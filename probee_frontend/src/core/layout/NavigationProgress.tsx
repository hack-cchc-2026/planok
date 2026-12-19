"use client";

import { Suspense, useCallback, useEffect, useRef, useState } from "react";
import { usePathname, useSearchParams } from "next/navigation";

// Fases de la máquina de estados de la barra. Es un indicador de navegación global que cubre el
// hueco del App Router entre el click en un link y el montaje de la nueva ruta (carga del bundle
// del segmento + primer render), intervalo en el que la vista queda estática sin feedback.
//
// idle     → invisible (width 0, opacity 0), sin timers corriendo.
// active   → visible, el "trickle" avanza con pasos decrecientes hacia un tope (~90%).
// complete → salta a 100%, hace fade out y luego resetea a idle.
type ProgressPhase = "idle" | "active" | "complete";

// Tope del trickle: nunca llega solo a 100%. El 100% se reserva para cuando la navegación termina
// de verdad (cambio de pathname/searchParams), para que el salto a 100% comunique "listo".
const TRICKLE_CEILING = 90;

// Retardo de aparición: no mostramos la barra apenas arranca la navegación. Si la ruta nueva monta
// antes de este umbral (navegación "instantánea", bundle cacheado), la barra ni se ve y evitamos
// un flash molesto. En navegaciones lentas, pasado el umbral, la barra aparece.
const SHOW_DELAY_MS = 120;

// Cadencia del trickle. Cada tick sube una fracción del espacio restante hasta el tope, así el
// avance es rápido al inicio y se frena cerca del final (sensación de "casi listo").
const TRICKLE_INTERVAL_MS = 200;
const TRICKLE_STEP_RATIO = 0.18;

// Tras saltar a 100%, dejamos que la transición de width se vea y luego fundimos y reseteamos.
const COMPLETE_HOLD_MS = 180;
const FADE_OUT_MS = 260;

// Detecta si el usuario prefiere movimiento reducido. Con reduced motion mostramos la barra pero
// sin el trickle llamativo: salta directo a un valor alto y se queda ahí hasta completar (fade
// simple), nada agresivo.
function prefersReducedMotion(): boolean {
  if (typeof window === "undefined" || !window.matchMedia) return false;
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

// Normaliza un href a su parte comparable (pathname + search) usando el origin actual. Devuelve
// null si el href no es una navegación interna que debamos interceptar.
function resolveInternalTarget(anchor: HTMLAnchorElement): string | null {
  const href = anchor.getAttribute("href");
  if (!href) return null;

  // Descarta esquemas no navegables y anclas en la misma página.
  if (
    href.startsWith("#") ||
    href.startsWith("mailto:") ||
    href.startsWith("tel:")
  ) {
    return null;
  }

  // Descarga: el click no cambia de ruta.
  if (anchor.hasAttribute("download")) return null;

  // Target que abre en otra pestaña/ventana: no es una navegación de esta vista.
  const target = anchor.getAttribute("target");
  if (target && target !== "_self") return null;

  // Resuelve contra el origin actual; si es externo, no lo tocamos.
  let url: URL;
  try {
    url = new URL(anchor.href, window.location.href);
  } catch {
    return null;
  }
  if (url.origin !== window.location.origin) return null;

  return `${url.pathname}${url.search}`;
}

// Lógica interna de la barra. Separada del wrapper con Suspense porque usa useSearchParams, que
// obliga a un límite de Suspense para no forzar CSR a toda la app.
function NavigationProgressInner() {
  const pathname = usePathname();
  const searchParams = useSearchParams();

  const [phase, setPhase] = useState<ProgressPhase>("idle");
  const [progress, setProgress] = useState(0);

  // Timers vivos entre renders. Se limpian en cada transición y en el cleanup del efecto.
  const showDelayRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const trickleRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const completeHoldRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const fadeOutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // Clave de la ruta actual (pathname + search). Cuando cambia, la navegación TERMINÓ: la ruta
  // nueva ya montó. La usamos para disparar el "complete".
  const routeKey = `${pathname}?${searchParams.toString()}`;

  // Marca que hay una navegación en curso iniciada por nosotros (click/popstate). Sin esto, el
  // primer render o cambios de ruta no originados por un click dispararían un "complete" espurio.
  const navigatingRef = useRef(false);
  // Guarda la ruta vigente al momento de arrancar, para no completar si el pathname no cambió.
  const lastRouteKeyRef = useRef(routeKey);

  const clearTimers = useCallback(() => {
    if (showDelayRef.current) {
      clearTimeout(showDelayRef.current);
      showDelayRef.current = null;
    }
    if (trickleRef.current) {
      clearInterval(trickleRef.current);
      trickleRef.current = null;
    }
    if (completeHoldRef.current) {
      clearTimeout(completeHoldRef.current);
      completeHoldRef.current = null;
    }
    if (fadeOutRef.current) {
      clearTimeout(fadeOutRef.current);
      fadeOutRef.current = null;
    }
  }, []);

  // Arranca el ciclo de la barra ante el inicio de una navegación (click interno o popstate).
  const startNavigation = useCallback(() => {
    // Ya hay una navegación en curso: no reiniciamos para no cortar el trickle en marcha.
    if (navigatingRef.current) return;
    navigatingRef.current = true;

    // Limpiamos cualquier timer residual (ej. un fade out a medio camino).
    clearTimers();

    const reduced = prefersReducedMotion();

    // Retardo de aparición: si la ruta monta antes del umbral, el efecto de routeKey completará
    // sin que la barra se haya mostrado (progress sigue en 0, phase vuelve a idle).
    showDelayRef.current = setTimeout(() => {
      showDelayRef.current = null;
      setPhase("active");

      if (reduced) {
        // Reduced motion: sin trickle animado. Saltamos a un valor alto y esperamos el complete.
        setProgress(TRICKLE_CEILING);
        return;
      }

      // Trickle: cada tick sube una fracción del espacio restante hasta el tope.
      setProgress(12);
      trickleRef.current = setInterval(() => {
        setProgress((current) => {
          if (current >= TRICKLE_CEILING) return current;
          const next = current + (TRICKLE_CEILING - current) * TRICKLE_STEP_RATIO;
          return next >= TRICKLE_CEILING ? TRICKLE_CEILING : next;
        });
      }, TRICKLE_INTERVAL_MS);
    }, SHOW_DELAY_MS);
  }, [clearTimers]);

  // Completa la barra: salta a 100%, sostiene un instante y luego funde y resetea a idle.
  const completeNavigation = useCallback(() => {
    navigatingRef.current = false;

    // Si la navegación completó durante el retardo de aparición, la barra nunca se mostró: cortamos
    // todo y volvemos a idle sin pintar nada (evita el flash en navegaciones instantáneas).
    if (showDelayRef.current) {
      clearTimers();
      setPhase("idle");
      setProgress(0);
      return;
    }

    // Si no estábamos en una navegación visible, no hay nada que completar.
    clearTimers();
    setPhase("complete");
    setProgress(100);

    completeHoldRef.current = setTimeout(() => {
      completeHoldRef.current = null;
      // Dispara el fade out (la opacity se controla por phase === "complete" en el estilo).
      fadeOutRef.current = setTimeout(() => {
        fadeOutRef.current = null;
        setPhase("idle");
        setProgress(0);
      }, FADE_OUT_MS);
    }, COMPLETE_HOLD_MS);
  }, [clearTimers]);

  // Intercepta clicks en anchors internos a nivel documento para detectar el INICIO de la
  // navegación (antes de que cambie el pathname). También escucha popstate (atrás/adelante).
  useEffect(() => {
    function onClick(event: MouseEvent) {
      // Respeta clicks modificados (abren en pestaña nueva / descargan) y botones no primarios.
      if (
        event.defaultPrevented ||
        event.button !== 0 ||
        event.metaKey ||
        event.ctrlKey ||
        event.shiftKey ||
        event.altKey
      ) {
        return;
      }

      // Busca el <a> en el target o sus ancestros (el click puede caer en un hijo del link).
      const target = event.target as Element | null;
      const anchor = target?.closest("a");
      if (!anchor) return;

      const destination = resolveInternalTarget(anchor as HTMLAnchorElement);
      if (destination === null) return;

      // Mismo destino que la ruta actual: no hay navegación, no mostramos la barra.
      const currentKey = `${window.location.pathname}${window.location.search}`;
      if (destination === currentKey) return;

      startNavigation();
    }

    function onPopState() {
      startNavigation();
    }

    document.addEventListener("click", onClick);
    window.addEventListener("popstate", onPopState);
    return () => {
      document.removeEventListener("click", onClick);
      window.removeEventListener("popstate", onPopState);
    };
  }, [startNavigation]);

  // Cuando cambia la ruta (pathname + searchParams), la navegación TERMINÓ: completamos la barra.
  // En el primer render routeKey === lastRouteKeyRef, así que no dispara nada.
  useEffect(() => {
    if (routeKey === lastRouteKeyRef.current) return;
    lastRouteKeyRef.current = routeKey;
    completeNavigation();
  }, [routeKey, completeNavigation]);

  // Limpieza de timers al desmontar.
  useEffect(() => clearTimers, [clearTimers]);

  const visible = phase !== "idle";

  return (
    <div
      // Región de estado, no interactiva. aria-hidden: es feedback visual puro; el screen reader
      // ya anuncia el cambio de página por el cambio de contenido.
      aria-hidden="true"
      className="pointer-events-none fixed inset-x-0 top-0 z-[70] h-0.5"
    >
      <div
        // La barra en sí: ancho = progreso, color de marca (token accent), con un leve glow al
        // frente para que lea más "pro". La opacidad baja a 0 en idle y en el fade out del complete.
        className="h-full bg-accent shadow-[0_0_8px_0_rgb(var(--accent)/0.6)]"
        style={{
          width: `${progress}%`,
          opacity: visible ? 1 : 0,
          // Width con ease-out; en complete la transición es un toque más rápida para que el salto
          // a 100% se sienta inmediato. Opacity siempre suave.
          transition:
            phase === "complete"
              ? `width 180ms ease-out, opacity ${FADE_OUT_MS}ms ease-out`
              : "width 220ms ease-out, opacity 160ms ease-out",
        }}
        data-testid="navigation-progress-bar"
        data-phase={phase}
      />
    </div>
  );
}

// Barra de progreso de navegación global. Se monta una vez en el shell y cubre tanto la vista
// normal como la admin. Envuelta en su propio Suspense porque useSearchParams exige un límite de
// Suspense; con fallback null no obligamos a CSR al resto de la app.
export function NavigationProgress() {
  return (
    <Suspense fallback={null}>
      <NavigationProgressInner />
    </Suspense>
  );
}

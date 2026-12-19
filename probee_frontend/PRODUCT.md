# Product
<!-- impeccable:product-schema 1 -->

## Platform
web

## Users
Auditores de obra (en terreno, desde el celular, con luz solar), revisores que validan evidencias (oficina, escritorio) y mandantes o financiadoras que deciden con el informe (solo lectura). Equipo de 3 personas en un hackathon; demo con jurado.

## Product Purpose
Probee verifica el avance de una obra con fotos geolocalizadas tomadas por cualquier auditor, mide la desviación contra la planificación y deja la decisión final en una persona. Éxito: registrar una evidencia en menos de 60 s y que el panel refleje el cambio de inmediato.

## Positioning
Las reglas son código determinista, ningún modelo decide; cada resultado muestra su evidencia (foto, hora, ubicación, auditor) y una persona confirma o rechaza lo dudoso.

## Operating Context
Caso de prueba: un auditorio tratado como obra en construcción, con cinco recintos y 15 partidas. Fecha de hoy simulada. Roles Auditor, Revisor y Mandante, sin login.

## Capabilities and Constraints
Texto de interfaz en español neutro simple, sin jerga ni siglas. Código en inglés. Pantallas desde 360 px de ancho. El color nunca es el único indicador de estado. Stack: Next.js, Tailwind, FastAPI.

## Brand Commitments
Nombre: Probee. La interfaz reutiliza el sistema de tokens y los componentes de `pia-jira-frontend` (Inter, tokens semánticos, navy y azul de marca).

## Evidence on Hand
Datos sintéticos y fotos de relleno. No hay fotos reales todavía ni logo definitivo.

## Product Principles
- La evidencia es visible en cada resultado.
- Una persona decide; el sistema solo señala.
- Una acción principal por pantalla.
- Claridad antes que ornamento.

## Accessibility & Inclusion
Texto de al menos 16 px en celular, objetivos táctiles de 48 px, estados con palabra además de color.

> Nota: este registro se infirió de la especificación del proyecto y de las instrucciones del usuario; no hubo entrevista de producto.

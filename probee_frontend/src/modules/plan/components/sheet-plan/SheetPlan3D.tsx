"use client";

import { Edges, OrbitControls, useTexture } from "@react-three/drei";
import { Canvas, useThree } from "@react-three/fiber";
import { RotateCcw, ZoomIn, ZoomOut } from "lucide-react";
import { Suspense, useEffect, useRef, useState, type ElementRef, type MutableRefObject, type RefObject } from "react";
import { PerspectiveCamera, SRGBColorSpace } from "three";

import { Button } from "@/shared/ui";
import type { PlanSheet } from "@/types";

import { ZONE_TONE_COLORS, type ZoneTone } from "../../lib";

const SHEET_WIDTH = 100;
const ZONE_HEIGHT = 3.2;
const ZOOM_IN_FACTOR = 0.8;
const ZOOM_OUT_FACTOR = 1.25;
const CAMERA_FOV = 35;
const CAMERA_ELEVATION = (55 * Math.PI) / 180;
const FRAME_MARGIN = 1.12;

function fitCameraPosition(depth: number, aspect: number): [number, number, number] {
  const verticalHalf = (CAMERA_FOV * Math.PI) / 360;
  const horizontalHalf = Math.atan(Math.tan(verticalHalf) * aspect);
  const distance = Math.max(
    SHEET_WIDTH / 2 / Math.tan(horizontalHalf),
    depth / 2 / Math.tan(verticalHalf),
  ) * FRAME_MARGIN;

  return [0, distance * Math.sin(CAMERA_ELEVATION), distance * Math.cos(CAMERA_ELEVATION)];
}

interface CameraFitProps {
  depth: number;
  controlsRef: RefObject<ElementRef<typeof OrbitControls> | null>;
  fitRef: MutableRefObject<(() => void) | null>;
}

function CameraFit({ depth, controlsRef, fitRef }: CameraFitProps) {
  const { camera, size } = useThree();

  useEffect(() => {
    function fit() {
      if (!(camera instanceof PerspectiveCamera))
        return;

      camera.position.set(...fitCameraPosition(depth, size.width / Math.max(size.height, 1)));
      camera.lookAt(0, 0, 0);
      controlsRef.current?.target.set(0, 0, 0);
      controlsRef.current?.update();
    }

    fitRef.current = fit;
    fit();
  }, [camera, size.width, size.height, depth, controlsRef, fitRef]);

  return null;
}

export interface SheetZone3D {
  id: string;
  name: string;
  floorPlan: { left: number; top: number; width: number; height: number };
  tone: ZoneTone;
  isInteractive: boolean;
}

interface SheetPlan3DProps {
  sheet: PlanSheet;
  zones: SheetZone3D[];
  selectedZoneId: string | null;
  onSelectZone: (zoneId: string) => void;
}

function SheetFloor({ imageUrl, depth }: { imageUrl: string; depth: number }) {
  const texture = useTexture(imageUrl);

  texture.colorSpace = SRGBColorSpace;
  texture.anisotropy = 8;

  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <planeGeometry args={[SHEET_WIDTH, depth]} />
      <meshStandardMaterial map={texture} roughness={1} />
    </mesh>
  );
}

interface ZoneBlockProps {
  zone: SheetZone3D;
  depth: number;
  isSelected: boolean;
  onHover: (zone: SheetZone3D | null) => void;
  onSelect: (zoneId: string) => void;
}

function ZoneBlock({ zone, depth, isSelected, onHover, onSelect }: ZoneBlockProps) {
  const { left, top, width, height } = zone.floorPlan;
  const color = ZONE_TONE_COLORS[zone.tone];
  const sizeX = (width / 100) * SHEET_WIDTH;
  const sizeZ = (height / 100) * depth;
  const centerX = ((left + width / 2) / 100) * SHEET_WIDTH - SHEET_WIDTH / 2;
  const centerZ = ((top + height / 2) / 100) * depth - depth / 2;
  const blockHeight = isSelected ? ZONE_HEIGHT * 1.6 : ZONE_HEIGHT;

  return (
    <mesh
      position={[centerX, blockHeight / 2 + 0.02, centerZ]}
      castShadow
      onClick={(event) => {
        event.stopPropagation();

        if (zone.isInteractive)
          onSelect(zone.id);
      }}
      onPointerOver={(event) => {
        event.stopPropagation();
        onHover(zone);
        document.body.style.cursor = zone.isInteractive ? "pointer" : "default";
      }}
      onPointerOut={() => {
        onHover(null);
        document.body.style.cursor = "auto";
      }}
    >
      <boxGeometry args={[Math.max(sizeX - 0.2, 0.2), blockHeight, Math.max(sizeZ - 0.2, 0.2)]} />
      <meshStandardMaterial color={color} transparent opacity={isSelected ? 0.6 : zone.isInteractive ? 0.32 : 0.18} roughness={0.9} />
      <Edges color={color} threshold={15} />
    </mesh>
  );
}

export function SheetPlan3D({ sheet, zones, selectedZoneId, onSelectZone }: SheetPlan3DProps) {
  const controlsRef = useRef<ElementRef<typeof OrbitControls>>(null);
  const [hoveredZone, setHoveredZone] = useState<SheetZone3D | null>(null);
  const depth = (sheet.height / sheet.width) * SHEET_WIDTH;
  const fitRef = useRef<(() => void) | null>(null);
  const selectedZone = zones.find((zone) => zone.id === selectedZoneId) ?? null;
  const labelZone = hoveredZone ?? selectedZone;

  useEffect(() => () => {
    document.body.style.cursor = "auto";
  }, []);

  function zoomBy(factor: number) {
    const controls = controlsRef.current;

    if (!controls)
      return;

    const offset = controls.object.position.clone().sub(controls.target).multiplyScalar(factor);

    controls.object.position.copy(controls.target).add(offset);
    controls.update();
  }

  function resetView() {
    fitRef.current?.();
  }

  return (
    <div className="relative h-[420px] min-h-0 overflow-hidden rounded-2xl border border-line/[0.08] bg-gradient-to-b from-slate-50 to-slate-100 shadow-card xl:h-[75vh]">
      <Canvas
        shadows
        dpr={[1, 2]}
        camera={{ position: [0, 120, 90], fov: CAMERA_FOV, near: 1, far: 2000 }}
        gl={{ alpha: true, antialias: true }}
        aria-label={`Modelo 3D de la lámina ${sheet.name}`}
        onPointerMissed={() => setHoveredZone(null)}
      >
        <ambientLight intensity={1.1} />
        <hemisphereLight args={["#ffffff", "#cbd5e1", 0.55]} />
        <directionalLight position={[40, 90, 50]} intensity={1.2} castShadow shadow-mapSize={[2048, 2048]} />
        <Suspense fallback={null}>
          <SheetFloor imageUrl={sheet.imageUrl} depth={depth} />
        </Suspense>
        {zones.map((zone) => (
          <ZoneBlock
            key={zone.id}
            zone={zone}
            depth={depth}
            isSelected={zone.id === selectedZoneId}
            onHover={setHoveredZone}
            onSelect={onSelectZone}
          />
        ))}
        <CameraFit depth={depth} controlsRef={controlsRef} fitRef={fitRef} />
        <OrbitControls
          ref={controlsRef}
          makeDefault
          enableDamping
          dampingFactor={0.1}
          minDistance={15}
          maxDistance={600}
          maxPolarAngle={Math.PI / 2.15}
          target={[0, 0, 0]}
        />
      </Canvas>
      {labelZone && (
        <div className="pointer-events-none absolute left-3 top-3 flex items-center gap-2 rounded-full bg-surface/95 px-3 py-1.5 text-sm font-medium text-content-strong shadow-menu ring-1 ring-line/10">
          <span aria-hidden className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: ZONE_TONE_COLORS[labelZone.tone] }} />
          {labelZone.name}
        </div>
      )}
      <div className="absolute bottom-3 right-3 flex items-center gap-1 rounded-full border border-line/15 bg-surface/95 p-0.5 shadow-sm">
        <Button variant="ghost" size="icon" aria-label="Alejar el modelo" onClick={() => zoomBy(ZOOM_OUT_FACTOR)} className="h-10 w-10 rounded-full">
          <ZoomOut className="h-4 w-4" aria-hidden />
        </Button>
        <Button variant="ghost" size="icon" aria-label="Acercar el modelo" onClick={() => zoomBy(ZOOM_IN_FACTOR)} className="h-10 w-10 rounded-full">
          <ZoomIn className="h-4 w-4" aria-hidden />
        </Button>
        <Button variant="ghost" size="icon" aria-label="Restablecer la vista del modelo" onClick={resetView} className="h-10 w-10 rounded-full">
          <RotateCcw className="h-4 w-4" aria-hidden />
        </Button>
      </div>
    </div>
  );
}

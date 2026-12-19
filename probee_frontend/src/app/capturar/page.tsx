import type { Metadata } from "next";
import { CaptureView } from "@/modules/capture/components/CaptureView";

export const metadata: Metadata = {
  title: "Registrar evidencia · Probee",
  robots: { index: false, follow: false },
};

export default function CapturePage() {
  return <CaptureView />;
}

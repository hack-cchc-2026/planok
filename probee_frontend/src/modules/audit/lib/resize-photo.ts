import { MAX_PHOTO_SIDE_PX, PHOTO_JPEG_QUALITY } from "./audit-constants";
import { calculateTargetSize } from "./calculate-target-size";

export async function resizePhoto(file: Blob): Promise<Blob> {
  const bitmap = await createImageBitmap(file, { imageOrientation: "from-image" });
  const { width, height } = calculateTargetSize(
    bitmap.width,
    bitmap.height,
    MAX_PHOTO_SIDE_PX,
  );
  const canvas = document.createElement("canvas");

  canvas.width = width;
  canvas.height = height;

  const context = canvas.getContext("2d");

  if (!context)
    throw new Error("Canvas no disponible");

  context.drawImage(bitmap, 0, 0, width, height);
  bitmap.close();

  return new Promise<Blob>((resolve, reject) => {
    canvas.toBlob(
      (blob) => (blob ? resolve(blob) : reject(new Error("No se pudo reducir la foto"))),
      "image/jpeg",
      PHOTO_JPEG_QUALITY,
    );
  });
}

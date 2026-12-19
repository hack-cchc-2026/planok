import Image from "next/image";

interface EvidencePhotoProps {
  url: string;
  alt: string;
}

export function EvidencePhoto({ url, alt }: EvidencePhotoProps) {
  return (
    <Image
      src={url}
      alt={alt}
      width={320}
      height={200}
      unoptimized
      className="aspect-[16/10] w-full rounded-xl object-cover ring-1 ring-line/10"
    />
  );
}

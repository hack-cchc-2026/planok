import type { EvidenceDraft } from "@/types";

export function buildEvidenceFormData(draft: EvidenceDraft): FormData {
  const formData = new FormData();
  const photosMeta = draft.photos.map((photo) => ({
    hash: photo.hash,
    lat: photo.lat,
    lon: photo.lon,
    capturedAt: photo.capturedAt,
  }));

  formData.set("workItemId", draft.workItemId);
  formData.set("result", draft.result);
  formData.set("criteriaMet", JSON.stringify(draft.criteriaMet));
  formData.set("comment", draft.comment);
  formData.set("photosMeta", JSON.stringify(photosMeta));

  if (draft.progressPct !== undefined && draft.progressPct !== null)
    formData.set("progressPct", String(draft.progressPct));

  draft.photos.forEach((photo, index) => {
    formData.append("photos", photo.file, `photo-${index + 1}.jpg`);
  });

  return formData;
}

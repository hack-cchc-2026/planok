import { describe, expect, it } from "vitest";

import { buildEvidenceFormData } from "./build-evidence-form-data";

describe("buildEvidenceFormData", () => {
  const formData = buildEvidenceFormData({
    workItemId: "P01",
    result: "observado",
    criteriaMet: ["a"],
    comment: "ok",
    photos: [
      {
        id: "1",
        file: new Blob(["x"]),
        previewUrl: "blob:x",
        hash: "abc",
        lat: null,
        lon: -70.5,
        capturedAt: "2026-12-19T10:00:00.000Z",
      },
    ],
  });

  it("serializes scalar fields and json arrays", () => {
    expect(formData.get("workItemId")).toBe("P01");
    expect(formData.get("criteriaMet")).toBe("[\"a\"]");
  });

  it("aligns photosMeta with the files and keeps null positions", () => {
    const meta = JSON.parse(formData.get("photosMeta") as string);

    expect(meta).toEqual([
      { hash: "abc", lat: null, lon: -70.5, capturedAt: "2026-12-19T10:00:00.000Z" },
    ]);
    expect(formData.getAll("photos")).toHaveLength(1);
  });
});

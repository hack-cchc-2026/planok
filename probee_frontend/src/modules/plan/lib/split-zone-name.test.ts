import { splitZoneName } from "./split-zone-name";

describe("splitZoneName", () => {
  it("keeps a single word in one line", () => {
    expect(splitZoneName("Platea")).toEqual(["Platea"]);
  });

  it("splits two words in two lines", () => {
    expect(splitZoneName("Cabina técnica")).toEqual(["Cabina", "técnica"]);
  });

  it("splits three words keeping the longer part first", () => {
    expect(splitZoneName("Salidas de emergencia")).toEqual(["Salidas de", "emergencia"]);
  });
});

import { suggestSlug, validateSlug } from "./suggest-slug";

describe("suggestSlug", () => {
  it("removes accents, spaces and symbols", () => {
    expect(suggestSlug("Constructora Ñuñoa & Cía.")).toBe("constructora-nunoa-cia");
  });

  it("limits the length without a trailing dash", () => {
    const slug = suggestSlug(`${"a".repeat(39)} b`);
    expect(slug.length).toBeLessThanOrEqual(40);
    expect(slug.endsWith("-")).toBe(false);
  });
});

describe("validateSlug", () => {
  it("accepts a valid slug", () => {
    expect(validateSlug("constructora-sur")).toBeNull();
  });

  it("rejects reserved and malformed slugs", () => {
    expect(validateSlug("admin")).not.toBeNull();
    expect(validateSlug("-sur")).not.toBeNull();
    expect(validateSlug("Sur")).not.toBeNull();
    expect(validateSlug("")).not.toBeNull();
  });
});

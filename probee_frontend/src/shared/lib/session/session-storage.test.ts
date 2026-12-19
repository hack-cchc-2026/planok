import type { Session } from "@/types";
import { isSessionValid } from "./session-storage";

const SESSION: Session = {
  accessToken: "token",
  expiresAt: 2_000,
  user: {
    id: "u1",
    name: "Dani",
    email: "dani@demo.probee.cl",
    tenant: { id: "t1", slug: "demo", name: "Demo" },
    enabledModules: ["plan"],
    permissions: { plan: ["read"] },
  },
};

describe("isSessionValid", () => {
  it("accepts a complete session that has not expired", () => {
    expect(isSessionValid(SESSION, 1_000)).toBe(true);
  });

  it("rejects an expired session", () => {
    expect(isSessionValid(SESSION, 3_000)).toBe(false);
  });

  it("rejects incomplete data", () => {
    expect(isSessionValid({ accessToken: "token" }, 1_000)).toBe(false);
    expect(isSessionValid(null, 1_000)).toBe(false);
  });
});

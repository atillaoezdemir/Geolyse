import { describe, expect, it } from "vitest";

import { shouldOpenDashboardCustomizer } from "./dashboard-customizer-query";

describe("shouldOpenDashboardCustomizer", () => {
  it("opens edit mode only for the allowlisted customize=1 value", () => {
    expect(shouldOpenDashboardCustomizer("1")).toBe(true);
    expect(shouldOpenDashboardCustomizer(null)).toBe(false);
    expect(shouldOpenDashboardCustomizer("true")).toBe(false);
    expect(shouldOpenDashboardCustomizer("0")).toBe(false);
  });
});

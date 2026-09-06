/** Only the explicit allowlisted query value opens dashboard edit mode. */
export function shouldOpenDashboardCustomizer(value: string | null): boolean {
  return value === "1";
}

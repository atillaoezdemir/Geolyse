import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import HelpPage from "./page";

const mockParams = { locale: "en" };

vi.mock("next/navigation", () => ({
  useParams: () => mockParams,
  useRouter: () => ({
    push: vi.fn(),
    replace: vi.fn(),
  }),
  usePathname: () => "/en/help",
}));

vi.mock("next-intl", () => ({
  useTranslations: () => (key: string, values?: Record<string, unknown>) => {
    if (values && "count" in values) {
      return `${values.count} result(s) found`;
    }
    return key;
  },
}));

describe("HelpPage", () => {
  beforeEach(() => {
    mockParams.locale = "en";
  });

  afterEach(cleanup);

  it("renders page header, search bar, table of contents, and guide sections", () => {
    render(<HelpPage />);

    expect(screen.getByRole("heading", { level: 1 })).toBeDefined();
    expect(screen.getByPlaceholderText("search_placeholder")).toBeDefined();
    expect(screen.getAllByText("user_guide_title").length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText("faq_title").length).toBeGreaterThanOrEqual(1);

    // Check that chapters from the English guide are rendered
    expect(screen.getAllByText("1. Getting Started with GeoLyse").length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText("2. Projects & Crawl Configuration").length).toBeGreaterThanOrEqual(1);
  });

  it("renders the table of contents with anchor links", () => {
    render(<HelpPage />);

    const faqAnchor = screen.getByRole("link", { name: /faq_title/i });
    expect(faqAnchor.getAttribute("href")).toBe("#faq");

    const gettingStartedAnchor = screen.getByRole("link", {
      name: /1\. Getting Started with GeoLyse/i,
    });
    expect(gettingStartedAnchor.getAttribute("href")).toBe("#getting-started");
  });

  it("expands and collapses FAQ accordion items on click", async () => {
    const user = userEvent.setup();
    render(<HelpPage />);

    const questionButton = screen.getByRole("button", {
      name: /How do I create a new project\?/i,
    });

    expect(questionButton.getAttribute("aria-expanded")).toBe("false");
    expect(
      screen.queryByText(/Click 'Projects' in the sidebar and then '\+ New Project'/i),
    ).toBeNull();

    // Click to expand
    await user.click(questionButton);
    expect(questionButton.getAttribute("aria-expanded")).toBe("true");
    expect(
      screen.getByText(/Click 'Projects' in the sidebar and then '\+ New Project'/i),
    ).toBeDefined();

    // Click again to collapse
    await user.click(questionButton);
    expect(questionButton.getAttribute("aria-expanded")).toBe("false");
  });

  it("filters guide sections and FAQs in real time when searching", async () => {
    const user = userEvent.setup();
    render(<HelpPage />);

    const searchInput = screen.getByPlaceholderText("search_placeholder");

    await user.type(searchInput, "robots.txt");

    // Match count appears
    expect(screen.getByText(/result\(s\) found/i)).toBeDefined();

    // Guide section mentioning robots.txt should be visible
    expect(screen.getAllByText("2. Projects & Crawl Configuration").length).toBeGreaterThanOrEqual(1);

    // Matching FAQ question should be visible
    expect(
      screen.getByRole("button", { name: /What are 'Allowed Hosts' and 'Path Prefixes'\?/i }),
    ).toBeDefined();

    // Clear search button should clear the query
    const clearButton = screen.getByRole("button", { name: "search_clear" });
    await user.click(clearButton);
    expect((searchInput as HTMLInputElement).value).toBe("");
  });

  it("shows an empty search state when no results match", async () => {
    const user = userEvent.setup();
    render(<HelpPage />);

    const searchInput = screen.getByPlaceholderText("search_placeholder");
    await user.type(searchInput, "nonexistentqueryXYZ12345");

    expect(screen.getByText("search_no_results_title")).toBeDefined();
    expect(screen.getByText("search_no_results_desc")).toBeDefined();

    const clearButtons = screen.getAllByRole("button", { name: "search_clear" });
    await user.click(clearButtons[0]);
    expect(screen.queryByText("search_no_results_title")).toBeNull();
  });

  it("filters content by category chip", async () => {
    const user = userEvent.setup();
    render(<HelpPage />);

    // Click "Pipeline & Execution" category
    const pipelineChip = screen.getByRole("button", { name: "Pipeline & Execution" });
    await user.click(pipelineChip);

    // Pipeline guide section should be present
    expect(screen.getAllByText("3. Pipeline Execution & Status Monitoring").length).toBeGreaterThanOrEqual(1);

    // Getting Started should not be visible
    expect(screen.queryByText("1. Getting Started with GeoLyse")).toBeNull();

    // All categories chip restores everything
    const allChip = screen.getByRole("button", { name: "category_filter_all" });
    await user.click(allChip);
    expect(screen.getAllByText("1. Getting Started with GeoLyse").length).toBeGreaterThanOrEqual(1);
  });

  it("renders German content when locale is de", () => {
    mockParams.locale = "de";
    render(<HelpPage />);

    expect(screen.getAllByText("1. Erste Schritte mit GeoLyse").length).toBeGreaterThanOrEqual(1);
    expect(
      screen.getByRole("button", { name: /Wie lege ich ein neues Projekt an\?/i }),
    ).toBeDefined();
  });
});

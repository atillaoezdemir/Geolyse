export const trackedProject = {
  id: "thws",
  name: "THWS",
  domain: "thws.de",
  sectorKey: "sector",
  currentScore: 72,
  previousScore: 68,
  lastScan: "2026-07-09 09:10",
  lastReport: "2026-07-09 09:45",
  nextScan: "2026-07-10 09:00",
  reportContact: "kommunikation@thws.de",
};

export const scoreHistory = [
  { id: "mon", score: 66 },
  { id: "tue", score: 68 },
  { id: "wed", score: 67 },
  { id: "thu", score: 70 },
  { id: "fri", score: 72 },
];

export const scoreBreakdown = [
  { id: "brand_clarity", score: 78 },
  { id: "page_consistency", score: 74 },
  { id: "structured_signals", score: 61 },
  { id: "citation_visibility", score: 69 },
];

export const openPoints = ["item_1", "item_2", "item_3"];

export const strengths = ["item_1", "item_2", "item_3"];

export const reportRequests = [
  { id: "meeting_summary" },
  { id: "weekly_summary" },
];

export const llmModels = [
  { id: "chatgpt", score: 81, citations: 14, trust: 84, tone: "clear", delta: 6 },
  { id: "gemini", score: 74, citations: 9, trust: 76, tone: "formal", delta: 3 },
  { id: "perplexity", score: 69, citations: 11, trust: 72, tone: "research", delta: 5 },
  { id: "claude", score: 77, citations: 8, trust: 80, tone: "balanced", delta: 4 },
];

export const llmResponses = [
  {
    id: "programs",
    questionKey: "programs",
    answerIds: ["chatgpt", "gemini", "perplexity", "claude"],
  },
  {
    id: "international",
    questionKey: "international",
    answerIds: ["chatgpt", "gemini", "perplexity", "claude"],
  },
];

export const citationSources = [
  { id: "study_programs", modelId: "chatgpt", citations: 5, confidence: 86 },
  { id: "admissions", modelId: "gemini", citations: 4, confidence: 73 },
  { id: "research", modelId: "perplexity", citations: 6, confidence: 78 },
  { id: "homepage", modelId: "claude", citations: 3, confidence: 81 },
  { id: "international_office", modelId: "chatgpt", citations: 4, confidence: 79 },
];

export const competitorBenchmarks = [
  { id: "thws", score: 72, llmVisibility: 81, citationShare: 24, structuredSignals: 61, rank: 2 },
  { id: "uni_wuerzburg", score: 79, llmVisibility: 85, citationShare: 29, structuredSignals: 74, rank: 1 },
  { id: "hs_ansbach", score: 66, llmVisibility: 70, citationShare: 18, structuredSignals: 58, rank: 3 },
  { id: "uni_bamberg", score: 63, llmVisibility: 67, citationShare: 16, structuredSignals: 55, rank: 4 },
];

export const timeComparisons = [
  { id: "baseline", labelKey: "baseline", score: 61, llmVisibility: 65, citations: 22 },
  { id: "last_week", labelKey: "last_week", score: 68, llmVisibility: 73, citations: 31 },
  { id: "current", labelKey: "current", score: 72, llmVisibility: 81, citations: 42 },
];

export const recommendedFocusAreas = [
  { id: "program_clarity", impact: "high" },
  { id: "entity_markup", impact: "medium" },
  { id: "international_pages", impact: "high" },
];

---
id: enable-or-disable-pipeline-step
version: 1
title: Enabling or Disabling Pipeline Evaluation Steps
locale: en
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - disable pipeline step
  - toggle evaluation step
  - turn off pdf ocr
  - enable analysis stage
keywords:
  - pipeline step
  - toggle
  - disable step
  - enable step
  - ocr toggle
  - modular stage
suggested_prompts:
  - "Can I disable OCR or deep PDF extraction in the pipeline?"
  - "How do I toggle optional evaluation steps?"
actions:
  - open_ai_pipeline_admin
related_articles:
  - ai-pipeline-steps
  - ai-pipeline-overview
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
Platform administrators can toggle optional pipeline steps—such as resource-intensive PDF optical character recognition (OCR) or supplemental keyword heuristics—to balance analysis speed against evaluation depth.

## Steps
1. Access AI Pipeline Admin and navigate to the Steps tab.
2. Locate the modular pipeline steps equipped with an Enable/Disable toggle switch.
3. Identify the step you wish to toggle, such as PDF OCR Fallback or Keyword Extraction.
4. Click the toggle switch to change the state between Enabled and Disabled.
5. Review the operational confirmation modal noting the impact on analysis duration and score granularity.
6. Confirm the change to update the active pipeline definition.

## What happens next?
Subsequent pipeline executions skip disabled steps. In run logs and stage monitors, skipped steps are tagged with a Skipped badge rather than Failed, and the flow proceeds immediately to the next task.

## Important notes
Mandatory core stages—Discovery, Content Extraction, LLM Evaluation, and Synthesis—cannot be disabled because omitting them prevents GEO score calculation. Disabling OCR means scanned image-only PDFs will yield empty text and cannot be evaluated by the LLM.

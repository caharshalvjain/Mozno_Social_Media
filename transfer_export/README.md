# Mozno Wealth — Portable Script & Tone Transfer Package

This folder is the **single canonical source of truth** for **CA Harshal Jain / Mozno Wealth's** writing voice, script structures, brand guidelines, Reel Scripts, LinkedIn Posts, and Instagram Captions (duplicate `.md` archives previously in `training_data/scripts/` have been retired and `mozno_wealth_agents/` now points directly here). It also serves as a complete portable package for any new AI tool, workspace, or content pipeline.

---

## Included Files

| File | Contents | Count |
| :--- | :--- | :--- |
| [`01_tone_and_style_guide.md`](./01_tone_and_style_guide.md) | Complete Voice, Tone, Formatting, Brand Colors/Typography, SEBI Compliance Checklist, and Copy-Paste System Prompt | Master Guide |
| [`02_all_reel_scripts.md`](./02_all_reel_scripts.md) | All deduplicated Instagram Reels & YouTube Shorts scripts (Part A: 7 original training scripts · Part B: 11 production & generated scripts) | **18 Scripts** |
| [`03_all_linkedin_scripts.md`](./03_all_linkedin_scripts.md) | All deduplicated LinkedIn posts (Part A: 21 original training posts · Part B: 9 production & generated posts) | **30 Posts** |
| [`04_all_instagram_captions.md`](./04_all_instagram_captions.md) | Consolidated Instagram Reel captions & descriptions extracted from Reels 11, 13–18 | **7 Captions** |

---

## Cleanup & Compliance Applied During Export

1. **Deduplication:** Removed 2 accidental duplicate entries from the original LinkedIn archive (duplicate *Life Cycle Funds* and duplicate *IDFC First Bank ₹590 Cr Fraud* posts, including glued hashtag boundaries).
2. **Noise Removal:** Excluded empty topic-only placeholder lines, internal E2E test dummy stubs (`Manual Video Script Edit` / `Manual LinkedIn Post Edit`), and AI chat preamble lines (`"Here is your high-retention..."`).
3. **Formatting Cleanup:** Converted raw LinkedIn markdown hashtag links (`[**hashtag#Tag**](https://www.linkedin.com/...)`) into clean `#Tag` tokens while preserving all post prose verbatim. Separated the STT LinkedIn draft that was previously embedded inside the short-form archive.
4. **Regulatory Sanitization:** Removed inaccurate `"SEBI-registered Investment Advisor"` / `"SEBI Registered RIA"` claims and cue-sheet badges from older generated drafts to enforce Mozno Wealth's strict regulatory rule (**Mozno Wealth is NOT a SEBI-registered Investment Advisor**).

---

## How to Transfer Into Another AI Tool or Project

1. Upload **`01_tone_and_style_guide.md`**, **`02_all_reel_scripts.md`**, **`03_all_linkedin_scripts.md`**, and **`04_all_instagram_captions.md`** as knowledge/reference files in your new Claude Project, Custom GPT, Gemini Gem, or Agent workspace.
2. Paste the **Copy-Paste Transfer System Prompt** from Section 6 of `01_tone_and_style_guide.md` into the project's custom instructions / system prompt.
3. Ask for a new Reel script or LinkedIn post on any financial topic—the model will have Harshal's exact Hinglish spoken cadence, English LinkedIn analytical structure, and regulatory guardrails in context.

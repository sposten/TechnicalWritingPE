# TechnicalWritingPE — The "Pro Enough" Guide to Technical Writing & Presentations

A friendly, zero-gatekeeping, deeply practical guide to writing documentation people actually read, emails people answer, READMEs that work in 60 seconds, and visual-first technical presentations that land cleanly in person and on screen.

## Files in This Repository

- **[`pro-enough-technical-writing-presentations-guide.md`](pro-enough-technical-writing-presentations-guide.md)** — Full Markdown source (34 sections across 6 parts, 4 appendices, 7 custom SVG figures, 7 Mermaid diagrams, concrete before/after rewrites, and 13 hands-on exercises).
- **[`pro-enough-technical-writing-presentations-guide.html`](pro-enough-technical-writing-presentations-guide.html)** — Standalone, offline, print-ready HTML handout (all SVG figures and diagrams inlined).
- **[`pro-enough-technical-writing-presentations-guide.pdf`](pro-enough-technical-writing-presentations-guide.pdf)** — Ready-to-share Letter-size PDF version.
- **[`figures/`](figures/)** — 7 custom vector SVG illustrations plus [`make_figures.py`](figures/make_figures.py) to regenerate them.
- **[`code/`](code/)** — Runnable pure-Python technical prose and slide-deck linter ([`doc_linter.py`](code/doc_linter.py)) computing Flesch Reading Ease, Flesch-Kincaid Grade Level, sentence length, passive-voice candidates, weasel/filler words, slide word budgets, and speaking-time estimates across the embedded PulseCheck v2.0 before/after suite or any Markdown file you pass on the CLI.

## What's Inside

1. **Part 1: Foundations — Clear Thinking on the Page (§1–§5)** — Why writing and presenting multiply your technical career (90-second history from Bell Labs memos and IETF RFCs to the Plain Writing Act of 2010 and docs-as-code), audience & Job-to-Be-Done analysis (scanning vs. studying and beating the curse of knowledge), BLUF and the inverted pyramid, plain English, strong verbs, readability formulas (Flesch Reading Ease and Flesch-Kincaid Grade Level with their honest limits), and the Four-Pass Editing Workflow plus global English.
2. **Part 2: Technical Documentation & Docs-as-Code (§6–§12)** — Daniele Procida's four-quadrant Diátaxis framework (Tutorials, How-To Guides, Reference, Explanation), scannable doc structure and progressive disclosure, docs-as-code with Git, `markdownlint`, Vale, and December 2026 static site generators (Zensical, Material for MkDocs maintenance mode, Astro Starlight, Docusaurus, Sphinx), OpenAPI 3.1/3.2 and CLI reference docs, engineering RFCs and Michael Nygard's ADRs, 3:00 AM runbooks and blameless postmortems, and keeping docs fresh without heroics.
3. **Part 3: READMEs, Repos & Everyday Workplace Writing (§13–§18)** — Nine-part anatomy of a 60-second Quickstart README, Keep a Changelog, `CONTRIBUTING.md`, Conventional Commits and PR descriptions, emails people actually read and answer (actionable subjects, BLUF, explicit ask, deadline, and safe default), async Slack/Teams hygiene and the "No Hello" rule, honest RAG executive summaries and narrative memos, and high-stakes workplace writing (bad news early, "Yes, if..." scope pushback, and CAR brag docs).
4. **Part 4: Slide Decks & Visual Storytelling (§19–§24)** — Killing the "slideument" by pairing memos with visual decks, Michael Alley's Assertion-Evidence slide design, typography floors, whitespace, and WCAG 2.2 AA contrast ratios (`4.5:1` normal / `3.0:1` large) with colorblind-safe palettes, annotated charts, simplified diagrams, and 4-line highlighted code on slides, GUI tools (Keynote, PowerPoint, Google Slides) vs. Markdown-as-Slides (Marp, Slidev, Reveal.js), and five-beat story arcs tailored across three audience altitudes.
5. **Part 5: Running Project — The "PulseCheck" Launch Communications Suite (§25–§30)** — Six end-to-end chapters taking one realistic service health monitor (`PulseCheck v2.0`) through every format: rewriting a bloated README (565 to 191 words, FKGL 17.21 to 7.94), mapping four-quadrant Diátaxis docs plus `ADR-004` (SQLite WAL vs. Redis), writing three distinct launch emails, slashing a 28-slide bullet dump (1,705 words) to a 10-slide Assertion-Evidence deck (226 words), scripting a timed 12-minute talk with live-demo fallback and tough Q&A cards, and auditing the whole suite with `code/doc_linter.py`.
6. **Part 6: Public Speaking, AI Co-Authoring & Troubleshooting Playbook (§31–§34)** — Voice pacing (120–145 WPM), purposeful pauses, opening-60-seconds prep, remote audio/camera setup, seven rules for live-demo survival, Q&A triage under pressure, honest AI co-authoring without losing your voice or accuracy, and a seven-scenario **"Nobody Read My Doc (or My Talk Went Sideways), Now What?"** recovery playbook.
7. **Appendices A–D** — Technical Writing & Presentations Cheat Sheet, complete A–Z Glossary, Where to Learn More (verified books, official style guides, and communities), and Worked Answers to all 13 Try It Yourself Exercises.

## Build

Verify the linter metrics, regenerate the SVG figures, and build the standalone HTML and PDF using the Pro Enough guides kit:

```bash
python3 code/doc_linter.py
python3 figures/make_figures.py
~/Claude/pe-guides-kit/.venv/bin/python ~/Claude/pe-guides-kit/build_guide.py pro-enough-technical-writing-presentations-guide.md
```

## Read It Online

The latest edition of this guide, and the rest of the series, is free at **[proenough.com/guides](https://proenough.com/guides/)**.

## Suggest a Change

Corrections and improvements are welcome. [Open an issue](../../issues/new/choose) to flag a mistake, or send a pull request that edits `pro-enough-technical-writing-presentations-guide.md` (the HTML and PDF are rebuilt after merging). See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the details.

## License

© 2026 Sam Posten, ProEnough LLC. Licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (see [`LICENSE`](LICENSE)). You're free to read, print, share, and adapt it, including for classes and workshops, as long as you credit "Sam Posten, ProEnough LLC (proenough.com)" and share adapted versions under the same license.

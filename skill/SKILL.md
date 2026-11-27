---
name: scholar-radar
description: Pull today's novelty-checked research plan, top new papers/lab releases and BibTeX from the scholar-radar repository before brainstorming a paper, proposal or prototype in ML for transportation, EV charging/grid resilience, V2X/cyber-physical security or energy/emissions modeling. Hands figures/tables to scholar-viz and prose to scholar-humanize.
---

# scholar-radar

scholar-radar is a GitHub Actions pipeline. Every morning at 07:23 America/New_York it crawls new work from OpenAlex, arXiv, Semantic Scholar, Crossref and the public blogs of the major AI labs. It then ranks cross-domain gaps, checks a candidate plan against the three closest prior papers, and commits the results here.

## When to use

Use this skill when the user wants to:
- brainstorm a new paper, thesis chapter, grant aim or proposal;
- know what is new or trending in their area this week;
- prototype code for a fresh research idea;
- find open datasets, baselines or BibTeX for a related-work section.

## Fetch first (always the live copy, never a cached one)

```
https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json
https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/LATEST_BRIEF.md
https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_stats.json
```

For older ideas, read `state/idea_archive.jsonl` (one JSON per day) or `state/daily_briefs/YYYY-MM-DD.md`.

## How to use the plan

1. Check `latest_stats.json → last_run_date`. If it is more than two days old, tell the user the radar may be stale.
2. Read `latest_plan.json`. The key fields are:
   - `title`, `venues`, `abstract`, `abstract_sections`
   - `problem_statement`, `notation` (LaTeX), `pipeline`
   - `datasets[]` and `baselines[]`, each with a real URL
   - `metrics`, `ablations[]`
   - `novelty.closest[]`: the three closest prior works, with `novelty_distance` and `our_difference`
   - `novelty.verdict`
   - `top_papers[]`, `bibtex{key: entry}`
3. Treat `novelty.verdict` as a screen, not a guarantee. If it says "moderate overlap" or "high overlap", sharpen or pivot the contribution before writing.
4. Never present the plan's expected outcomes as results. Nothing has been run yet.
5. When you cite, use the `bibtex` entries verbatim. Check any DOI you add yourself.

## Handoffs

- **Figures and tables go to `scholar-viz`.** Pass `handoff["scholar-viz"]` as-is. It lists the architecture diagram, error-vs-horizon chart, ablation heatmap, ROC curves, novelty table, main-results table and dataset table, plus a style block. Supply real experimental numbers. Never invent data to fill a figure.
- **Prose goes to `scholar-humanize`.** Pass `handoff["scholar-humanize"]`, which carries the banned phrases, sentence-length variance target, voice rules and the "no unmeasured claims" rule. Send it the abstract, introduction and related work for revision. Citations, numbers, equations and labels must stay unchanged.

## Code prototypes

When asked to prototype the plan:
- start from the listed `baselines` repositories;
- implement the `pipeline` stages in order, keeping the trust head and adversarial curriculum as switchable modules so the `ablations` matrix can run directly;
- load the listed `datasets` from their official sources, with no scraped mirrors.

## Changing the radar

The owner can open a GitHub issue labelled `watchlist-update` with lines like `add-org: Purdue University` or `add-topic: V2X misbehavior detection`. Do not edit `state/` by hand from an agent session; the daily workflow owns those files.

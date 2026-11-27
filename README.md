# scholar-radar

[![CI](https://github.com/faysalchowdhoury/scholar-radar/actions/workflows/ci.yml/badge.svg)](https://github.com/faysalchowdhoury/scholar-radar/actions/workflows/ci.yml)
[![Daily Radar](https://github.com/faysalchowdhoury/scholar-radar/actions/workflows/daily_radar.yml/badge.svg)](https://github.com/faysalchowdhoury/scholar-radar/actions/workflows/daily_radar.yml)
[![papers tracked](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Ffaysalchowdhoury%2Fscholar-radar%2Fmain%2Fstate%2Flatest_stats.json&query=%24.papers_tracked&label=papers%20tracked&color=0b5cad)](state/latest_stats.json)
[![ideas generated](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Ffaysalchowdhoury%2Fscholar-radar%2Fmain%2Fstate%2Flatest_stats.json&query=%24.ideas_generated&label=ideas%20generated&color=2e7d32)](state/idea_archive.jsonl)
[![last run](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Ffaysalchowdhoury%2Fscholar-radar%2Fmain%2Fstate%2Flatest_stats.json&query=%24.last_run_date&label=last%20run&color=6d4c41)](state/LATEST_BRIEF.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-lightgrey.svg)](LICENSE)

scholar-radar runs daily on GitHub Actions. Each morning it crawls new papers and lab releases from top AI labs and universities, then:

1. Finds an under-explored intersection of a trending architecture and an application domain.
2. Checks the resulting research idea against the closest existing literature.
3. Writes a full research plan with a LaTeX outline and BibTeX.
4. Commits everything to this repo, publishes a dashboard and emails you the brief.

**Dashboard:** https://faysalchowdhoury.github.io/scholar-radar/
**Latest brief:** [`state/LATEST_BRIEF.md`](state/LATEST_BRIEF.md) · **Machine-readable plan:** [`state/latest_plan.json`](state/latest_plan.json)

## Email setup (1–2 minutes)

The workflow runs without any email secrets. It logs a warning and skips the email until you add them. Secrets go under **Settings → Secrets and variables → Actions → New repository secret**.

`--send-email` uses the **first configured transport** in this order. If one fails, the next configured one is tried.

| Priority | Transport | Required secrets | Optional secrets |
|---|---|---|---|
| 1 | Resend API | `RESEND_API_KEY`, `RECIPIENT_EMAIL` | `RESEND_FROM` (default `onboarding@resend.dev`) |
| 2 | Brevo API | `BREVO_API_KEY`, `RECIPIENT_EMAIL` | `BREVO_SENDER` (default `RECIPIENT_EMAIL`) |
| 3 | Gmail SMTP | `GMAIL_USER`, `GMAIL_APP_PASSWORD` | `RECIPIENT_EMAIL` (default `GMAIL_USER`) |

`RECIPIENT_EMAIL` accepts a comma-separated list.

### Option A: Resend (1 minute, no password, no 2FA)

1. Sign up at https://resend.com, then open **API Keys → Create API Key** and choose *Sending access*. Copy the key, which starts with `re_`.
2. Add the secrets `RESEND_API_KEY` (the key) and `RECIPIENT_EMAIL` (the address you signed up with).

Without a verified domain, Resend's shared `onboarding@resend.dev` sender can only deliver to your own Resend account address. To send to anyone else, verify a domain under **Domains** and set `RESEND_FROM`, for example `Scholar Radar <radar@yourdomain.org>`.

### Option B: Brevo (1 minute, no domain needed)

1. Sign up at https://www.brevo.com. The free plan allows 300 emails/day. Open **SMTP & API → API Keys → Generate a new API key** and copy the key, which starts with `xkeysib-`.
2. Add the secrets `BREVO_API_KEY` (the key) and `RECIPIENT_EMAIL`.

Brevo sends from `BREVO_SENDER`, which defaults to `RECIPIENT_EMAIL`. That address must be a verified sender under **Senders, Domains & Dedicated IPs → Senders**. Your sign-up address is usually verified already.

### Option C: Gmail SMTP

1. Turn on 2-Step Verification for your Google account, then create an app password named `scholar-radar` at https://myaccount.google.com/apppasswords.
2. Add the secrets `GMAIL_USER` (your Gmail address) and `GMAIL_APP_PASSWORD` (the 16-character code).

To test any option, open **Actions → Daily Radar → Run workflow**. The run log shows `Brief emailed via resend|brevo|gmail`.

These optional secrets unlock more:

| Secret | Effect |
|---|---|
| `OPENALEX_API_KEY` | Own daily OpenAlex budget plus cursor paging (free key at https://openalex.org/settings/api) |
| `SEMANTIC_SCHOLAR_API_KEY` | Dedicated Semantic Scholar rate limit (sent as `x-api-key`) |
| `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` | LLM polish of the abstract. The output is accepted only if it passes the same prose checks as the deterministic draft. Override models with `ANTHROPIC_MODEL` / `OPENAI_MODEL`. |

No credentials or personal addresses are stored in this repository. Everything is read from GitHub Secrets at run time.

## What a daily run does

```
sources (parallel)                      analysis                         outputs
─────────────────────                   ──────────────────────────       ─────────────────────────────
OpenAlex  (lineage + subfield filter) ┐ TF-IDF keyphrases (1-3 grams)    state/LATEST_BRIEF.md
arXiv     (cs.AI/LG/CR/CL/NE, eess.SY)│ co-occurrence clusters           state/daily_briefs/YYYY-MM-DD.md
Semantic Scholar bulk search          ├► architecture / threat / dataset ► state/latest_plan.json (handoff)
Crossref  (journal articles)          │ detectors, limitation hooks      state/idea_archive.jsonl
Lab RSS/Atom (Google, DeepMind, Meta, │ Novelty · Momentum · Code ·      docs/index.html + docs/data.json
Microsoft, NVIDIA, OpenAI)            ┘ Alignment scores → gap ranking    email (multipart, plain + HTML)
            │                                       │
  dedup vs state/seen_works.jsonl          reverse-literature novelty guard
  (rolling 10,000 IDs)                     (top-3 closest prior work + distance)
```

- **Watchlist** ([`state/watched_orgs.json`](state/watched_orgs.json)): 20 organizations with OpenAlex and ROR IDs resolved from the OpenAlex institutions API. The corporate labs are Google Research, Google DeepMind, Meta FAIR, Microsoft Research, Amazon Science, Apple, NVIDIA, OpenAI, Anthropic and IBM Research. The universities are MIT, Stanford, CMU, UC Berkeley, ETH Zurich, Oxford, Cambridge, Georgia Tech, UIUC and the University of Washington. Anthropic publishes no public RSS feed, so its work is picked up through the OpenAlex lineage filter.
- **Profile** ([`state/researcher_profile.json`](state/researcher_profile.json)): ML for smart and sustainable transportation, covering EV charging load and grid resilience, V2X and cyber-physical security, and energy/emissions prediction. The focus architectures are temporal graph networks, state-space models, foundation models and multimodal transformers. PINNs are explicitly deprioritized.
- **Brief contents:** working title and venues, a structured abstract, problem statement and notation, the pipeline, a novelty differentiation table, open datasets and baselines with links, metrics, an ablation matrix, today's top papers with code links and "why it matters" notes, a trend radar, a copy-paste LaTeX outline and BibTeX.

Typical runtime on `ubuntu-latest` is 10–25 seconds.

## Update the watchlist from an issue

Open an issue labelled `watchlist-update`. Only the repo owner can trigger this. Put one command per line:

```
add-org: Purdue University
add-topic: V2X misbehavior detection
remove-topic: grid resilience under EV adoption
```

The workflow resolves OpenAlex/ROR IDs for new organizations, commits the change, comments with a diff summary and closes the issue.

## Local / CLI use

```bash
pip install -e ".[dev]"
scholar-radar run --source file --path examples/sample_papers.jsonl --state-dir /tmp/s --docs-dir /tmp/d --no-llm
scholar-radar run --source auto            # live crawl of every source
scholar-radar run --source arxiv           # single source: openalex | arxiv | semantic_scholar | crossref | rss
scholar-radar watchlist list
scholar-radar watchlist add-topic "spatio-temporal foundation models for charging networks"
ruff check . && pytest -v
```

`examples/sample_papers.jsonl` is a **synthetic fixture** for offline tests. Its records use `example.org` URLs and the reserved `10.5555` DOI prefix, and they are not real publications.

## For AI coding agents

See [`skill/SKILL.md`](skill/SKILL.md) and [`CLAUDE.md`](CLAUDE.md). Agents can fetch the latest brief and plan directly:

```
https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/skill/SKILL.md
https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/LATEST_BRIEF.md
https://raw.githubusercontent.com/faysalchowdhoury/scholar-radar/main/state/latest_plan.json
```

## License

MIT

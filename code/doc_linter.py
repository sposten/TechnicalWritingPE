#!/usr/bin/env python3
"""Pure-Python technical prose, README, email, and slide-deck linter.

Companion verification lab for:
The "Pro Enough" Guide to Technical Writing & Presentations

Features (Python 3 standard library only):
- Exact syllable estimation, word/sentence counts, avg & max sentence length
- Flesch Reading Ease (FRE) and Flesch-Kincaid Grade Level (FKGL)
- Passive-voice candidate detection (be-verb + regular/irregular participle)
- Weasel-word, throat-clearing, and nominalization-phrase detection
- Slide-deck word budget (words/slide) and speaking-time estimation (at 130 WPM)
- Embedded PulseCheck v2.0 before/after suite (Part 5 running project)
- CLI mode for linting your own Markdown docs, emails, or slide decks

Usage:
    python3 code/doc_linter.py
    python3 code/doc_linter.py path/to/doc.md
    python3 code/doc_linter.py path/to/slides.md --slides --wpm 130
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

VOWELS = "aeiouy"

IRREGULAR_PARTICIPLES = {
    "been", "begun", "broken", "brought", "built", "chosen", "done", "drawn",
    "driven", "eaten", "fallen", "felt", "found", "forgotten", "frozen", "given",
    "gone", "grown", "heard", "held", "hidden", "hit", "kept", "known", "laid",
    "led", "left", "lost", "made", "meant", "met", "paid", "put", "read", "run",
    "said", "seen", "sent", "set", "shown", "shut", "sold", "spent", "spoken",
    "stood", "taken", "taught", "told", "thought", "thrown", "understood",
    "won", "written",
}

BE_VERBS = {"am", "is", "are", "was", "were", "be", "been", "being"}

WEASEL_PHRASES = [
    "very", "really", "actually", "basically", "simply", "just", "obviously",
    "clearly", "easily", "various", "several", "numerous", "significantly",
    "substantially", "fairly", "quite", "rather", "somewhat", "arguably",
    "effectively", "essentially", "virtually", "utilize", "utilizes",
    "utilizing", "utilization", "leverage", "leveraging", "synergy",
    "in order to", "due to the fact that", "at this point in time",
    "it should be noted that", "please be advised that", "as previously mentioned",
    "with respect to", "for the purpose of", "a large number of",
    "make a decision", "made a decision", "conduct an investigation",
    "conducted an investigation", "perform an analysis", "performed an analysis",
    "provide assistance", "give consideration to", "given consideration to",
]

# ---------------------------------------------------------------------------
# Core text-analysis helpers
# ---------------------------------------------------------------------------


def strip_markdown_for_prose(text: str) -> tuple[str, int, int]:
    """Strip fenced code blocks and Markdown syntax while returning stats.

    Returns (clean_prose, raw_line_count, code_block_count).
    """
    raw_lines = text.strip().splitlines()
    code_blocks = len(re.findall(r"^```", text, flags=re.MULTILINE)) // 2

    # Remove fenced code blocks completely so code does not skew prose scores
    no_code = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    # Remove HTML comments
    no_code = re.sub(r"<!--.*?-->", " ", no_code, flags=re.DOTALL)
    # Remove images ![alt](url)
    no_code = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", no_code)
    # Replace links [label](url) with label
    no_code = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", no_code)
    # Remove inline code ticks but keep the word inside
    no_code = re.sub(r"`([^`]+)`", r"\1", no_code)
    # Remove table separator rows and pipe tables for prose scoring
    cleaned_lines: list[str] = []
    for line in no_code.splitlines():
        s = line.strip()
        if not s:
            cleaned_lines.append("")
            continue
        if s.startswith("|") or re.match(r"^[-:| ]+$", s):
            continue
        if re.match(r"^#{1,6}\s+", s):
            # Keep heading text as its own short sentence if needed?
            # Standard prose linters skip pure headings or treat them separately.
            continue
        # Strip leading blockquote/list markers
        was_list = bool(re.match(r"^(?:[\-\*\+]|\d+\.)\s+", s))
        s = re.sub(r"^[>\-\*\+]\s+", "", s)
        s = re.sub(r"^\d+\.\s+", "", s)
        # Strip bold/italic markers
        s = re.sub(r"[\*_]{1,3}", "", s)
        if was_list and s and s[-1] not in ".!?:":
            s += "."
        cleaned_lines.append(s)

    prose = "\n".join(cleaned_lines)
    prose = re.sub(r"\s+", " ", prose).strip()
    return prose, len(raw_lines), code_blocks


def count_syllables(word: str) -> int:
    """Deterministic English syllable estimator (minimum 1 per word)."""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1

    # Remove silent trailing 'e' unless word ends in consonant + 'le'
    if w.endswith("e") and not (len(w) > 2 and w.endswith("le") and w[-3] not in VOWELS):
        w = w[:-1]
    elif w.endswith("es") and len(w) > 3 and w[-3] not in "szxhc":
        w = w[:-2]
    elif w.endswith("ed") and len(w) > 3 and w[-3] not in "td":
        w = w[:-2]

    groups = re.findall(r"[aeiouy]+", w)
    count = len(groups)

    # Common adjustments for hiatuses like -ia, -io, -eo
    for pattern in ("ia", "io", "eo", "ua", "uo"):
        if pattern in w and not w.endswith("tion") and not w.endswith("sion"):
            count += 1

    return max(1, count)


def split_sentences(prose: str) -> list[str]:
    """Split prose into sentences while avoiding common abbreviations."""
    if not prose.strip():
        return []
    protected = re.sub(r"\b(e\.g|i\.e|v\d+\.\d+|Dr|Mr|Ms|Jr|Sr|vs|etc)\.", r"\1<DOT>", prose)
    # Protect decimal numbers like 99.9 or 2.0
    protected = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", protected)
    raw = re.split(r"[.!?]+(?:\s+|$)", protected)
    sentences = []
    for s in raw:
        restored = s.replace("<DOT>", ".").strip()
        if re.search(r"[A-Za-z0-9]", restored):
            sentences.append(restored)
    return sentences


def extract_words(text: str) -> list[str]:
    """Extract alphabetic/alphanumeric word tokens."""
    return re.findall(r"[A-Za-z]+(?:['-][A-Za-z]+)*", text)


def find_passive_candidates(prose: str) -> list[str]:
    """Detect likely passive-voice constructions: be-verb + [adverb] + participle."""
    tokens = re.findall(r"[A-Za-z']+", prose.lower())
    hits: list[str] = []
    n = len(tokens)
    for i, tok in enumerate(tokens):
        if tok not in BE_VERBS:
            continue
        for offset in (1, 2):
            if i + offset >= n:
                break
            cand = tokens[i + offset]
            if offset == 2 and not tokens[i + 1].endswith("ly") and tokens[i + 1] != "not":
                continue
            is_participle = (
                cand in IRREGULAR_PARTICIPLES
                or (len(cand) > 4 and cand.endswith("ed") and cand not in {"need", "speed", "seed", "feed", "bleed"})
            )
            if is_participle:
                phrase = " ".join(tokens[i : i + offset + 1])
                hits.append(phrase)
                break
    return hits


def find_weasel_words(prose: str) -> list[str]:
    """Find weasel words, filler adverbs, and bloated phrases."""
    lower = prose.lower()
    hits: list[str] = []
    for phrase in WEASEL_PHRASES:
        pattern = r"\b" + re.escape(phrase) + r"\b"
        matches = re.findall(pattern, lower)
        hits.extend(matches)
    return hits


@dataclass
class LintReport:
    name: str
    raw_lines: int
    code_blocks: int
    words: int
    sentences: int
    syllables: int
    avg_sentence_len: float
    max_sentence_len: int
    avg_syllables_per_word: float
    flesch_reading_ease: float
    flesch_kincaid_grade: float
    passive_count: int
    weasel_count: int
    speaking_minutes: float
    passive_examples: list[str]
    weasel_examples: list[str]


def lint_text(name: str, text: str, wpm: float = 130.0) -> LintReport:
    prose, raw_lines, code_blocks = strip_markdown_for_prose(text)
    sentences = split_sentences(prose)
    words = extract_words(prose)
    word_count = len(words)
    sent_count = max(1, len(sentences))
    syllables = sum(count_syllables(w) for w in words)

    sent_lengths = [len(extract_words(s)) for s in sentences] or [0]
    asl = word_count / sent_count if word_count else 0.0
    asw = syllables / word_count if word_count else 0.0

    fre = 206.835 - (1.015 * asl) - (84.6 * asw) if word_count else 0.0
    fkgl = (0.39 * asl) + (11.8 * asw) - 15.59 if word_count else 0.0

    passives = find_passive_candidates(prose)
    weasels = find_weasel_words(prose)
    speaking_minutes = word_count / wpm if wpm > 0 else 0.0

    return LintReport(
        name=name,
        raw_lines=raw_lines,
        code_blocks=code_blocks,
        words=word_count,
        sentences=len(sentences),
        syllables=syllables,
        avg_sentence_len=asl,
        max_sentence_len=max(sent_lengths),
        avg_syllables_per_word=asw,
        flesch_reading_ease=fre,
        flesch_kincaid_grade=fkgl,
        passive_count=len(passives),
        weasel_count=len(weasels),
        speaking_minutes=speaking_minutes,
        passive_examples=passives[:5],
        weasel_examples=weasels[:6],
    )


@dataclass
class SlideDeckReport:
    name: str
    slide_count: int
    total_words: int
    avg_words_per_slide: float
    max_words_slide: int
    slides_over_40_words: int
    estimated_read_overload: str


def lint_slide_deck(name: str, markdown_slides: str) -> SlideDeckReport:
    raw_slides = [s.strip() for s in re.split(r"(?m)^---\s*$", markdown_slides.strip()) if s.strip()]
    counts: list[int] = []
    for slide in raw_slides:
        # Remove fenced code blocks only if marked visual? No, count all visible slide words
        cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", slide)
        cleaned = re.sub(r"[#*_`>|]", " ", cleaned)
        counts.append(len(extract_words(cleaned)))

    slide_count = len(counts)
    total_words = sum(counts)
    avg_words = total_words / slide_count if slide_count else 0.0
    max_words = max(counts) if counts else 0
    over_40 = sum(1 for c in counts if c > 40)
    overload = "HIGH (teleprompter deck)" if avg_words > 45 else "LOW (visual-first deck)"
    return SlideDeckReport(
        name=name,
        slide_count=slide_count,
        total_words=total_words,
        avg_words_per_slide=avg_words,
        max_words_slide=max_words,
        slides_over_40_words=over_40,
        estimated_read_overload=overload,
    )


# ---------------------------------------------------------------------------
# Embedded PulseCheck v2.0 Running Project Samples (Part 5, Sections 25-30)
# ---------------------------------------------------------------------------

PULSECHECK_README_BEFORE = """# PulseCheck

## Introduction and Background History

PulseCheck is an enterprise-grade, next-generation, synergistically architected distributed observability and synthetic HTTP/TCP probing platform that was originally created by our infrastructure team in order to provide assistance with the monitoring of various internal microservices across numerous heterogeneous environments. Due to the fact that legacy monitoring solutions were considered to be fairly cumbersome and significantly resource-intensive, it was decided that a lightweight alternative should be developed utilizing modern Python and Go components. At this point in time, version 2.0 has been released with a large number of architectural enhancements that essentially allow operators to perform an analysis of endpoint availability and latency metrics.

## System Philosophy and Theoretical Foundations

It should be noted that reliable alerting is obviously a critical component of modern site reliability engineering. Various monitoring approaches have been explored over the years, and several trade-offs must be given consideration to before deployment is initiated. In PulseCheck, probes are executed periodically by worker routines, and results are persisted into an internal state engine so that alert transitions can be evaluated accurately. Previously, Redis was utilized for state coordination, which was found to introduce operational complexity for smaller teams who basically just wanted to run a single binary on a modest virtual machine. Therefore, the decision was made to transition default state persistence to embedded SQLite in WAL mode, although Redis is still supported for multi-region high-availability topologies.

## Installation Prerequisites and Environment Setup

Before installation is attempted, please be advised that a compatible operating system (Linux x86_64, Linux arm64, or macOS) must be provisioned and various dependencies may need to be verified. You should obviously ensure that appropriate firewall rules have been configured with respect to outbound HTTP and HTTPS traffic on ports 80 and 443, and that permissions have been granted to the local filesystem directory where state files will be stored.

1. First, navigate to the GitHub releases page in your web browser and locate the archive corresponding to your platform architecture and operating system.
2. Next, download the compressed tarball and verify its SHA-256 checksum against the manifest file that is published alongside the release artifacts.
3. Extract the binary into a directory that is included in your system PATH environment variable, or alternatively run it directly from the extracted folder.
4. Create a YAML configuration file manually by consulting the comprehensive configuration reference located in the wiki, making sure that all required fields such as target URLs, timeout thresholds, retry policies, notification webhooks, and SQLite file paths are properly populated.
5. Finally, launch the daemon process and inspect standard output or the configured log file to confirm that health checks are being scheduled and evaluated without errors.

## Configuration Overview

A large number of configuration parameters are supported by PulseCheck. For the purpose of maximizing flexibility across various deployment scenarios, almost every behavior can be customized via YAML keys or environment variables. It should be noted that environment variables take precedence over YAML values when conflicts are detected. Detailed documentation of each parameter will be updated soon as previously mentioned in issue 412.

## Troubleshooting and Support

If errors are encountered during startup or runtime execution, logs should be inspected carefully and a GitHub issue can be opened by users who need help. Please make sure to include your configuration file, operating system version, and relevant stack traces so that an investigation can be conducted by the maintainers.

## Contributing and License

Pull requests are welcomed from the community. Contributions should be formatted cleanly and tests should be added before submission is made. This project is distributed under the MIT License.
"""

PULSECHECK_README_AFTER = """# PulseCheck

**A single-binary HTTP and TCP health monitor with zero external dependencies.**

PulseCheck probes your services every few seconds, stores alert state in embedded SQLite, and fires Slack, email, or webhook alerts when endpoints slow down or fail.

## 60-Second Quickstart

Install PulseCheck on macOS or Linux (requires no Redis or database server):

```bash
curl -fsSL https://pulsecheck.example.com/install.sh | sh
pulsecheck init
pulsecheck run --config pulsecheck.yaml
```

Open `http://127.0.0.1:8080` to view live endpoint status. You should see `api-health: UP` within five seconds.

## Prerequisites

- macOS 13+ or Linux (x86_64 or arm64)
- Outbound access to the URLs or TCP ports you monitor
- Write access to `./pulsecheck.db` (or set `PULSECHECK_DB_PATH`)

## Common Configuration

Edit `pulsecheck.yaml` created by `pulsecheck init`:

| Key | Default | What it controls |
|---|---|---|
| `interval` | `15s` | Time between probes for each target |
| `timeout` | `5s` | Maximum wait before marking a probe failed |
| `db_path` | `./pulsecheck.db` | Embedded SQLite WAL state file |
| `webhook_url` | `""` | Slack, PagerDuty, or generic JSON alert URL |

Environment variables override YAML keys (for example, `PULSECHECK_WEBHOOK_URL`).

## Documentation

- **New to PulseCheck?** Start with the [10-Minute Tutorial](docs/tutorials/first-monitor.md).
- **Solving a specific task?** Browse [How-To Guides](docs/howto/index.md) (TLS certs, systemd, multi-node Redis).
- **Looking up a flag or key?** See the [CLI & Config Reference](docs/reference/config.md).
- **Curious why v2.0 replaced Redis with SQLite?** Read [ADR-004](docs/adr/0004-sqlite-wal-state.md).

## Troubleshooting

- **`permission denied` on `pulsecheck.db`:** Pass `--db /tmp/pulsecheck.db` or grant write access to the working directory.
- **No alerts firing:** Run `pulsecheck test-alert --config pulsecheck.yaml` to verify your webhook immediately.

## Contributing & License

Run `go test ./...` before opening a pull request. See `CONTRIBUTING.md` for style checks. MIT License.
"""

PULSECHECK_EMAIL_BEFORE = """Subject: PulseCheck Project Update and Some Thoughts on Q4

Hi Elena,

I hope your week is going well and that you had a nice weekend! I wanted to reach out and give you a quick update on where the team is at with the PulseCheck v2.0 work that we have been focusing on for the past couple of months.

As you might recall from our September planning meeting, we had originally been seeing a lot of friction from smaller partner teams who wanted to deploy PulseCheck on single VMs, because the v1 architecture required standing up and maintaining a separate Redis instance just to track alert state transitions. Over the last six weeks, the engineering team conducted an investigation into embedded alternatives and evaluated BadgerDB, BoltDB, and SQLite in WAL mode. After running several benchmark suites and reviewing failure modes during unexpected container restarts, we made a decision to switch the default local state store to SQLite WAL while keeping Redis as an optional adapter for multi-region deployments.

In addition to the storage refactor, we also cleaned up the CLI flags, rewrote the Quickstart documentation, and fixed fourteen minor bugs reported by internal teams. QA finished regression testing on Tuesday and the release candidate has been running cleanly in staging for seventy-two hours with zero memory leaks and p99 probe overhead under 4 milliseconds.

One thing I should mention is that the old `--redis-host` flag is being replaced by `--state-backend redis://...`, which is a breaking change for the three internal teams still running v1.4 in production. We wrote a migration guide for them, and we are planning to cut the v2.0 release next Thursday, December 17, unless you think we should hold it until January because of the holiday change freeze. Also, we might need roughly $1,200 in cloud test credits in Q1 for load-testing the multi-region cluster mode, though that isn't urgent right now. Let me know what you think whenever you get a chance!

Best,
Jordan
"""

PULSECHECK_EMAIL_AFTER = """Subject: [Decision Needed by Fri Dec 11] Ship PulseCheck v2.0 on Dec 17

Hi Elena,

**Bottom line:** PulseCheck v2.0 is staging-verified and ready to ship Thursday, December 17. I need your sign-off by **Friday, December 11 at 3:00 PM** on shipping before the holiday freeze; if I do not hear back, I will hold the release until Monday, January 4.

**Key changes in v2.0:**
- **Zero-dependency default:** Replaced mandatory Redis with embedded SQLite WAL, cutting single-node setup from 45 minutes to 60 seconds.
- **Staging proof:** 72 hours clean soak test, zero memory leaks, and p99 probe overhead under 4 ms.
- **Breaking CLI change:** Replaced `--redis-host` with `--state-backend`. Three internal v1.4 teams are affected; all three already have our 5-minute migration guide and a 90-day v1.4 security patch window.

**Separate Q1 heads-up (no action needed today):** We will request $1,200 in Q1 cloud test credits during January budget review for multi-region load testing.

Please reply **"Approve Dec 17"** or **"Hold for Jan 4"** by Friday at 3:00 PM.

Thanks,
Jordan
"""

# 28-slide cluttered bullet dump (each slide separated by ---)
PULSECHECK_DECK_BEFORE = "\n---\n".join([
    "# PulseCheck v2.0 Engineering Review\n- Platform Observability Team\n- Q4 Release Readiness Presentation\n- Presented by Jordan Patel, Staff Infrastructure Engineer\n- Agenda, Background, Architecture, Benchmarks, Migration, Roadmap, Q&A",
    "# Agenda\n- First we will cover the historical background of PulseCheck v1.0 through v1.4\n- Then we will discuss the various user pain points we observed during onboarding\n- Next we will review the storage engine evaluation criteria and benchmark methodology\n- After that we will walk through the SQLite WAL implementation details and schema\n- Finally we will cover CLI changes, migration timelines, testing results, and Q1 roadmap items",
    "# Background: What Is PulseCheck?\n- PulseCheck is an internal and open-source synthetic health monitoring tool built by our team\n- It monitors HTTP endpoints, TLS certificates, and raw TCP sockets on configurable intervals\n- It was originally built two years ago to replace an expensive commercial SaaS tool\n- Currently deployed by fourteen internal teams and roughly two hundred external users\n- Runs primarily on Linux containers, bare-metal VMs, and developer laptops",
    "# Problems With Version 1.4\n- Version 1.4 required every user to provision and manage a dedicated Redis server\n- Smaller teams complained that setting up Redis took longer than configuring the actual checks\n- Developers testing locally had to run Docker Compose just to try out one endpoint probe\n- Several support tickets every month stemmed from Redis authentication or eviction misconfigurations\n- Operations teams had to patch and monitor Redis just to monitor their other services",
    "# Customer Feedback Summary\n- We surveyed twenty-two internal engineers and read forty-eight GitHub issues from the past year\n- Seventy-four percent of new users cited Redis setup as their single biggest onboarding obstacle\n- Many teams abandoned setup halfway through when local ports conflicted with existing services\n- Several users asked why a simple health prober needed an external distributed cache\n- Meanwhile three large multi-region teams confirmed they still needed shared HA state",
    "# Project Goals for v2.0\n- Eliminate mandatory external dependencies for single-node and small-team deployments\n- Reduce time-to-first-probe on a fresh machine from forty-five minutes down to sixty seconds\n- Preserve optional Redis support for multi-region active-active enterprise deployments\n- Clean up legacy CLI flags that had accumulated inconsistently across minor releases\n- Maintain p99 probe scheduling overhead under five milliseconds at one thousand targets",
    "# Non-Goals for v2.0\n- We are not building a full time-series metrics database like Prometheus or VictoriaMetrics\n- We are not replacing Grafana dashboards or distributed tracing pipelines\n- We are not supporting Windows native services in this specific release milestone\n- We are not rewriting the probe scheduler in another programming language\n- We are not changing the core alert evaluation rules engine syntax",
    "# Storage Evaluation Candidates\n- We evaluated four candidate storage engines for embedded local alert state persistence\n- Candidate 1: Flat JSON files on disk with atomic rename writes after every check\n- Candidate 2: BoltDB (bbolt) pure-Go key-value store with B+tree pages\n- Candidate 3: BadgerDB log-structured merge-tree embedded key-value store\n- Candidate 4: SQLite 3 in Write-Ahead Logging (WAL) mode with pure-Go driver",
    "# Candidate 1 Analysis: Flat JSON Files\n- Very simple to implement and inspect with standard command-line tools like jq\n- However rewriting the entire state file on every probe caused severe write amplification\n- At five hundred probes per second disk I/O spiked and occasional partial reads occurred\n- Querying historical state transitions required loading the entire file into memory\n- Ultimately rejected due to poor concurrency and durability characteristics under load",
    "# Candidate 2 Analysis: BoltDB\n- Single-file B+tree storage with strong ACID transactions and zero CGo dependencies\n- Read performance was excellent across all synthetic benchmark workloads\n- However single-writer locking serialized concurrent probe updates from worker goroutines\n- Database file size grew over time without periodic compaction runs during maintenance\n- Operators could not easily inspect alert history without custom CLI dump tools",
    "# Candidate 3 Analysis: BadgerDB\n- High write throughput thanks to LSM-tree architecture and value log separation\n- Performed well under heavy bursty alert-storm simulation workloads\n- However memory footprint was roughly four times higher than SQLite on small VMs\n- Multi-file directory structure complicated simple backup and copy workflows\n- Occasional garbage-collection stalls created tail-latency spikes in our soak tests",
    "# Candidate 4 Analysis: SQLite WAL Mode\n- Battle-tested single-file relational database with full ACID durability guarantees\n- Write-Ahead Logging allows concurrent readers without blocking single batched writer\n- Tiny memory footprint under twelve megabytes even with one thousand active targets\n- Operators can inspect state directly with standard sqlite3 queries during incidents\n- Pure-Go driver keeps cross-compilation and single-binary distribution completely clean",
    "# Decision Matrix Comparison\n- Flat JSON: Low complexity, poor concurrency, poor queryability, rejected quickly\n- BoltDB: Medium complexity, good reads, write-lock contention, custom inspection tools\n- BadgerDB: High complexity, fast writes, high RAM overhead, multi-file layout\n- SQLite WAL: Low operational risk, tiny RAM, fast batched writes, standard SQL inspection\n- Unanimous engineering consensus documented in ADR-004 after peer review",
    "# Architecture Overview v1.4 vs v2.0\n- In v1.4 the binary talked over TCP to an external Redis container on port 6379\n- Every probe transition issued three round-trip Redis commands plus pub-sub updates\n- In v2.0 a storage interface abstracts state behind LocalSQLite and RemoteRedis adapters\n- Default startup initializes pulsecheck.db in WAL mode with busy_timeout set to 5000ms\n- Multi-region users simply pass a redis:// URI to enable the distributed adapter",
    "# SQLite Tuning Parameters Used\n- PRAGMA journal_mode = WAL enables concurrent reads alongside batched writes\n- PRAGMA synchronous = NORMAL balances crash safety with fast commit latency\n- PRAGMA busy_timeout = 5000 prevents transient SQLITE_BUSY errors under spikes\n- PRAGMA cache_size = -8000 caps page cache memory to roughly eight megabytes\n- Writer goroutine batches probe updates every 100 milliseconds in a single transaction",
    "# Database Schema Details\n- Table targets stores target_id, url, method, interval_ms, timeout_ms, and enabled flag\n- Table probe_state stores target_id, status, consecutive_failures, last_checked_at, last_latency_ms\n- Table alert_events stores event_id, target_id, old_status, new_status, fired_at, webhook_code\n- Indexes on alert_events(target_id, fired_at) speed up dashboard timeline queries\n- Automatic retention pruner deletes alert_events older than thirty days nightly",
    "# Benchmark Methodology\n- Ran identical 1,000-target synthetic load against local HTTP mock server\n- Hardware: 2 vCPU, 2 GB RAM Linux VM with standard GP3 NVMe volume\n- Measured p50, p95, and p99 probe scheduling overhead, RSS memory, and disk IOPS\n- Simulated hard SIGKILL crashes every ten minutes during write bursts to test recovery\n- Verified zero corrupted databases and zero duplicate alert notifications after restart",
    "# Benchmark Results: Latency\n- Redis v1.4 baseline: p50 overhead 1.8 ms, p95 overhead 4.1 ms, p99 overhead 8.9 ms\n- BoltDB prototype: p50 overhead 1.2 ms, p95 overhead 3.7 ms, p99 overhead 7.4 ms\n- BadgerDB prototype: p50 overhead 1.1 ms, p95 overhead 4.9 ms, p99 overhead 11.2 ms\n- SQLite WAL batched: p50 overhead 0.9 ms, p95 overhead 2.1 ms, p99 overhead 3.8 ms\n- All targets remained well beneath the five-millisecond p99 engineering budget",
    "# Benchmark Results: Memory and Disk\n- Redis v1.4 combined RSS (PulseCheck plus Redis server): 84 MB idle, 118 MB under load\n- BadgerDB prototype RSS: 68 MB under 1,000-target load with spikes during compaction\n- SQLite WAL single-binary RSS: 21 MB idle, 29 MB under 1,000-target load\n- Disk usage stabilized at 14 MB for thirty days of alert history with automatic pruning\n- Startup time from cold launch to first completed probe dropped from 12 seconds to 0.4 seconds",
    "# 72-Hour Staging Soak Test\n- Deployed release candidate v2.0.0-rc2 to staging environment monitoring 420 live endpoints\n- Ran continuously for seventy-two hours from Saturday morning through Tuesday morning\n- Goroutine count remained completely flat at 48 with zero memory growth over three days\n- Simulated three upstream outages and verified Slack and PagerDuty webhooks fired within 3 seconds\n- Zero uncaught panics, zero database lock timeouts, and zero dropped probe cycles",
    "# CLI Flag Cleanup and Breaking Changes\n- Removed legacy flags --redis-host, --redis-port, and --redis-password from v1.4\n- Replaced them with a single unified --state-backend URI flag supporting sqlite:// and redis://\n- Added pulsecheck init subcommand to generate a working starter pulsecheck.yaml file\n- Added pulsecheck test-alert subcommand so operators can verify webhooks without waiting for outages\n- Legacy flags now exit with code 2 and print the exact replacement command",
    "# Migration Plan for Existing Teams\n- Audited internal infrastructure and identified exactly three teams still running v1.4\n- Payments API team, Warehouse Scanner team, and Internal Docs Portal team\n- Published a step-by-step five-minute migration guide with before and after YAML snippets\n- v1.4 branch will continue receiving critical security patches for ninety days until March 2027\n- Offered hands-on pairing sessions next Tuesday for any team wanting live upgrade help",
    "# Documentation Overhaul\n- Rewrote the main README to deliver a working 60-second Quickstart on a clean machine\n- Reorganized all docs into the four Diataxis quadrants: Tutorials, How-To, Reference, Explanation\n- Added automated CI link checking and Vale prose linting to prevent documentation drift\n- Published ADR-004 explaining the SQLite WAL decision and Redis trade-offs transparently\n- Verified every single command snippet on fresh macOS and Ubuntu containers",
    "# Security and Reliability Review\n- Completed internal threat model review covering webhook SSRF and SQLite file permissions\n- Added explicit validation blocking private link-local metadata endpoints on webhook URLs\n- Default database file permissions restricted to 0600 owner read-write only\n- Dependencies audited with govulncheck showing zero known high or critical CVEs\n- Reproducible release binaries signed with Cosign and accompanied by SHA-256 checksums",
    "# Launch Timeline and Rollout Schedule\n- Friday December 11: Leadership sign-off deadline for pre-freeze December 17 launch\n- Monday December 14: Final release candidate tag and pre-announcement to internal teams\n- Tuesday December 15: Optional migration office hours for the three v1.4 internal teams\n- Thursday December 17: Cut v2.0.0 GitHub release, publish Homebrew formula and container image\n- Fallback plan: If freeze exception is declined, ship cleanly on Monday January 4",
    "# Risks and Mitigations\n- Risk 1: Holiday freeze timing could leave fewer maintainers on call if an edge-case bug appears\n- Mitigation 1: Staging soak is clean, v1.4 stays supported 90 days, and rollback is one binary swap\n- Risk 2: A v1.4 team misses the CLI flag change during an automated redeploy\n- Mitigation 2: Old flags fail fast with an explicit copy-paste migration error message\n- Risk 3: Multi-region Redis users encounter untested load behavior at very high scale",
    "# Q1 2027 Roadmap Preview\n- Multi-region active-active load test cluster (estimated $1,200 cloud credit request in January)\n- Native OpenTelemetry metrics exporter for teams already running OTel collectors\n- Prometheus scrape endpoint improvements with per-region latency histogram buckets\n- Official Windows service wrapper and MSI installer based on community requests\n- Interactive web dashboard dark mode and alert silence scheduling",
    "# Summary and Questions\n- PulseCheck v2.0 removes mandatory Redis and cuts single-node onboarding to sixty seconds\n- SQLite WAL lowers RAM by 75 percent and trims p99 overhead to 3.8 milliseconds\n- Three internal teams have a clear migration path and 90-day v1.4 support window\n- Seeking approval today to ship v2.0 on Thursday December 17\n- Thank you for your time — are there any questions or feedback from the group?",
])

# 10-slide Assertion-Evidence engineering review deck
PULSECHECK_DECK_AFTER = "\n---\n".join([
    "# PulseCheck v2.0: Zero-Dependency Health Monitoring\nEngineering Review · December 2026 · Jordan Patel",
    "# Removing mandatory Redis cuts new-team setup from 45 minutes to 60 seconds.\nVisual: Side-by-side timeline — v1.4 (5 setup steps, 45 min) vs. v2.0 (3 commands, 60 sec).",
    "# Three of four new teams stalled on Redis before monitoring a single endpoint.\nVisual: Horizontal bar chart of 48 onboarding tickets — 74% Redis setup, 15% YAML, 11% TLS.",
    "# SQLite WAL beat Redis, BoltDB, and BadgerDB on latency, RAM, and crash safety.\nVisual: 4-row scorecard highlighting SQLite WAL: 3.8 ms p99, 29 MB RAM, 0 crash errors.",
    "# Batching writes every 100 ms keeps p99 probe overhead at 3.8 ms under 1,000 targets.\nVisual: Grouped bar chart — v1.4 Redis (8.9 ms) vs. v2.0 SQLite WAL (3.8 ms) with 5 ms budget line.",
    "# One storage adapter keeps SQLite as default while preserving Redis for multi-region HA.\nVisual: 3-box architecture diagram — Prober -> StateStore Interface -> SQLite (default) / Redis (HA).",
    "# A 72-hour staging soak across 420 endpoints logged zero leaks and zero missed alerts.\nVisual: Flat 72-hour RSS memory line (29 MB) with 3 green outage-alert markers (< 3 s).",
    "# Only three internal teams need a 5-minute CLI flag update, backed by 90-day v1.4 support.\nVisual: 3-row migration table (Payments, Warehouse, Docs) + fail-fast CLI error callout.",
    "# Live Demo: From empty folder to alerting dashboard in 60 seconds.\nVisual: Terminal screen (24 pt font) — curl install, pulsecheck init, pulsecheck run.",
    "# Approve Thursday, December 17 launch — or hold cleanly for January 4.\nVisual: 2-option decision card with rollback safety net and Friday 3 PM sign-off deadline.",
])

# Full 12-minute talk script (~1,430 spoken words = ~11.0 min at 130 WPM + 60 s live demo pause = 12.0 min)
PULSECHECK_TALK_SCRIPT = """Good morning everyone. Two months ago, a backend engineer on our warehouse team sat down to add one health check to a staging API. Forty-five minutes later, she still had not monitored a single URL. She was stuck debugging a local Redis password mismatch inside Docker Compose to run a tool whose whole job is sending an HTTP GET request every fifteen seconds.

That afternoon changed our roadmap for PulseCheck v2.0. Today I will walk you through four things. First, why we replaced mandatory Redis with embedded SQLite in Write-Ahead Logging mode. Second, what our one-thousand-target benchmarks and seventy-two-hour staging soak proved. Third, how we are protecting the three internal teams still on version 1.4. Fourth, why we are asking for sign-off to ship next Thursday, December 17.

Let us start with the onboarding problem. Over the past year, we audited forty-eight internal support tickets and GitHub issues. Three out of four new teams stalled on Redis setup before they ever saw a green health check. Look at the bar chart on the slide: seventy-four percent of onboarding tickets came from Redis containers, port conflicts, or password settings. Only fifteen percent involved YAML syntax, and eleven percent involved TLS certificates.

Why did that happen? Because most teams run PulseCheck on a single virtual machine or a small cluster sidecar. Forcing them to provision, patch, and monitor a separate Redis server to watch their other services created an ironic trap: the monitoring dependency broke more often than the services it watched. At the same time, three large multi-region teams depend on shared Redis state for active-active failover. Ripping Redis out completely would break their production topology, so we needed a clean way to serve both groups.

Our design goal for version 2.0 was clear. Make single-node setup take sixty seconds with zero external services. Preserve Redis as an opt-in adapter for multi-region teams. Keep p99 probe scheduling overhead under five milliseconds at one thousand targets.

Before writing production code, we built prototypes for four embedded storage engines and tested them under identical load. Our four candidates were flat JSON files, BoltDB, BadgerDB, and SQLite in WAL mode.

Flat JSON files failed almost immediately. Rewriting the state file after every check caused heavy disk write amplification and risked partial reads during concurrent dashboard requests. BoltDB gave fast reads, yet its single-writer lock serialized updates from hundreds of probe workers and pushed tail latency up. BadgerDB handled bursty write storms cleanly, but its memory footprint climbed to sixty-eight megabytes on small virtual machines. Worse, background compaction pauses pushed p99 latency above eleven milliseconds.

SQLite in Write-Ahead Logging mode won every category that mattered for PulseCheck. WAL lets dashboard readers query current health while one writer commits batched updates without blocking readers. We routed probe transitions through a small in-memory channel that flushes one transaction every one hundred milliseconds. We also pinned four pragmas: WAL journal mode, NORMAL synchronous mode, a five-second busy timeout, and an eight-megabyte page cache cap.

Here are the benchmark numbers from a modest two-vCPU, two-gigabyte Linux VM running one thousand synthetic targets. Under version 1.4 with Redis, p99 probe scheduling overhead was 8.9 milliseconds. Under version 2.0 with batched SQLite WAL, p99 overhead dropped to 3.8 milliseconds—well inside our five-millisecond budget. Combined memory usage dropped seventy-five percent, from 118 megabytes down to 29 megabytes. Cold startup fell from twelve seconds to four hundred milliseconds. To test crash safety, we sent hard SIGKILL signals every ten minutes during heavy write bursts. Across twenty simulated crashes, we saw zero corrupted databases and zero duplicate alerts on restart. Every tradeoff and rejected candidate is documented in ADR-004 in the repository.

Now look at the architecture diagram. In version 1.4, the prober spoke Redis commands directly over TCP. In version 2.0, the prober talks to a four-method StateStore interface. By default, startup opens a local file named pulsecheck.db with strict owner-only 0600 permissions. If a multi-region team passes `--state-backend redis://...`, the exact same binary activates the distributed Redis adapter. One binary, one release pipeline, and zero surprise differences in alert evaluation.

Benchmarks on synthetic endpoints only tell half the story. Before asking for a release date, we ran a seventy-two-hour staging soak test against four hundred twenty live internal endpoints from Saturday morning through Tuesday morning. Look at the flat memory line on the chart: steady at twenty-nine megabytes for three straight days, with goroutines locked at forty-eight. We triggered three controlled upstream outages during the soak. Every Slack and PagerDuty alert fired in under three seconds, with zero lock timeouts and zero missed probe cycles.

Let us talk openly about the breaking change. Version 1.4 carried three separate Redis flags: `--redis-host`, `--redis-port`, and `--redis-password`. Version 2.0 replaces all three with one unified `--state-backend` URI flag. We audited every internal cluster and confirmed exactly three teams still run version 1.4: Payments API, Warehouse Scanner, and the Internal Docs Portal.

We built three guardrails so none of those teams get surprised. First, passing any removed flag exits immediately with code two and prints the exact replacement command to copy and paste. Second, all three teams already received our five-minute migration guide plus an invite to Tuesday pairing office hours. Third, we committed to a ninety-day security patch window on the version 1.4 branch through March 2027. Nobody has to rush an upgrade during holiday week.

Before we discuss the launch calendar, let me switch to my terminal for a live sixty-second demo. I am starting in an empty temporary folder with no Redis running and no Docker containers active. Notice the font is bumped up so folks in the back can read every flag. First, I run `pulsecheck init`, which creates a starter `pulsecheck.yaml` with two local mock targets. Second, I run `pulsecheck run --config pulsecheck.yaml`. Startup finishes in under half a second. Refreshing localhost port 8080 shows both targets green within five seconds. Now I stop the mock target in my lower pane. Within one probe interval, the dashboard flips red, SQLite logs the state transition, and `pulsecheck test-alert` verifies the Slack webhook payload cleanly. That full loop took under sixty seconds on a clean machine, and the three commands in our rewritten README reproduce it step for step.

Let us address the elephant in the room: launch timing. Thursday, December 17 sits right before the holiday change freeze, when fewer maintainers watch Slack. Why do we think December 17 is responsible? Three reasons. The seventy-two-hour soak is spotless, existing version 1.4 clusters stay untouched until teams opt in, and rolling back a single static binary takes thirty seconds. Even so, if leadership prefers zero pre-holiday releases as a strict policy, our fallback plan costs nothing: we hold the release tag and ship cleanly on Monday, January 4.

One brief heads-up for next quarter that needs no decision today. In Q1 we plan to run a multi-region active-active Redis stress test, which will require roughly $1,200 in cloud test credits during January budget review.

Let me bring it home. PulseCheck v2.0 removes mandatory Redis, cuts single-node onboarding from forty-five minutes to sixty seconds, lowers p99 probe overhead to 3.8 milliseconds, cuts memory use by seventy-five percent, and protects all three version 1.4 teams with a ninety-day upgrade window.

Our single ask today is straightforward. By Friday, December 11 at 3:00 PM, please reply with either "Approve December 17" or "Hold for January 4." If we do not hear back by Friday afternoon, our safe default is holding until January 4.

Thank you for your time. I would love to take your questions—whether on SQLite WAL crash recovery, the multi-region Redis adapter, or the team migration plan.
"""


def print_prose_report(rep: LintReport) -> None:
    print(f"=== {rep.name} ===")
    print(f"  Raw lines          : {rep.raw_lines}")
    print(f"  Code blocks        : {rep.code_blocks}")
    print(f"  Prose words        : {rep.words}")
    print(f"  Sentences          : {rep.sentences}")
    print(f"  Syllables          : {rep.syllables}")
    print(f"  Avg sentence len   : {rep.avg_sentence_len:.2f} words (max: {rep.max_sentence_len})")
    print(f"  Avg syllables/word : {rep.avg_syllables_per_word:.2f}")
    print(f"  Flesch Reading Ease: {rep.flesch_reading_ease:.2f}")
    print(f"  Flesch-Kincaid Grd : {rep.flesch_kincaid_grade:.2f}")
    print(f"  Passive candidates : {rep.passive_count} {rep.passive_examples}")
    print(f"  Weasel/filler hits : {rep.weasel_count} {rep.weasel_examples}")
    print(f"  Speaking time      : {rep.speaking_minutes:.2f} min")
    print()


def print_deck_report(rep: SlideDeckReport) -> None:
    print(f"=== {rep.name} ===")
    print(f"  Slide count        : {rep.slide_count}")
    print(f"  Total words        : {rep.total_words}")
    print(f"  Avg words / slide  : {rep.avg_words_per_slide:.2f}")
    print(f"  Max words on slide : {rep.max_words_slide}")
    print(f"  Slides > 40 words  : {rep.slides_over_40_words}")
    print(f"  Cognitive load     : {rep.estimated_read_overload}")
    print()


def run_pulsecheck_suite(wpm: float) -> None:
    print(f'PulseCheck v2.0 Communications Linter Suite (speaking pace = {wpm:.0f} WPM)\n')
    samples = [
        ("PulseCheck README (Before)", PULSECHECK_README_BEFORE),
        ("PulseCheck README (After)", PULSECHECK_README_AFTER),
        ("PulseCheck VP Email (Before)", PULSECHECK_EMAIL_BEFORE),
        ("PulseCheck VP Email (After)", PULSECHECK_EMAIL_AFTER),
        ("PulseCheck 12-Min Talk Script", PULSECHECK_TALK_SCRIPT),
    ]
    for title, content in samples:
        print_prose_report(lint_text(title, content, wpm=wpm))

    print_deck_report(lint_slide_deck("PulseCheck Deck (Before: 28-Slide Bullet Dump)", PULSECHECK_DECK_BEFORE))
    print_deck_report(lint_slide_deck("PulseCheck Deck (After: 10-Slide Assertion-Evidence)", PULSECHECK_DECK_AFTER))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Lint technical docs, READMEs, emails, scripts, and Markdown slide decks."
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="Optional Markdown or text file to analyze. Omit to run the PulseCheck v2.0 suite.",
    )
    parser.add_argument(
        "--slides",
        action="store_true",
        help="Treat the input file as a Markdown slide deck separated by '---'.",
    )
    parser.add_argument(
        "--wpm",
        type=float,
        default=130.0,
        help="Speaking pace in words per minute for talk-time estimation (default: 130).",
    )
    args = parser.parse_args(argv)

    if not args.file:
        run_pulsecheck_suite(wpm=args.wpm)
        return 0

    path = Path(args.file)
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 1

    text = path.read_text(encoding="utf-8")
    if args.slides:
        print_deck_report(lint_slide_deck(path.name, text))
    else:
        print_prose_report(lint_text(path.name, text, wpm=args.wpm))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

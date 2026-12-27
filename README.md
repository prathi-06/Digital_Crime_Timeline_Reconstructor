# ChronoTrust

[![tests](https://github.com/prathi-06/FOR2_Digital_Crime_Timeline_Reconstructor/actions/workflows/tests.yml/badge.svg)](https://github.com/prathi-06/FOR2_Digital_Crime_Timeline_Reconstructor/actions/workflows/tests.yml)

ChronoTrust is a local forensic timeline reconstruction prototype that preserves interval uncertainty, clock-skew alternatives, and explicit ordering contradictions across heterogeneous logs instead of collapsing records to a single guessed timestamp.

![ChronoTrust dashboard showing clock corrections, investigation findings, and evidence sources](docs/ChronoTrust_Dashboard.png)

## Problem & approach

Raw system logs frequently mix naive local wall times, differing time zones, coarse timestamp granularities, and unsynchronized or jumping host clocks. Sorting those strings or UTC timestamps directly produces false event orderings. ChronoTrust separates raw text, normalized UTC intervals, clock-corrected candidate intervals, and partial-order relationships, keeping an inspectable trail back to the original file hash and line/record index.

## Key features

- **Interval-preserving normalization:** Models floor, round, and ceiling timestamp granularities as half-open intervals, retains DST fold alternatives, and refuses to invent UTC bounds when timezone or year provenance is missing (`missing_year`, `tz: null`).
- **Piecewise clock correction & abstention:** Estimates clock offsets from policy-approved anchors, detects step changes when a trusted sequence exists, and preserves separate candidate intervals (no fabricated midpoint or `best_utc`) when incompatible clock periods occur without a sequence.
- **Partial-order & contradiction tracking:** Combines interval precedence with monotonic sequence and request/response constraints, quarantining `conflicting` events and flagging `sequence_inversion`, `impossible_order`, `order_cycle`, and `timezone_mismatch`.
- **Read-only Streamlit workspace & exports:** Interactive 6-tab UI (`Overview`, `Timeline`, `Evidence`, `Clocks`, `Contradictions`, `Validation`), live CSV/JSON/JSONL upload workflow, Timesketch CSV, disposition manifest, and escaped HTML report.

## Quick start

Python 3.12 or 3.13 is recommended (Python 3.11+ supported).

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/build_demo_dbs.py
streamlit run app.py --server.address 127.0.0.1
```

For the full five-minute walkthrough, live upload policy, and audit commands, see [docs/DETAILED_GUIDE.md](docs/DETAILED_GUIDE.md).

## Running tests

```bash
python -m pytest -q
```

If the synthetic scale or public demo databases are missing, the root `conftest.py` fixture automatically runs `scripts/build_demo_dbs.py` before the test suite executes.

## Results and limits

> **Scope note:** All accuracy numbers below are measured on **synthetic data with known ground truth**. No real-world forensic accuracy is claimed.

From [docs/VERIFIED.md](docs/VERIFIED.md):

**Packaged synthetic workloads** (exhaustive scoring; 10,000-event set covers 12 synthetic cases):

| Events | Eligible pairs | Correct | Reversed | Unresolved | Accuracy |
|---:|---:|---:|---:|---:|---:|
| 100 | 398 | 326 | 0 | 72 | 81.910% |
| 500 | 11,292 | 10,538 | 0 | 754 | 93.323% |
| 1,000 | 46,196 | 43,868 | 0 | 2,328 | 94.961% |
| 5,000 | 1,176,816 | 1,131,178 | 0 | 45,638 | 96.122% |
| 10,000 | 4,718,593 | 4,542,730 | 0 | 175,863 | 96.273% |

**Controlled clock-perturbation comparison** (synthetic EvidenceForge SOC Team Demo, 11,365,784 cross-host pairs):

| Condition | Ordinary sort accuracy | Verified accuracy | Verified reversed | Verified unresolved |
|---|---:|---:|---:|---:|
| Fixed clock differences | 98.5068% | 99.9660% | 0 | 3,860 |
| Clock jumps with trusted sequence | 98.5527% | 99.9357% | 0 | 7,306 |
| Clock jumps without sequence | 98.5527% | 96.1098% | 0 | 442,150 |
| Fixed differences, no anchors or sequence | 98.5068% | 0% | 0 | 11,365,784 |

- **Abstention over guessing:** When clocks jump with no trusted sequence, ChronoTrust retains separate candidate intervals and abstains on unanchored cross-host pairs instead of guessing a single estimate (on the <=60 s close subset without sequence: 27.63% accuracy, 0 reversed, 52,595 unresolved).
- **Known limits:** Requires adequate independent anchor observations; continuous/gradual drift is not modeled; close offsets, invalid trust assumptions, and clock changes after the last anchor can still produce wrong results. Zero reversals in these benchmarks is not a general guarantee.

## Research basis & documentation

- Hornung et al., [A Formal Model for Forensically Sound Timestamp Normalization](https://doi.org/10.4230/OASIcs.TIME.2026.10)
- Dreier et al., [Beyond timestamps](https://doi.org/10.1016/j.fsidi.2024.301755)
- Vanini et al., [Was the clock correct?](https://doi.org/10.1016/j.fsidi.2024.301759)

Further reading: [Detailed Guide](docs/DETAILED_GUIDE.md) · [Verification Record](docs/VERIFIED.md) · [Architecture](docs/ARCHITECTURE.md) · [Audit Report](AUDIT_REPORT.md) · [Dataset Catalogue](datasets/DATASET_CATALOGUE.md)

## License

Code is licensed under the [MIT License](LICENSE). Third-party logs under `datasets/public/` remain under their respective upstream licenses (see `datasets/public/licenses/` and `datasets/public/PROVENANCE.md`).

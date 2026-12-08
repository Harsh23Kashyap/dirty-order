# Dirty Order

An interactive snapshot interleaving desk inspired by Peter Klemperer’s historical memory-introspection research. Inspect a saved case, step through background copies and writes, compare three policies, filter all authored interleavings and export exact evidence.

The 37,835-case study found zero final mismatches for clear-before and version acknowledgment. Version acknowledgment used fewer page copies in 13,891 cases. The deliberately faulty clear-after control lost updates in 18,540 cases. These counts describe an atomic-page state model; version tracking costs and real concurrency safety are unmeasured.

## Reproduce the saved evidence

Python 3.10+ and its standard library are sufficient. From this repository:

```sh
python research/check.py
python build.py
python -m http.server 8000 --directory website
```

The checker independently reconstructs all outcomes from event positions and performs a clean temporary rerun, preserving saved data. `research/study.py` is the original scorer; it overwrites data/results.json and data/summary.json when run directly. `research/freeze.py` records the prospective authored cohort and protocol seal; the first release commit contains these before the scorer. Prefer the checker for routine verification.

Read [PROTOCOL.md](PROTOCOL.md), [FINDINGS.md](FINDINGS.md), [SOURCES.md](SOURCES.md), [QA.md](QA.md) and [DEVIATIONS.md](DEVIATIONS.md) for scope and provenance. No datasets, malware samples, acquired papers or upstream implementation code are redistributed. Only authored traces, original code and a concise source ledger are included.

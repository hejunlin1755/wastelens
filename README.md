# WasteLens — Rethinking Digital & Compute Waste

**Built for Arbiter Hacks V1 — Theme Track: "Rethinking Waste" ($2,100 1st / $1,550 2nd)**

Live Interactive Demo (zero upload, 100% client-side): **https://hejunlin1755.github.io/wastelens/**

## The Waste Problem We Solve
Every day, software repositories accumulate invisible **digital waste**:
- **Exact SHA-256 duplicate blobs** (copied images, fonts, fixtures, datasets)
- **Oversized uncompressed assets** committed directly into Git history
- **Leaked cache/temp/log artifacts** (`__pycache__`, `.pyc`, `.log`, `.tmp`, `.bak`)

Every time a developer clones a repo or a CI runner executes a build, those wasted megabytes are transferred, stored, and processed over and over again — turning into real **bandwidth, electricity (kWh), CO₂e emissions, and cloud egress bills**.

## What WasteLens Measures
1. **Measurable Waste Bytes & %** (deduplicated per file path)
2. **Duplicate Blob Groups** (exact SHA-256 content hashing)
3. **Efficiency Score (0–100, Grade A–F)**
4. **Annualized Environmental & Cost Impact** (`GB/year`, `kWh/year`, `kg CO₂e/year`, and estimated `$/year` cloud egress saved), configurable by monthly clone/CI run volume.

Conservative, documented emission factors:
- Transfer energy intensity: `0.06 kWh / GB`
- Global grid carbon intensity: `0.35 kg CO₂e / kWh`
- Cloud egress cost proxy: `$0.09 / GB`

## Quick Start (Zero-Dependency Python CLI)
```bash
python wastelens.py /path/to/any/repo --out-dir ./wastelens_report --runs-per-month 300
```
Outputs:
- `wastelens_report/report.html` (standalone executive dashboard)
- `wastelens_report/report.md` (PR-ready summary table)
- `wastelens_report/report.json` (CI/CD machine-readable metrics)

## Run Unit Tests
```bash
python -m unittest discover -s tests -v
```

## License
MIT

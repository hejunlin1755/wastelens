# Devpost Submission Packet — Arbiter Hacks V1

- **Hackathon**: Arbiter Hacks V1 (`https://arbiter-hacks-v1.devpost.com/`)
- **Deadline**: December 21, 2026 (12:00 AM EST)
- **Track**: **Theme Track — "Rethinking Waste"** ($2,100 1st / $1,550 2nd cash)
- **Project Name**: **WasteLens**
- **Tagline**: Quantify hidden digital & compute waste inside any repository — duplicate blobs, oversized assets, and leaked cache artifacts — in GB, kWh, kg CO₂e, and cloud dollars.
- **Public Repo**: https://github.com/hejunlin1755/wastelens
- **Live Interactive Demo (zero upload)**: https://hejunlin1755.github.io/wastelens/

---

## Copy-Paste Description (Devpost)

### Inspiration
Most "waste" discussions stop at physical trash, yet software engineering generates enormous invisible **digital and compute waste**: duplicated images/fonts/source trees committed multiple times, huge uncompressed binaries checked into Git history, and leaked temp/cache files downloaded by every developer and CI runner on every single run.

### What It Does
**WasteLens** scans any codebase locally (zero external dependencies in Python CLI, and 100% client-side SHA-256 hashing in the browser web app — zero files uploaded) and produces:
1. **Efficiency Score (0–100, Grade A–F)**
2. **Deduplicated Measurable Waste (bytes & % of repo)** across:
   - Exact SHA-256 Duplicate Blobs
   - Oversized Uncompressed Assets (>1 MB / >5 MB)
   - Cache, Log & Temp Artifacts (`__pycache__`, `.pyc`, `.log`, `.tmp`, `.bak`)
   - Dead Empty Files
3. **Annualized Impact Model** (interactive slider for monthly clones/CI runs):
   - Bandwidth Saved (`GB/year`)
   - Electricity Saved (`kWh/year` at `0.06 kWh/GB`)
   - Carbon Avoided (`kg CO₂e/year` at `0.35 kg CO₂e/kWh` global grid avg)
   - Estimated Cloud Egress Saved (`$/year` at `$0.09/GB`)

### How We Measure the Waste (Theme Track Requirement)
We tested WasteLens on a real active open-source repository (`HiveForensics-AI/knolo-core`):
- **Total Size**: 32.2 MB across 1,962 files
- **Measurable Waste**: **19.4 MB (60.43%)** across 185 findings
- **Exact Duplicate Groups**: **111 duplicate file groups** (480.9 KB wasted)
- **Efficiency Score**: **30/100 (Grade F)**
- **Annual Impact at 500 clones/CI runs per month**: **113.95 GB/yr bandwidth**, **6.84 kWh/yr energy**, **2.39 kg CO₂e/yr avoided**, and **$10.26/yr egress saved** from a single medium-sized repo.

### Built With
Python 3 (zero dependencies), HTML5/CSS3/Vanilla JS, Web Crypto API (`SHA-256`), GitHub Actions CI, GitHub Pages.

---

## 2-Minute Demo Video Script (Record & Upload to YouTube/Vimeo)

- **0:00–0:20 (Hook)**: "We think of waste as plastic or food — but every git clone and CI build quietly wastes gigabytes of bandwidth, kilowatt-hours of energy, and real money. Meet **WasteLens**."
- **0:20–0:55 (Live Web Demo)**: Open https://hejunlin1755.github.io/wastelens/. Show the sample report, adjust the **Clones / CI runs per month** slider to watch GB, kWh, kg CO₂e, and $ saved update live, then click **Select Local Folder to Audit** to prove it runs 100% client-side with zero uploads.
- **0:55–1:30 (Real OSS Benchmark)**: Show `benchmark_knolo/report.html` — explain how WasteLens caught **19.4 MB (60.43%)** of waste and **111 exact SHA-256 duplicate groups** in a real open-source repository.
- **1:30–1:55 (CLI + Tests + Close)**: Run `python wastelens.py .` and `python -m unittest discover -s tests -v` in terminal, mention zero dependencies & MIT license, and show the GitHub repo link.

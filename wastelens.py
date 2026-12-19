#!/usr/bin/env python3
"""
WasteLens — Digital & Compute Waste Auditor for Software Repositories.

Built for Arbiter Hacks V1 — Theme Track: "Rethinking Waste" ($2,100 1st / $1,550 2nd).

Measures real, quantifiable software waste inside any codebase:
1. Duplicate file blobs (exact SHA-256 duplicates wasting storage, git history, and bandwidth)
2. Oversized uncompressed/binary assets (>1 MB files shipped inside repos)
3. Unreferenced / orphan scratch & build artifact waste (temp files, logs, caches, .bak/.tmp/.pyc)
4. Redundant / stale image & media waste (multiple unoptimized copies)
5. Estimated annual CI/CD bandwidth, storage, energy (Wh), and CO2e (gCO2e) waste
   using documented conservative emission factors (0.06 kWh/GB transfer + 0.35 kgCO2e/kWh global avg).

Outputs JSON, Markdown, and a standalone interactive HTML Waste Report.
Zero external dependencies (Python 3.9+ stdlib only).
"""

from __future__ import annotations

import argparse
import collections
import dataclasses
import datetime as dt
import hashlib
import html
import json
import os
from pathlib import Path
from typing import Dict, List, Tuple

VERSION = "1.0.0"

# Conservative, transparent sustainability conversion constants
KWH_PER_GB_TRANSFER = 0.06          # ~60 Wh per GB network + edge transfer
KG_CO2E_PER_KWH = 0.35              # Conservative global grid average
DEFAULT_CLONES_OR_CI_RUNS_PER_MONTH = 300  # Active team/OSS repo clones + CI fetches

IGNORE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
}

WASTE_EXTENSIONS = {
    ".log", ".tmp", ".bak", ".old", ".orig", ".swp", ".swo",
    ".pyc", ".pyo", ".pyd", ".ds_store", ".cache", ".pid",
}

WASTE_DIR_NAMES = {
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    "htmlcov", ".cache", ".parcel-cache", ".turbo",
}

MEDIA_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".webp",
    ".mp4", ".mov", ".avi", ".wav", ".mp3", ".zip", ".tar", ".gz", ".rar", ".7z",
}


@dataclasses.dataclass
class WasteItem:
    category: str
    severity: str
    path: str
    wasted_bytes: int
    reason: str
    action: str


def sha256_file(path: Path, max_bytes: int = 64 * 1024 * 1024) -> str | None:
    try:
        if path.stat().st_size > max_bytes:
            return None
        h = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def fmt_bytes(num: int) -> str:
    val = float(num)
    for unit in ("B", "KB", "MB", "GB"):
        if val < 1024.0 or unit == "GB":
            return f"{val:.1f} {unit}" if unit != "B" else f"{int(val)} B"
        val /= 1024.0
    return f"{num} B"


def estimate_impact(wasted_bytes: int, runs_per_month: int = DEFAULT_CLONES_OR_CI_RUNS_PER_MONTH) -> Dict[str, float]:
    gb_once = wasted_bytes / (1024 ** 3)
    gb_per_year = gb_once * runs_per_month * 12
    kwh_per_year = gb_per_year * KWH_PER_GB_TRANSFER
    kg_co2e_per_year = kwh_per_year * KG_CO2E_PER_KWH
    # Cloud CI egress / storage proxy (~$0.09/GB egress)
    usd_saved_per_year = gb_per_year * 0.09
    return {
        "gb_per_clone": round(gb_once, 6),
        "gb_per_year": round(gb_per_year, 3),
        "kwh_per_year": round(kwh_per_year, 3),
        "kg_co2e_per_year": round(kg_co2e_per_year, 3),
        "est_usd_saved_per_year": round(usd_saved_per_year, 2),
    }


def scan_waste(
    target_dir: Path,
    project_name: str | None = None,
    runs_per_month: int = DEFAULT_CLONES_OR_CI_RUNS_PER_MONTH,
) -> Dict:
    target_dir = target_dir.resolve()
    if not target_dir.exists() or not target_dir.is_dir():
        raise FileNotFoundError(f"Directory does not exist: {target_dir}")

    name = project_name or target_dir.name
    items: List[WasteItem] = []
    hashes: Dict[str, List[Tuple[str, int]]] = collections.defaultdict(list)
    total_files = 0
    total_bytes = 0
    empty_files = 0

    for root, dirs, files in os.walk(target_dir):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        rel_root = Path(root).relative_to(target_dir)
        in_waste_dir = any(part in WASTE_DIR_NAMES for part in rel_root.parts)

        for fname in files:
            fpath = Path(root) / fname
            rel = str(fpath.relative_to(target_dir)).replace("\\", "/")
            try:
                size = fpath.stat().st_size
            except OSError:
                continue

            total_files += 1
            total_bytes += size
            lower_name = fname.lower()
            ext = fpath.suffix.lower()

            if size == 0:
                empty_files += 1
                if lower_name not in {"__init__.py", ".gitkeep", ".nojekyll"}:
                    items.append(
                        WasteItem(
                            category="Dead Files",
                            severity="LOW",
                            path=rel,
                            wasted_bytes=0,
                            reason="Empty placeholder file with no content.",
                            action="Delete if unused or document its purpose.",
                        )
                    )
                continue

            if in_waste_dir or ext in WASTE_EXTENSIONS or lower_name == ".ds_store":
                items.append(
                    WasteItem(
                        category="Cache & Temp Artifacts",
                        severity="MEDIUM" if size > 10 * 1024 else "LOW",
                        path=rel,
                        wasted_bytes=size,
                        reason="Generated cache/temp/log file that should not live in source control.",
                        action="Delete locally and add pattern to .gitignore.",
                    )
                )
                continue

            # Track exact content hashes for duplicate detection (files >= 256 bytes)
            if size >= 256:
                digest = sha256_file(fpath)
                if digest:
                    hashes[digest].append((rel, size))

            # Oversized assets
            if size >= 1024 * 1024:
                sev = "HIGH" if size >= 5 * 1024 * 1024 else "MEDIUM"
                cat = "Oversized Media/Archive" if ext in MEDIA_EXTENSIONS else "Oversized File"
                items.append(
                    WasteItem(
                        category=cat,
                        severity=sev,
                        path=rel,
                        wasted_bytes=size,
                        reason=f"File is {fmt_bytes(size)}; bloats every git clone and CI build.",
                        action="Compress, convert to WebP/AVIF, or move to Git LFS / CDN / Releases.",
                    )
                )

    # Duplicate blob waste (keep 1 canonical copy, count N-1 copies as wasted)
    dup_groups = 0
    dup_bytes = 0
    for digest, entries in hashes.items():
        if len(entries) > 1:
            entries.sort(key=lambda e: e[0])
            canonical_path, file_size = entries[0]
            dup_groups += 1
            for dup_path, _ in entries[1:]:
                dup_bytes += file_size
                items.append(
                    WasteItem(
                        category="Duplicate Blobs",
                        severity="HIGH" if file_size >= 256 * 1024 else "MEDIUM",
                        path=dup_path,
                        wasted_bytes=file_size,
                        reason=f"Exact byte-for-byte duplicate of `{canonical_path}` (sha256:{digest[:10]}).",
                        action=f"Reference `{canonical_path}` instead of storing a duplicate copy.",
                    )
                )

    # Sort findings by wasted bytes descending
    items.sort(key=lambda x: x.wasted_bytes, reverse=True)

    # Deduplicate overlapping byte totals by taking max waste per file path
    per_file_waste: Dict[str, int] = {}
    category_bytes: Dict[str, int] = collections.defaultdict(int)
    for it in items:
        category_bytes[it.category] += it.wasted_bytes
        if it.wasted_bytes > per_file_waste.get(it.path, 0):
            per_file_waste[it.path] = it.wasted_bytes

    total_wasted_bytes = sum(per_file_waste.values())
    waste_ratio = (total_wasted_bytes / total_bytes) if total_bytes > 0 else 0.0
    efficiency_score = max(0, min(100, round(100 - waste_ratio * 100 - min(len(items), 20) * 0.5)))
    grade = (
        "A" if efficiency_score >= 90 else
        "B" if efficiency_score >= 80 else
        "C" if efficiency_score >= 65 else
        "D" if efficiency_score >= 50 else "F"
    )

    impact = estimate_impact(total_wasted_bytes, runs_per_month=runs_per_month)

    return {
        "tool": f"WasteLens v{VERSION}",
        "project_name": name,
        "scanned_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "efficiency_score": efficiency_score,
        "grade": grade,
        "runs_per_month": runs_per_month,
        "metrics": {
            "total_files": total_files,
            "total_bytes": total_bytes,
            "total_human": fmt_bytes(total_bytes),
            "wasted_bytes": total_wasted_bytes,
            "wasted_human": fmt_bytes(total_wasted_bytes),
            "waste_pct": round(waste_ratio * 100, 2),
            "duplicate_groups": dup_groups,
            "duplicate_bytes": dup_bytes,
            "empty_files": empty_files,
            "findings_count": len(items),
        },
        "annual_impact_if_fixed": impact,
        "waste_by_category": [
            {"category": k, "bytes": v, "human": fmt_bytes(v)}
            for k, v in sorted(category_bytes.items(), key=lambda kv: kv[1], reverse=True)
        ],
        "findings": [dataclasses.asdict(i) for i in items[:200]],
    }


def render_markdown(report: Dict) -> str:
    m = report["metrics"]
    imp = report["annual_impact_if_fixed"]
    lines = [
        f"# WasteLens Report — {report['project_name']}",
        "",
        f"- **Efficiency Score**: **{report['efficiency_score']}/100 (Grade {report['grade']})**",
        f"- **Total Size**: {m['total_human']} ({m['total_files']} files)",
        f"- **Measurable Waste**: **{m['wasted_human']} ({m['waste_pct']}%)** across {m['findings_count']} findings",
        f"- **Duplicate Groups**: {m['duplicate_groups']} ({fmt_bytes(m['duplicate_bytes'])} wasted)",
        "",
        f"## Annual Impact if Eliminated ({report['runs_per_month']} clones/CI runs per month)",
        "",
        f"- **Bandwidth Saved**: {imp['gb_per_year']} GB/year",
        f"- **Energy Saved**: {imp['kwh_per_year']} kWh/year",
        f"- **Carbon Avoided**: {imp['kg_co2e_per_year']} kg CO₂e/year",
        f"- **Est. Egress Cost Saved**: ${imp['est_usd_saved_per_year']}/year",
        "",
        "## Top Waste Sources",
        "",
        "| Severity | Category | Wasted | Path | Action |",
        "| :--- | :--- | ---: | :--- | :--- |",
    ]
    for f in report["findings"][:25]:
        lines.append(
            f"| **{f['severity']}** | {f['category']} | {fmt_bytes(f['wasted_bytes'])} | `{f['path']}` | {f['action']} |"
        )
    return "\n".join(lines) + "\n"


def render_html(report: Dict) -> str:
    e = html.escape
    m = report["metrics"]
    imp = report["annual_impact_if_fixed"]
    rows = "".join(
        f"""<tr>
          <td><span class="badge {f['severity'].lower()}">{e(f['severity'])}</span></td>
          <td>{e(f['category'])}</td>
          <td style="text-align:right;font-weight:700;">{e(fmt_bytes(f['wasted_bytes']))}</td>
          <td><code>{e(f['path'])}</code><div class="reason">{e(f['reason'])}</div></td>
          <td>{e(f['action'])}</td>
        </tr>"""
        for f in report["findings"][:80]
    ) or '<tr><td colspan="5" style="text-align:center;padding:24px;color:#34d399;">Zero measurable waste detected!</td></tr>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>WasteLens Report — {e(report['project_name'])}</title>
<style>
  :root {{ --bg:#061310; --card:#0d211b; --border:#1b3b31; --text:#e8fff7; --muted:#8eb8aa; --green:#34d399; --amber:#fbbf24; --red:#f87171; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:var(--bg); color:var(--text); line-height:1.5; }}
  .wrap {{ max-width:1080px; margin:0 auto; padding:32px 20px; }}
  header {{ display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:16px; border-bottom:1px solid var(--border); padding-bottom:20px; }}
  .grade {{ font-size:2.2rem; font-weight:800; padding:10px 22px; border-radius:14px; background:linear-gradient(135deg,#059669,#10b981); color:#022c22; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:14px; margin:24px 0; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:16px; }}
  .label {{ color:var(--muted); font-size:0.82rem; }}
  .val {{ font-size:1.55rem; font-weight:800; margin-top:4px; }}
  table {{ width:100%; border-collapse:collapse; background:var(--card); border:1px solid var(--border); border-radius:12px; overflow:hidden; }}
  th, td {{ padding:11px 13px; border-bottom:1px solid var(--border); text-align:left; vertical-align:top; font-size:0.88rem; }}
  th {{ background:#0a1a15; color:var(--muted); }}
  .badge {{ display:inline-block; padding:2px 8px; border-radius:6px; font-size:0.74rem; font-weight:700; }}
  .badge.high {{ background:#7f1d1d; color:#fecaca; }}
  .badge.medium {{ background:#713f12; color:#fef08a; }}
  .badge.low {{ background:#1e3a5f; color:#bfdbfe; }}
  code {{ font-family:ui-monospace,Consolas,monospace; font-size:0.82rem; color:#6ee7b7; }}
  .reason {{ font-size:0.8rem; color:var(--muted); margin-top:3px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div style="color:var(--green);font-weight:700;letter-spacing:.08em;font-size:.8rem;">WASTELENS — RETHINKING DIGITAL WASTE</div>
      <h1 style="margin:4px 0 0;">{e(report['project_name'])}</h1>
      <div style="color:var(--muted);font-size:.88rem;">Scanned {e(report['scanned_at_utc'])} · {e(report['tool'])}</div>
    </div>
    <div class="grade">{report['efficiency_score']}/100 ({e(report['grade'])})</div>
  </header>
  <div class="grid">
    <div class="card"><div class="label">Measurable Waste</div><div class="val" style="color:var(--amber);">{e(m['wasted_human'])} ({m['waste_pct']}%)</div></div>
    <div class="card"><div class="label">Bandwidth Saved / yr</div><div class="val" style="color:var(--green);">{imp['gb_per_year']} GB</div></div>
    <div class="card"><div class="label">Energy Saved / yr</div><div class="val" style="color:var(--green);">{imp['kwh_per_year']} kWh</div></div>
    <div class="card"><div class="label">CO₂e Avoided / yr</div><div class="val" style="color:var(--green);">{imp['kg_co2e_per_year']} kg</div></div>
    <div class="card"><div class="label">Est. Cost Saved / yr</div><div class="val">${imp['est_usd_saved_per_year']}</div></div>
  </div>
  <h2>Findings ({m['findings_count']})</h2>
  <table>
    <thead><tr><th>Severity</th><th>Category</th><th style="text-align:right;">Wasted</th><th>Path &amp; Reason</th><th>Recommended Action</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</div>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="WasteLens — Digital & Compute Waste Auditor")
    parser.add_argument("target", help="Directory or repository to analyze")
    parser.add_argument("--out-dir", default="./wastelens_report", help="Output folder for reports")
    parser.add_argument("--name", default=None, help="Override project name")
    parser.add_argument("--runs-per-month", type=int, default=DEFAULT_CLONES_OR_CI_RUNS_PER_MONTH, help="Estimated clones/CI fetches per month")
    args = parser.parse_args()

    report = scan_waste(Path(args.target), project_name=args.name, runs_per_month=args.runs_per_month)
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "report.md").write_text(render_markdown(report), encoding="utf-8")
    (out / "report.html").write_text(render_html(report), encoding="utf-8")
    print(f"[WasteLens] {report['project_name']}: Efficiency {report['efficiency_score']}/100 ({report['grade']}) | Waste={report['metrics']['wasted_human']} ({report['metrics']['waste_pct']}%) | CO2e avoided={report['annual_impact_if_fixed']['kg_co2e_per_year']} kg/yr")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

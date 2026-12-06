"""Shared data loader, badges, helpers, and Chromium print stylesheet."""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
DATA = ROOT / "requirements_pipeline" / "data" / "scoring_table.csv"

with DATA.open(encoding="utf-8-sig", newline="") as _f:
    ROWS = list(csv.DictReader(_f))

for _r in ROWS:
    for _k in ("reddit_demand", "pain_severity", "educational_value", "feasibility", "weighted_score"):
        _r[_k] = float(_r[_k])
    for _k in ("mentions", "story_points", "estimated_hours", "rank"):
        _r[_k] = int(_r[_k])

BY = {r["req_id"]: r for r in ROWS}

TIER = {  # moscow -> (label, color, bg)
    "Must-have": ("ضروری (Must)", "#b42318", "#fee4e2"),
    "Should-have": ("مهم (Should)", "#b54708", "#fef0c7"),
    "Could-have": ("مطلوب (Could)", "#175cd3", "#d1e9ff"),
    "Won't-have (v1)": ("بعداً (Won't v1)", "#475467", "#eaecf0"),
}


def badge(moscow: str) -> str:
    label, color, bg = TIER[moscow]
    return f'<span class="badge" style="color:{color};background:{bg}">{label}</span>'


def badge_by_req(req: str) -> str:
    return badge(BY[req]["moscow"])


def h2(major: str, minor: str, title: str) -> str:
    """Render Persian RTL subsection heading with explicit RLM around en-dash so major stays right of minor."""
    return f"<h2>{major}\u200f–\u200f{minor}. {title}</h2>"


CSS = r"""
@page {
  size: A4;
  margin: 18mm 15mm 18mm 15mm;
  @top-right {
    content: "تحلیل و مستندسازی نیازمندی‌های نرم‌افزار آموزش زبان «زبان‌یار»";
    font-family: 'Vazirmatn', sans-serif;
    font-size: 7.5pt;
    color: #667085;
    border-bottom: 0.4pt solid #e4e7ec;
    padding-bottom: 2mm;
    margin-bottom: 3mm;
    vertical-align: bottom;
  }
  @top-left {
    content: "محمدرضا عباداله عموقین — 40323115132";
    font-family: 'Vazirmatn', sans-serif;
    font-size: 7.5pt;
    color: #667085;
    border-bottom: 0.4pt solid #e4e7ec;
    padding-bottom: 2mm;
    margin-bottom: 3mm;
    vertical-align: bottom;
  }
  @bottom-center {
    content: "صفحه " counter(page) " از " counter(pages);
    font-family: 'Vazirmatn', sans-serif;
    font-size: 8pt;
    color: #667085;
    vertical-align: top;
    padding-top: 2mm;
  }
}
@page :first {
  margin: 0;
  @top-right { content: none; border: 0; }
  @top-left { content: none; border: 0; }
  @bottom-center { content: none; }
}
:root {
  --ink: #101828;
  --muted: #475467;
  --line: #d0d5dd;
  --brand: #0e4f4a;
  --brand2: #12766e;
  --accent: #e8a317;
  --soft: #f2f8f7;
}
* { box-sizing: border-box; }
html { direction: rtl; }
body {
  font-family: 'Vazirmatn', 'DejaVu Sans', sans-serif;
  font-size: 9.7pt;
  line-height: 1.78;
  color: var(--ink);
  direction: rtl;
  text-align: right;
  margin: 0;
  background: #fff;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
.ltr, code, .id {
  direction: ltr;
  unicode-bidi: isolate;
  font-family: 'IBM Plex Mono', 'DejaVu Sans', 'Vazirmatn', monospace;
  font-size: 0.82em;
}
.id { white-space: nowrap; }
h1 {
  font-size: 18pt;
  font-weight: 800;
  color: var(--brand);
  border-bottom: 2.5pt solid var(--accent);
  padding-bottom: 2.8mm;
  margin: 0 0 5mm;
  break-before: page;
  page-break-before: always;
  break-after: avoid;
  page-break-after: avoid;
}
h1.first {
  break-before: auto;
  page-break-before: auto;
}
h2 {
  font-size: 12.4pt;
  font-weight: 700;
  color: var(--brand2);
  margin: 5.5mm 0 2.2mm;
  break-after: avoid;
  page-break-after: avoid;
}
h3 {
  font-size: 10.4pt;
  font-weight: 700;
  color: var(--ink);
  margin: 4mm 0 1.6mm;
  break-after: avoid;
  page-break-after: avoid;
}
p { margin: 0 0 2.5mm; text-align: justify; }
ul, ol { margin: 0 0 2.5mm; padding-right: 6mm; padding-left: 0; }
li { margin-bottom: 1mm; }

table {
  width: 100%;
  border-collapse: collapse;
  margin: 1.8mm 0 4.2mm;
  font-size: 8.2pt;
  line-height: 1.58;
  break-inside: auto;
}
table.keep-together {
  break-inside: avoid;
  page-break-inside: avoid;
}
table.compact th,
table.compact td {
  padding: 1.05mm 1.15mm;
  font-size: 7.1pt;
  line-height: 1.42;
}
table.tight th,
table.tight td {
  padding: 1.15mm 1.7mm;
  font-size: 8pt;
  line-height: 1.52;
}
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th {
  background: var(--brand);
  color: #fff;
  font-weight: 700;
  padding: 1.5mm 2mm;
  border: 0.4pt solid var(--brand);
  text-align: right;
}
td {
  padding: 1.35mm 2mm;
  border: 0.4pt solid var(--line);
  vertical-align: top;
}
tbody tr:nth-child(even) td { background: #f9fafb; }
td.c, th.c { text-align: center; }

.badge {
  display: inline-block;
  padding: 0 1.7mm;
  border-radius: 3mm;
  font-size: 7.1pt;
  font-weight: 700;
  white-space: nowrap;
  line-height: 1.55;
}
.note {
  background: #fffaeb;
  border-right: 2.2pt solid var(--accent);
  padding: 2.3mm 3.8mm;
  margin: 2.5mm 0 3.5mm;
  font-size: 8.8pt;
  border-radius: 1mm;
  break-inside: avoid;
  page-break-inside: avoid;
}
.note.info { background: var(--soft); border-right-color: var(--brand2); }
.note.warn { background: #fef3f2; border-right-color: #b42318; }

.fig {
  margin: 2.5mm 0 4mm;
  break-inside: avoid;
  page-break-inside: avoid;
  text-align: center;
}
.cap {
  font-size: 8.1pt;
  color: var(--muted);
  text-align: center;
  margin-top: 1.3mm;
}
.cols2 { display: flex; gap: 5mm; }
.cols2 > div { flex: 1; }

.kpi {
  display: flex;
  gap: 3mm;
  margin: 3mm 0 4.5mm;
  break-inside: avoid;
  page-break-inside: avoid;
}
.kpi div {
  flex: 1;
  background: var(--soft);
  border: 0.4pt solid #cfe5e2;
  border-radius: 2mm;
  padding: 2.4mm;
  text-align: center;
}
.kpi b {
  display: block;
  font-size: 14.5pt;
  color: var(--brand);
  line-height: 1.3;
}
.kpi span { font-size: 7.9pt; color: var(--muted); }
.small { font-size: 8.1pt; color: var(--muted); }
.mono { direction: ltr; unicode-bidi: isolate; display: inline-block; }

/* Full-bleed Emerald Cover */
.cover {
  width: 210mm;
  height: 296.8mm;
  padding: 36mm 24mm 20mm;
  background: linear-gradient(160deg, #0b3d39 0%, #12766e 100%);
  color: #fff;
  position: relative;
  overflow: hidden;
  break-after: page;
  page-break-after: always;
}
.cover .tag {
  display: inline-block;
  background: var(--accent);
  color: #1b1b1b;
  padding: 1.2mm 4.5mm;
  border-radius: 3mm;
  font-size: 9pt;
  font-weight: 700;
}
.cover h1 {
  color: #fff;
  border: 0;
  font-size: 27pt;
  line-height: 1.52;
  margin: 12mm 0 5mm;
  padding-bottom: 0;
  break-before: auto;
  page-break-before: auto;
}
.cover .sub {
  font-size: 12.5pt;
  color: #cdeae7;
  line-height: 1.85;
}
.cover .cover-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 2.5mm;
  margin-top: 12mm;
}
.cover .cover-chip {
  border: 0.6pt solid rgba(255, 255, 255, 0.32);
  background: rgba(255, 255, 255, 0.08);
  color: #eef9f8;
  border-radius: 2mm;
  padding: 1.4mm 3.5mm;
  font-size: 8.5pt;
}
.cover .meta {
  position: absolute;
  bottom: 24mm;
  right: 24mm;
  left: 24mm;
  border-top: 0.6pt solid rgba(255, 255, 255, 0.42);
  padding-top: 5mm;
  font-size: 10.2pt;
  line-height: 2.15;
  color: #e6f4f2;
}
.cover .meta b { color: #fff; }

/* Table of Contents */
.toc {
  list-style: none;
  padding: 0;
  margin: 4mm 0;
  font-size: 10.8pt;
}
.toc li {
  display: flex;
  align-items: baseline;
  padding: 2mm 0;
  border-bottom: 0.4pt dotted var(--line);
}
.toc li b { width: 9mm; color: var(--accent); font-weight: 800; }
.toc li small { margin-right: auto; color: var(--muted); font-size: 8.4pt; }

/* Horizontal Bars */
.bar {
  display: flex;
  align-items: center;
  gap: 2mm;
  margin: 0.65mm 0;
  font-size: 7.8pt;
}
.bar .lbl { width: 62mm; text-align: right; line-height: 1.35; }
.bar .track {
  flex: 1;
  background: #eef2f6;
  height: 3.7mm;
  border-radius: 1mm;
  position: relative;
  direction: rtl;
  overflow: hidden;
}
.bar .fill { height: 100%; border-radius: 1mm; }
.bar .val { width: 11mm; direction: ltr; text-align: left; font-weight: 700; }

/* Mobile & Web Wireframes */
.wf-row {
  display: flex;
  gap: 5.5mm;
  justify-content: center;
  margin: 2mm 0 3.5mm;
  break-inside: avoid;
  page-break-inside: avoid;
}
.wf { width: 53mm; break-inside: avoid; page-break-inside: avoid; }
.phone {
  width: 53mm;
  height: 102mm;
  border: 1.2pt solid #344054;
  border-radius: 5mm;
  background: #fff;
  padding: 2.8mm 2.5mm 9.5mm;
  position: relative;
  overflow: hidden;
  font-size: 6.5pt;
  line-height: 1.48;
  text-align: right;
}
.phone .notch {
  width: 14mm;
  height: 1.2mm;
  background: #344054;
  border-radius: 1mm;
  margin: 0 auto 2mm;
}
.wf .t {
  text-align: center;
  font-size: 7.9pt;
  font-weight: 700;
  margin-top: 1.5mm;
  color: var(--brand);
  line-height: 1.4;
}
.wf .d {
  text-align: center;
  font-size: 6.9pt;
  color: var(--muted);
  line-height: 1.4;
}
.ph-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.8mm;
}
.box {
  border: 0.7pt solid #98a2b3;
  border-radius: 1.5mm;
  padding: 1.2mm 1.7mm;
  margin-bottom: 1.35mm;
  background: #fff;
}
.box.row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1mm;
}
.box.row span:last-child { white-space: nowrap; flex-shrink: 0; }
.box.g { background: #f2f4f7; }
.box.ok { border-color: #12766e; background: #e8f5f3; }
.box.bad { border-color: #b42318; background: #fef3f2; }
.box.sel { border-color: var(--brand2); border-width: 1.2pt; background: #f2f8f7; }
.btn {
  background: var(--brand2);
  color: #fff;
  text-align: center;
  border-radius: 1.6mm;
  padding: 1.3mm;
  font-weight: 700;
  margin-top: 1.4mm;
}
.btn.o {
  background: #fff;
  color: var(--brand2);
  border: 0.8pt solid var(--brand2);
}
.pill {
  display: inline-block;
  border: 0.6pt solid #98a2b3;
  border-radius: 3mm;
  padding: 0 1.4mm;
  margin-left: 1mm;
  font-size: 5.9pt;
}
.prog {
  height: 1.5mm;
  background: #e4e7ec;
  border-radius: 1mm;
  margin: 1.3mm 0;
  overflow: hidden;
}
.prog i {
  display: block;
  height: 100%;
  background: var(--brand2);
  border-radius: 1mm;
}
.ph-foot {
  position: absolute;
  bottom: 2.2mm;
  right: 2.5mm;
  left: 2.5mm;
  display: flex;
  justify-content: space-around;
  border-top: 0.6pt solid #d0d5dd;
  padding-top: 1.3mm;
  font-size: 5.9pt;
  color: #667085;
  background: #fff;
}
.circle {
  display: inline-block;
  width: 5.4mm;
  height: 5.4mm;
  border-radius: 50%;
  border: 0.8pt solid #98a2b3;
  text-align: center;
  line-height: 5.1mm;
  font-size: 5.4pt;
  margin: 0 0.25mm;
  background: #f2f4f7;
}
.circle.on {
  background: var(--brand2);
  color: #fff;
  border-color: var(--brand2);
}
.web {
  width: 100%;
  border: 1.2pt solid #344054;
  border-radius: 2mm;
  background: #fff;
  font-size: 7.9pt;
  text-align: right;
  overflow: hidden;
}
.web .top {
  background: #344054;
  color: #fff;
  padding: 1.6mm 3mm;
  display: flex;
  justify-content: space-between;
}
.web .body { display: flex; min-height: 66mm; }
.web .side {
  width: 38mm;
  background: #f2f4f7;
  border-left: 0.6pt solid #d0d5dd;
  padding: 2mm;
}
.web .side div { padding: 1.2mm 2mm; margin-bottom: 1mm; border-radius: 1mm; }
.web .side .on { background: var(--brand2); color: #fff; font-weight: 600; }
.web .main { flex: 1; padding: 2.5mm 3mm; }
.web table { font-size: 7.3pt; margin: 1.5mm 0 2mm; }
.web th { background: #475467; border-color: #475467; }

/* 3-Level Goal-Requirement Graph */
.graph {
  position: relative;
  width: 178mm;
  height: 196mm;
  margin: 0 auto;
  direction: ltr;
}
.graph svg { position: absolute; inset: 0; }
.gn {
  position: absolute;
  direction: rtl;
  text-align: center;
  border-radius: 2mm;
  font-size: 7.2pt;
  line-height: 1.32;
  padding: 0.9mm 1.4mm;
  display: flex;
  align-items: center;
  justify-content: center;
}
.gn.m {
  background: var(--brand);
  color: #fff;
  font-weight: 700;
  font-size: 8.8pt;
  line-height: 1.45;
  padding: 2mm;
}
.gn.g {
  background: #fff3d6;
  border: 0.9pt solid var(--accent);
  color: #3b2a00;
  font-size: 7.5pt;
}
.gn.r { background: #fff; border: 0.8pt solid; }
"""


def page(body: str) -> str:
    return (
        '<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8">'
        "<title>تحلیل و مستندسازی نیازمندی‌های نرم‌افزار آموزش زبان «زبان‌یار»</title>"
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=Vazirmatn:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
        f"<style>{CSS}</style></head><body>{body}</body></html>"
    )

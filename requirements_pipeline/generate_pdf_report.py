#!/usr/bin/env python3
"""
Generate the comprehensive Persian academic A4 PDF Report (`ZabanYar_Requirements_Report.pdf`)
from the modular 12-chapter report builder (`pdf_report/common.py`, `part_a.py`, `part_b.py`, `part_c.py`)
backed by the real 1,800-post `r/duolingo` dataset (`data/scoring_table.csv`).

Renders via headless Chromium (`playwright-cli`) with Google Fonts `Vazirmatn` + `IBM Plex Mono`,
full-bleed emerald cover, 3-level Goal-Requirement Graph, 33 FRs, 9 TCs, 13 NFRs,
weighted scoring + sensitivity analysis, 9 wireframes, traceability matrix, and risks.
"""

from __future__ import annotations

import functools
import http.server
import json
import shutil
import subprocess
import sys
import threading
from pathlib import Path

PIPELINE_DIR = Path(__file__).resolve().parent
ROOT = PIPELINE_DIR.parent
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from pdf_report.common import page  # noqa: E402
from pdf_report.part_a import cover, sec1, sec2, sec3, toc  # noqa: E402
from pdf_report.part_b import sec4, sec5, sec6, sec7  # noqa: E402
from pdf_report.part_c import sec8, sec9, sec10, sec11  # noqa: E402

OUT_DOCS_PDF = ROOT / "docs" / "ZabanYar_Requirements_Report.pdf"
OUT_PUBLIC_PDF = ROOT / "public" / "ZabanYar_Requirements_Report.pdf"


def build_html() -> str:
    body = "".join(
        [
            cover(),
            toc(),
            sec1(),
            sec2(),
            sec3(),
            sec4(),
            sec5(),
            sec6(),
            sec7(),
            sec8(),
            sec9(),
            sec10(),
            sec11(),
        ]
    )
    return page(body)


def main() -> int:
    html_doc = build_html()

    OUT_DOCS_PDF.parent.mkdir(parents=True, exist_ok=True)
    OUT_PUBLIC_PDF.parent.mkdir(parents=True, exist_ok=True)
    html_path = OUT_DOCS_PDF.with_suffix(".html")
    html_path.write_text(html_doc, encoding="utf-8")

    handler = functools.partial(
        http.server.SimpleHTTPRequestHandler,
        directory=str(OUT_DOCS_PDF.parent.resolve()),
    )
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    url = f"http://127.0.0.1:{port}/{html_path.name}"
    pdf_opts = {
        "path": str(OUT_DOCS_PDF.resolve()),
        "format": "A4",
        "printBackground": True,
        "preferCSSPageSize": True,
        "displayHeaderFooter": False,
    }
    pdf_code = (
        f"async page => {{ "
        f"await page.emulateMedia({{ media: 'print' }}); "
        f"await page.evaluate(() => document.fonts.ready); "
        f"await page.waitForTimeout(1000); "
        f"await page.pdf({json.dumps(pdf_opts)}); "
        f"}}"
    )
    try:
        subprocess.run(["playwright-cli", "-s=pdfgen", "open", url], check=True)
        subprocess.run(["playwright-cli", "-s=pdfgen", "run-code", pdf_code], check=True)
    finally:
        subprocess.run(["playwright-cli", "-s=pdfgen", "close"], check=False)
        server.shutdown()
        server.server_close()
        html_path.unlink(missing_ok=True)

    shutil.copy(OUT_DOCS_PDF, OUT_PUBLIC_PDF)
    print(f"Generated PDF ({OUT_DOCS_PDF.stat().st_size:,} bytes) -> {OUT_DOCS_PDF} & {OUT_PUBLIC_PDF}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Branded PDF report generator (fpdf2) converting Markdown reports + charts to PDF."""
from __future__ import annotations

from pathlib import Path
from typing import List

from fpdf import FPDF

from python.utils.config_loader import load_settings, resolve_path
from python.utils.logger import get_logger


def _sanitize_latin1(text: str) -> str:
    """Ensure text renders cleanly with fpdf2 built-in Helvetica font."""
    replacements = {
        "—": "--",
        "–": "-",
        "’": "'",
        "‘": "'",
        "“": '"',
        "”": '"',
        "×": "x",
        "≥": ">=",
        "≤": "<=",
        "→": "->",
        "•": "-",
        "…": "...",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("latin-1", errors="replace").decode("latin-1")


class CorporatePDF(FPDF):
    """Branded Fogo & Flame Kitchen PDF layout."""

    def __init__(self, doc_title: str) -> None:
        super().__init__()
        self.doc_title = _sanitize_latin1(doc_title)
        self.set_auto_page_break(auto=True, margin=16)

    def header(self) -> None:
        self.set_fill_color(15, 118, 110)  # Primary Teal #0F766E
        self.rect(0, 0, 210, 14, "F")
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(255, 255, 255)
        self.set_xy(10, 4)
        self.cell(0, 6, f"FOGO & FLAME KITCHEN BI  |  {self.doc_title}", align="L")
        self.ln(14)

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        self.cell(0, 8, f"Page {self.page_no()}  |  Synthetic Demonstration Data  |  Fogo & Flame Kitchen Sdn. Bhd.", align="C")


def markdown_to_pdf(md_path: Path, pdf_path: Path, title: str, chart_paths: List[Path] | None = None) -> Path:
    """Render a Markdown document + optional PNG charts into a styled PDF."""
    if not md_path.exists():
        raise FileNotFoundError(f"Markdown source not found: {md_path}")

    pdf = CorporatePDF(title)
    pdf.add_page()
    lines = md_path.read_text(encoding="utf-8").splitlines()

    for raw_line in lines:
        line = _sanitize_latin1(raw_line.rstrip())
        pdf.set_x(pdf.l_margin)
        w = pdf.epw
        if not line:
            pdf.ln(3)
            continue
        if line.startswith("# "):
            pdf.set_font("Helvetica", "B", 15)
            pdf.set_text_color(30, 41, 59)
            pdf.multi_cell(w, 7, line[2:].strip())
            pdf.ln(2)
        elif line.startswith("## "):
            pdf.set_font("Helvetica", "B", 12)
            pdf.set_text_color(15, 118, 110)
            pdf.multi_cell(w, 6, line[3:].strip())
            pdf.ln(1)
        elif line.startswith("### "):
            pdf.set_font("Helvetica", "B", 10.5)
            pdf.set_text_color(217, 72, 15)
            pdf.multi_cell(w, 5.5, line[4:].strip())
        elif line.startswith("|"):
            # Skip markdown separator rows
            stripped = line.replace("|", "").replace("-", "").replace(":", "").strip()
            if not stripped:
                continue
            pdf.set_font("Courier", "", 7.5)
            pdf.set_text_color(30, 41, 59)
            pdf.multi_cell(w, 4.2, line.replace("**", ""))
        elif line.startswith("- ") or line.startswith("* "):
            pdf.set_font("Helvetica", "", 9.5)
            pdf.set_text_color(30, 41, 59)
            pdf.multi_cell(w, 5, "  - " + line[2:].replace("**", "").replace("`", ""))
        elif line.startswith("---"):
            pdf.set_draw_color(226, 232, 240)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())
            pdf.ln(2)
        else:
            pdf.set_font("Helvetica", "", 9.5)
            pdf.set_text_color(30, 41, 59)
            pdf.multi_cell(w, 5, line.replace("**", "").replace("`", ""))

    if chart_paths:
        existing = [p for p in chart_paths if p.exists()]
        if existing:
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 13)
            pdf.set_text_color(15, 118, 110)
            pdf.cell(0, 8, "Executive Analytical Charts", ln=True)
            pdf.ln(3)
            for cp in existing:
                if pdf.get_y() > 180:
                    pdf.add_page()
                pdf.set_font("Helvetica", "B", 9)
                pdf.set_text_color(30, 41, 59)
                pdf.cell(0, 6, _sanitize_latin1(cp.stem.replace("_", " ").title()), ln=True)
                pdf.image(str(cp), w=180)
                pdf.ln(5)

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(pdf_path))
    return pdf_path


def generate_all_pdfs(run_id: str | None = None) -> dict:
    """Generate the 4 required PDF packs if their Markdown sources exist."""
    settings = load_settings()
    logger = get_logger("pdf_generator", run_id=run_id)
    reports_dir = resolve_path(settings["paths"]["outputs_reports_dir"])
    charts_dir = resolve_path(settings["paths"]["outputs_charts_dir"])
    portfolio_dir = resolve_path(settings["paths"]["docs_dir"]) / "portfolio"

    charts = [
        charts_dir / "forecast_backtest_model_comparison.png",
        charts_dir / "forecast_actual_vs_pred_casas.png",
        charts_dir / "forecast_fva_by_casa.png",
    ]
    targets = [
        (reports_dir / "reconciliation_report.md", reports_dir / "reconciliation_report.pdf", "Reconciliation & Governance Report", None),
        (reports_dir / "test_execution_report.md", reports_dir / "test_execution_report.pdf", "Automated Test Execution Report", None),
        (reports_dir / "final_project_summary.md", reports_dir / "final_project_summary.pdf", "Final Project Executive Summary", charts),
        (portfolio_dir / "portfolio_case_study.md", portfolio_dir / "portfolio_case_study.pdf", "Portfolio Case Study", charts),
    ]
    built = {}
    for md_p, pdf_p, title, ch in targets:
        if md_p.exists():
            markdown_to_pdf(md_p, pdf_p, title, ch)
            built[pdf_p.name] = str(pdf_p)
            logger.info("Generated PDF: %s", pdf_p)
    return built

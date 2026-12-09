from __future__ import annotations

import html
import re
import shutil
import subprocess
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parents[1]
DELIVERABLE = ROOT / "entregable"
GREEN = colors.HexColor("#07553f")
GREEN_DARK = colors.HexColor("#063d2e")
WOOD = colors.HexColor("#f2e7d8")
INK = colors.HexColor("#20252a")
MUTED = colors.HexColor("#5c6670")
LINE = colors.HexColor("#d9d0c6")


def inline_markup(value: str) -> str:
    value = html.escape(value, quote=False)
    value = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", value)
    value = re.sub(r"`(.+?)`", r"<font name='Courier'>\1</font>", value)
    return value


def parse_markdown(path: Path):
    lines = path.read_text(encoding="utf-8").splitlines()
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith("```"):
            code = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            if i < len(lines):
                i += 1
            blocks.append(("code", "\n".join(code)))
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                current = lines[i].strip()
                cells = [cell.strip() for cell in current.strip("|").split("|")]
                if not all(re.fullmatch(r"[-: ]+", cell or " ") for cell in cells):
                    rows.append(cells)
                i += 1
            blocks.append(("table", rows))
            continue
        match = re.match(r"^(#{1,3})\s+(.+)$", line)
        if match:
            blocks.append((f"h{len(match.group(1))}", match.group(2)))
            i += 1
            continue
        if re.match(r"^[-*]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            blocks.append(("bullets", items))
            continue
        if re.match(r"^\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            blocks.append(("numbered", items))
            continue
        paragraph = [line]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if not nxt or nxt.startswith("#") or nxt.startswith("|") or re.match(r"^[-*]\s+", nxt) or re.match(r"^\d+\.\s+", nxt):
                break
            paragraph.append(nxt)
            i += 1
        blocks.append(("p", " ".join(paragraph)))
    return blocks


def pdf_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="DocTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=22, leading=27, textColor=GREEN_DARK, alignment=TA_CENTER, spaceAfter=10))
    styles.add(ParagraphStyle(name="DocSub", parent=styles["Normal"], fontSize=10.5, leading=15, textColor=MUTED, alignment=TA_CENTER, spaceAfter=15))
    styles.add(ParagraphStyle(name="H1Brand", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=16, leading=20, textColor=GREEN_DARK, spaceBefore=10, spaceAfter=7))
    styles.add(ParagraphStyle(name="H2Brand", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=15, textColor=GREEN, spaceBefore=8, spaceAfter=5))
    styles.add(ParagraphStyle(name="H3Brand", parent=styles["Heading3"], fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=GREEN, spaceBefore=6, spaceAfter=4))
    styles.add(ParagraphStyle(name="BodyBrand", parent=styles["BodyText"], fontSize=9.2, leading=13.2, textColor=INK, spaceAfter=5))
    styles.add(ParagraphStyle(name="BulletBrand", parent=styles["BodyText"], fontSize=9.1, leading=13, leftIndent=14, firstLineIndent=-8, textColor=INK, spaceAfter=3))
    styles.add(ParagraphStyle(name="TableBrand", parent=styles["BodyText"], fontSize=7.8, leading=10, textColor=INK))
    return styles


def render_pdf(source: Path, output: Path, title: str):
    styles = pdf_styles()
    story = [Spacer(1, 0.1 * inch), Paragraph(inline_markup(title), styles["DocTitle"]), Paragraph("Occidental de Maderas & Derivados · versión 1.1.0 · 9 de diciembre de 2026", styles["DocSub"])]
    skipped_title = False
    for kind, value in parse_markdown(source):
        if kind == "h1":
            if not skipped_title and value.strip().lower() == title.strip().lower():
                skipped_title = True
                continue
            story.append(Paragraph(inline_markup(value), styles["H1Brand"]))
        elif kind == "h2":
            story.append(Paragraph(inline_markup(value), styles["H2Brand"]))
        elif kind == "h3":
            story.append(Paragraph(inline_markup(value), styles["H3Brand"]))
        elif kind == "p":
            story.append(Paragraph(inline_markup(value), styles["BodyBrand"]))
        elif kind == "bullets":
            for item in value:
                story.append(Paragraph("- " + inline_markup(item), styles["BulletBrand"]))
        elif kind == "numbered":
            for index, item in enumerate(value, 1):
                story.append(Paragraph(f"{index}. " + inline_markup(item), styles["BulletBrand"]))
        elif kind == "code":
            code_style = ParagraphStyle(name="CodeBrand", fontName="Courier", fontSize=7.7, leading=10, textColor=INK, backColor=colors.HexColor("#f4f1ed"), borderColor=LINE, borderWidth=0.5, borderPadding=6, leftIndent=8, rightIndent=8, spaceBefore=4, spaceAfter=7)
            story.append(Preformatted(value, code_style))
        elif kind == "table":
            table_rows = [[Paragraph(inline_markup(cell), styles["TableBrand"]) for cell in row] for row in value]
            if table_rows:
                columns = max(len(row) for row in table_rows)
                widths = [6.4 * inch / columns] * columns
                table = Table(table_rows, colWidths=widths, repeatRows=1)
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), GREEN),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("BOX", (0, 0), (-1, -1), 0.5, LINE),
                    ("INNERGRID", (0, 0), (-1, -1), 0.3, LINE),
                    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#fbf9f6")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]))
                story.extend([Spacer(1, 0.04 * inch), table, Spacer(1, 0.08 * inch)])

    def footer(canvas, doc):
        canvas.saveState()
        width, _ = letter
        canvas.setStrokeColor(LINE)
        canvas.line(0.55 * inch, 0.46 * inch, width - 0.55 * inch, 0.46 * inch)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(0.55 * inch, 0.27 * inch, "Occidental de Maderas & Derivados · Documento de entrega")
        canvas.drawRightString(width - 0.55 * inch, 0.27 * inch, f"Página {doc.page}")
        canvas.restoreState()

    output.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(output), pagesize=letter, rightMargin=0.55 * inch, leftMargin=0.55 * inch, topMargin=0.55 * inch, bottomMargin=0.62 * inch, title=title, author="Occidental de Maderas & Derivados")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def render_docx(source: Path, output: Path, title: str):
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Inches, Pt, RGBColor

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)
    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(10.5)
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title_para.add_run(title)
    run.bold = True
    run.font.size = Pt(20)
    run.font.color.rgb = RGBColor(6, 61, 46)
    sub = doc.add_paragraph("Occidental de Maderas & Derivados · versión 1.1.0 · 9 de diciembre de 2026")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.runs[0].font.color.rgb = RGBColor(92, 102, 112)
    skipped_title = False
    for kind, value in parse_markdown(source):
        if kind in {"h1", "h2", "h3"}:
            if not skipped_title and kind == "h1" and value.strip().lower() == title.strip().lower():
                skipped_title = True
                continue
            level = {"h1": 1, "h2": 2, "h3": 3}[kind]
            doc.add_heading(value, level=level)
        elif kind == "p":
            doc.add_paragraph(re.sub(r"\*\*([^*]+)\*\*", r"\1", value))
        elif kind == "bullets":
            for item in value:
                doc.add_paragraph(re.sub(r"\*\*([^*]+)\*\*", r"\1", item), style="List Bullet")
        elif kind == "numbered":
            for item in value:
                doc.add_paragraph(re.sub(r"\*\*([^*]+)\*\*", r"\1", item), style="List Number")
        elif kind == "code":
            paragraph = doc.add_paragraph()
            run = paragraph.add_run(value)
            run.font.name = "Courier New"
            run.font.size = Pt(8)
        elif kind == "table":
            if not value:
                continue
            table = doc.add_table(rows=len(value), cols=max(len(row) for row in value))
            table.style = "Table Grid"
            for row_index, row in enumerate(value):
                for col_index, cell in enumerate(row):
                    table.cell(row_index, col_index).text = re.sub(r"\*\*([^*]+)\*\*", r"\1", cell)
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)


def main():
    tech = DELIVERABLE / "03_manual_tecnico" / "Manual_Tecnico_Desarrollo_Occidental_de_Maderas_Derivados_v1.1.0.md"
    scope = DELIVERABLE / "04_alcance_y_condiciones" / "Alcance_y_condiciones_de_servicio_Occidental_de_Maderas_Derivados_v1.1.0.md"
    user_pdf = ROOT / "design" / "Manual_Usuario_Occidental_de_Maderas_Derivados.pdf"
    packaged_user_pdf = DELIVERABLE / "02_manual_usuario" / "Manual_Usuario_Occidental_de_Maderas_Derivados_v1.1.0.pdf"
    if user_pdf.exists():
        packaged_user_pdf.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(user_pdf, packaged_user_pdf)
    render_pdf(tech, DELIVERABLE / "03_manual_tecnico" / "Manual_Tecnico_Desarrollo_Occidental_de_Maderas_Derivados_v1.1.0.pdf", "Manual técnico de desarrollo")
    render_pdf(scope, DELIVERABLE / "04_alcance_y_condiciones" / "Alcance_y_condiciones_de_servicio_Occidental_de_Maderas_Derivados_v1.1.0.pdf", "Alcance entregado y condiciones de servicio")
    try:
        render_docx(scope, DELIVERABLE / "04_alcance_y_condiciones" / "Alcance_y_condiciones_de_servicio_Occidental_de_Maderas_Derivados_v1.1.0.docx", "Alcance entregado y condiciones de servicio")
    except ModuleNotFoundError as error:
        if error.name != "docx":
            raise
        print("DOCX no regenerado: falta python-docx; los PDF sí fueron actualizados.")

    acceptance_script = ROOT / "scripts" / "build_acceptance_act.py"
    result = subprocess.run([sys.executable, str(acceptance_script)], cwd=ROOT)
    if result.returncode:
        raise SystemExit(result.returncode)

    installer_candidates = [
        ROOT / "dist-installer" / "Control_Impresion_Occidental_de_Maderas_Derivados_Setup.exe",
        ROOT / "dist-installer" / "Control_Impresion_Occidental_de_Maderas_Derivados_Setup_v1.1.0.exe",
    ]
    installer = next((path for path in installer_candidates if path.exists()), None)
    if installer:
        destination = DELIVERABLE / "01_instalador" / "Control_Impresion_Occidental_de_Maderas_Derivados_Setup_v1.1.0.exe"
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(installer, destination)
    reference = DELIVERABLE / "05_referencia"
    reference.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "README.md", reference / "README_PROYECTO.md")
    shutil.copy2(ROOT / "docs" / "bases-del-proyecto.md", reference / "bases-del-proyecto.md")
    print(f"Entrega generada en: {DELIVERABLE}")


if __name__ == "__main__":
    main()

from pathlib import Path
from xml.sax.saxutils import escape

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "entregable" / "04_alcance_y_condiciones"
DOCX_OUTPUT = OUTPUT_DIR / "Acta_de_entrega_y_aceptacion_Occidental_de_Maderas_Derivados_v1.1.0.docx"
PDF_OUTPUT = OUTPUT_DIR / "Acta_de_entrega_y_aceptacion_Occidental_de_Maderas_Derivados_v1.1.0.pdf"
CLIENT = "Occidental de Maderas & Derivados"
PROVIDER = "Corporación Tectronic"
VERSION = "1.1.0"
DATE = "11 de diciembre de 2026"

GREEN = "063D2E"
GRAY = "E7E7E7"
LIGHT = "F7F7F7"
INK = "1F1F1F"


SCOPE_ROWS = [
    ("Aplicación de escritorio", "Aplicación Windows 10/11 de 64 bits y Windows Server 2022 con Desktop Experience para operar el catálogo y preparar impresiones."),
    ("Catálogo o base de datos", "Importación Excel/CSV, búsqueda, filtros, columnas, paginación, selección, edición y eliminación."),
    ("Impresión por lote", "Selección de productos, copias, pedimento por lote o producto, folio y fecha automáticos."),
    ("Impresión manual", "Captura de los campos requeridos por el diseño configurado y acción directa Imprimir."),
    ("Vista previa e historial", "Vista previa de cada etiqueta del lote, historial de trabajos y reimpresión."),
    ("Diseños de etiqueta", "Carga y edición de ZPL, TSPL, PRN y TXT; variables copiables individualmente o con Copiar todas."),
    ("Impresoras", "Selección de una impresora USB instalada como cola de Windows y validación de su disponibilidad."),
    ("Persistencia y soporte", "SQLite local, foreign keys, migraciones versionadas, respaldos automáticos protegidos, logs estructurados y ayuda integrada."),
    ("Entrega documental", "Manual de usuario, manual técnico, alcance y condiciones de servicio, acta de aceptación e instalador Windows."),
]


CHECKS = [
    "El instalador se ejecuta en un equipo Windows compatible.",
    "La aplicación abre y permite navegar entre Impresión, Base de datos, Diseños, Historial, Configuración y Ayuda.",
    "Se puede importar o seleccionar un catálogo Excel/CSV y buscar productos con filtros.",
    "Se pueden seleccionar productos y revisar la tabla de datos para impresión.",
    "La vista previa muestra la etiqueta y permite recorrer las etiquetas seleccionadas.",
    "La impresión manual muestra los campos requeridos por el diseño y permite imprimir.",
    "La impresión por lote permite configurar copias y pedimento y enviar el trabajo.",
    "La impresión se realiza mediante la cola USB instalada en Windows; se valida que la impresora esté conectada y disponible.",
    "El historial permite consultar trabajos y solicitar una reimpresión.",
    "El cliente recibe y puede consultar los manuales, la ayuda y este documento.",
]


def set_cell_shading(cell, fill):
    properties = cell._tc.get_or_add_tcPr()
    shading = properties.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        properties.append(shading)
    shading.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=90, start=100, bottom=90, end=100):
    properties = cell._tc.get_or_add_tcPr()
    margins = properties.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        properties.append(margins)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = margins.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_text(cell, text, *, bold=False, color=INK, size=10):
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_after = Pt(0)
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_margins(cell)


def style_table(table, header=True):
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for row_index, row in enumerate(table.rows):
        for cell in row.cells:
            set_cell_shading(cell, GRAY if header and row_index == 0 else (LIGHT if row_index % 2 == 0 else "FFFFFF"))
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(0)
                paragraph.paragraph_format.line_spacing = 1.0


def add_page_field(paragraph):
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def configure_docx(document):
    section = document.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    for style_name in ("Normal", "Body Text", "Title", "Heading 1", "Heading 2"):
        style = document.styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal = document.styles["Normal"]
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1
    title = document.styles["Title"]
    title.font.size = Pt(19)
    title.font.bold = True
    title.font.color.rgb = RGBColor.from_string(INK)
    title.paragraph_format.space_after = Pt(8)
    for name, size in (("Heading 1", 15), ("Heading 2", 12)):
        style = document.styles[name]
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(INK)
        style.paragraph_format.space_before = Pt(10)
        style.paragraph_format.space_after = Pt(5)
    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.LEFT
    footer.paragraph_format.space_before = Pt(0)
    footer.paragraph_format.space_after = Pt(0)
    run = footer.add_run(f"Acta de entrega y aceptación | Versión {VERSION}")
    run.font.name = "Times New Roman"
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor.from_string("666666")
    tab = OxmlElement("w:ptab")
    for attribute, value in (("alignment", "right"), ("relativeTo", "margin"), ("leader", "none")):
        tab.set(qn(f"w:{attribute}"), value)
    footer.add_run()._r.append(tab)
    page = footer.add_run("Página ")
    page.font.name = "Times New Roman"
    page.font.size = Pt(9)
    add_page_field(footer)


def add_bullet(document, text):
    paragraph = document.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.space_after = Pt(3)
    paragraph.add_run(text)


def build_docx():
    document = Document()
    configure_docx(document)

    title = document.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run("Acta de entrega y aceptación del software")
    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(14)
    run = subtitle.add_run("Control de impresión de etiquetas")
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(13)

    identification = document.add_table(rows=4, cols=2)
    identification.autofit = False
    identification.columns[0].width = Inches(1.7)
    identification.columns[1].width = Inches(5.6)
    values = [
        ("Cliente", CLIENT),
        ("Proveedor", PROVIDER),
        ("Versión entregada", VERSION),
        ("Fecha del documento", DATE),
    ]
    for row, (label, value) in zip(identification.rows, values):
        set_cell_text(row.cells[0], label, bold=True)
        set_cell_text(row.cells[1], value)
    style_table(identification, header=False)

    document.add_heading("1. Objeto del acta", level=1)
    document.add_paragraph(
        "Por medio de este documento, el Proveedor deja constancia de la entrega de la versión "
        f"{VERSION} del software de control de impresión de etiquetas para el Cliente. El Cliente "
        "podrá revisar el funcionamiento descrito, registrar observaciones y firmar la aceptación de la entrega. "
        "Este documento identifica lo solicitado y lo entregado; no sustituye el documento de alcance y condiciones de servicio."
    )

    document.add_heading("2. Necesidad y solicitud del Cliente", level=1)
    document.add_paragraph(
        "Se solicitó una aplicación de escritorio para Windows que permitiera administrar un catálogo de productos de madera, "
        "seleccionar registros, preparar etiquetas, visualizar el resultado y enviar impresiones manuales o por lote. También se "
        "solicitó administrar diseños de etiqueta, consultar el historial, configurar la impresora y contar con documentación y ayuda "
        "para la operación y el mantenimiento."
    )

    document.add_heading("3. Alcance solicitado y entregado", level=1)
    table = document.add_table(rows=1, cols=2)
    table.autofit = False
    table.columns[0].width = Inches(1.8)
    table.columns[1].width = Inches(5.5)
    set_cell_text(table.rows[0].cells[0], "Componente", bold=True)
    set_cell_text(table.rows[0].cells[1], "Resultado entregado", bold=True)
    for component, result in SCOPE_ROWS:
        cells = table.add_row().cells
        set_cell_text(cells[0], component, bold=True)
        set_cell_text(cells[1], result)
    style_table(table)

    document.add_heading("4. Condiciones de la entrega", level=1)
    for text in (
        "La versión entregada es para Windows 10/11 de 64 bits y Windows Server 2022 con Desktop Experience; utiliza una base SQLite local por perfil de Windows.",
        "La aplicación imprime únicamente mediante una impresora USB instalada como cola de Windows. La prueba de aceptación debe confirmar que la cola esté disponible y que el equipo pueda enviar una etiqueta.",
        "La aplicación se entrega sin firma digital y sin actualización automática integrada. Las futuras versiones se distribuirán mediante un nuevo instalador.",
        "La impresión física, la lectura del QR, el controlador, los consumibles y el comportamiento de la impresora deben validarse en el equipo del Cliente.",
        "Las nuevas funcionalidades, integraciones, reportes, flujos, hardware no contemplado o cambios estructurales se cotizan y autorizan por separado. Los detalles menores y correcciones que no cambien el comportamiento acordado se atienden conforme al alcance y condiciones de servicio.",
    ):
        add_bullet(document, text)

    document.add_heading("5. Lista de validación del Cliente", level=1)
    validation = document.add_table(rows=1, cols=3)
    validation.autofit = False
    validation.columns[0].width = Inches(0.55)
    validation.columns[1].width = Inches(5.55)
    validation.columns[2].width = Inches(1.2)
    for cell, text in zip(validation.rows[0].cells, ("", "Punto de validación", "Resultado")):
        set_cell_text(cell, text, bold=True)
    for item in CHECKS:
        cells = validation.add_row().cells
        set_cell_text(cells[0], "[ ]", size=11)
        set_cell_text(cells[1], item)
        set_cell_text(cells[2], "________")
    style_table(validation)

    document.add_heading("6. Observaciones del Cliente", level=1)
    document.add_paragraph("Escriba aquí cualquier observación, pendiente o evidencia adicional de la validación:")
    observations = document.add_table(rows=4, cols=1)
    observations.autofit = False
    observations.columns[0].width = Inches(7.3)
    for row in observations.rows:
        set_cell_text(row.cells[0], " ", size=11)
    style_table(observations, header=False)

    document.add_heading("7. Declaración de aceptación", level=1)
    document.add_paragraph(
        "Con su firma, las partes manifiestan que revisaron la descripción anterior, que el Cliente recibió la versión indicada y "
        "que conoce las condiciones, exclusiones y responsabilidades de validación. La aceptación podrá quedar condicionada a las "
        "observaciones escritas en este documento; cualquier cambio posterior que agregue funcionalidad seguirá el proceso de análisis, "
        "estimación y autorización correspondiente."
    )

    document.add_page_break()
    document.add_heading("8. Firmas", level=1)
    signatures = document.add_table(rows=1, cols=2)
    signatures.autofit = False
    signatures.columns[0].width = Inches(3.55)
    signatures.columns[1].width = Inches(3.55)
    left, right = signatures.rows[0].cells
    for cell, heading, role in (
        (left, "Por el Cliente", CLIENT),
        (right, "Por el Proveedor", PROVIDER),
    ):
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(heading)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)
        for line in ("\n\n\n______________________________", f"Nombre y cargo: __________________", "Fecha: _________________________"):
            r = p.add_run(line)
            r.font.name = "Times New Roman"
            r.font.size = Pt(10)
        p.add_run(f"\n{role}")
    style_table(signatures, header=False)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    document.save(DOCX_OUTPUT)


def pdf_paragraph(text, style):
    return Paragraph(escape(text).replace("\n", "<br/>") , style)


def build_pdf():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ActTitle", parent=styles["Title"], fontName="Times-Bold", fontSize=18, leading=22, textColor=colors.HexColor("#000000"), alignment=TA_CENTER, spaceAfter=8))
    styles.add(ParagraphStyle(name="ActSub", parent=styles["Normal"], fontName="Times-Roman", fontSize=11, leading=14, textColor=colors.HexColor("#000000"), alignment=TA_CENTER, spaceAfter=12))
    styles.add(ParagraphStyle(name="ActH1", parent=styles["Heading1"], fontName="Times-Bold", fontSize=14, leading=17, textColor=colors.HexColor("#000000"), spaceBefore=10, spaceAfter=5))
    styles.add(ParagraphStyle(name="ActBody", parent=styles["BodyText"], fontName="Times-Roman", fontSize=10.5, leading=14, textColor=colors.HexColor("#000000"), spaceAfter=6))
    styles.add(ParagraphStyle(name="ActCell", parent=styles["BodyText"], fontName="Times-Roman", fontSize=9, leading=11, textColor=colors.HexColor("#000000"), spaceAfter=0))
    styles.add(ParagraphStyle(name="ActCellBold", parent=styles["BodyText"], fontName="Times-Bold", fontSize=9, leading=11, textColor=colors.HexColor("#000000"), spaceAfter=0))

    def P(text, style="ActBody"):
        return Paragraph(escape(text), styles[style])

    def table(data, widths, header=True):
        converted = []
        for row_index, row in enumerate(data):
            converted.append([Paragraph(escape(str(value)), styles["ActCellBold" if header and row_index == 0 else "ActCell"]) for value in row])
        result = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="CENTER")
        result.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#BDBDBD")),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E7E7E7") if header else colors.white),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F7F7F7")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        return result

    story = [Spacer(1, 0.1 * inch), P("Acta de entrega y aceptación del software", "ActTitle"), P("Control de impresión de etiquetas", "ActSub")]
    story.append(table([
        ("Cliente", CLIENT),
        ("Proveedor", PROVIDER),
        ("Versión entregada", VERSION),
        ("Fecha del documento", DATE),
    ], [1.6 * inch, 5.4 * inch], header=False))
    story += [Spacer(1, 0.1 * inch), P("1. Objeto del acta", "ActH1"), P("Por medio de este documento, el Proveedor deja constancia de la entrega de la versión " + VERSION + " del software de control de impresión de etiquetas para el Cliente. El Cliente podrá revisar el funcionamiento descrito, registrar observaciones y firmar la aceptación de la entrega. Este documento identifica lo solicitado y lo entregado; no sustituye el documento de alcance y condiciones de servicio.")]
    story += [P("2. Necesidad y solicitud del Cliente", "ActH1"), P("Se solicitó una aplicación de escritorio para Windows que permitiera administrar un catálogo de productos de madera, seleccionar registros, preparar etiquetas, visualizar el resultado y enviar impresiones manuales o por lote. También se solicitó administrar diseños de etiqueta, consultar el historial, configurar la impresora y contar con documentación y ayuda para la operación y el mantenimiento.")]
    story += [P("3. Alcance solicitado y entregado", "ActH1"), table([("Componente", "Resultado entregado")] + SCOPE_ROWS, [1.8 * inch, 5.2 * inch])]
    story += [P("4. Condiciones de la entrega", "ActH1")]
    for item in (
        "La versión entregada es para Windows 10/11 de 64 bits y Windows Server 2022 con Desktop Experience; utiliza una base SQLite local por perfil de Windows.",
        "La aplicación imprime únicamente mediante una impresora USB instalada como cola de Windows. La prueba de aceptación debe confirmar que la cola esté disponible y que el equipo pueda enviar una etiqueta.",
        "La aplicación se entrega sin firma digital y sin actualización automática integrada. Las futuras versiones se distribuirán mediante un nuevo instalador.",
        "La impresión física, la lectura del QR, el controlador, los consumibles y el comportamiento de la impresora deben validarse en el equipo del Cliente.",
        "Las nuevas funcionalidades, integraciones, reportes, flujos, hardware no contemplado o cambios estructurales se cotizan y autorizan por separado.",
    ):
        story.append(P("- " + item))
    story.append(P("5. Lista de validación del Cliente", "ActH1"))
    story.append(table([("", "Punto de validación", "Resultado")] + [("[ ]", item, "________") for item in CHECKS], [0.45 * inch, 5.35 * inch, 1.2 * inch]))
    story += [P("6. Observaciones del Cliente", "ActH1"), P("Escriba aquí cualquier observación, pendiente o evidencia adicional de la validación:"), Table([[" "] for _ in range(4)], colWidths=[7 * inch], rowHeights=[0.32 * inch] * 4, style=TableStyle([("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#BDBDBD")), ("INNERGRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D9D9D9"))]))]
    story += [P("7. Declaración de aceptación", "ActH1"), P("Con su firma, las partes manifiestan que revisaron la descripción anterior, que el Cliente recibió la versión indicada y que conoce las condiciones, exclusiones y responsabilidades de validación. La aceptación podrá quedar condicionada a las observaciones escritas en este documento; cualquier cambio posterior que agregue funcionalidad seguirá el proceso de análisis, estimación y autorización correspondiente."), PageBreak()]
    signature = Table([[P("Por el Cliente", "ActCellBold"), P("Por el Proveedor", "ActCellBold")], [P("\n\n\n______________________________\nNombre y cargo: __________________\nFecha: _________________________\n" + CLIENT, "ActCell"), P("\n\n\n______________________________\nNombre y cargo: __________________\nFecha: _________________________\n" + PROVIDER, "ActCell")]], colWidths=[3.5 * inch, 3.5 * inch], rowHeights=[0.35 * inch, 1.65 * inch], hAlign="CENTER")
    signature.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.45, colors.HexColor("#BDBDBD")), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E7E7E7")), ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8)]))
    story.append(KeepTogether([P("8. Firmas", "ActH1"), signature]))

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Times-Roman", 8)
        canvas.setFillColor(colors.HexColor("#666666"))
        canvas.drawString(0.75 * inch, 0.42 * inch, f"Acta de entrega y aceptación | Versión {VERSION}")
        canvas.drawRightString(7.75 * inch, 0.42 * inch, f"Página {doc.page}")
        canvas.restoreState()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pdf = SimpleDocTemplate(str(PDF_OUTPUT), pagesize=letter, rightMargin=0.75 * inch, leftMargin=0.75 * inch, topMargin=0.65 * inch, bottomMargin=0.65 * inch, title="Acta de entrega y aceptación", author=PROVIDER)
    pdf.build(story, onFirstPage=footer, onLaterPages=footer)


def main():
    build_docx()
    build_pdf()
    print(DOCX_OUTPUT)
    print(PDF_OUTPUT)


if __name__ == "__main__":
    main()

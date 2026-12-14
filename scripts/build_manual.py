from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = [
    ROOT / "design" / "Manual_Usuario_Occidental_de_Maderas_Derivados.pdf",
    ROOT / "occidental" / "resources" / "Manual_Usuario_Occidental_de_Maderas_Derivados.pdf",
]
LOGO = ROOT / "occidental" / "resources" / "tapatia-madererias.png"

GREEN = colors.HexColor("#07553f")
GREEN_DARK = colors.HexColor("#063d2e")
WOOD = colors.HexColor("#f2e7d8")
INK = colors.HexColor("#20252a")
MUTED = colors.HexColor("#5c6670")
LINE = colors.HexColor("#d9d0c6")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=25, leading=30, textColor=GREEN_DARK, alignment=TA_CENTER, spaceAfter=10))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontSize=12, leading=17, textColor=MUTED, alignment=TA_CENTER, spaceAfter=16))
styles.add(ParagraphStyle(name="H1Brand", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=17, leading=22, textColor=GREEN_DARK, spaceBefore=6, spaceAfter=8))
styles.add(ParagraphStyle(name="H2Brand", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=GREEN, spaceBefore=8, spaceAfter=5))
styles.add(ParagraphStyle(name="BodyBrand", parent=styles["BodyText"], fontSize=9.5, leading=14, textColor=INK, spaceAfter=6))
styles.add(ParagraphStyle(name="SmallBrand", parent=styles["BodyText"], fontSize=8.5, leading=12, textColor=MUTED, spaceAfter=4))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontSize=9, leading=13, textColor=GREEN_DARK, backColor=WOOD, borderColor=LINE, borderWidth=0.6, borderPadding=8, spaceBefore=5, spaceAfter=9))
styles.add(ParagraphStyle(name="TableText", parent=styles["BodyText"], fontSize=8.5, leading=11, textColor=INK))


def P(text, style="BodyBrand"):
    return Paragraph(text, styles[style])


def bullet(text):
    return P(f"• {text}")


def footer(canvas, doc):
    canvas.saveState()
    width, _ = letter
    canvas.setStrokeColor(LINE)
    canvas.line(0.55 * inch, 0.46 * inch, width - 0.55 * inch, 0.46 * inch)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(0.55 * inch, 0.27 * inch, "Occidental de Maderas & Derivados · Manual de usuario")
    canvas.drawRightString(width - 0.55 * inch, 0.27 * inch, f"Página {doc.page}")
    canvas.restoreState()


def section(title, intro, items):
    flow = [P(title, "H1Brand"), P(intro)]
    flow.extend(bullet(item) for item in items)
    return flow


story = []
story.append(Spacer(1, 0.35 * inch))
if LOGO.exists():
    logo = Image(str(LOGO), width=1.5 * inch, height=1.5 * inch)
    logo.hAlign = "CENTER"
    story.append(logo)
story.append(Spacer(1, 0.16 * inch))
story.append(P("Control de impresión", "CoverTitle"))
story.append(P("Manual de usuario · versión 1.1.0", "CoverSub"))
story.append(P("Aplicación de escritorio para seleccionar productos, preparar etiquetas, visualizar cada registro y enviar lotes a la impresora.", "CoverSub"))
story.append(Spacer(1, 0.25 * inch))
story.append(P("Novedades de esta versión", "H1Brand"))
story.append(P("La aplicación inicia con un paquete instalado en carpeta para reducir la espera del primer arranque. La vista de impresión conserva la última selección válida, ofrece navegación individual de etiquetas y mantiene separados los flujos de catálogo, impresión e historial.", "Callout"))
story.append(Table([[P("Versión", "TableText"), P("1.1.0", "TableText")], [P("Empresa", "TableText"), P("Occidental de Maderas & Derivados", "TableText")], [P("Plataforma", "TableText"), P("Windows 10/11 · 64 bits · Windows Server 2022 Desktop Experience", "TableText")]], colWidths=[1.3 * inch, 4.9 * inch], style=TableStyle([("BACKGROUND", (0, 0), (0, -1), WOOD), ("BOX", (0, 0), (-1, -1), 0.6, LINE), ("INNERGRID", (0, 0), (-1, -1), 0.3, LINE), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)])))
story.append(PageBreak())

story.extend(section("1. Flujo de trabajo", "El flujo recomendado es seleccionar productos, revisar la etiqueta, preparar los datos y finalmente imprimir.", [
    "Abra Impresión desde la barra principal. Si todavía no hay una selección, la tabla permanece vacía; si existe una selección guardada, se restaura al volver a la vista.",
    "Use Seleccionar desde el catálogo para regresar a Catálogo y marcar productos. La selección se conserva al cambiar de sección.",
    "Regrese a Impresión, revise la tabla Datos para impresión y pulse Imprimir cuando la selección sea correcta.",
    "El botón de tres puntos contiene acciones secundarias, incluido el acceso a la captura manual.",
]))
story.extend(section("2. Catálogo", "Catálogo es el lugar para localizar y seleccionar los productos que participarán en una impresión.", [
    "Buscar en permite localizar rápidamente por código, descripción, dimensiones u otro campo disponible.",
    "Filtros se muestra con el mismo estilo visual que Columnas e Importar Excel o CSV; úselo para acotar los resultados.",
    "Seleccione filas con las casillas. El contador indica cuántos productos están listos para imprimir.",
    "Seleccionar todo el catálogo incluye los productos de todas las páginas. Cuando todo está seleccionado, el mismo botón cambia a Borrar selección.",
    "Imprimir lote y Borrar seleccionados se encuentran en el contenedor del contador para mantener las acciones principales visibles.",
]))
story.append(PageBreak())

story.extend(section("3. Preparar impresión", "La preparación se concentra en los datos de la tabla; la vista previa de la etiqueta se revisa en Impresión.", [
    "La tabla muestra únicamente los registros seleccionados y conserva la última carga o selección válida.",
    "El checkbox de cada fila activa o desactiva el registro para imprimir. El cambio debe verse de inmediato en el contador y en la vista previa.",
    "Los datos automáticos, como folio y fecha, se generan al imprimir y no necesitan captura manual en cada producto.",
    "No se incluye la columna Pedimento en la tabla de datos para impresión.",
]))
story.extend(section("4. Vista previa e impresión", "La vista previa permite comprobar el resultado antes de enviar el lote a la impresora.", [
    "La etiqueta se muestra en el panel izquierdo de Impresión; la tabla de datos permanece en el panel derecho.",
    "Cuando hay varias etiquetas seleccionadas, use los botones circulares de anterior y siguiente para verlas una por una.",
    "El botón Imprimir envía los registros activos del lote. Si se desactiva una fila, esa etiqueta ya no participa.",
    "Revise impresora, formato y copias por registro antes de confirmar el trabajo.",
    "Desde el menú de tres puntos puede abrir Imprimir manual. El formulario se adapta al diseño configurado y muestra solo las variables que utiliza; folio y fecha de entrada se generan automáticamente.",
]))
story.append(P("Consejo: si la vista previa no corresponde al registro esperado, vuelva a seleccionar la fila en la tabla y verifique el contador antes de imprimir.", "Callout"))
story.append(PageBreak())

story.extend(section("5. Historial y configuración", "Estas secciones permiten comprobar trabajos anteriores y adaptar la aplicación al equipo.", [
    "Historial muestra las impresiones realizadas y permite reimprimir un trabajo sin volver a capturar todos sus datos.",
    "Configuración concentra impresora, formato, rutas y preferencias disponibles para el equipo. USB es la opción predeterminada y usa una cola instalada en Windows.",
    "La impresión se realiza únicamente mediante una impresora USB instalada como cola de Windows. Selecciona la cola detectada y guarda la configuración.",
    "Si una impresora no aparece, confirme que esté instalada en Windows y que el controlador corresponda al modelo.",
]))
story.extend(section("6. Diseños y variables", "La sección Diseños permite administrar plantillas ZPL y TSPL.", [
    "Nuevo diseño acepta archivos .zpl, .tspl, .prn y .txt. Los archivos .prn se interpretan como TSPL y deben contener un único comando PRINT.",
    "Después de cargar una plantilla puedes editarla desde la misma ventana. Pulsa una variable para copiar el token completo, por ejemplo {{sku}}, o usa Copiar todas.",
]))
story.extend(section("7. Inicio y solución de problemas", "La versión instalada utiliza un paquete en carpeta. Esto evita desempaquetar cientos de megabytes cada vez que se ejecuta.", [
    "El primer inicio después de instalar puede tardar un poco más mientras Windows registra componentes; los siguientes deben ser más ágiles.",
    "Si la aplicación no abre, cierre otra instancia desde el Administrador de tareas y vuelva a iniciar desde el acceso directo creado por el instalador.",
    "Si aparece un error de permisos en logs, use una ruta de datos dentro de AppData del usuario y no dentro de Program Files.",
    "Si la interfaz no carga, conserve el texto completo del error y la fecha/hora para soporte.",
]))
story.append(P("Soporte: soporte@tectronic.mx", "Callout"))

doc = SimpleDocTemplate(str(OUTPUTS[0]), pagesize=letter, rightMargin=0.55 * inch, leftMargin=0.55 * inch, topMargin=0.55 * inch, bottomMargin=0.62 * inch, title="Manual de usuario · Occidental de Maderas & Derivados", author="Occidental de Maderas & Derivados")
OUTPUTS[0].parent.mkdir(parents=True, exist_ok=True)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
for output in OUTPUTS[1:]:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(OUTPUTS[0].read_bytes())
print(OUTPUTS[0])

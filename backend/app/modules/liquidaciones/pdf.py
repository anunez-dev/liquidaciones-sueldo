from decimal import Decimal

from fpdf import FPDF
from fpdf.fonts import FontFace

from app.modules.indicadores.schemas.previred import PreviredSchema
from app.modules.liquidaciones.schemas import Liquidacion, LiquidacionRequest

MESES = (
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
)
ACENTO = (15, 94, 156)
SUAVE = (91, 102, 118)
BORDE = (223, 227, 232)
FONDO = (245, 247, 250)

ETIQUETA = FontFace(color=SUAVE)
SECCION = FontFace(emphasis="BOLD", color=ACENTO, size_pt=8)
TOTAL = FontFace(emphasis="BOLD")
LIQUIDO = FontFace(emphasis="BOLD", color=(255, 255, 255), fill_color=ACENTO, size_pt=11)


def clp(monto: int) -> str:
    return f"$ {monto:,}".replace(",", ".")


def decimal_cl(valor: Decimal) -> str:
    return f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))


def texto(valor: str) -> str:
    """Reemplaza los caracteres que la fuente estándar del PDF no soporta."""
    return valor.encode("latin-1", "replace").decode("latin-1")


def generar_pdf(
    datos: LiquidacionRequest, liquidacion: Liquidacion, previred: PreviredSchema
) -> bytes:
    anio, mes = datos.periodo.split("-")

    pdf = FPDF(format="letter")
    pdf.set_margin(18)
    pdf.add_page()
    pdf.set_title("Liquidación de sueldo")
    mitad = pdf.epw / 2

    # Encabezado: empresa a la izquierda, documento y período a la derecha.
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(mitad, 7, texto(datos.empresa_nombre))
    pdf.set_text_color(*ACENTO)
    pdf.cell(mitad, 7, "LIQUIDACIÓN DE SUELDO", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=9)
    pdf.set_text_color(*SUAVE)
    pdf.cell(mitad, 5, f"RUT {datos.empresa_rut}")
    pdf.cell(mitad, 5, f"{MESES[int(mes) - 1]} {anio}", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0)
    pdf.set_draw_color(*ACENTO)
    pdf.set_line_width(0.6)
    pdf.line(pdf.l_margin, pdf.y + 3, pdf.l_margin + pdf.epw, pdf.y + 3)
    pdf.ln(8)

    antecedentes = [
        ("Trabajador", datos.trabajador_nombre, "RUT", datos.trabajador_rut),
        ("Cargo", datos.cargo, "Fecha de ingreso", datos.fecha_ingreso.strftime("%d-%m-%Y")),
        ("Contrato", datos.contrato.replace("_", " ").capitalize(), "Días trabajados", str(datos.dias_trabajados)),
    ]
    with pdf.table(
        col_widths=(17, 43, 20, 20),
        first_row_as_headings=False,
        borders_layout="NONE",
        cell_fill_color=FONDO,
        cell_fill_mode="ALL",
        line_height=5,
        padding=(1, 3),
    ) as tabla:
        for etiqueta_1, valor_1, etiqueta_2, valor_2 in antecedentes:
            fila = tabla.row()
            fila.cell(etiqueta_1, style=ETIQUETA)
            fila.cell(texto(valor_1))
            fila.cell(etiqueta_2, style=ETIQUETA)
            fila.cell(texto(valor_2))
    pdf.ln(6)

    pdf.set_draw_color(*BORDE)
    pdf.set_line_width(0.2)
    with pdf.table(
        col_widths=(75, 25),
        text_align=("LEFT", "RIGHT"),
        first_row_as_headings=False,
        borders_layout="HORIZONTAL_LINES",
        line_height=5,
        padding=(1, 3),
    ) as tabla:

        def seccion(titulo: str, items: list[tuple[str, int]]) -> None:
            tabla.row().cell(titulo, colspan=2, style=SECCION)
            for nombre, monto in items:
                if monto:
                    tabla.row((nombre, clp(monto)))

        seccion("HABERES IMPONIBLES", liquidacion.haberes_imponibles)
        tabla.row(("Total imponible", clp(liquidacion.total_imponible)), style=TOTAL)
        seccion("HABERES NO IMPONIBLES", liquidacion.haberes_no_imponibles)
        tabla.row(("Total haberes", clp(liquidacion.total_haberes)), style=TOTAL)
        seccion("DESCUENTOS LEGALES", liquidacion.descuentos_legales)
        seccion("OTROS DESCUENTOS", liquidacion.otros_descuentos)
        tabla.row(("Total descuentos", clp(liquidacion.total_descuentos)), style=TOTAL)
        tabla.row(("LÍQUIDO A PAGAR", clp(liquidacion.liquido)), style=LIQUIDO)
    pdf.ln(3)

    pdf.set_font(size=8)
    pdf.set_text_color(*SUAVE)
    pdf.set_x(pdf.l_margin + 3)
    pdf.cell(
        0, 5,
        f"Base tributable: {clp(liquidacion.base_tributable)}   ·   "
        f"UF: $ {decimal_cl(previred.get_uf())}   ·   UTM: {clp(int(previred.get_utm()))}",
        new_x="LMARGIN", new_y="NEXT",
    )
    pdf.ln(6)

    pdf.set_font(size=9)
    pdf.set_text_color(0)
    pdf.multi_cell(
        0, 5,
        "Certifico que he recibido de mi empleador, a mi entera satisfacción, el líquido a pagar "
        "indicado en esta liquidación, sin tener cargo ni cobro posterior que hacer por los "
        "conceptos comprendidos en ella.",
    )
    pdf.ln(22)

    pdf.set_draw_color(0)
    for x in (pdf.l_margin + 12, pdf.l_margin + mitad + 12):
        pdf.line(x, pdf.y, x + mitad - 24, pdf.y)
    pdf.ln(1.5)
    pdf.cell(mitad, 5, "Firma empleador", align="C")
    pdf.cell(mitad, 5, "Firma trabajador", align="C")

    return bytes(pdf.output())

from decimal import Decimal

from fpdf import FPDF
from fpdf.fonts import FontFace

from app.modules.indicadores.schemas.previred import PreviredSchema
from app.modules.liquidaciones.schemas import Liquidacion, LiquidacionRequest

MESES = (
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
)
NEGRITA = FontFace(emphasis="BOLD")
TITULO = FontFace(emphasis="BOLD", fill_color=(230, 230, 230))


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

    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 8, "LIQUIDACIÓN DE SUELDO", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    pdf.cell(0, 6, f"{MESES[int(mes) - 1]} {anio}", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    pdf.set_font("Helvetica", size=9)
    antecedentes = [
        ("Empresa", datos.empresa_nombre, "RUT", datos.empresa_rut),
        ("Trabajador", datos.trabajador_nombre, "RUT", datos.trabajador_rut),
        ("Cargo", datos.cargo, "Fecha de ingreso", datos.fecha_ingreso.strftime("%d-%m-%Y")),
        ("Contrato", datos.contrato.replace("_", " ").capitalize(), "Días trabajados", str(datos.dias_trabajados)),
        ("Valor UF", f"$ {decimal_cl(previred.get_uf())}", "Valor UTM", clp(int(previred.get_utm()))),
    ]
    with pdf.table(col_widths=(16, 44, 20, 20), first_row_as_headings=False, line_height=6) as tabla:
        for etiqueta_1, valor_1, etiqueta_2, valor_2 in antecedentes:
            fila = tabla.row()
            fila.cell(etiqueta_1, style=NEGRITA)
            fila.cell(texto(valor_1))
            fila.cell(etiqueta_2, style=NEGRITA)
            fila.cell(texto(valor_2))
    pdf.ln(4)

    with pdf.table(
        col_widths=(75, 25), text_align=("LEFT", "RIGHT"), first_row_as_headings=False, line_height=6
    ) as tabla:

        def seccion(titulo: str, items: list[tuple[str, int]]) -> None:
            tabla.row().cell(titulo, colspan=2, style=TITULO)
            for nombre, monto in items:
                if monto:
                    tabla.row((nombre, clp(monto)))

        def total(nombre: str, monto: int, estilo: FontFace = NEGRITA) -> None:
            tabla.row((nombre, clp(monto)), style=estilo)

        seccion("HABERES IMPONIBLES", liquidacion.haberes_imponibles)
        total("Total imponible", liquidacion.total_imponible)
        seccion("HABERES NO IMPONIBLES", liquidacion.haberes_no_imponibles)
        total("Total haberes", liquidacion.total_haberes)
        seccion("DESCUENTOS LEGALES", liquidacion.descuentos_legales)
        tabla.row(("Base tributable (informativa)", clp(liquidacion.base_tributable)))
        seccion("OTROS DESCUENTOS", liquidacion.otros_descuentos)
        total("Total descuentos", liquidacion.total_descuentos)
        total("LÍQUIDO A PAGAR", liquidacion.liquido, TITULO)
    pdf.ln(5)

    pdf.multi_cell(
        0, 5,
        "Certifico que he recibido de mi empleador, a mi entera satisfacción, el líquido a pagar "
        "indicado en esta liquidación, sin tener cargo ni cobro posterior que hacer por los "
        "conceptos comprendidos en ella.",
    )
    pdf.ln(22)

    ancho = pdf.epw / 2
    pdf.cell(ancho, 5, "_" * 32, align="C")
    pdf.cell(ancho, 5, "_" * 32, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(ancho, 5, "Firma empleador", align="C")
    pdf.cell(ancho, 5, "Firma trabajador", align="C")

    return bytes(pdf.output())

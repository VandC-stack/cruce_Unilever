import warnings
warnings.filterwarnings(
    "ignore",
    message="Cell .* is marked as a date but the serial value .*"
)

from openpyxl import load_workbook, Workbook
from openpyxl.utils import column_index_from_string
from openpyxl.styles import Font, PatternFill, Alignment

# =========================
# CONFIGURACION
# =========================

CLIENTE_OBJETIVO = "UNILEVER MANUFACTURERA, S. De R.L. De C.V."

# Layout
CLIENT_COL = "E"
LAYOUT_INVOICE_COL = "I"   # Factura Layout (LLAVE)

# Plan de importacion
PLAN_INVOICE_COL = "O"     # Factura Plan (LLAVE)

# =========================
# UTILIDADES
# =========================

def col_idx(col):
    return column_index_from_string(col)

def normalize_text(value):
    if value is None:
        return ""
    return str(value).strip().upper()

def normalize_invoice(value):
    if value is None:
        return ""

    s = str(value).strip()
    s = s.replace("\n", "").replace("\r", "").replace(" ", "")

    # Convertir floats tipo 7095887182.0
    try:
        if "." in s:
            s = str(int(float(s)))
    except:
        pass

    if s == "" or s.lower() == "none":
        return ""

    # Solo numeros -> quitar ceros a la izquierda
    if s.isdigit():
        s = s.lstrip("0")
        return s if s else "0"

    return s.upper()

# =========================
# LOGICA PRINCIPAL
# =========================

def ejecutar_cruce(layout_path, plan_path, out_path):
    wb_layout = load_workbook(layout_path, data_only=True)
    wb_plan = load_workbook(plan_path, data_only=True)

    ws_layout = wb_layout.active
    ws_plan = wb_plan.active

    # =========================
    # INDEXAR PLAN POR FACTURA
    # =========================

    plan_map = {}

    for r in range(2, ws_plan.max_row + 1):
        raw_factura = ws_plan.cell(row=r, column=col_idx(PLAN_INVOICE_COL)).value
        norm = normalize_invoice(raw_factura)
        if not norm:
            continue

        if norm not in plan_map:
            plan_map[norm] = {
                # Datos existentes
                "F": ws_plan.cell(row=r, column=col_idx("L")).value,
                "H": ws_plan.cell(row=r, column=col_idx("M")).value,
                "N": ws_plan.cell(row=r, column=col_idx("E")).value,

                # NUEVOS DATOS
                "O": ws_plan.cell(row=r, column=col_idx("K")).value,
                "Q": ws_plan.cell(row=r, column=col_idx("N")).value,
            }

    # =========================
    # CREAR ARCHIVO SALIDA
    # =========================

    out_wb = Workbook()
    out_ws = out_wb.active
    out_ws.title = "CRUCE"

    # =========================
    # ENCABEZADOS ESTETICOS
    # =========================

    headers = {
        "B": "SOLICITUD",
        "C": "FECHA",
        "D": "USUARIO",
        "E": "ALMACEN",
        "F": "SKU",
        "H": "PRODUCTO PEDIMENTO",
        "I": "NO. FACTURA",
        "J": "NO. FACTURA",
        "N": "ORDEN DE COMPRA",
        "O": "PAIS DE ORIGEN",
        "Q": "PIEZAS",
    }

    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill("solid", fgColor="282828")
    header_align = Alignment(horizontal="center", vertical="center")

    for col, text in headers.items():
        cell = out_ws[f"{col}1"]
        cell.value = text
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align

    out_ws.row_dimensions[1].height = 28

    # =========================
    # LLENADO DE DATOS
    # =========================

    out_row = 2
    coincidencias = 0

    for r in range(2, ws_layout.max_row + 1):
        cliente = ws_layout.cell(row=r, column=col_idx(CLIENT_COL)).value
        if normalize_text(cliente) != normalize_text(CLIENTE_OBJETIVO):
            continue

        raw_inv = ws_layout.cell(row=r, column=col_idx(LAYOUT_INVOICE_COL)).value
        norm_inv = normalize_invoice(raw_inv)
        if not norm_inv or norm_inv not in plan_map:
            continue

        # ===== Layout -> Destino =====
        out_ws[f"B{out_row}"] = ws_layout.cell(row=r, column=col_idx("C")).value
        out_ws[f"C{out_row}"] = ws_layout.cell(row=r, column=col_idx("B")).value
        out_ws[f"D{out_row}"] = ws_layout.cell(row=r, column=col_idx("D")).value
        out_ws[f"E{out_row}"] = ws_layout.cell(row=r, column=col_idx("H")).value
        out_ws[f"I{out_row}"] = raw_inv
        out_ws[f"J{out_row}"] = ws_layout.cell(row=r, column=col_idx("F")).value

        # ===== Plan -> Destino =====
        for col, val in plan_map[norm_inv].items():
            out_ws[f"{col}{out_row}"] = val

        coincidencias += 1
        out_row += 1

    if coincidencias == 0:
        return 0

    out_wb.save(out_path)
    return coincidencias

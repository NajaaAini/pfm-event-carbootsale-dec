import streamlit as st
import pandas as pd
import io
import re
from datetime import datetime
from streamlit_gsheets import GSheetsConnection
from style import apply_style
from components import page_header, load_sheet_safe, get_active_event

st.set_page_config(page_title="Admin - Senarai Vendor", layout="wide")
apply_style()
page_header()

if not st.session_state.get("is_admin", False):
    st.error("Sila log masuk di sidebar kiri."); st.stop()

# ============================================================
# KONFIGURASI KOLUM
# ============================================================
COL_NAME = "Nama Perniagaan Syarikat"
COL_PHONE = "Nombor Telefon/Phone Number"
COL_TYPE = "Kategori Produk/Product Category"
COL_CAT = "F&B CATEGORY"
COL_PLATE = "Plate Number"

# --- Ambil event aktif ---
if "active_event" in st.session_state:
    active_event = st.session_state["active_event"]
    event_name = st.session_state.get("active_event_name", "Event 1")
else:
    active_event, event_name = get_active_event()
    st.session_state["active_event"] = active_event
    st.session_state["active_event_name"] = event_name

SHEET_URL = (
    active_event.get("sheet_url")
    or active_event.get("previous_sheet_url")
    or st.secrets.get("connections", {}).get("gsheets", {}).get("spreadsheet", "")
)

# ============================================================
# FUNGSI BANTUAN (Sama macam dalam admin_dashboard)
# ============================================================
def clean_plate(p):
    if p is None or pd.isna(p): return ""
    return "".join(e for e in str(p) if e.isalnum()).upper()

def format_phone_display(raw):
    if raw is None or pd.isna(raw): return "-"
    cleaned = str(raw).strip().lstrip("'")
    if cleaned.endswith(".0"): cleaned = cleaned[:-2]
    digits = "".join(filter(str.isdigit, cleaned))
    if digits.startswith("60"): digits = "0" + digits[2:]
    elif digits.startswith("1"): digits = "0" + digits
    if len(digits) == 11: return f"{digits[:3]}-{digits[3:7]} {digits[7:]}"
    elif len(digits) == 10: return f"{digits[:2]}-{digits[2:6]} {digits[6:]}"
    return digits

def _clean_bool(val):
    if pd.isna(val) or val is None: return False
    if isinstance(val, bool): return val
    return str(val).strip().lower() in ["true", "1", "1.0", "yes", "ya", "y", "paid", "checked"]

# ============================================================
# SAMBUNG & LOAD DATA
# ============================================================
conn = st.connection("gsheets", type=GSheetsConnection)
df = load_sheet_safe(conn, "Vendors", ttl=0, spreadsheet_url=SHEET_URL)

if df is None: st.stop()

# --- PERISAI KESELAMATAN ---
if "Status" not in df.columns: df["Status"] = "Pending"
else: df["Status"] = df["Status"].fillna("Pending").astype(str).str.title()

if "Paid" not in df.columns: df["Paid"] = False
else: df["Paid"] = df["Paid"].apply(_clean_bool)

# --- LOAD PAYMENTS ---
payments_df = load_sheet_safe(conn, "Payments", ttl=0, spreadsheet_url=SHEET_URL)
if payments_df is None or payments_df.empty:
    payments_df = pd.DataFrame(columns=["Timestamp", "Plate Number", "Pilih parking lot", "Pilih F&B Lot", "Pilih Arts/Crafts & Others Lot", "Pilih Food Truck Lot"])

for col in ["Timestamp", "Plate Number", "Pilih parking lot", "Pilih F&B Lot", "Pilih Arts/Crafts & Others Lot", "Pilih Food Truck Lot"]:
    if col not in payments_df.columns: payments_df[col] = ""
    
payments_df["_plate_norm"] = payments_df["Plate Number"].apply(clean_plate)

def get_vendor_payment_info(plate):
    normalized = clean_plate(plate)
    matched = payments_df[payments_df["_plate_norm"] == normalized]
    if matched.empty:
        return {"parking_lot": "", "fnb_lot": "", "ft_lot": "", "arts_lot": ""}
    
    # Ambil rekod terkini
    try: matched = matched.sort_values("Timestamp", ascending=False)
    except: pass
    latest = matched.iloc[0]
    
    # Fungsi cari kolum (diambil terus dari admin_dashboard)
    def _find_col(df_, *candidates):
        for col in df_.columns:
            col_clean = str(col).lower().replace(" ", "")
            for cand in candidates:
                if cand.lower().replace(" ", "") in col_clean:
                    return col
        return None
        
    col_parking = _find_col(payments_df, "Pilih parking lot", "Parking Lot", "Parking")
    col_fnb     = _find_col(payments_df, "Pilih F&B Lot", "F&B Lot", "FNB Lot", "F&B")
    col_ft      = _find_col(payments_df, "Pilih Food Truck Lot", "Food Truck Lot", "Food Truck", "FT Lot")
    col_arts    = _find_col(payments_df, "Pilih Arts/Crafts & Others Lot", "Arts & Crafts Lot", "Arts Lot")
    
    def _get(col):
        if not col: return ""
        val = latest.get(col, "")
        return "" if pd.isna(val) or str(val).strip().lower() in ("nan", "none", "") else str(val).strip()

    return {
        "parking_lot": _get(col_parking),
        "fnb_lot": _get(col_fnb),
        "ft_lot": _get(col_ft),
        "arts_lot": _get(col_arts),
    }

# ============================================================
# UI UTAMA — SENARAI VENDOR
# ============================================================
st.title("📋 Senarai Penuh Vendor")
st.caption("Cari, tapis, dan muat turun senarai vendor.")

# --- FILTER BAR ---
f1, f2, f3, f4 = st.columns([1, 1, 1, 2])
with f1:
    status_options = df["Status"].dropna().unique().tolist()
    status_filter = st.multiselect("Status", options=status_options, default=status_options)
with f2:
    paid_filter = st.selectbox("Paid", options=["Semua", "Paid ✅", "Belum Bayar ❌"])
with f3:
    type_filter = st.selectbox("Kategori", options=["Semua", "Car Boot Sales", "F&B", "Food Truck", "Arts/Crafts & Others"])
with f4:
    search = st.text_input("🔍 Cari (Nama / Plate)").strip().lower()

# --- APPLY FILTER ---
filtered_df = df[df["Status"].isin(status_filter)]

if paid_filter == "Paid ✅":
    filtered_df = filtered_df[filtered_df["Paid"] == True]
elif paid_filter == "Belum Bayar ❌":
    filtered_df = filtered_df[filtered_df["Paid"] == False]

if type_filter != "Semua":
    filtered_df = filtered_df[filtered_df[COL_TYPE] == type_filter]

if search:
    filtered_df = filtered_df[
        filtered_df[COL_NAME].astype(str).str.lower().str.contains(search, na=False) |
        filtered_df[COL_PLATE].astype(str).str.lower().str.contains(search, na=False)
    ]

# --- BINA PAPARAN JADUAL (HANYA 10 KOLUM PENTING) ---
if filtered_df.empty:
    st.warning("Tiada vendor sepadan dengan tapisan anda.")
else:
    vd_rows = []
    
    # Loop melalui setiap vendor (sama macam Section 6 admin_dashboard)
    for _, row in filtered_df.iterrows():
        plate = row[COL_PLATE]
        info = get_vendor_payment_info(plate)
        
        # Bina dictionary untuk setiap baris
        vd_rows.append({
            "Plate No": plate,
            "No Telefon": format_phone_display(row.get(COL_PHONE, "")),
            "Nama": row.get(COL_NAME, ""),
            "Kategori": row.get(COL_TYPE, ""),
            "Parking Lot": info.get("parking_lot", "") or "-",
            "F&B Lot": info.get("fnb_lot", "") or "-",
            "Food Truck Lot": info.get("ft_lot", "") or "-",
            "Arts & Crafts": info.get("arts_lot", "") or "-",
            "Status": row.get("Status", "Pending"),
            "Paid": "✅ Yes" if row.get("Paid") else "❌ No"
        })

    # Tukar ke DataFrame
    display_df = pd.DataFrame(vd_rows)

    # Pastikan semua data adalah string supaya Streamlit boleh render
    for c in display_df.columns:
        display_df[c] = display_df[c].astype(str)

    st.dataframe(
        display_df,
        hide_index=True,
        use_container_width=True,
        height=min(max(len(display_df) * 35 + 45, 300), 700)
    )

    # --- MUAT TURUN EXCEL ---
    st.markdown("<br>", unsafe_allow_html=True)
    buffer = io.BytesIO()
    
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        display_df.to_excel(writer, index=False, sheet_name="Senarai Vendor")
        
    today_date = datetime.now().strftime("%d-%m-%Y")
    
    st.download_button(
        label="📥 Muat Turun Excel (Hasil Tapisan)",
        data=buffer.getvalue(),
        file_name=f"senarai_vendor_{event_name}_{today_date}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

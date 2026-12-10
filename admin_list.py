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

def clean_cat_str(raw):
    if raw is None or pd.isna(raw): return ""
    s = str(raw).strip()
    return "" if s.lower() in ("nan", "none", "nat", "null") else s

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

def format_timestamp_display(raw):
    if raw is None or pd.isna(raw): return "—"
    s = str(raw).strip()
    if s == "" or s.lower() in ("nan", "none", "nat", "null", "—", "-"): return "—"
    for fmt in ["%d/%m/%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M", "%Y-%m-%d %H:%M"]:
        try: return datetime.strptime(s, fmt).strftime("%d %b %Y, %I:%M %p")
        except: continue
    try:
        dt = pd.to_datetime(s, dayfirst=True, errors="coerce")
        if pd.notna(dt): return dt.strftime("%d %b %Y, %I:%M %p")
    except: pass
    return s

def get_category_price(vendor_type):
    vt = str(vendor_type).strip().lower()
    try:
        if vt == "car boot sales": return float(active_event["price_car_boot"])
        elif vt == "f&b": return float(active_event["price_fb"])
        elif vt == "food truck": return float(active_event["price_ft"])
        else: return float(active_event.get("price_others", 0))
    except: return 0.0

def get_deposit(vendor_type):
    vt = str(vendor_type).strip().lower()
    try:
        if vt == "f&b": return float(active_event["deposit_fb"])
        elif vt == "food truck": return float(active_event["deposit_ft"])
        elif vt == "arts/crafts & others": return float(active_event.get("deposit_others", 100))
        return 0.0
    except: return 0.0

def get_vendor_total(vendor_type):
    return get_category_price(vendor_type) + get_deposit(vendor_type)

def format_rm(amount):
    try: return f"RM {float(amount):,.2f}"
    except: return "RM 0.00"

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

# --- LOAD PAYMENTS (Untuk dapatkan Lot & Bukti) ---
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
        return {"timestamp": "", "parking_lot": "", "fnb_lot": "", "ft_lot": "", "arts_lot": "", "proof_url": ""}
    try: matched = matched.sort_values("Timestamp", ascending=False)
    except: pass
    latest = matched.iloc[0]
    
    def _find_col(df_, *candidates):
        for col in df_.columns:
            if any(cand.lower() in str(col).lower() for cand in candidates): return col
        return None
        
    col_ts = _find_col(payments_df, "Timestamp")
    col_parking = _find_col(payments_df, "Pilih parking lot", "Parking Lot")
    col_fnb = _find_col(payments_df, "Pilih F&B Lot", "F&B Lot")
    col_ft = _find_col(payments_df, "Pilih Food Truck Lot", "Food Truck Lot")
    col_arts = _find_col(payments_df, "Pilih Arts/Crafts & Others Lot", "Arts & Crafts Lot")
    
    def _get(col):
        if not col: return ""
        val = latest.get(col, "")
        return "" if pd.isna(val) or str(val).strip().lower() in ("nan", "none", "") else str(val).strip()

    return {
        "timestamp": _get(col_ts), "parking_lot": _get(col_parking),
        "fnb_lot": _get(col_fnb), "ft_lot": _get(col_ft), "arts_lot": _get(col_arts),
        "proof_url": _get(_find_col(payments_df, "Upload Bukti Pembayaran", "Bukti Bayaran"))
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

# --- BINA PAPARAN JADUAL (LOGIK DARI SECTION 6 ADMIN_DASHBOARD) ---
if filtered_df.empty:
    st.warning("Tiada vendor sepadan dengan tapisan anda.")
else:
    display_df = filtered_df.copy()
    
    # Tarik data Lot & Timestamp
    display_df["Timestamp"] = display_df[COL_PLATE].apply(lambda p: format_timestamp_display(get_vendor_payment_info(p)["timestamp"]))
    display_df["Parking Lot"] = display_df[COL_PLATE].apply(lambda p: get_vendor_payment_info(p)["parking_lot"] or "-")
    display_df["F&B Lot"] = display_df[COL_PLATE].apply(lambda p: get_vendor_payment_info(p)["fnb_lot"] or "-")
    display_df["Food Truck Lot"] = display_df[COL_PLATE].apply(lambda p: get_vendor_payment_info(p).get("ft_lot", "") or "-")
    display_df["Arts & Crafts Lot"] = display_df[COL_PLATE].apply(lambda p: get_vendor_payment_info(p)["arts_lot"] or "-")
    display_df["Upload Bukti Bayaran"] = display_df[COL_PLATE].apply(lambda p: get_vendor_payment_info(p).get("proof_url") or None)
    display_df["Total Price"] = display_df.apply(lambda r: format_rm(get_vendor_total(r[COL_TYPE])), axis=1)

    # Susun & buang kolum yang tak perlu
    priority_cols = [COL_PLATE, COL_NAME, COL_PHONE, COL_TYPE, COL_CAT, "Parking Lot", "F&B Lot", "Food Truck Lot", "Arts & Crafts Lot", "Timestamp", "Total Price", "Upload Bukti Bayaran", "Status", "Paid"]
    ordered_cols = [c for c in priority_cols if c in display_df.columns] + [c for c in display_df.columns if c not in priority_cols]
    display_df = display_df[ordered_cols]

    # Format Phone
    if COL_PHONE in display_df.columns:
        display_df[COL_PHONE] = display_df[COL_PHONE].apply(format_phone_display)

    # Tukar Paid kepada Checkbox / Teks
    display_df["Paid"] = display_df["Paid"].map({True: "✅ Yes", False: "❌ No"})

    # Kemas kini untuk Streamlit
    for c in display_df.columns:
        if c != "Upload Bukti Bayaran": display_df[c] = display_df[c].astype(str)

    st.dataframe(
        display_df,
        hide_index=True,
        use_container_width=True,
        height=min(max(len(display_df) * 35 + 45, 300), 700),
        column_config={
            "Upload Bukti Bayaran": st.column_config.LinkColumn("Bukti", display_text="Buka 📄", width="small"),
            "Plate": st.column_config.TextColumn("Plate", width="small"),
            "Nama": st.column_config.TextColumn("Nama", width="medium"),
            "Total Price": st.column_config.TextColumn("Total", width="small"),
        }
    )

    # --- MUAT TURUN EXCEL ---
    st.markdown("<br>", unsafe_allow_html=True)
    buffer = io.BytesIO()
    
    # Buang kolum yang ada link supaya Excel nampak bersih (optional)
    excel_df = display_df.copy()
    
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        excel_df.to_excel(writer, index=False, sheet_name="Senarai Vendor")
        
    today_date = datetime.now().strftime("%d-%m-%Y")
    
    st.download_button(
        label="📥 Muat Turun Excel (Hasil Tapisan)",
        data=buffer.getvalue(),
        file_name=f"senarai_vendor_{event_name}_{today_date}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

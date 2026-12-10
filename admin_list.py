import streamlit as st
import pandas as pd
from streamlit_gsheets import GSheetsConnection
from style import apply_style
from components import page_header, load_sheet_safe, get_active_event
import datetime
import io

st.set_page_config(page_title="Admin - Senarai Vendor", layout="wide")
apply_style()
page_header()

if not st.session_state.get("is_admin", False):
    st.error("Sila log masuk di sidebar kiri."); st.stop()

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

conn = st.connection("gsheets", type=GSheetsConnection)

# ============================================================
# LOAD DATA (Sama macam kod asal yang berjaya)
# ============================================================
df = load_sheet_safe(conn, "Vendors", ttl=0, spreadsheet_url=SHEET_URL)
if df is None: st.stop()

if "Status" not in df.columns:
    df["Status"] = "Pending"
else:
    df["Status"] = df["Status"].fillna("Pending").astype(str).str.title()

if "Paid" not in df.columns:
    df["Paid"] = False
else:
    df["Paid"] = df["Paid"].apply(lambda x: str(x).lower() in ["true", "1", "yes", "paid"] if pd.notna(x) else False)

# Load data dari sheet Payments untuk dapatkan Lot
payments_df = load_sheet_safe(conn, "Payments", ttl=0, spreadsheet_url=SHEET_URL)
if payments_df is None:
    payments_df = pd.DataFrame()

# ============================================================
# FUNGSI CARI LOT (Berdasarkan logik asal yang berjaya)
# ============================================================
def clean_plate(p):
    return "".join(e for e in str(p) if e.isalnum()).upper()

def get_lot_info(plate):
    if payments_df.empty: return "-", "-", "-", "-"
    
    # Cari padanan plate
    payments_df["_plate"] = payments_df["Plate Number"].apply(clean_plate)
    match = payments_df[payments_df["_plate"] == clean_plate(plate)]
    
    if match.empty: return "-", "-", "-", "-"
    
    # Ambil baris terakhir
    row = match.iloc[-1]
    
    # Fungsi bantuan cari nama kolum
    def cari(kata_kunci):
        for col in payments_df.columns:
            if kata_kunci.lower() in str(col).lower():
                return str(row.get(col, "-")).strip()
        return "-"

    parking = cari("parking")
    fnb = cari("f&b lot")
    ft = cari("food truck")
    arts = cari("arts")
    
    # Buang 'nan'
    def bersih(val):
        return "-" if val.lower() in ["nan", "none", ""] else val

    return bersih(parking), bersih(fnb), bersih(ft), bersih(arts)

def format_phone(raw):
    if pd.isna(raw): return "-"
    s = str(raw).strip()
    if s.endswith(".0"): s = s[:-2]
    return s

# ============================================================
# UI UTAMA
# ============================================================
st.title("📋 Senarai Penuh Vendor")
st.caption("Cari, tapis, dan muat turun senarai vendor.")

# --- FILTER ---
f1, f2, f3, f4 = st.columns([1, 1, 1, 2])
with f1:
    status_filter = st.multiselect("Status", options=["Pending", "Approved", "Rejected", "Cancelled"], default=["Pending", "Approved"])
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

# ============================================================
# PAPARAN JADUAL (10 KOLUM SAHAJA)
# ============================================================
if not filtered_df.empty:
    
    # Sediakan list kosong
    data_paparan = []
    
    # Loop setiap baris
    for index, row in filtered_df.iterrows():
        plate = row[COL_PLATE]
        
        # Ambil Lot guna fungsi get_lot_info
        p_lot, f_lot, ft_lot, a_lot = get_lot_info(plate)
        
        data_paparan.append({
            "Plate No": plate,
            "No Telefon": format_phone(row.get(COL_PHONE)),
            "Nama": row.get(COL_NAME),
            "Kategori": row.get(COL_TYPE),
            "Parking Lot": p_lot,
            "F&B Lot": f_lot,
            "Food Truck Lot": ft_lot,
            "Arts & Crafts": a_lot,
            "Status": row.get("Status"),
            "Paid": "✅ Yes" if row.get("Paid") else "❌ No"
        })
        
    # Tukar ke DataFrame
    display_df = pd.DataFrame(data_paparan)
    
    # Papar
    st.dataframe(display_df, hide_index=True, use_container_width=True)
    
    # --- DOWNLOAD ---
    st.markdown("---")
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        display_df.to_excel(writer, index=False, sheet_name="Vendor")
        
    st.download_button(
        label="📥 Muat Turun Excel",
        data=buffer.getvalue(),
        file_name=f"senarai_vendor_{datetime.date.today()}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

else:
    st.warning("Tiada data untuk dipaparkan. Sila ubah tapisan anda.")

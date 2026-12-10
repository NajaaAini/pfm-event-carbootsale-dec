import streamlit as st
import pandas as pd
from streamlit_gsheets import GSheetsConnection
from style import apply_style
from components import page_header, load_sheet_safe, get_active_event
import datetime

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
df = load_sheet_safe(conn, "Vendors", ttl=0, spreadsheet_url=SHEET_URL)

if df is None: st.stop()

# --- PERISAI KESELAMATAN ---
if "Status" not in df.columns:
    df["Status"] = "Pending"
else:
    df["Status"] = df["Status"].fillna("Pending").astype(str).str.title()

if "Paid" not in df.columns:
    df["Paid"] = False
else:
    df["Paid"] = df["Paid"].fillna(False).astype(bool)

# =========================================================================
# --- TAMBAHAN: CARI KOLUM LOT SECARA AUTOMATIK ---
# Kod ini akan cari mana-mana kolum yang mengandungi perkataan 'lot' 
# (tidak kira huruf besar/kecil atau ada ruang kosong)
# =========================================================================
kolum_lot_dijumpai = [col for col in df.columns if "lot" in str(col).lower()]

def get_lot_number(row):
    lots = []
    for col in kolum_lot_dijumpai:
        val = row[col]
        # Jika sel tidak kosong dan bukan 'nan'
        if pd.notna(val) and str(val).strip().lower() not in ['', 'nan', 'none', '-']:
            lots.append(str(val).strip())
    
    # Cantumkan jika ada lebih dari satu lot (contoh: A5, I1)
    return " / ".join(lots) if lots else "-"

# Jalankan fungsi untuk setiap baris
df["Lot No."] = df.apply(get_lot_number, axis=1)
# =========================================================================

st.title("📋 Senarai Penuh Vendor")
st.caption("Cari, tapis, dan muat turun senarai vendor.")

# Filter
f1, f2, f3, f4 = st.columns([1, 1, 1, 2])
with f1:
    status_filter = st.multiselect(
        "Status",
        options=["Pending", "Approved", "Rejected", "Cancelled"],
        default=["Pending", "Approved"],
    )
with f2:
    paid_filter = st.selectbox("Paid", options=["Semua", "Paid ✅", "Belum Bayar ❌"])
with f3:
    type_filter = st.selectbox(
        "Kategori",
        options=["Semua", "Car Boot Sales", "F&B", "Food Truck", "Arts/Crafts & Others"],
    )
with f4:
    search = st.text_input("🔍 Cari (Nama / Plate)").strip().lower()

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

# Paparan
display_df = filtered_df[
    ["Lot No.", COL_PLATE, COL_NAME, COL_PHONE, COL_TYPE, COL_CAT, "Status", "Paid"]
].copy()
display_df["Paid"] = display_df["Paid"].map({True: "✅ Yes", False: "❌ No"})
display_df.columns = ["Lot No.", "Plate", "Nama", "Telefon", "Kategori", "Sub-Kat", "Status", "Paid"]

st.dataframe(display_df, hide_index=True, use_container_width=True)
st.caption(f"Jumlah dipaparkan: **{len(display_df)}** vendor")

# Download
import io
buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
    display_df.to_excel(writer, index=False, sheet_name="Vendors")

today_date = datetime.date.today().strftime("%d-%m-%Y")

st.download_button(
    label="📥 Muat Turun Excel",
    data=buffer.getvalue(),
    file_name=f"senarai_vendor_{event_name}_{today_date}.xlsx", 
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

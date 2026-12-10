import streamlit as st
import pandas as pd
from streamlit_gsheets import GSheetsConnection
from style import apply_style
from components import page_header, load_sheet_safe, get_active_event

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

# --- TAMBAHAN: Nombor Slot ikut susunan (index asal + 1) ---
df = df.reset_index(drop=True)
df.insert(0, "No. Slot", df.index + 1)
# -----------------------------------------------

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
    ["No. Slot", COL_PLATE, COL_NAME, COL_PHONE, COL_TYPE, COL_CAT, "Status", "Paid"]
].copy()
display_df["Paid"] = display_df["Paid"].map({True: "✅ Yes", False: "❌ No"})
display_df.columns = ["No. Slot", "Plate", "Nama", "Telefon", "Kategori", "Sub-Kat", "Status", "Paid"]

st.dataframe(display_df, hide_index=True, use_container_width=True)
st.caption(f"Jumlah dipaparkan: **{len(display_df)}** vendor")

# Download (hasil yang telah ditapis)
import io
buffer = io.BytesIO()
with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
    display_df.to_excel(writer, index=False, sheet_name="Vendors")

st.download_button(
    label="📥 Muat Turun Excel",
    data=buffer.getvalue(),
    file_name=f"senarai_vendor_{event_name}.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)

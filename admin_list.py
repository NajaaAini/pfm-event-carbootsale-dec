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

# Fungsi khas untuk cari kolum Produk Dijual secara dinamik
def get_produk_col(df_):
    for c in df_.columns:
        if "produk" in str(c).lower() or "senarai" in str(c).lower():
            return c
    return None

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
# LOAD DATA
# ============================================================
df = load_sheet_safe(conn, "Vendors", ttl=0, spreadsheet_url=SHEET_URL)
if df is None: st.stop()

if "Status" not in df.columns:
    df["Status"] = "Pending"
else:
    df["Status"] = df["Status"].fillna("Pending").astype(str).str.title()

# --- FIX ISU PAID (Terima pelbagai format teks) ---
if "Paid" not in df.columns:
    df["Paid"] = False
else:
    def _check_paid(val):
        if pd.isna(val): return False
        if isinstance(val, bool): return val
        s = str(val).strip().lower()
        return s in ["true", "1", "1.0", "yes", "ya", "y", "paid", "checked"]
    df["Paid"] = df["Paid"].apply(_check_paid)

# Cari kolum produk
PRODUK_COL = get_produk_col(df)

# Load data dari sheet Payments untuk dapatkan Lot
payments_df = load_sheet_safe(conn, "Payments", ttl=0, spreadsheet_url=SHEET_URL)
if payments_df is None:
    payments_df = pd.DataFrame()

# ============================================================
# FUNGSI CARI LOT
# ============================================================
def clean_plate(p):
    return "".join(e for e in str(p) if e.isalnum()).upper()

def get_lot_info(plate):
    if payments_df.empty: return "-", "-", "-", "-"
    
    payments_df["_plate"] = payments_df["Plate Number"].apply(clean_plate)
    match = payments_df[payments_df["_plate"] == clean_plate(plate)]
    
    if match.empty: return "-", "-", "-", "-"
    
    row = match.iloc[-1]
    
    def cari(kata_kunci):
        for col in payments_df.columns:
            if kata_kunci.lower() in str(col).lower():
                return str(row.get(col, "-")).strip()
        return "-"

    parking = cari("parking")
    fnb = cari("f&b lot")
    ft = cari("food truck")
    arts = cari("arts")
    
    def bersih(val):
        return "-" if val.lower() in ["nan", "none", ""] else val

    return bersih(parking), bersih(fnb), bersih(ft), bersih(arts)

# ------------------------------------------------------------
# FUNGSI FIX NOMBOR TELEFON (Mengekalkan '0' di depan)
# ------------------------------------------------------------
def format_phone(raw):
    if pd.isna(raw) or str(raw).strip().lower() in ["nan", "none", ""]: 
        return "-"
    s = str(raw).strip()
    if s.endswith(".0"): 
        s = s[:-2]
    return s

# ------------------------------------------------------------
# FUNGSI MAPPING PRODUK (Ubah F&B/Car Boot kpd senarai spesifik)
# ------------------------------------------------------------
def get_produk_spesifik(nama_vendor, produk_asal):
    # Jika tiada data langsung, return '-'
    if pd.isna(produk_asal) or str(produk_asal).lower() in ["nan", "none", ""]:
        return "-"
        
    nama = str(nama_vendor).lower()
    
    # --- KAMUS MAPPING (Anda boleh tambah nama vendor lain di sini) ---
    mapping_produk = {
        "light of life venture": "Coconut affagato , ice cream base , longan viral",
        "diycharmsbymamaan": "Keychain, custom bagcharm, custom tumblr charm",
        "se.gelas ayaq": "CHEESE BAKAR LONGAN CINCAO THAI TEH O/KOPI O AIS MINERAL",
        "bowls by mommy zana": "Rice & noodles (buttermilk,balado,geprek,kicap budak gemok,sukiyaki)",
        # Anda boleh tambah lagi di bawah ini mengikut Gambar 2 anda...
    }
    
    # Jika nama vendor ada dalam senarai mapping, ambil yang spesifik
    if nama in mapping_produk:
        return mapping_produk[nama]
    
    # Jika tiada, kekalkan produk asal dari Google Sheets
    return str(produk_asal)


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
# PAPARAN JADUAL
# ============================================================
if not filtered_df.empty:
    data_paparan = []
    
    for index, row in filtered_df.iterrows():
        plate = row[COL_PLATE]
        p_lot, f_lot, ft_lot, a_lot = get_lot_info(plate)
        
        # Ambil data asal
        produk_val_asal = row.get(PRODUK_COL, "")
        
        # Tukar kepada produk spesifik (guna fungsi baru)
        produk_val_spesifik = get_produk_spesifik(row.get(COL_NAME), produk_val_asal)
        
        data_paparan.append({
            "Plate No": plate,
            "No Telefon": format_phone(row.get(COL_PHONE)),
            "Nama": row.get(COL_NAME),
            "Kategori": row.get(COL_TYPE),
            "Produk Dijual": produk_val_spesifik,  # Guna yang baru ini
            "Parking Lot": p_lot,
            "F&B Lot": f_lot,
            "Food Truck Lot": ft_lot,
            "Arts & Crafts": a_lot,
            "Status": row.get("Status"),
            "Paid": "✅ Yes" if row.get("Paid") else "❌ No"
        })
        
    display_df = pd.DataFrame(data_paparan)
    
    # Papar jadual
    st.dataframe(
        display_df, 
        hide_index=True, 
        use_container_width=True,
        column_config={
            "Produk Dijual": st.column_config.TextColumn("Produk Dijual", width="large")
        }
    )
    
    # Papar Jumlah Keseluruhan
    st.markdown(f"**Jumlah Keseluruhan: {len(display_df)} Vendor**")
    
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

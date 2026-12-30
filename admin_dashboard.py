# ============================================================
# admin_dashboard.py — MULTI-EVENT VERSION
# ============================================================
import streamlit as st
import pandas as pd
import re
import io
import urllib.parse
from datetime import date, timedelta, datetime
from streamlit_gsheets import GSheetsConnection
from style import apply_style
from components import page_header, load_sheet_safe, log_action, get_active_event

st.set_page_config(page_title="Admin Panel", layout="wide", initial_sidebar_state="expanded")
apply_style()

# ============================================================
# PROFESSIONAL CSS
# ============================================================
st.markdown("""
<style>
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        -webkit-font-smoothing: antialiased;
    }

    :root {
        --brand-900: #431407;
        --brand-800: #78350f;
        --brand-700: #92400e;
        --brand-100: #fef3c7;
        --brand-50: #fffbeb;
        --neutral-900: #0c0a09;
        --neutral-700: #292524;
        --neutral-500: #78716c;
        --neutral-300: #d6d3d1;
        --neutral-200: #e7e5e4;
        --neutral-100: #f5f5f4;
        --neutral-50: #fafaf9;
        --success: #16a34a;
        --success-bg: #f0fdf4;
        --warning: #d97706;
        --warning-bg: #fffbeb;
        --danger: #dc2626;
        --danger-bg: #fef2f2;
        --info: #2563eb;
        --info-bg: #eff6ff;
        --radius: 12px;
        --radius-sm: 8px;
        --shadow-sm: 0 1px 2px rgba(0,0,0,0.04);
        --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.06), 0 2px 4px -1px rgba(0,0,0,0.04);
        --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.08), 0 4px 6px -2px rgba(0,0,0,0.04);
    }

    .block-container {
        padding-top: 1.75rem !important;
        padding-bottom: 3rem !important;
        max-width: 1440px;
    }

    .section-header {
        display: flex;
        align-items: center;
        gap: 0.85rem;
        margin: 0 0 1.75rem 0;
        padding-bottom: 1rem;
        border-bottom: 1px solid var(--neutral-200);
    }
    .section-badge {
        width: 42px;
        height: 42px;
        border-radius: 10px;
        background: linear-gradient(135deg, var(--brand-800) 0%, var(--brand-700) 100%);
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 800;
        font-size: 1.1rem;
        flex-shrink: 0;
        box-shadow: 0 2px 4px rgba(120, 53, 15, 0.2);
    }
    .section-header-text { flex: 1; min-width: 0; }
    .section-title {
        font-size: 1.4rem; font-weight: 700; color: var(--neutral-900);
        margin: 0; letter-spacing: -0.02em; line-height: 1.2;
    }
    .section-sub {
        font-size: 0.85rem; color: var(--neutral-500);
        margin: 0.15rem 0 0 0; line-height: 1.4;
    }
    .section-count {
        background: var(--neutral-100); color: var(--neutral-700);
        padding: 0.35rem 0.75rem; border-radius: 999px;
        font-size: 0.8rem; font-weight: 700; white-space: nowrap;
    }

    [data-testid="stMetric"] {
        background: #ffffff; border: 1px solid var(--neutral-200);
        border-radius: var(--radius); padding: 1.1rem 1.25rem;
        box-shadow: var(--shadow-sm);
        transition: box-shadow 0.15s ease, transform 0.15s ease;
        border-top: 3px solid var(--brand-800);
    }
    [data-testid="stMetric"]:hover {
        box-shadow: var(--shadow-md); transform: translateY(-1px);
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.7rem !important; color: var(--neutral-500) !important;
        text-transform: uppercase; letter-spacing: 0.06em; font-weight: 700 !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.7rem !important; font-weight: 800 !important;
        color: var(--neutral-900) !important; letter-spacing: -0.02em;
    }

    .stButton > button,
    .stDownloadButton > button,
    .stLinkButton > a {
        border-radius: var(--radius-sm) !important;
        font-weight: 600 !important; font-size: 0.85rem !important;
        padding: 0.5rem 1rem !important;
        border: 1px solid var(--neutral-300) !important;
        transition: all 0.15s ease !important; letter-spacing: 0.01em;
    }
    .stButton > button:hover,
    .stDownloadButton > button:hover,
    .stLinkButton > a:hover {
        transform: translateY(-1px);
        box-shadow: var(--shadow-md) !important;
        border-color: var(--neutral-500) !important;
    }
    .stButton > button[kind="primary"],
    .stDownloadButton > button[kind="primary"],
    .stLinkButton > a[kind="primary"] {
        background: var(--brand-800) !important;
        color: #ffffff !important; border: none !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: var(--brand-900) !important;
        box-shadow: 0 4px 12px rgba(120, 53, 15, 0.25) !important;
    }

    .product-box {
        background: var(--neutral-50); border-left: 3px solid var(--brand-800);
        border-radius: var(--radius-sm); padding: 0.7rem 0.9rem;
        margin: 0.5rem 0 0.6rem 0; font-size: 0.85rem;
        color: var(--neutral-700); white-space: pre-wrap; line-height: 1.55;
    }
    .remark-box {
        background: var(--warning-bg); border-left: 3px solid var(--warning);
        border-radius: var(--radius-sm); padding: 0.7rem 0.9rem;
        margin: 0.5rem 0 0.6rem 0; font-size: 0.85rem;
        color: var(--neutral-700); white-space: pre-wrap; line-height: 1.55;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--neutral-200); border-radius: var(--radius);
        overflow: hidden; box-shadow: var(--shadow-sm);
    }
    [data-testid="stDataFrame"] [role="columnheader"] {
        background: var(--neutral-50) !important; font-weight: 700 !important;
        font-size: 0.72rem !important; color: var(--neutral-700) !important;
        text-transform: uppercase; letter-spacing: 0.05em;
    }

    hr { margin: 2rem 0 !important; border-color: var(--neutral-200) !important; }

    .stTextInput > div > div > input,
    .stSelectbox > div > div > div,
    .stMultiSelect > div > div > div,
    .stTextArea > div > div > textarea {
        border-radius: var(--radius-sm) !important;
        border-color: var(--neutral-300) !important; font-size: 0.88rem !important;
    }
    .stTextInput > div > div > input:focus,
    .stSelectbox > div > div > div:focus-within,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--brand-800) !important;
        box-shadow: 0 0 0 3px rgba(120, 53, 15, 0.1) !important;
    }

    [data-testid="stAlert"] { border-radius: var(--radius-sm); border: none; font-size: 0.88rem; }
    .stProgress > div > div > div > div { background: var(--brand-800); }
    [data-testid="stDialog"] > div { border-radius: var(--radius); box-shadow: var(--shadow-lg); }

    .badge {
        display: inline-block; padding: 0.25rem 0.65rem; border-radius: 999px;
        font-size: 0.7rem; font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase;
    }
    .badge-success { background: var(--success-bg); color: var(--success); }
    .badge-warning { background: var(--warning-bg); color: var(--warning); }
    .badge-danger  { background: var(--danger-bg);  color: var(--danger); }
    .badge-info    { background: var(--info-bg);    color: var(--info); }
    .badge-neutral { background: var(--neutral-100); color: var(--neutral-700); }

    .sub-header {
        display: flex; align-items: center; gap: 0.6rem; margin: 1.5rem 0 1rem 0;
    }
    .sub-header-line { flex: 1; height: 1px; background: var(--neutral-200); }
    .sub-header-text {
        font-size: 0.9rem; font-weight: 700; color: var(--neutral-700);
        text-transform: uppercase; letter-spacing: 0.06em;
    }

    .empty-state { text-align: center; padding: 2.5rem 1rem; color: var(--neutral-500); }
    .empty-state-icon { font-size: 2.5rem; margin-bottom: 0.75rem; opacity: 0.6; }
    .empty-state-text { font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)


# ============================================================
# HELPERS — SECTION HEADER
# ============================================================
def section_header(num, title, subtitle, count=None):
    count_html = f"<div class='section-count'>{count}</div>" if count is not None else ""
    st.markdown(
        f"<div class='section-header'>"
        f"<div class='section-badge'>{num}</div>"
        f"<div class='section-header-text'>"
        f"<div class='section-title'>{title}</div>"
        f"<div class='section-sub'>{subtitle}</div>"
        f"</div>"
        f"{count_html}"
        f"</div>",
        unsafe_allow_html=True,
    )


def sub_header(text):
    st.markdown(
        f"<div class='sub-header'>"
        f"<span class='sub-header-text'>{text}</span>"
        f"<div class='sub-header-line'></div>"
        f"</div>",
        unsafe_allow_html=True,
    )


# ============================================================
# FUNGSI BERSIHKAN NO PLATE & BOOLEAN
# ============================================================
def clean_plate(p):
    if p is None or pd.isna(p):
        return ""
    return "".join(e for e in str(p) if e.isalnum()).upper()


def _clean_bool(val):
    if pd.isna(val) or val is None:
        return False
    if isinstance(val, bool):
        return val
    s = str(val).strip().lower()
    if s in ["true", "1", "1.0", "yes", "ya", "y", "paid", "checked"]:
        return True
    return False


# ============================================================
# SEMAKAN LOG MASUK
# ============================================================
if not st.session_state.get("is_admin", False):
    st.error("Sila log masuk di sidebar kiri.")
    st.stop()

page_header()
ADMIN_NAME = st.session_state.get("admin_name", "Admin")


# ============================================================
# AMBIL EVENT DARI SESSION STATE
# ============================================================
if 'active_event' in st.session_state:
    active_event = st.session_state['active_event']
    event_name = st.session_state.get('active_event_name', 'Event 1')
else:
    active_event, event_name = get_active_event()
    st.session_state['active_event'] = active_event
    st.session_state['active_event_name'] = event_name


# ============================================================
# KONFIGURASI — GUNA active_event
# ============================================================
CAR_BOOT_LIMIT        = active_event["total_car_boot"]
FB_OVERALL_LIMIT      = active_event["total_fb"]
FT_LIMIT              = active_event["total_ft"]
FB_CATEGORY_LIMIT     = active_event["fb_per_category"]
OTHERS_LIMIT          = active_event["total_others"]
EVENT_DATE            = date.fromisoformat(active_event["event_date"])
PAYMENT_DEADLINE_DAYS = 2

PAYMENT_PROOF_FOLDER_ID = active_event.get("payment_proof_folder_id", "")

FB_CATEGORIES = [
    "Local Food", "Dessert", "Coffee/Air", "Grill and BBQ",
    "Deep-Fry", "Italian/Western Food", "Japanese Food", "Chinese Food",
]

COL_NAME = COL_PHONE = COL_TYPE = COL_CAT = None
COL_PLATE = COL_PRODUCTS = COL_REMARK = None
PROOF_COL = None

VALID_STATUSES = ["Pending", "Approved", "Rejected", "Cancelled"]
CAT_CARBOOT = "Car Boot Sales"
CAT_FB = "F&B"
CAT_FT = "Food Truck"
CAT_ARTS = "Arts/Crafts & Others"


# ============================================================
# REJECT TEMPLATES
# ============================================================
REJECT_TEMPLATES = {
    "Deadline bayaran lepas": (
        "Maaf, tempahan slot anda telah dibatalkan kerana bayaran tidak "
        "diterima sebelum tarikh akhir yang ditetapkan. Slot anda kini "
        "telah dibuka semula kepada vendor lain. Terima kasih atas "
        "minat anda. Semoga kita dapat bekerjasama pada event akan datang. 🙏"
    ),
    "Slot kategori penuh": (
        "Dukacita dimaklumkan bahawa kuota vendor bagi kategori yang "
        "dipilih telah penuh. Terima kasih atas minat dan kesudian anda "
        "untuk menyertai kami.\n\n"
        "Sila ikuti media sosial @pfm.events untuk mendapatkan maklumat "
        "terkini mengenai acara akan datang dan peluang penyertaan vendor "
        "bagi event seterusnya.\n\n"
        "Terima kasih atas sokongan anda! ❤️"
    ),
    "Maklumat tidak lengkap": (
        "Maaf, permohonan anda tidak dapat diproses kerana maklumat yang "
        "diberikan tidak lengkap. Sila hubungi admin untuk maklumat lanjut. 🙏"
    ),
    "Custom (taip sendiri)": "",
}


# ============================================================
# CANCEL TEMPLATES
# ============================================================
CANCEL_TEMPLATES = {
    "Vendor cancel sendiri": (
        "Permohonan anda telah dibatalkan atas permintaan anda sendiri. "
        "Slot anda telah dilepaskan. Terima kasih kerana berminat. 🙏"
    ),
    "Vendor tak dapat hadir": (
        "Slot anda telah dibatalkan kerana ketidakupayaan untuk hadir ke event. "
        "Terima kasih atas maklum balas anda. 🙏"
    ),
    "Custom (taip sendiri)": "",
}


# ============================================================
# HELPER — CALLBACK TEMPLATE DROPDOWN
# ============================================================
def _on_reject_tpl_change(plate):
    tpl = st.session_state.get(f"reject_tpl_{plate}", "")
    if tpl and tpl != "Custom (taip sendiri)":
        st.session_state[f"reject_note_{plate}"] = REJECT_TEMPLATES.get(tpl, "")


def _on_cancel_tpl_change(plate):
    tpl = st.session_state.get(f"cancel_tpl_{plate}", "")
    if tpl and tpl != "Custom (taip sendiri)":
        st.session_state[f"cancel_note_{plate}"] = CANCEL_TEMPLATES.get(tpl, "")


# ============================================================
# COLUMN RESOLVER
# ============================================================
def _norm_key(s):
    if s is None:
        return ""
    s = str(s).replace("\ufeff", "").replace("\u00a0", " ")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def resolve_column(df_, exact_candidates, keywords=None, required=True, label=None):
    norm_map = {_norm_key(c): c for c in df_.columns}

    for cand in exact_candidates:
        k = _norm_key(cand)
        if k in norm_map:
            return norm_map[k]

    if keywords:
        kw = [_norm_key(k) for k in keywords]
        for col in df_.columns:
            n = _norm_key(col)
            if all(k in n for k in kw):
                return col

    if required:
        st.error(f"❌ Kolum tidak dijumpai: **{label or exact_candidates[0]}**")
        st.write("**Kolum sebenar dalam sheet (repr):**")
        st.write([repr(c) for c in df_.columns])
        st.info("Kemaskini `admin_dashboard.py` untuk sepadan dengan nama di atas.")
        st.stop()
    return None


# ============================================================
# HELPERS
# ============================================================
def normalize_type(raw):
    if raw is None or pd.isna(raw):
        return ""
    s = str(raw).strip()
    if s.lower() in ("", "nan", "none", "nat", "null"):
        return ""
    if s.lower() in ("arts & crafts / toys", "arts & crafts", "arts/crafts"):
        return "Arts/Crafts & Others"
    if s.lower() in ("food truck", "foodtruck", "ft"):
        return "Food Truck"
    return s


def normalize_status(raw):
    if raw is None or pd.isna(raw) or str(raw).strip() == "":
        return "Pending"
    s = str(raw).strip().title()
    aliases = {
        "Menunggu": "Pending", "Waiting": "Pending", "New": "Pending",
        "Approve": "Approved", "Reject": "Rejected",
        "Cancel": "Cancelled", "Canceled": "Cancelled",
    }
    s = aliases.get(s, s)
    return s if s in VALID_STATUSES else "Pending"


def clean_phone_raw(raw):
    if raw is None or pd.isna(raw):
        return ""
    s = str(raw).strip().lstrip("'")
    if s.endswith(".0"):
        s = s[:-2]
    return s.strip()


def format_phone_display(raw):
    cleaned = clean_phone_raw(raw)
    if not cleaned:
        return "-"
    if cleaned.startswith("0") and cleaned[1:].isdigit():
        digits = cleaned
    else:
        digits = "".join(filter(str.isdigit, cleaned))
        if digits.startswith("60"):
            digits = "0" + digits[2:]
        elif digits.startswith("1"):
            digits = "0" + digits
    if len(digits) == 11:
        return f"{digits[:3]}-{digits[3:7]} {digits[7:]}"
    elif len(digits) == 10:
        return f"{digits[:2]}-{digits[2:6]} {digits[6:]}"
    return digits


def clean_cat_str(raw):
    if raw is None or pd.isna(raw):
        return ""
    s = str(raw).strip()
    if s.lower() in ("nan", "none", "nat", "null"):
        return ""
    return s


def clean_products_str(raw):
    if raw is None or pd.isna(raw):
        return ""
    s = str(raw).strip()
    if s.lower() in ("nan", "none", "nat", "null"):
        return ""
    return s


def clean_text(raw):
    if raw is None or pd.isna(raw):
        return ""
    s = str(raw).strip()
    if s.lower() in ("nan", "none", "nat", "null"):
        return ""
    return s


def _get_products_col(df_):
    for c in df_.columns:
        if "Senarai Produk yang Dijual" in str(c):
            return c
    return None


def _get_remark_col(df_):
    for c in df_.columns:
        cname = str(c).strip().lower()
        if cname in ("remark", "remarks"):
            return c
    for c in df_.columns:
        if "remark" in str(c).strip().lower():
            return c
    return None


def _normalize_type(v):
    if v is None or pd.isna(v):
        return ""
    return str(v).strip().lower()


def format_rm(amount):
    try:
        return f"RM {float(amount):,.2f}"
    except (ValueError, TypeError):
        return "RM 0.00"


def format_timestamp_display(raw):
    if raw is None or pd.isna(raw):
        return "—"
    s = str(raw).strip()
    if s == "" or s.lower() in ("nan", "none", "nat", "null", "—", "-"):
        return "—"

    formats = [
        "%d/%m/%Y %H:%M:%S", "%m/%d/%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S",
        "%d/%m/%Y %H:%M", "%m/%d/%Y %H:%M", "%Y-%m-%d %H:%M",
        "%d/%m/%Y", "%m/%d/%Y", "%Y-%m-%d",
    ]
    for fmt in formats:
        try:
            dt = datetime.strptime(s, fmt)
            return dt.strftime("%d %b %Y, %I:%M %p")
        except (ValueError, TypeError):
            continue

    try:
        dt = pd.to_datetime(s, dayfirst=True, errors="coerce")
        if pd.notna(dt):
            return dt.strftime("%d %b %Y, %I:%M %p")
    except Exception:
        pass

    return s


def _df_to_str(df_):
    out = df_.copy()
    for c in out.columns:
        out[c] = out[c].astype(str)
    return out


def format_lot_display(info, vendor_type):
    """Pulangkan string No. Lot berdasarkan kategori vendor."""
    vt = str(vendor_type or "").strip().lower()
    parts = []
    if info.get("parking_lot"):
        parts.append(f"Parking: {info['parking_lot']}")
    if info.get("fnb_lot"):
        parts.append(f"F&B: {info['fnb_lot']}")
    if info.get("ft_lot"):
        parts.append(f"Food Truck: {info['ft_lot']}")
    if info.get("arts_lot"):
        parts.append(f"Arts/Crafts: {info['arts_lot']}")
    if not parts:
        return "—"

    if vt == "car boot sales" and info.get("parking_lot"):
        return f"🅿️ {info['parking_lot']}"
    if vt == "f&b" and info.get("fnb_lot"):
        return f"🍴 {info['fnb_lot']}"
    if vt == "food truck" and (info.get("ft_lot") or info.get("fnb_lot")):
        return f"🚚 {info.get('ft_lot') or info.get('fnb_lot')}"
    if "arts" in vt and info.get("arts_lot"):
        return f"🎨 {info['arts_lot']}"

    return " · ".join(parts)


# ============================================================
# HELPER — BUILD GOOGLE DRIVE PROOF URL
# ============================================================
def build_drive_proof_url(raw_link):
    if raw_link is None or pd.isna(raw_link):
        return None

    s = str(raw_link).strip()
    if s == "" or s.lower() in ("nan", "none", "nat", "null", "-", "—"):
        return None

    if s.startswith("http") or "drive.google.com" in s:
        if not s.startswith("http"):
            s = "https://" + s

        file_id = None
        if "id=" in s:
            file_id = s.split("id=")[1].split("&")[0]
        elif "/file/d/" in s:
            file_id = s.split("/file/d/")[1].split("/")[0]
        elif "/d/" in s:
            file_id = s.split("/d/")[1].split("/")[0]

        if file_id:
            return f"https://drive.google.com/file/d/{file_id}/preview"
        return s

    if PAYMENT_PROOF_FOLDER_ID:
        return f"https://drive.google.com/drive/folders/{PAYMENT_PROOF_FOLDER_ID}"

    return None


# ============================================================
# SAMBUNGAN DATA
# ============================================================
conn = st.connection("gsheets", type=GSheetsConnection)

SHEET_URL = (
    active_event.get("sheet_url")
    or active_event.get("previous_sheet_url")
    or st.secrets.get("connections", {}).get("gsheets", {}).get("spreadsheet", "")
)

df = load_sheet_safe(conn, "Vendors", ttl=60, spreadsheet_url=SHEET_URL)

if df is None:
    st.stop()

COL_NAME     = resolve_column(df, ["Nama Perniagaan Syarikat", "Nama Perniagaan", "Business Name"],
                              keywords=["nama", "perniagaan"])
COL_PHONE    = resolve_column(df, ["Nombor Telefon/Phone Number", "Nombor Telefon", "Phone Number", "Telefon"],
                              keywords=["telefon"])
COL_TYPE     = resolve_column(df, ["Kategori Produk/Product Category", "Kategori Produk", "Product Category"],
                              keywords=["kategori"])
COL_CAT      = resolve_column(df, ["F&B CATEGORY", "FNB CATEGORY", "F&B Category"],
                              keywords=["category"], required=False)
COL_PLATE    = resolve_column(df, ["Plate Number", "No. Plate", "No Plate", "Nombor Plat"],
                              keywords=["plate"])
COL_PRODUCTS = resolve_column(df, ["Senarai Produk yang Dijual", "Senarai Produk"],
                              keywords=["senarai", "produk"], required=False)
COL_REMARK   = resolve_column(df, ["Remark", "Remarks", "Catatan"],
                              keywords=["remark"], required=False)
PROOF_COL    = resolve_column(df, ["Upload Bukti Bayaran", "Bukti Bayaran"],
                              keywords=["bukti"], required=False) or "Upload Bukti Bayaran"

if COL_CAT is None:
    COL_CAT = "F&B CATEGORY"
    df[COL_CAT] = ""
if COL_PRODUCTS is None:
    COL_PRODUCTS = "Senarai Produk yang Dijual"
    df[COL_PRODUCTS] = ""
if COL_REMARK is None:
    COL_REMARK = "Remark"
    df[COL_REMARK] = ""

df[COL_TYPE] = df[COL_TYPE].apply(normalize_type)

_paid_col   = resolve_column(df, ["Paid", "PAID", "Bayar"], keywords=["paid"], required=False)
_status_col = resolve_column(df, ["Status", "STATUS"], keywords=["status"], required=False)

if _paid_col:
    df["Paid"] = df[_paid_col].apply(_clean_bool)
else:
    df["Paid"] = False

df["Status"] = df[_status_col].apply(normalize_status) if _status_col else "Pending"

if COL_PHONE in df.columns:
    df[COL_PHONE] = df[COL_PHONE].apply(clean_phone_raw)

# --- FIX SSM / IC ---
col_ssm = None
for c in df.columns:
    if "SSM" in str(c) or "Pendaftaran Syarikat" in str(c) or "IC" in str(c).upper():
        col_ssm = c
        break

if col_ssm:
    def format_ic_ssm(val):
        if pd.isna(val) or str(val).strip() == "":
            return ""
        s = str(val).strip()
        if s.lower() in ("nan", "none", "null"):
            return ""
        if s.endswith(".0"):
            s = s[:-2]
        return s

    df[col_ssm] = df[col_ssm].apply(format_ic_ssm).astype(str)

if "Notes" not in df.columns:
    df["Notes"] = ""
df["Notes"] = df["Notes"].astype("object").fillna("").astype(str)


# ============================================================
# LOAD PAYMENTS (DARI GOOGLE FORM)
# ============================================================
payments_df = load_sheet_safe(conn, "Payments", ttl=60, spreadsheet_url=SHEET_URL)
if payments_df is None or payments_df.empty:
    payments_df = pd.DataFrame(
        columns=[
            "Timestamp", "Plate Number", PROOF_COL, "FolderUrl",
            "Pilih parking lot", "Pilih F&B Lot",
            "Pilih Arts/Crafts & Others Lot", "Pilih Food Truck Lot",
        ]
    )

for col in [
    "Timestamp", "Plate Number", PROOF_COL, "FolderUrl",
    "Pilih parking lot", "Pilih F&B Lot",
    "Pilih Arts/Crafts & Others Lot", "Pilih Food Truck Lot",
]:
    if col not in payments_df.columns:
        payments_df[col] = ""

payments_df["_plate_norm"] = payments_df["Plate Number"].apply(clean_plate)


def _clean_payment_val(v):
    if v is None or pd.isna(v):
        return ""
    s = str(v).strip()
    if s.lower() in ("nan", "none", "nat", "null"):
        return ""
    return s


def get_vendor_payment_info(plate):
    normalized = clean_plate(plate)
    payments_df["_plate_norm"] = payments_df["Plate Number"].apply(clean_plate)

    matched = payments_df[payments_df["_plate_norm"] == normalized]

    if matched.empty:
        return {
            "proof_url": None, "folder_url": "", "timestamp": "",
            "parking_lot": "", "fnb_lot": "", "ft_lot": "", "arts_lot": "",
        }

    try:
        matched = matched.sort_values("Timestamp", ascending=False)
    except Exception:
        pass

    latest = matched.iloc[0]

    def _find_col(df_, *candidates):
        for col in df_.columns:
            col_clean = str(col).lower().replace(" ", "")
            for cand in candidates:
                if cand.lower().replace(" ", "") in col_clean:
                    return col
        return None

    col_proof   = _find_col(payments_df, "Upload Bukti Pembayaran", "Upload Bukti Bayaran", "Bukti Bayaran", "Proof")
    col_folder  = _find_col(payments_df, "FolderUrl", "Folder URL")
    col_ts      = _find_col(payments_df, "Timestamp", "Tarikh")
    col_parking = _find_col(payments_df, "Pilih parking lot", "Parking Lot", "Parking")
    col_fnb     = _find_col(payments_df, "Pilih F&B Lot", "F&B Lot", "FNB Lot", "F&B")
    col_ft      = _find_col(payments_df, "Pilih Food Truck Lot", "Food Truck Lot", "Food Truck", "FT Lot")
    col_arts    = _find_col(
        payments_df,
        "Pilih Arts/Crafts & Others Lot",
        "Pilih Arts & Crafts / Toys Lot",
        "Arts & Crafts / Toys Lot",
        "Arts & Crafts Lot",
        "Arts Lot",
    )

    def _get(col):
        if col is None:
            return ""
        return _clean_payment_val(latest.get(col, ""))

    raw_proof = _get(col_proof)
    proof_url = build_drive_proof_url(raw_proof)

    return {
        "proof_url":   proof_url,
        "folder_url":  _get(col_folder),
        "timestamp":   _get(col_ts),
        "parking_lot": _get(col_parking),
        "fnb_lot":     _get(col_fnb),
        "ft_lot":      _get(col_ft),
        "arts_lot":    _get(col_arts),
    }


# ============================================================
# FUNGSI BANTUAN
# ============================================================
def count_approved(**filters):
    mask = pd.Series(True, index=df.index)
    for col, val in filters.items():
        mask &= (df[col] == val)
    mask &= (df["Status"] == "Approved")
    return df[mask].shape[0]


def count_pending(**filters):
    mask = pd.Series(True, index=df.index)
    for col, val in filters.items():
        mask &= (df[col] == val)
    mask &= (df["Status"] == "Pending")
    return df[mask].shape[0]


def others_approved():
    mask = ~df[COL_TYPE].isin([CAT_CARBOOT, CAT_FB, CAT_FT])
    mask &= (df["Status"] == "Approved")
    return df[mask].shape[0]


def others_pending():
    mask = ~df[COL_TYPE].isin([CAT_CARBOOT, CAT_FB, CAT_FT])
    mask &= (df["Status"] == "Pending")
    return df[mask].shape[0]


def safe_update(conn, df, sheet_name="Vendors"):
    try:
        fresh = load_sheet_safe(conn, sheet_name, ttl=60, spreadsheet_url=SHEET_URL)
    except Exception:
        fresh = None

    if fresh is not None and len(fresh) > 0:
        if len(df) < len(fresh):
            st.error(
                f"⚠️ **Safety block**: Data yang nak diupdate ada **{len(df)}** baris, "
                f"tapi sheet sekarang ada **{len(fresh)}** baris. "
                f"Kemungkinan ada data baru dari sumber lain (form / admin lain). "
                f"Sila refresh page (tekan R) dan cuba lagi."
            )
            st.stop()

    if "Notes" in df.columns:
        df["Notes"] = df["Notes"].astype("object").fillna("").astype(str)
    if COL_PHONE in df.columns:
        df[COL_PHONE] = df[COL_PHONE].astype("object").fillna("").astype(str)

    conn.update(data=df, spreadsheet=SHEET_URL)


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================
with st.sidebar:
    st.markdown(
        "<div style='padding: 0.5rem 0 1.25rem 0;'>"
        "<div style='font-size: 1.15rem; font-weight: 800; color: #0c0a09; "
        "letter-spacing: -0.02em;'>Admin Panel</div>"
        "<div style='font-size: 0.72rem; color: #a8a29e; margin-top: 0.15rem; "
        "letter-spacing: 0.05em; text-transform: uppercase; font-weight: 600;'>"
        f"Event: {event_name}</div>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")
    section = st.radio(
        "NAVIGASI",
        options=[
            "🏠 Semua Section",
            "1️⃣ Dashboard",
            "2️⃣ Permohonan Menunggu",
            "3️⃣ Rekod Bayaran (Baru)",
            "4️⃣ Bayaran Pending",
            "5️⃣ Vendor Diluluskan",
            "6️⃣ Semua Vendor",
            "7️⃣ ⚙️ Tindakan Admin",
            "8️⃣ 💰 Senarai Harga Tapak",
        ],
        label_visibility="visible",
        key="admin_nav",
    )
    st.markdown("---")

show_all = section == "🏠 Semua Section"


def show_section(label):
    return show_all or section == label


# ============================================================
# WHATSAPP GROUP BANNER
# ============================================================
wa_group = active_event.get("whatsapp_group", "")

if wa_group:
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
        border: 1px solid #fde68a;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 2rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1rem;
        box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    ">
        <div>
            <div style="font-weight: 700; color: #0c0a09; font-size: 0.95rem; letter-spacing: -0.01em;">
                💬 WhatsApp Group Vendor
            </div>
            <div style="color: #78350f; font-size: 0.82rem; margin-top: 0.25rem;">
                Hantar mesej terus dalam group
            </div>
        </div>
        <a href="{wa_group}" target="_blank" style="
            background-color: #78350f;
            color: #ffffff;
            padding: 0.55rem 1.15rem;
            border-radius: 8px;
            text-decoration: none;
            font-weight: 600;
            font-size: 0.85rem;
            white-space: nowrap;
        ">Buka Group →</a>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# DIALOG
# ============================================================
@st.dialog("Sahkan Tindakan")
def confirm_approve_dialog(plate, vendor_name):
    st.write("Anda akan **meluluskan** permohonan ini:")
    st.markdown(f"**No. Plate:** `{plate}`  \n**Nama:** {vendor_name}")

    vendor_row = df[df[COL_PLATE] == plate]
    if not vendor_row.empty:
        vendor_remark = clean_text(vendor_row.iloc[0].get(COL_REMARK, ""))
        if vendor_remark:
            st.markdown("**📝 Remark Vendor:**")
            st.markdown(f"<div class='remark-box'>{vendor_remark}</div>", unsafe_allow_html=True)

    existing_row = df[df[COL_PLATE] == plate]
    existing_note = ""
    if not existing_row.empty:
        existing_val = existing_row.iloc[0].get("Notes", "")
        if pd.notna(existing_val) and str(existing_val).strip():
            existing_note = str(existing_val).strip()

    admin_note = st.text_area(
        "Nota Admin (vendor akan nampak — optional)",
        value=existing_note,
        placeholder="Contoh: Sila bawa salinan resit semasa event.",
        height=120,
        key=f"approve_note_{plate}",
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Ya, Luluskan", type="primary", use_container_width=True, key="dlg_approve_yes"):
            df.loc[df[COL_PLATE] == plate, "Status"] = "Approved"
            df.loc[df[COL_PLATE] == plate, "Notes"] = admin_note.strip()
            safe_update(conn, df, sheet_name="Vendors")
            log_action(conn, ADMIN_NAME, "APPROVE", plate, f"Lulus: {vendor_name}")
            st.toast(f"✅ {plate} telah diluluskan", icon="✅")
            st.rerun()
    with col2:
        if st.button("Batal", use_container_width=True, key="dlg_approve_no"):
            st.rerun()


@st.dialog("Sahkan Tindakan")
def confirm_reject_dialog(plate, vendor_name):
    st.write("Anda akan **menolak** permohonan ini:")
    st.markdown(f"**No. Plate:** `{plate}`  \n**Nama:** {vendor_name}")

    existing_row = df[df[COL_PLATE] == plate]
    existing_reason = ""

    if not existing_row.empty:
        existing_val = existing_row.iloc[0].get("Notes", "")
        if pd.notna(existing_val) and str(existing_val).strip():
            existing_reason = str(existing_val).strip()

    default_reject_reason = (
        "Dukacita dimaklumkan bahawa kuota vendor bagi kategori yang "
        "dipilih telah penuh. Terima kasih atas minat dan kesudian "
        "anda untuk menyertai kami.\n\n"
        "Sila ikuti media sosial @pfm.events untuk mendapatkan maklumat "
        "terkini mengenai acara akan datang dan peluang penyertaan "
        "vendor bagi event seterusnya.\n\n"
        "Terima kasih atas sokongan anda! ❤️"
    )

    reject_key = f"reject_reason_{plate}"

    if reject_key not in st.session_state:
        st.session_state[reject_key] = (
            existing_reason or default_reject_reason
        )

    reject_reason = st.text_area(
        "Sebab Penolakan",
        height=200,
        key=reject_key,
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Ya, Tolak", type="primary", use_container_width=True, key="dlg_reject_yes"):
            if not reject_reason.strip():
                st.warning("⚠️ Sila masukkan sebab penolakan.")
            else:
                df.loc[df[COL_PLATE] == plate, "Status"] = "Rejected"
                df.loc[df[COL_PLATE] == plate, "Notes"] = reject_reason.strip()
                safe_update(conn, df, sheet_name="Vendors")
                log_action(conn, ADMIN_NAME, "REJECT", plate,
                           f"Tolak: {vendor_name} — Sebab: {reject_reason[:100]}")
                st.toast(f"❌ {plate} telah ditolak", icon="❌")
                st.rerun()
    with col2:
        if st.button("Batal", use_container_width=True, key="dlg_reject_no"):
            st.rerun()


@st.dialog("💰 Sahkan Bayaran", width="large")
def confirm_verify_payment_dialog(plate, vendor_name):
    st.markdown(
        "<div style='text-align:center; padding:0.5rem 0 1rem 0;'>"
        "<div style='font-size:3rem; line-height:1;'>💰</div>"
        "<div style='font-size:1.3rem; font-weight:700; color:#78350f; "
        "margin-top:0.5rem;'>Sahkan Bayaran Vendor?</div>"
        "<div style='font-size:0.85rem; color:#78716c; margin-top:0.35rem;'>"
        "Vendor akan ditandakan sebagai <b>Approved + Paid</b>.</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div style='background:#fffbeb; border:1px solid #fde68a; "
        f"border-radius:10px; padding:0.8rem 1rem; margin:0.5rem 0;'>"
        f"<div style='font-size:1rem; font-weight:700; color:#78350f;'>"
        f"🚗 {plate} — {vendor_name}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    info = get_vendor_payment_info(plate)
    proof_url = info.get("proof_url", "")
    ts_display = format_timestamp_display(info.get("timestamp", ""))

    vendor_row = df[df[COL_PLATE] == plate]
    v_type = ""
    v_remark = ""
    if not vendor_row.empty:
        v_type = str(vendor_row.iloc[0].get(COL_TYPE, "")).strip()
        v_remark = clean_text(vendor_row.iloc[0].get(COL_REMARK, ""))
        cur_status = vendor_row.iloc[0]["Status"]
        cur_paid = vendor_row.iloc[0]["Paid"]
        st.caption(f"Status semasa: **{cur_status}** · Paid: **{cur_paid}**")

    if proof_url:
        st.markdown("**📄 Bukti Bayaran:**")
        st.markdown(f"[🔗 Buka Bukti Bayaran]({proof_url})")
        if ts_display and ts_display != "—":
            st.caption(f"⏰ Dihantar: {ts_display}")

    lot_display = format_lot_display(info, v_type)
    if lot_display and lot_display != "—":
        st.markdown(
            f"<div style='background:#f0fdf4; border:1px solid #bbf7d0; "
            f"border-radius:8px; padding:0.6rem 0.85rem; margin:0.5rem 0; "
            f"font-size:0.88rem; color:#14532d;'>"
            f"📍 <b>No. Lot Dipilih:</b> {lot_display}</div>",
            unsafe_allow_html=True,
        )
    else:
        st.caption("📍 No. Lot dipilih: —")

    if v_remark:
        st.markdown("**📝 Remark Vendor:**")
        st.markdown(f"<div class='remark-box'>{v_remark}</div>", unsafe_allow_html=True)

    st.markdown("")
    st.info("Selepas disahkan, vendor akan masuk ke **Section 5 — Vendor Diluluskan**.")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ Ya, Sahkan", type="primary", use_container_width=True,
                     key=f"dlg_verify_yes_{plate}"):
            df.loc[df[COL_PLATE] == plate, "Paid"] = True
            df.loc[df[COL_PLATE] == plate, "Status"] = "Approved"
            safe_update(conn, df, sheet_name="Vendors")
            log_action(conn, ADMIN_NAME, "VERIFY_PAYMENT", plate,
                       f"Sahkan bayaran: {vendor_name} | Lot: {lot_display}")
            st.toast(f"💰 {plate} bayaran disahkan", icon="💰")
            st.rerun()
    with col2:
        if st.button("Batal", use_container_width=True, key=f"dlg_verify_no_{plate}"):
            st.rerun()


@st.dialog("🚫 Reject Vendor", width="large")
def reject_unpaid_dialog(plate, vendor_name, vendor_type):
    st.markdown(
        "<div style='text-align:center; padding:0.5rem 0 1rem 0;'>"
        "<div style='font-size:3rem; line-height:1;'>🚫</div>"
        "<div style='font-size:1.3rem; font-weight:700; color:#991b1b; "
        "margin-top:0.5rem;'>Reject Vendor Ini?</div>"
        "<div style='font-size:0.85rem; color:#78716c; margin-top:0.35rem;'>"
        "Ayat di bawah akan dipaparkan kepada vendor.</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div style='background:#fef2f2; border:1px solid #fecaca; "
        f"border-radius:10px; padding:0.8rem 1rem; margin:0.5rem 0;'>"
        f"<div style='font-size:1rem; font-weight:700; color:#991b1b;'>"
        f"🚗 {plate} — {vendor_name}</div>"
        f"<div style='font-size:0.82rem; color:#7f1d1d; margin-top:0.2rem;'>"
        f"Kategori: {vendor_type}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown("")

    existing_note = ""
    vendor_row = df[df[COL_PLATE] == plate]
    if not vendor_row.empty:
        val = vendor_row.iloc[0].get("Notes", "")
        if pd.notna(val) and str(val).strip() and str(val).strip().lower() not in ("nan", "none", "null"):
            existing_note = str(val).strip()

    note_key = f"reject_note_{plate}"
    if note_key not in st.session_state:
        st.session_state[note_key] = existing_note

    tpl_key = f"reject_tpl_{plate}"
    if tpl_key not in st.session_state:
        st.session_state[tpl_key] = "Custom (taip sendiri)"

    st.selectbox(
        "Pilih template ayat:",
        options=list(REJECT_TEMPLATES.keys()),
        key=tpl_key,
        on_change=_on_reject_tpl_change,
        args=(plate,),
    )

    reject_note = st.text_area(
        "Ayat untuk vendor (boleh edit):",
        key=note_key,
        height=160,
        help="Ayat ini akan dipaparkan di page Semak Kelayakan.",
    )

    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🚫 Ya, Reject", type="primary", use_container_width=True,
                     key=f"dlg_reject_unpaid_yes_{plate}"):
            if not reject_note.strip():
                st.warning("⚠️ Sila masukkan ayat untuk vendor.")
            else:
                df.loc[df[COL_PLATE] == plate, "Status"] = "Rejected"
                df.loc[df[COL_PLATE] == plate, "Notes"] = reject_note.strip()
                safe_update(conn, df, sheet_name="Vendors")
                log_action(conn, ADMIN_NAME, "REJECT_UNPAID", plate,
                           f"Tolak (belum bayar): {vendor_name}")
                st.session_state.pop(note_key, None)
                st.session_state.pop(tpl_key, None)
                st.toast(f"🚫 {plate} telah direject", icon="🚫")
                st.rerun()
    with col2:
        if st.button("Batal", use_container_width=True, key=f"dlg_reject_unpaid_no_{plate}"):
            st.session_state.pop(note_key, None)
            st.session_state.pop(tpl_key, None)
            st.rerun()


@st.dialog("🚫 Cancel Vendor (Dah Bayar)", width="large")
def cancel_paid_dialog(plate, vendor_name, vendor_type):
    st.markdown(
        "<div style='text-align:center; padding:0.5rem 0 1rem 0;'>"
        "<div style='font-size:3rem; line-height:1;'>🚫</div>"
        "<div style='font-size:1.3rem; font-weight:700; color:#991b1b; "
        "margin-top:0.5rem;'>Cancel Vendor Ini?</div>"
        "<div style='font-size:0.85rem; color:#78716c; margin-top:0.35rem;'>"
        "Vendor ini <b>dah bayar</b>. Status akan ditukar ke <b>Cancelled</b>."
        "</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div style='background:#fef2f2; border:1px solid #fecaca; "
        f"border-radius:10px; padding:0.8rem 1rem; margin:0.5rem 0;'>"
        f"<div style='font-size:1rem; font-weight:700; color:#991b1b;'>"
        f"🚗 {plate} — {vendor_name}</div>"
        f"<div style='font-size:0.82rem; color:#7f1d1d; margin-top:0.2rem;'>"
        f"Kategori: {vendor_type}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    info = get_vendor_payment_info(plate)
    ts_display = format_timestamp_display(info.get("timestamp", ""))
    proof_url = info.get("proof_url", "")

    if proof_url:
        st.caption(f"💰 Bukti bayaran: [Buka 📄]({proof_url}) · {ts_display}")

    st.markdown("---")

    existing_note = ""
    vendor_row = df[df[COL_PLATE] == plate]
    if not vendor_row.empty:
        val = vendor_row.iloc[0].get("Notes", "")
        if pd.notna(val) and str(val).strip() and str(val).strip().lower() not in ("nan", "none", "null"):
            existing_note = str(val).strip()

    note_key = f"cancel_note_{plate}"
    if note_key not in st.session_state:
        st.session_state[note_key] = existing_note

    tpl_key = f"cancel_tpl_{plate}"
    if tpl_key not in st.session_state:
        st.session_state[tpl_key] = "Custom (taip sendiri)"

    st.selectbox(
        "Pilih template ayat untuk vendor:",
        options=list(CANCEL_TEMPLATES.keys()),
        key=tpl_key,
        on_change=_on_cancel_tpl_change,
        args=(plate,),
    )

    cancel_note = st.text_area(
        "Ayat untuk vendor (boleh edit):",
        key=note_key,
        height=140,
        help="Ayat ini akan dipaparkan di page Semak Kelayakan.",
    )

    st.markdown("---")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🚫 Ya, Cancel", type="primary", use_container_width=True,
                     key=f"dlg_cancel_paid_yes_{plate}"):
            if not cancel_note.strip():
                st.warning("⚠️ Sila masukkan ayat untuk vendor.")
            else:
                df.loc[df[COL_PLATE] == plate, "Status"] = "Cancelled"
                df.loc[df[COL_PLATE] == plate, "Notes"] = cancel_note.strip()
                safe_update(conn, df, sheet_name="Vendors")
                log_action(
                    conn, ADMIN_NAME, "CANCEL_PAID", plate,
                    f"Cancel (dah bayar): {vendor_name}"
                )
                st.session_state.pop(note_key, None)
                st.session_state.pop(tpl_key, None)
                st.toast(f"🚫 {plate} telah dicancel", icon="🚫")
                st.rerun()
    with col2:
        if st.button("Batal", use_container_width=True, key=f"dlg_cancel_paid_no_{plate}"):
            st.session_state.pop(note_key, None)
            st.session_state.pop(tpl_key, None)
            st.rerun()


@st.dialog("Sahkan Penolakan")
def confirm_cancel_all_dialog(count):
    st.warning(f"Anda akan **reject {count}** vendor yang belum bayar.")
    st.caption("Status akan ditukar ke **Rejected** dengan ayat default di bawah.")
    st.write("Tindakan ini tidak boleh diundur.")

    default_reason = (
        "Maaf, tempahan slot anda telah dibatalkan kerana bayaran tidak "
        "diterima sebelum tarikh akhir yang ditetapkan. Slot anda kini "
        "telah dibuka semula kepada vendor lain. Terima kasih atas "
        "minat anda. 🙏"
    )

    bulk_reason = st.text_area(
        "Ayat untuk vendor (boleh edit):",
        value=default_reason,
        height=140,
        key="bulk_cancel_reason",
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Ya, Reject Semua", type="primary", use_container_width=True, key="dlg_cancel_yes"):
            if not bulk_reason.strip():
                st.warning("⚠️ Sila masukkan ayat untuk vendor.")
            else:
                mask = (df["Status"] == "Approved") & (~df["Paid"])
                df.loc[mask, "Status"] = "Rejected"
                df.loc[mask, "Notes"] = bulk_reason.strip()
                safe_update(conn, df, sheet_name="Vendors")
                log_action(conn, ADMIN_NAME, "REJECT_ALL_UNPAID", "-",
                           f"{count} vendor belum bayar ditolak")
                st.toast(f"✅ {count} vendor telah ditolak", icon="✅")
                st.rerun()
    with col2:
        if st.button("Batal", use_container_width=True, key="dlg_cancel_no"):
            st.rerun()


@st.dialog("🗑️ Sahkan Padam", width="large")
def confirm_delete_dialog(plate, vendor_name, target_index):
    st.markdown(
        "<div style='text-align:center; padding:0.5rem 0 1rem 0;'>"
        "<div style='font-size:3rem; line-height:1;'>🗑️</div>"
        "<div style='font-size:1.3rem; font-weight:700; color:#991b1b; "
        "margin-top:0.5rem;'>Padam Vendor Ini?</div>"
        "<div style='font-size:0.85rem; color:#78716c; margin-top:0.35rem;'>"
        "Rekod akan dipadam <b>kekal</b> dari Google Sheet. "
        "Tindakan ini <b>tidak boleh diundur</b>.</div>"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"<div style='background:#fef2f2; border:1px solid #fecaca; "
        f"border-radius:10px; padding:0.8rem 1rem; margin:0.5rem 0;'>"
        f"<div style='font-size:1rem; font-weight:700; color:#991b1b;'>"
        f"🚗 {plate} — {vendor_name}</div>"
        f"</div>",
        unsafe_allow_html=True,
    )

    st.warning("⚠️ Pastikan ini baris yang betul (kalau ada duplicate plate).")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗑️ Ya, Padam", type="primary", use_container_width=True,
                     key=f"dlg_delete_yes_{plate}_{target_index}"):
            try:
                df.drop(index=target_index, inplace=True)
                df.reset_index(drop=True, inplace=True)
                safe_update(conn, df, sheet_name="Vendors")
                log_action(
                    conn, ADMIN_NAME, "DELETE", plate,
                    f"Padam: {vendor_name} (index: {target_index})"
                )
                st.toast(f"🗑️ {plate} telah dipadam", icon="🗑️")
                st.rerun()
            except KeyError:
                st.error("❌ Baris tidak dijumpai — mungkin sudah dipadam. Refresh page.")

    with col2:
        if st.button("Batal", use_container_width=True, key=f"dlg_delete_no_{plate}_{target_index}"):
            st.rerun()


@st.dialog("Edit Maklumat Vendor", width="large")
def edit_vendor_dialog(plate):
    vendor = df[df[COL_PLATE] == plate].iloc[0]
    st.caption(f"Mengedit rekod untuk: **{plate}**")

    new_plate = st.text_input("No. Plate", value=str(vendor.get(COL_PLATE, "")))
    new_name = st.text_input("Nama Perniagaan", value=str(vendor.get(COL_NAME, "")))
    new_phone = st.text_input("No. Telefon", value=format_phone_display(vendor.get(COL_PHONE, "")))

    type_options = ["Car Boot Sales", "F&B", "Food Truck", "Arts/Crafts & Others"]
    curr_type = str(vendor.get(COL_TYPE, "Car Boot Sales"))
    type_idx = type_options.index(curr_type) if curr_type in type_options else 0
    new_type = st.selectbox("Kategori", options=type_options, index=type_idx)

    status_options = ["Pending", "Approved", "Rejected", "Cancelled"]
    curr_status = str(vendor.get("Status", "Pending")).strip().title()
    status_idx = status_options.index(curr_status) if curr_status in status_options else 0
    new_status = st.selectbox("Status Permohonan", options=status_options, index=status_idx)

    existing_note = str(vendor.get("Notes", "") or "")
    new_note = st.text_area("Ayat / Nota Admin (Vendor akan nampak di page Semak)", value=existing_note, height=100)

    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Simpan", type="primary", use_container_width=True):
            idx = df[df[COL_PLATE] == plate].index[0]

            old_plate = df.at[idx, COL_PLATE]
            old_status = df.at[idx, "Status"]
            old_note = df.at[idx, "Notes"]

            df.at[idx, COL_PLATE] = new_plate.upper()
            df.at[idx, COL_NAME] = new_name
            df.at[idx, COL_PHONE] = new_phone
            df.at[idx, COL_TYPE] = new_type
            df.at[idx, "Status"] = new_status
            df.at[idx, "Notes"] = new_note.strip()

            conn.update(data=df, spreadsheet=SHEET_URL)

            changes = []
            if old_plate != new_plate.upper(): changes.append(f"Plate: '{old_plate}' → '{new_plate.upper()}'")
            if old_status != new_status: changes.append(f"Status: '{old_status}' → '{new_status}'")
            if old_note != new_note.strip(): changes.append("Ubah Ayat/Nota")

            if changes:
                log_action(conn, ADMIN_NAME, "EDIT", new_plate.upper(), " | ".join(changes))

            st.success("✅ Maklumat berjaya dikemaskini!")
            st.rerun()
    with c2:
        if st.button("Batal", use_container_width=True):
            st.rerun()


# ============================================================
# SECTION 1 — DASHBOARD
# ============================================================
if show_section("1️⃣ Dashboard"):
    cb_approved = count_approved(**{COL_TYPE: CAT_CARBOOT})
    fb_approved = count_approved(**{COL_TYPE: CAT_FB})
    ft_approved = count_approved(**{COL_TYPE: CAT_FT})
    ot_approved = others_approved()

    cb_pending = count_pending(**{COL_TYPE: CAT_CARBOOT})
    fb_pending = count_pending(**{COL_TYPE: CAT_FB})
    ft_pending = count_pending(**{COL_TYPE: CAT_FT})
    ot_pending = others_pending()

    total_approved = cb_approved + fb_approved + ft_approved + ot_approved
    total_pending = cb_pending + fb_pending + ft_pending + ot_pending
    total_limit = CAR_BOOT_LIMIT + FB_OVERALL_LIMIT + FT_LIMIT + OTHERS_LIMIT

    section_header("1", "Dashboard", "Ringkasan slot & permohonan vendor", f"{total_approved} / {total_limit}")

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Car Boot", f"{cb_approved} / {CAR_BOOT_LIMIT}",
              f"⏳ {cb_pending} pending" if cb_pending else None, delta_color="off")
    c2.metric("F&B", f"{fb_approved} / {FB_OVERALL_LIMIT}",
              f"⏳ {fb_pending} pending" if fb_pending else None, delta_color="off")
    c3.metric("Food Truck", f"{ft_approved} / {FT_LIMIT}",
              f"⏳ {ft_pending} pending" if ft_pending else None, delta_color="off")
    c4.metric("Others", f"{ot_approved} / {OTHERS_LIMIT}",
              f"⏳ {ot_pending} pending" if ot_pending else None, delta_color="off")
    c5.metric("Total", f"{total_approved} / {total_limit}",
              f"⏳ {total_pending} pending" if total_pending else None, delta_color="off")

    st.markdown("")
    cb_committed = cb_approved + cb_pending
    fb_committed = fb_approved + fb_pending
    ft_committed = ft_approved + ft_pending
    ot_committed = ot_approved + ot_pending
    total_committed = total_approved + total_pending

    pc1, pc2, pc3, pc4, pc5 = st.columns(5)
    with pc1:
        st.caption("**Car Boot**")
        st.progress(min(cb_committed / CAR_BOOT_LIMIT, 1.0), text=f"{cb_committed}/{CAR_BOOT_LIMIT}")
    with pc2:
        st.caption("**F&B**")
        st.progress(min(fb_committed / FB_OVERALL_LIMIT, 1.0), text=f"{fb_committed}/{FB_OVERALL_LIMIT}")
    with pc3:
        st.caption("**Food Truck**")
        st.progress(min(ft_committed / FT_LIMIT, 1.0), text=f"{ft_committed}/{FT_LIMIT}")
    with pc4:
        st.caption("**Crafts & Others**")
        st.progress(min(ot_committed / OTHERS_LIMIT, 1.0), text=f"{ot_committed}/{OTHERS_LIMIT}")
    with pc5:
        st.caption("**Total**")
        st.progress(min(total_committed / total_limit, 1.0), text=f"{total_committed}/{total_limit}")

    st.caption(f"📅 Event: **{EVENT_DATE.strftime('%d %b %Y')}** &nbsp;·&nbsp; ✅ Approved &nbsp;·&nbsp; ⏳ Pending")

    st.markdown("---")
    sub_header("Pecahan Kategori F&B")
    st.caption(f"Had: **{FB_CATEGORY_LIMIT}** vendor per kategori")

    rows = []
    for cat in FB_CATEGORIES:
        a = df[(df[COL_TYPE] == CAT_FB) & (df[COL_CAT] == cat) & (df["Status"] == "Approved")].shape[0]
        p = df[(df[COL_TYPE] == CAT_FB) & (df[COL_CAT] == cat) & (df["Status"] == "Pending")].shape[0]
        committed_n = a + p
        left = max(0, FB_CATEGORY_LIMIT - committed_n)
        if left == 0:
            status_text = "🔴 Penuh"
        elif left <= 2:
            status_text = "🟡 Hampir Penuh"
        else:
            status_text = "🟢 Tersedia"
        rows.append({
            "Status": status_text, "Kategori": cat, "Approved": a, "Pending": p,
            "Total": committed_n, "Limit": FB_CATEGORY_LIMIT, "Baki": left,
        })

    fb_df = pd.DataFrame(rows)
    st.dataframe(_df_to_str(fb_df), hide_index=True, use_container_width=True)

    st.divider()


# ============================================================
# SECTION 2 — PERMOHONAN MENUNGGU
# ============================================================
if show_section("2️⃣ Permohonan Menunggu"):
    pending_df = df[df["Status"] == "Pending"]
    section_header("2", "Permohonan Menunggu", "Semak & luluskan permohonan vendor baru", len(pending_df))

    form_url = active_event.get("google_form_responses_url", "")

    if form_url:
        st.markdown(f"""
        <div style="
            background: #fafaf9;
            border: 1px solid #e7e5e4;
            border-radius: 10px;
            padding: 0.75rem 1rem;
            margin-bottom: 1.25rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
        ">
            <div style="font-size: 0.85rem; color: #57534e;">
                📋 <b>Response Google Form</b> — buka Responses tab untuk urus response asal
            </div>
            <a href="{form_url}" target="_blank" style="
                background-color: #78350f;
                color: #ffffff;
                padding: 0.5rem 1rem;
                border-radius: 8px;
                text-decoration: none;
                font-weight: 600;
                font-size: 0.82rem;
                white-space: nowrap;
            ">Buka Form →</a>
        </div>
        """, unsafe_allow_html=True)

    products_col = _get_products_col(df)
    remark_col = _get_remark_col(df)

    if pending_df.empty:
        st.markdown(
            "<div class='empty-state'>"
            "<div class='empty-state-icon'>📭</div>"
            "<div class='empty-state-text'>Tiada permohonan yang menunggu.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        f_col1, f_col2, f_col3 = st.columns([2, 3, 1])

        with f_col1:
            type_options = ["Semua", "Car Boot Sales", "F&B", "Food Truck", "Arts/Crafts & Others"]
            type_filter = st.selectbox("Kategori", options=type_options, key="pending_type_filter")

        with f_col2:
            search_query = st.text_input(
                "Cari",
                placeholder="No. Plate / Nama / Telefon",
                key="pending_search",
            ).strip()

        with f_col3:
            st.markdown(
                "<div style='height: 1.85rem;'></div>"
                f"<div style='font-size: 0.85rem; color: #78716c; text-align: right;'>"
                f"<b>{len(pending_df)}</b> permohonan</div>",
                unsafe_allow_html=True,
            )

        filtered = pending_df.copy()
        if type_filter != "Semua":
            filtered = filtered[filtered[COL_TYPE] == type_filter]
        if search_query:
            q = search_query.lower()
            filtered = filtered[
                filtered[COL_PLATE].astype(str).str.lower().str.contains(q, na=False)
                | filtered[COL_NAME].astype(str).str.lower().str.contains(q, na=False)
                | filtered[COL_PHONE].astype(str).str.lower().str.contains(q, na=False)
            ]

        if filtered.empty:
            st.warning("Tiada permohonan sepadan dengan tapisan anda.")
        else:
            list_height = min(max(len(filtered) * 340, 340), 1200)

            with st.container(height=list_height, border=False):
                for idx, (_, row) in enumerate(filtered.iterrows()):
                    plate = row[COL_PLATE]
                    name = row[COL_NAME]
                    v_type = row[COL_TYPE]
                    v_cat = clean_cat_str(row.get(COL_CAT, ""))
                    phone = format_phone_display(row[COL_PHONE])

                    with st.container(border=True):
                        badge_cat = f" <span class='badge badge-neutral'>{v_cat}</span>" if v_cat else ""

                        st.markdown(
                            f"<div style='font-size: 1.05rem; font-weight: 700; color: #0c0a09; "
                            f"margin-bottom: 0.35rem; letter-spacing: -0.01em;'>"
                            f"📋 {plate} — {name}</div>"
                            f"<div style='font-size: 0.85rem; color: #57534e; margin-bottom: 0.2rem;'>"
                            f"<span class='badge badge-info'>{v_type}</span>"
                            f"{badge_cat}"
                            f"</div>"
                            f"<div style='font-size: 0.85rem; color: #78716c; margin-bottom: 0.5rem;'>"
                            f"📞 {phone}</div>",
                            unsafe_allow_html=True,
                        )

                        products_text = clean_products_str(row.get(products_col, "")) if products_col else ""
                        if products_text:
                            st.markdown(
                                f"<div style='font-size:0.72rem; font-weight:700; color:#78350f; "
                                f"text-transform:uppercase; letter-spacing:0.06em; margin:0.5rem 0 0.35rem 0;'>"
                                f"🛍️ Senarai Produk</div>"
                                f"<div class='product-box'>{products_text}</div>",
                                unsafe_allow_html=True,
                            )
                        else:
                            st.caption("🛍️ _(Tiada senarai produk diisi)_")

                        remark_text = clean_text(row.get(remark_col, "")) if remark_col else ""
                        st.markdown(
                            f"<div style='font-size:0.72rem; font-weight:700; color:#92400e; "
                            f"text-transform:uppercase; letter-spacing:0.06em; margin:0.5rem 0 0.35rem 0;'>"
                            f"📝 Remark Vendor</div>",
                            unsafe_allow_html=True,
                        )
                        if remark_text:
                            st.markdown(f"<div class='remark-box'>{remark_text}</div>", unsafe_allow_html=True)
                        else:
                            st.caption("_(Tiada remark dari vendor)_")

                        b1, b2, b3, _ = st.columns([1, 1, 1, 3])

                        with b1:
                            if st.button("✓ Lulus", type="primary", use_container_width=True, key=f"approve_{plate}_{idx}"):
                                confirm_approve_dialog(plate, name)
                        with b2:
                            if st.button("✗ Tolak", use_container_width=True, key=f"reject_{plate}_{idx}"):
                                confirm_reject_dialog(plate, name)
                        with b3:
                            if st.button("✎ Edit", use_container_width=True, key=f"edit_{plate}_{idx}"):
                                edit_vendor_dialog(plate)

    st.divider()


# ============================================================
# SECTION 3 — SAHKAN BAYARAN
# ============================================================
if show_section("3️⃣ Rekod Bayaran (Baru)"):
    candidates = df[
        (~df["Paid"]) &
        (df["Status"].isin(["Pending", "Approved"]))
    ]

    remark_col = _get_remark_col(df)

    pending_verify = []
    for _, row in candidates.iterrows():
        plate = row[COL_PLATE]
        info = get_vendor_payment_info(plate)
        proof_url = info.get("proof_url", "")
        v_type = str(row.get(COL_TYPE, "")).strip()

        if proof_url:
            pending_verify.append({
                "Plate": plate,
                "Nama": row[COL_NAME],
                "Telefon": format_phone_display(row.get(COL_PHONE, "")),
                "Kategori": v_type,
                "F&B Category": clean_cat_str(row.get(COL_CAT, "")) or "—",
                "Remark": clean_text(row.get(remark_col, "")) if remark_col else "",
                "Lot": format_lot_display(info, v_type),
                "Status": str(row.get("Status", "")).strip(),
                "Timestamp": format_timestamp_display(info.get("timestamp", "")),
                "Bukti": proof_url,
            })

    section_header("3", "Sahkan Bayaran",
                   "Vendor yang sudah upload bukti bayaran — tick & sahkan",
                   len(pending_verify))

    if not pending_verify:
        st.markdown(
            "<div class='empty-state'>"
            "<div class='empty-state-icon'>✅</div>"
            "<div class='empty-state-text'>Tiada bayaran yang perlu disahkan.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        new_df = pd.DataFrame(pending_verify)

        new_filter_col, _ = st.columns([1, 3])
        with new_filter_col:
            new_category_filter = st.selectbox(
                "Kategori",
                options=["Semua", "Car Boot Sales", "F&B", "Food Truck", "Arts/Crafts & Others"],
                key="new_pay_filter_category",
            )

        if new_category_filter != "Semua":
            new_df = new_df[new_df["Kategori"] == new_category_filter]

        if new_df.empty:
            st.info("Tiada vendor dalam kategori ini.")
        else:
            st.caption(f"Menunjukkan **{len(new_df)}** vendor menunggu pengesahan bayaran.")

            new_df = new_df.sort_values(["Kategori", "Plate"]).reset_index(drop=True)

            new_df.insert(0, "✓", False)

            editor_cols = ["✓", "Bukti", "Plate", "Nama", "Telefon",
                           "Kategori", "F&B Category", "Remark", "Lot",
                           "Status", "Timestamp"]
            editor_df = new_df[editor_cols].copy()

            for c in ["Plate", "Nama", "Telefon", "Kategori", "F&B Category",
                      "Remark", "Lot", "Status", "Timestamp"]:
                editor_df[c] = editor_df[c].astype(str)

            edited = st.data_editor(
                editor_df,
                hide_index=True,
                use_container_width=True,
                key="verify_payment_editor",
                column_config={
                    "✓": st.column_config.CheckboxColumn(
                        "✓", width="small", default=False,
                    ),
                    "Bukti": st.column_config.LinkColumn(
                        "Bukti", display_text="Buka 📄", width="small",
                    ),
                    "Plate": st.column_config.TextColumn("Plate", width="small"),
                    "Nama": st.column_config.TextColumn("Nama", width="medium"),
                    "Telefon": st.column_config.TextColumn("Telefon", width="small"),
                    "Kategori": st.column_config.TextColumn("Kategori", width="medium"),
                    "F&B Category": st.column_config.TextColumn("F&B Cat", width="small"),
                    "Remark": st.column_config.TextColumn("Remark", width="medium"),
                    "Lot": st.column_config.TextColumn("Lot", width="small"),
                    "Status": st.column_config.TextColumn("Status", width="small"),
                    "Timestamp": st.column_config.TextColumn("Timestamp", width="medium"),
                },
                disabled=["Bukti", "Plate", "Nama", "Telefon", "Kategori",
                          "F&B Category", "Remark", "Lot", "Status", "Timestamp"],
            )

            ticked = edited[edited["✓"] == True]

            st.markdown("")

            cta1, cta2 = st.columns([2, 1])
            with cta1:
                st.caption(
                    f"**{len(ticked)}** vendor ditick untuk disahkan."
                    if len(ticked) else "Tick ✓ pada baris yang nak disahkan."
                )
            with cta2:
                if st.button(
                    f"💰 Sahkan Bayaran ({len(ticked)})",
                    type="primary",
                    use_container_width=True,
                    key="verify_payment_btn",
                    disabled=(len(ticked) == 0),
                ):
                    plates_to_verify = ticked["Plate"].tolist()
                    names_map = dict(zip(ticked["Plate"], ticked["Nama"]))
                    lots_map = dict(zip(ticked["Plate"], ticked["Lot"]))

                    for p in plates_to_verify:
                        df.loc[df[COL_PLATE] == p, "Paid"] = True
                        df.loc[df[COL_PLATE] == p, "Status"] = "Approved"

                    safe_update(conn, df, sheet_name="Vendors")

                    for p in plates_to_verify:
                        log_action(conn, ADMIN_NAME, "VERIFY_PAYMENT", p,
                                   f"Sahkan bayaran: {names_map.get(p, '')} | Lot: {lots_map.get(p, '—')}")

                    st.toast(f"💰 {len(plates_to_verify)} vendor disahkan", icon="💰")
                    st.rerun()

            st.markdown("")
            st.caption(
                "💡 Klik **Buka 📄** untuk tengok bukti bayaran dulu, "
                "kemudian tick ✓ dan tekan butang sahkan."
            )

    st.divider()


# ============================================================
# SECTION 4 — BAYARAN PENDING (Approved + Belum Bayar)
# ============================================================
cutoff_date = EVENT_DATE - timedelta(days=PAYMENT_DEADLINE_DAYS)

if show_section("4️⃣ Bayaran Pending"):
    today = date.today()
    days_left = (cutoff_date - today).days

    unpaid_base = df[(df["Status"] == "Approved") & (~df["Paid"])]
    section_header("4", "Bayaran Pending",
                   f"Vendor diluluskan yang belum bayar — deadline {cutoff_date.strftime('%d %b %Y')}",
                   len(unpaid_base))

    if today > cutoff_date:
        st.caption(f"⚠️ Deadline telah berlalu ({abs(days_left)} hari lepas)")
    else:
        st.caption(f"📅 Deadline — {days_left} hari lagi")

    st.markdown("")

    filter_col1, _ = st.columns([1, 3])
    with filter_col1:
        unpaid_category_filter = st.selectbox(
            "Kategori",
            options=["Semua", "Car Boot Sales", "F&B", "Food Truck", "Arts/Crafts & Others"],
            key="unpaid_category_filter",
        )

    unpaid = unpaid_base.copy()
    if unpaid_category_filter != "Semua":
        unpaid = unpaid[unpaid[COL_TYPE] == unpaid_category_filter]

    unpaid = unpaid[unpaid[COL_PLATE].apply(lambda p: get_vendor_payment_info(p).get("proof_url") is None)]

    if unpaid.empty:
        st.success("✅ Semua vendor yang diluluskan telah membuat bayaran.")
    else:
        st.warning(f"⚠️ **{len(unpaid)}** vendor belum membuat bayaran.")

        remark_col = _get_remark_col(df)
        unpaid_display = unpaid[[COL_PLATE, COL_NAME, COL_PHONE, COL_TYPE, COL_CAT, COL_REMARK]].copy()
        unpaid_display[COL_PHONE] = unpaid_display[COL_PHONE].apply(format_phone_display)
        st.dataframe(_df_to_str(unpaid_display), hide_index=True, use_container_width=True)

        st.markdown("")
        sub_header("🚫 Reject Vendor (Belum Bayar)")

        reject_options = ["— Pilih vendor —"] + [
            f"{row[COL_PLATE]} — {row[COL_NAME]}" for _, row in unpaid.iterrows()
        ]

        rc1, rc2 = st.columns([3, 1])
        with rc1:
            reject_choice = st.selectbox(
                "Vendor",
                options=reject_options,
                key="reject_unpaid_select_s2",
                label_visibility="collapsed",
            )
        with rc2:
            if st.button("🚫 Reject", type="primary", use_container_width=True, key="reject_unpaid_btn_s2"):
                if reject_choice and reject_choice != "— Pilih vendor —":
                    plate_pick = reject_choice.split(" — ")[0]
                    row_pick = unpaid[unpaid[COL_PLATE] == plate_pick].iloc[0]
                    reject_unpaid_dialog(plate_pick, row_pick[COL_NAME], row_pick[COL_TYPE])
                else:
                    st.error("Sila pilih vendor.")

        st.markdown("")

        if st.button(f"Reject Semua Yang Belum Bayar ({len(unpaid)})",
                     type="secondary", key="cancel_all_s2"):
            confirm_cancel_all_dialog(len(unpaid))

    st.divider()


# ============================================================
# SECTION 5 — VENDOR DILULUSKAN (Approved + Paid)
# ============================================================
if show_section("5️⃣ Vendor Diluluskan"):
    approved_paid = df[(df["Status"] == "Approved") & (df["Paid"])]
    section_header("5", "Vendor Diluluskan",
                   "Vendor yang telah diluluskan & disahkan bayaran",
                   len(approved_paid))

    if approved_paid.empty:
        st.markdown(
            "<div class='empty-state'>"
            "<div class='empty-state-icon'>✅</div>"
            "<div class='empty-state-text'>Belum ada vendor yang disahkan bayaran.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        total_car_boot = len(approved_paid[approved_paid[COL_TYPE] == CAT_CARBOOT])
        total_fb = len(approved_paid[approved_paid[COL_TYPE] == CAT_FB])
        total_ft = len(approved_paid[approved_paid[COL_TYPE] == CAT_FT])
        total_ot = len(approved_paid[~approved_paid[COL_TYPE].isin([CAT_CARBOOT, CAT_FB, CAT_FT])])

        mc1, mc2, mc3, mc4, mc5 = st.columns(5)
        mc1.metric("Car Boot", total_car_boot)
        mc2.metric("F&B", total_fb)
        mc3.metric("Food Truck", total_ft)
        mc4.metric("Others", total_ot)
        mc5.metric("Total", len(approved_paid))

        st.markdown("---")

        vf1, vf2 = st.columns([1, 3])
        with vf1:
            vd_category_filter = st.selectbox(
                "Kategori",
                options=["Semua", "Car Boot Sales", "F&B", "Food Truck", "Arts/Crafts & Others"],
                key="vd_category_filter",
            )

        vd_df = approved_paid.copy()
        if vd_category_filter != "Semua":
            vd_df = vd_df[vd_df[COL_TYPE] == vd_category_filter]

        if vd_df.empty:
            st.info("Tiada vendor dalam kategori ini.")
        else:
            remark_col = _get_remark_col(df)
            vd_rows = []
            for _, row in vd_df.iterrows():
                plate = row[COL_PLATE]
                info = get_vendor_payment_info(plate)

                row_type = str(row[COL_TYPE]).strip()
                if row_type == CAT_CARBOOT:
                    lot_val = info["parking_lot"]
                elif row_type == CAT_FB:
                    lot_val = info["fnb_lot"]
                elif row_type == CAT_FT:
                    lot_val = info.get("ft_lot", "") or info["fnb_lot"]
                elif row_type == CAT_ARTS:
                    lot_val = info["arts_lot"]
                else:
                    lot_val = info["parking_lot"] or info["fnb_lot"]

                vd_rows.append({
                    "Plate": plate,
                    "Nama": row[COL_NAME],
                    "Telefon": format_phone_display(row.get(COL_PHONE, "")),
                    "Kategori": row_type,
                    "F&B Category": clean_cat_str(row.get(COL_CAT, "")) or "—",
                    "Remark": clean_text(row.get(remark_col, "")) if remark_col else "",
                    "Lot": lot_val or "—",
                    "Bukti": info.get("proof_url", "") or "—",
                })

            vd_display = pd.DataFrame(vd_rows)

            for c in vd_display.columns:
                if c != "Bukti":
                    vd_display[c] = vd_display[c].astype(str)

            st.caption(f"Menunjukkan **{len(vd_display)}** vendor yang telah disahkan bayaran.")

            vd_height = min(max(len(vd_display) * 35 + 45, 250), 600)

            st.dataframe(
                vd_display,
                hide_index=True,
                use_container_width=True,
                height=vd_height,
                column_config={
                    "Plate": st.column_config.TextColumn("Plate", width="small"),
                    "Nama": st.column_config.TextColumn("Nama", width="medium"),
                    "Telefon": st.column_config.TextColumn("Telefon", width="small"),
                    "Kategori": st.column_config.TextColumn("Kategori", width="medium"),
                    "F&B Category": st.column_config.TextColumn("F&B Category", width="medium"),
                    "Remark": st.column_config.TextColumn("Remark", width="medium"),
                    "Lot": st.column_config.TextColumn("Lot", width="small"),
                    "Bukti": st.column_config.LinkColumn("Bukti", display_text="Buka 📄", width="small"),
                },
            )

    st.divider()


# ============================================================
# SECTION 6 — SEMUA VENDOR
# ============================================================
if show_section("6️⃣ Semua Vendor"):
    section_header("6", "Semua Vendor", "Senarai penuh vendor + muat turun CSV", len(df))

    form_url  = active_event.get("google_form_responses_url", "")
    sheet_url = active_event.get("sheet_url", "")

    quick_col1, quick_col2 = st.columns(2)
    with quick_col1:
        if form_url:
            st.markdown(f"""
            <a href="{form_url}" target="_blank" style="
                display: flex; align-items: center; justify-content: center; gap: 0.5rem;
                background-color: #78350f; color: #ffffff; padding: 0.6rem 1rem;
                border-radius: 10px; text-decoration: none; font-weight: 600; font-size: 0.85rem;
            ">📋 Buka Google Form Responses</a>
            """, unsafe_allow_html=True)
    with quick_col2:
        if sheet_url:
            st.markdown(f"""
            <a href="{sheet_url}" target="_blank" style="
                display: flex; align-items: center; justify-content: center; gap: 0.5rem;
                background-color: #ffffff; color: #78350f; padding: 0.6rem 1rem;
                border-radius: 10px; text-decoration: none; font-weight: 600; font-size: 0.85rem;
                border: 1px solid #d6c4a3;
            ">📊 Buka Google Sheet</a>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)
    st.markdown("---")

    all_f1, all_f2, all_f3 = st.columns([2, 2, 3])

    with all_f1:
        status_options = df["Status"].dropna().unique().tolist()
        status_filter = st.multiselect(
            "Status", options=status_options, default=status_options, key="all_status_filter"
        )
    with all_f2:
        all_category_filter = st.selectbox(
            "Kategori",
            options=["Semua", "Car Boot Sales", "F&B", "Food Truck", "Arts/Crafts & Others"],
            key="all_category_filter",
        )
    with all_f3:
        all_search = st.text_input(
            "🔍 Cari (Plate / Nama / Telefon)",
            placeholder="Contoh: PJL3465 atau Cute Club",
            key="all_search",
        ).strip()

    filtered_all = df[df["Status"].isin(status_filter)]

    if all_category_filter != "Semua":
        filtered_all = filtered_all[filtered_all[COL_TYPE] == all_category_filter]

    if all_search:
        q = all_search.lower()
        filtered_all = filtered_all[
            filtered_all[COL_PLATE].astype(str).str.lower().str.contains(q, na=False)
            | filtered_all[COL_NAME].astype(str).str.lower().str.contains(q, na=False)
            | filtered_all[COL_PHONE].astype(str).str.lower().str.contains(q, na=False)
        ]

    display_df = filtered_all.copy()
    display_df["Timestamp"] = display_df[COL_PLATE].apply(
        lambda p: format_timestamp_display(get_vendor_payment_info(p)["timestamp"]))
    display_df["Parking Lot"] = display_df[COL_PLATE].apply(
        lambda p: get_vendor_payment_info(p)["parking_lot"] or "-")
    display_df["F&B Lot"] = display_df[COL_PLATE].apply(
        lambda p: get_vendor_payment_info(p)["fnb_lot"] or "-")
    display_df["Food Truck Lot"] = display_df[COL_PLATE].apply(
        lambda p: get_vendor_payment_info(p).get("ft_lot", "") or "-")
    display_df["Arts & Crafts Lot"] = display_df[COL_PLATE].apply(
        lambda p: get_vendor_payment_info(p)["arts_lot"] or "-")

    display_df["Upload Bukti Bayaran"] = display_df[COL_PLATE].apply(
        lambda p: get_vendor_payment_info(p).get("proof_url") or None
    )

    drop_exact = {
        "Media Sosial Perniagaan (Jika Ada)",
        "Notes", "TOTAL PRICE", "Jenis Model Kenderaan", "Email address", "Nama/Name",
    }
    drop_contains = [
        "Media Sosial Perniagaan", "Jenis Model Kenderaan", "Email address",
        "TERMA DAN SYARAT", "IC (",
    ]

    def _should_drop(col_name):
        cname = str(col_name).strip()
        if cname in drop_exact:
            return True
        for pat in drop_contains:
            if pat in cname:
                return True
        if cname == "Notes" or cname == "":
            return True
        if cname.startswith("Unnamed:"):
            return True
        if re.fullmatch(r"Column\s*\d+", cname, flags=re.IGNORECASE):
            return True
        if cname.lower() in ("nan", "none", "nat", "null"):
            return True
        return False

    display_df = display_df[[c for c in display_df.columns if not _should_drop(c)]]

    if COL_PHONE in display_df.columns:
        display_df[COL_PHONE] = display_df[COL_PHONE].apply(format_phone_display)

    priority_cols = [COL_PLATE, COL_NAME, COL_PHONE, COL_TYPE, COL_CAT, COL_REMARK,
                     "Parking Lot", "F&B Lot", "Food Truck Lot", "Arts & Crafts Lot",
                     "Timestamp", "Upload Bukti Bayaran"]
    ordered_cols = [c for c in priority_cols if c in display_df.columns] + \
                   [c for c in display_df.columns if c not in priority_cols]
    display_df = display_df[ordered_cols]

    for c in display_df.columns:
        if c != "Upload Bukti Bayaran":
            display_df[c] = display_df[c].astype(str)

    display_df["Upload Bukti Bayaran"] = display_df["Upload Bukti Bayaran"].apply(
        lambda x: None if pd.isna(x) or str(x).strip().lower() in ("none", "nan", "") else x
    )

    table_height = min(max(len(display_df) * 35 + 45, 250), 600)
    st.dataframe(
        display_df,
        hide_index=True,
        use_container_width=True,
        height=table_height,
        column_config={
            "Upload Bukti Bayaran": st.column_config.LinkColumn(
                "Upload Bukti Bayaran", display_text="Buka 📄", width="small"
            ),
        },
    )

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    sub_header("🗑️ Padam 1 Baris")
    st.caption("Kalau ada duplicate plate, pilih **baris tepat** untuk dipadam — baris lain akan kekal.")

    display_df_reset = display_df.reset_index(drop=True)
    delete_options = ["— Pilih baris —"] + [
        f"Baris {i+1}: {display_df_reset.iloc[i][COL_PLATE]} — {display_df_reset.iloc[i][COL_NAME]}"
        for i in range(len(display_df_reset))
    ]

    act_col1, act_col2 = st.columns([3, 1])
    with act_col1:
        delete_choice = st.selectbox(
            "Pilih baris untuk dipadam",
            options=delete_options,
            key="delete_row_select",
            label_visibility="collapsed",
        )
    with act_col2:
        if st.button("🗑️ Padam", type="primary", use_container_width=True):
            if delete_choice and delete_choice != "— Pilih baris —":
                idx_pick = delete_options.index(delete_choice) - 1
                row_pick = display_df_reset.iloc[idx_pick]
                plate_pick = row_pick[COL_PLATE]
                name_pick = row_pick[COL_NAME]

                actual_idx = df[(df[COL_PLATE] == plate_pick) & (df[COL_NAME] == name_pick)].index[0]
                confirm_delete_dialog(plate_pick, name_pick, actual_idx)
            else:
                st.error("Sila pilih baris.")

    st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

    # ============================================================
    # DOWNLOAD EXCEL — 4 SHEETS
    # ============================================================
    excel_buffer = io.BytesIO()

    excel_df = display_df.copy()

    source_df = filtered_all.reset_index(drop=True).copy()
    export_df = excel_df.reset_index(drop=True).copy()

    if len(source_df) != len(export_df):
        st.error("Ralat: Bilangan baris data eksport tidak sepadan.")
    else:
        source_status = (
            source_df["Status"]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.casefold()
        )

        source_category = (
            source_df[COL_TYPE]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.casefold()
        )

        approved_mask = source_status.eq("approved")

        carboot_df = export_df.loc[
            (approved_mask & source_category.eq("car boot sales")).to_numpy()
        ].copy()

        arts_df = export_df.loc[
            (approved_mask & source_category.eq("arts/crafts & others")).to_numpy()
        ].copy()

        fnb_df = export_df.loc[
            (approved_mask & source_category.eq("f&b")).to_numpy()
        ].copy()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:

            excel_df.to_excel(
                writer,
                sheet_name="Semua Vendor",
                index=False,
            )

            carboot_df.to_excel(
                writer,
                sheet_name="Approved Car Boot",
                index=False,
            )

            arts_df.to_excel(
                writer,
                sheet_name="Approved Arts Crafts",
                index=False,
            )

            fnb_df.to_excel(
                writer,
                sheet_name="Approved F&B",
                index=False,
            )

        excel_buffer.seek(0)

        st.download_button(
            "📥 Muat Turun Excel",
            data=excel_buffer.getvalue(),
            file_name=(
                f"vendors_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx"
            ),
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            use_container_width=True,
        )


# ============================================================
# SECTION 7 — TINDAKAN ADMIN (Reject / Cancel / Padam)
# ============================================================
if show_section("7️⃣ ⚙️ Tindakan Admin"):
    section_header("7", "Tindakan Admin",
                   "Cari vendor & pilih tindakan (Reject / Cancel / Padam)")

    st.caption(
        "Taip **plate number** (partial OK, contoh `PMV`) untuk cari vendor. "
        "Kemudian tekan butang tindakan pada kad vendor."
    )

    ta_search = st.text_input(
        "🔍 No. Plate",
        placeholder="Contoh: PMV atau PMV9987",
        key="ta_search_input",
    ).strip().upper()

    st.markdown("")

    if not ta_search:
        st.markdown(
            "<div class='empty-state'>"
            "<div class='empty-state-icon'>🔍</div>"
            "<div class='empty-state-text'>Taip plate number untuk cari vendor.</div>"
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        ta_search_clean = clean_plate(ta_search)
        matched = df[df[COL_PLATE].apply(clean_plate).str.contains(ta_search_clean, na=False)]

        if matched.empty:
            st.markdown(
                "<div class='empty-state'>"
                "<div class='empty-state-icon'>❌</div>"
                "<div class='empty-state-text'>Tiada vendor dijumpai dengan plate berkenaan.</div>"
                "</div>",
                unsafe_allow_html=True,
            )
        else:
            st.caption(f"Menunjukkan **{len(matched)}** vendor.")
            st.markdown("")

            remark_col = _get_remark_col(df)

            for idx, (_, row) in enumerate(matched.iterrows()):
                plate = row[COL_PLATE]
                name = row[COL_NAME]
                v_type = row[COL_TYPE]
                v_cat = clean_cat_str(row.get(COL_CAT, ""))
                phone = format_phone_display(row.get(COL_PHONE, ""))
                cur_status = str(row.get("Status", "")).strip()
                cur_paid = bool(row.get("Paid", False))

                cat_str = f" · {v_cat}" if v_cat else ""
                paid_str = "✓ Paid" if cur_paid else "✗ Unpaid"
                paid_color = "#16a34a" if cur_paid else "#dc2626"

                badge_cat_html = f"<span class='badge badge-neutral'>{v_cat}</span>" if v_cat else ""

                with st.container(border=True):
                    st.markdown(
                        f"<div style='font-size: 1.05rem; font-weight: 700; color: #0c0a09; "
                        f"margin-bottom: 0.35rem; letter-spacing: -0.01em;'>"
                        f"🚗 {plate} — {name}</div>"
                        f"<div style='font-size: 0.85rem; color: #57534e; margin-bottom: 0.2rem;'>"
                        f"<span class='badge badge-info'>{v_type}</span> "
                        f"{badge_cat_html}"
                        f"</div>"
                        f"<div style='font-size: 0.85rem; color: #78716c; margin-bottom: 0.35rem;'>"
                        f"📞 {phone}</div>"
                        f"<div style='font-size: 0.85rem; color: #57534e;'>"
                        f"Status: <b>{cur_status}</b> · "
                        f"<span style='color:{paid_color}; font-weight:600;'>{paid_str}</span>"
                        f"</div>",
                        unsafe_allow_html=True,
                    )

                    remark_text = clean_text(row.get(remark_col, "")) if remark_col else ""
                    if remark_text:
                        st.markdown(
                            f"<div style='font-size:0.72rem; font-weight:700; color:#92400e; "
                            f"text-transform:uppercase; letter-spacing:0.06em; margin:0.5rem 0 0.35rem 0;'>"
                            f"📝 Remark Vendor</div>"
                            f"<div class='remark-box'>{remark_text}</div>",
                            unsafe_allow_html=True,
                        )

                    st.markdown("")

                    can_reject = (not cur_paid) and cur_status not in ("Rejected", "Cancelled")
                    can_cancel = cur_paid and cur_status != "Cancelled"

                    b1, b2, b3, _ = st.columns([1, 1, 1, 3])

                    with b1:
                        reject_clicked = st.button(
                            "🚫 Reject",
                            key=f"ta_reject_{plate}_{idx}",
                            use_container_width=True,
                            disabled=not can_reject,
                            help=None if can_reject else "Vendor dah bayar atau status dah Rejected/Cancelled",
                        )
                        if reject_clicked:
                            reject_unpaid_dialog(plate, name, v_type)

                    with b2:
                        cancel_clicked = st.button(
                            "❌ Cancel",
                            key=f"ta_cancel_{plate}_{idx}",
                            use_container_width=True,
                            disabled=not can_cancel,
                            help=None if can_cancel else "Vendor belum bayar atau status dah Cancelled",
                        )
                        if cancel_clicked:
                            cancel_paid_dialog(plate, name, v_type)

                    with b3:
                        delete_clicked = st.button(
                            "🗑️ Padam",
                            key=f"ta_delete_{plate}_{idx}",
                            use_container_width=True,
                        )
                        if delete_clicked:
                            confirm_delete_dialog(plate, name, row.name)

    st.divider()


# ============================================================
# SECTION 8 — SENARAI HARGA TAPAK (RUJUKAN ADMIN)
# ============================================================
if show_section("8️⃣ 💰 Senarai Harga Tapak"):
    section_header("8", "Senarai Harga Tapak & Deposit",
                   "Rujukan kadar sewa mengikut tempoh (4 Hari / 2 Hari)")

    try:
        price_cb_4 = float(active_event.get("price_car_boot", 180))
        price_cb_2 = float(active_event.get("price_car_boot_2", 110))
        price_fb_4 = float(active_event.get("price_fb", 450))
        price_fb_2 = float(active_event.get("price_fb_2", 240))
        price_ot_4 = float(active_event.get("price_others", 220))
        price_ot_2 = float(active_event.get("price_others_2", 130))
        dep_fb     = float(active_event.get("deposit_fb", 100))
        dep_ot     = float(active_event.get("deposit_others", 50))
    except Exception:
        price_cb_4 = 180; price_cb_2 = 110
        price_fb_4 = 450; price_fb_2 = 240
        price_ot_4 = 220; price_ot_2 = 130
        dep_fb = 100; dep_ot = 50

    harga_rows = [
        {
            "Kategori Tapak": "Car Boot Sales",
            "Harga 4 Hari": format_rm(price_cb_4),
            "Harga 2 Hari": format_rm(price_cb_2),
            "Deposit": "-",
        },
        {
            "Kategori Tapak": "F&B",
            "Harga 4 Hari": format_rm(price_fb_4),
            "Harga 2 Hari": format_rm(price_fb_2),
            "Deposit": f"+{format_rm(dep_fb)}",
        },
        {
            "Kategori Tapak": "Arts & Craft & Others",
            "Harga 4 Hari": format_rm(price_ot_4),
            "Harga 2 Hari": format_rm(price_ot_2),
            "Deposit": f"+{format_rm(dep_ot)}",
        },
    ]

    st.dataframe(pd.DataFrame(harga_rows), hide_index=True, use_container_width=True)

    st.markdown(
        "<div style='background:#fef3c7; border-left:4px solid #d97706; "
        "border-radius:8px; padding:0.6rem 0.9rem; margin:0.75rem 0; "
        "font-size:0.85rem; color:#78350f;'>"
        "💳 <b>Nota:</b> Pembayaran dibuat secara <b>penuh</b> (sewa + deposit). "
        "Vendor pilih tempoh (4 Hari / 2 Hari) semasa buat pembayaran dan catat dalam Remark."
        "</div>",
        unsafe_allow_html=True,
    )

    st.divider()

st.divider()

from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import streamlit as st
import streamlit.components.v1 as components

from style import apply_style
from components import page_header

# ==========================================
# 1. PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="PFM | Pendaftaran & Maklumat Acara",
    page_icon="🛍️",
    layout="wide",
)

apply_style()
page_header()

# ==========================================
# 2. CONFIGURATION & HELPERS
# ==========================================

MAP_URL = "https://www.google.com/maps/search/?api=1&query=Penang+Ferry+Museum"
MAP_EMBED_URL = "https://www.google.com/maps?q=Penang+Ferry+Museum&output=embed"
WHATSAPP_URL = (
    "https://wa.me/601157727459?"
    "text=Hi%20Admin,%20saya%20nak%20tanya%20pasal%20PFM%20Car%20Boot%20Sale"
)

TIMEZONE = ZoneInfo("Asia/Kuala_Lumpur")
TODAY = datetime.now(TIMEZONE).date()

MONTHS_MS = [
    "Januari", "Februari", "Mac", "April", "Mei", "Jun",
    "Julai", "Ogos", "September", "Oktober", "November", "Disember",
]

FALLBACK_OPEN_DATES = {1: "2026-11-23", 2: "2026-11-26"}

# --- TAMBAHAN: event yang butangnya aktif ---
ACTIVE_EVENT_KEYS = {"event_2"}
# --------------------------------------------

STATUS_BADGES = {
    "open": ("🟢 Pendaftaran dibuka", "green"),
    "soon": ("🟡 Akan datang", "orange"),
    "closed": ("⚪ Acara selesai", "gray"),
}


def parse_date(value):
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def format_date(d, raw="TBA"):
    return f"{d.day} {MONTHS_MS[d.month - 1]} {d.year}" if d else str(raw)


def build_events():
    keys = sorted(k for k in st.secrets.keys() if k.startswith("event_"))
    events = []
    for idx, key in enumerate(keys):
        data = st.secrets[key]
        event_date = parse_date(data.get("event_date"))
        open_date = parse_date(data.get("reg_open_date", FALLBACK_OPEN_DATES.get(idx + 1)))

        active = key in ACTIVE_EVENT_KEYS

        if active:
            status, note = "open", "Pendaftaran kini dibuka"
        else:
            if event_date and TODAY > event_date:
                status, note = "closed", "Pendaftaran telah ditutup"
            elif open_date and TODAY < open_date:
                if idx == 0:
                    status, note = "soon", f"Pendaftaran dibuka: {format_date(open_date)}"
                else:
                    status, note = "soon", "Pendaftaran akan dibuka tidak lama lagi"
            else:
                status, note = "open", "Pendaftaran kini dibuka"

            if not active and status == "open":
                status, note = "soon", "Maklumat akan diumumkan"

        # Untuk event_1 yang tak aktif, paksa status closed
        if key == "event_1" and not active:
            status, note = "closed", "Pendaftaran telah ditutup"

        events.append({
            "key": key,
            "active": active,
            "name": data.get("name", "Event PFM"),
            "date_obj": event_date,
            "date_text": format_date(event_date, data.get("event_date", "TBA")),
            "status": status,
            "note": note,
        })
    return events


events_list = build_events()


# ==========================================
# 3. ADVANCED STYLING & NAVIGATION BAR CSS
# ==========================================

st.markdown("""
<style>
.stApp { background-color: #FFF8ED; }
.block-container { max-width: 900px; padding-top: 0.8rem; padding-bottom: 2rem; }
h1 { font-size: 26px !important; color: #292524 !important; font-weight: 750 !important; }
h2 { font-size: 21px !important; color: #78350F !important; font-weight: 700 !important; }
h3 { font-size: 16px !important; color: #78350F !important; font-weight: 700 !important; }
p { font-size: 13px; color: #57534e; }

@media (max-width: 768px) { .block-container { padding-left: 0.8rem; padding-right: 0.8rem; } }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 4. TOP NAVIGATION BAR (MENU PANTAS)
# ==========================================


nav_col1, nav_col2, nav_col3 = st.columns(3)
with nav_col1:
    if st.button("Terma & Syarat", use_container_width=True):
        components.html("""
            <script>
                const el = window.parent.document.getElementById('terma-syarat');
                if (el) { el.scrollIntoView({ behavior: 'smooth' }); }
            </script>
        """, height=0)
with nav_col2:
    if st.button("Daftar dan Semak Status", use_container_width=True):
        components.html("""
            <script>
                const el = window.parent.document.getElementById('senarai-acara');
                if (el) { el.scrollIntoView({ behavior: 'smooth' }); }
            </script>
        """, height=0)
with nav_col3:
    if st.button("Cara Mendaftar", use_container_width=True):
        components.html("""
            <script>
                const el = window.parent.document.getElementById('cara-mendaftar');
                if (el) { el.scrollIntoView({ behavior: 'smooth' }); }
            </script>
        """, height=0)

# ==========================================
# 5. HERO
# ==========================================

with st.container(border=True):
    st.header("🛍️ Pendaftaran Vendor PFM", anchor=False)
    st.write("Jom berniaga bersama PFM. Daftar sebagai vendor dan pilih ruang niaga anda.")
    st.write("**Slot adalah terhad.**")
    st.success("🎉 Pendaftaran PFM X Xmas kini dibuka !")


# ==========================================
# 6. COUNTDOWN ACARA SETERUSNYA
# ==========================================

st.divider()
st.subheader("⏳ Acara Seterusnya", anchor=False)

upcoming = sorted(
    (e for e in events_list if e["date_obj"] and e["date_obj"] >= TODAY),
    key=lambda e: e["date_obj"],
)

if upcoming:
    nxt = upcoming[0]
    days_left = (nxt["date_obj"] - TODAY).days
    if days_left == 0:
        st.success(f"🎊 {nxt['name']} berlangsung hari ini.")
    else:
        st.metric(nxt["name"], f"{days_left} hari lagi")
        st.caption(f"📅 Tarikh acara: {nxt['date_text']}")
elif events_list:
    st.info("Semua acara telah selesai. Nantikan acara PFM yang seterusnya.")
else:
    st.info("Tiada acara dijumpai. Sila semak konfigurasi secrets.toml.")


# ==========================================
# 7. TERMA & SYARAT
# ==========================================

st.divider()
st.markdown('<div id="terma-syarat"></div>', unsafe_allow_html=True)
st.subheader("📌 Terma & Syarat", anchor=False)
st.caption("Sila baca peraturan dan syarat kami sebelum membuat pendaftaran.")

with st.container(border=True):
    st.markdown("**Peraturan & Syarat Vendor PFM**")
    st.caption("Muat turun dokumen syarat vendor untuk rujukan anda sebelum mendaftar.")
    pdf_path = Path("assets/rules.pdf")
    if pdf_path.exists():
        st.download_button(
            label="📥 Muat turun terma & syarat",
            data=pdf_path.read_bytes(),
            file_name="PFM_Terma_dan_Syarat_Vendor.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
        )
    else:
        st.warning("⚠️ Fail rules.pdf tidak dijumpai dalam folder assets.")


# ==========================================
# 8. SENARAI ACARA (DAFTAR DAN SEMAK STATUS)
# ==========================================

import base64

def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except Exception:
        return ""

st.divider()
st.markdown('<div id="senarai-acara"></div>', unsafe_allow_html=True)
st.subheader("🗓️ Senarai Acara (Daftar & Semak Status)", anchor=False)
st.caption("Pilih acara untuk melihat maklumat lanjut, countdown dan semak status pendaftaran.")

if events_list:
    for idx, ev in enumerate(events_list):

        card_style = (
            "padding: 1.2rem; border-radius: 12px; border: 1.5px solid #E8DCC7; "
            "margin-bottom: 0.5rem; position: relative;"
        )

        # --- LOGIK BACKGROUND IKUT EVENT ---
        bg_image_base64 = ""

        if ev["key"] == "event_1":
            img_path = Path("assets/cbssh.jpeg")
            if img_path.exists():
                bg_image_base64 = get_base64_image(img_path)
        elif ev["key"] == "event_2":
            img_path = Path("assets/xmas.png")  # Fail gambar Xmas
            if img_path.exists():
                bg_image_base64 = get_base64_image(img_path)

        # Kekalkan background untuk event_1 & event aktif
        if bg_image_base64 and (ev["active"] or ev["key"] == "event_1"):
            border_col = "#D97706" if ev["active"] else "#E8DCC7"
            card_style = f"""
                padding: 1.2rem;
                border-radius: 12px;
                border: 1.5px solid {border_col};
                margin-bottom: 0.5rem;
                position: relative;
                background-image: linear-gradient(rgba(255, 252, 247, 0.88), rgba(255, 252, 247, 0.88)), url('data:image/jpeg;base64,{bg_image_base64}');
                background-size: cover;
                background-position: center 2%;
            """
        else:
            card_style += " background-color: #FFFCF7;"
        # -----------------------------------

        # --- Tulisan "EVENT SELESAI" guna <span> (bukan div) ---
        selesai_tag = ""
        if ev["key"] == "event_1" and not ev["active"]:
            selesai_tag = (
                "<span style='display:block; font-size:1.6rem; font-weight:900; "
                "color:#991b1b; text-align:center; letter-spacing:0.06em; "
                "margin:0 0 0.5rem 0; text-shadow:1px 1px 3px rgba(255,255,255,0.9);'>"
                "EVENT SELESAI</span>"
            )
        # -------------------------------------------------------

        # --- Label butang ikut status ---
        if ev["active"]:
            btn_label = "Daftar dan Semak Status"
        elif ev["key"] == "event_1":
            btn_label = "🚫 Event Selesai"
        else:
            btn_label = "🔒 Akan datang"
        # --------------------------------

        with st.container(border=True):
            st.markdown(f"""
            <span style="display:block; {card_style}">
                {selesai_tag}
                <span style="display:block; font-size: 11px; font-weight: 700; margin-bottom: 6px;">
                    { '🟢 Pendaftaran dibuka' if ev['status'] == 'open' else ('🟡 Akan datang' if ev['status'] == 'soon' else '⚪ Acara selesai') }
                </span>
                <span style="display:block; font-size: 16px; font-weight: 700; color: #292524; margin-bottom: 6px;">{ev['name']}</span>
                <span style="display:block; font-size: 13px; color: #78716c; margin-bottom: 2px;">📅 Tarikh acara</span>
                <span style="display:block; font-size: 13px; font-weight: 700; color: #292524; margin-bottom: 6px;">{ev['date_text']}</span>
                <span style="display:block; font-size: 13px; color: #b45309; font-weight: 600; margin-bottom: 8px;">{ev['note']}</span>
                <span style="display:block; font-size: 12px; color: #57534e; margin-bottom: 4px;">
                    { 'Klik butang untuk pendaftaran dan semak kelayakan.' if ev['active'] else ('Acara ini telah selesai.' if ev['key'] == 'event_1' else 'Maklumat pendaftaran akan diumumkan.') }
                </span>
            </span>
            """, unsafe_allow_html=True)

            if st.button(
                btn_label,
                key=f"btn_info_{ev['key']}",
                disabled=not ev["active"],
                use_container_width=True,
                type="primary" if ev["active"] else "secondary",
            ):
                st.query_params.clear()
                st.query_params["event"] = ev["key"]

                # Simpan dalam session_state supaya tak hilang masa switch_page
                st.session_state["selected_event"] = ev["key"]

                st.switch_page("event_detail.py")

        st.write("")


# ==========================================
# 9. LOKASI
# ==========================================

st.divider()
st.subheader("📍 Lokasi Acara", anchor=False)

with st.container(border=True):
    st.markdown("**🏛️ Penang Ferry Museum**")
    st.caption("Perkarangan Penang Ferry Museum")
    components.iframe(MAP_EMBED_URL, height=300, scrolling=False)
    st.link_button("🗺️ Buka lokasi di Google Maps", MAP_URL, use_container_width=True)


# ==========================================
# 10. CARA PENDAFTARAN
# ==========================================

st.divider()
st.markdown('<div id="cara-mendaftar"></div>', unsafe_allow_html=True)
st.subheader("📝 Cara Pendaftaran", anchor=False)
st.caption("Ikuti langkah berikut untuk menjadi vendor PFM.")

steps = [
    ("Baca terma & syarat", "Fahami semua peraturan dan syarat yang ditetapkan oleh pihak PFM."),
    ("Klik maklumat lanjut", "Pilih acara di atas untuk melihat butiran lengkap dan menyemak status."),
    ("Lengkapkan borang pendaftaran", "Isi semua maklumat dengan tepat di Google Form."),
    ("Tunggu kelulusan admin", "Semak status permohonan anda di halaman khusus acara tersebut."),
    ("Buat pembayaran", "Jika diluluskan, teruskan pembayaran dan pilih lot pilihan anda."),
    ("Pengesahan pembayaran", "Pihak admin akan menyemak dan mengesahkan pembayaran anda."),
    ("Sertai group WhatsApp", "Sertai kumpulan WhatsApp rasmi untuk pengumuman terkini."),
]

with st.container(border=True):
    for number, (title, description) in enumerate(steps, start=1):
        st.markdown(f"**{number}. {title}**")
        st.caption(description)


# ==========================================
# 11. HUBUNGI ADMIN
# ==========================================

st.divider()
st.subheader("💬 Perlukan Bantuan?", anchor=False)

with st.container(border=True):
    st.markdown("**Hubungi admin PFM**")
    st.link_button("📲 WhatsApp admin", WHATSAPP_URL, type="primary", use_container_width=True)

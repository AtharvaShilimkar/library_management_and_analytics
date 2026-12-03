import os
import tempfile
from pathlib import Path
from datetime import date, timedelta

import mysql.connector
import pandas as pd
import streamlit as st


# =============================================================================
# ADMIN AUTHENTICATION
# =============================================================================

def is_admin():
    return bool(st.session_state.get('is_admin', False))


def admin_login():
    st.sidebar.markdown('<div class="sidebar-admin-label">STAFF ACCESS</div>', unsafe_allow_html=True)
    username = st.sidebar.text_input('Username', key='admin_username_input', placeholder='Username')
    password = st.sidebar.text_input('Password', type='password', key='admin_password_input', placeholder='Password')
    if st.sidebar.button('Sign in', type='primary', use_container_width=True):
        admin_secrets = st.secrets.get('admin', {})
        if username == admin_secrets.get('username') and password == admin_secrets.get('password'):
            st.session_state['is_admin'] = True
            st.session_state['admin_username'] = username
            st.rerun()
        else:
            st.sidebar.error('Incorrect credentials.')


def admin_logout():
    if st.sidebar.button('Sign out', use_container_width=True):
        st.session_state['is_admin'] = False
        st.session_state.pop('admin_username', None)
        st.rerun()


# =============================================================================
# PAGE CONFIG
# =============================================================================

st.set_page_config(
    page_title="Library OS",
    page_icon="▦",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =============================================================================
# DESIGN / CSS
# =============================================================================

st.markdown(
"""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Source+Serif+4:opsz,wght@8..60,500;8..60,600;8..60,700&display=swap');
:root { --paper:#f3efe6; --ink:#191815; --muted:#716b60; --line:#cfc7b8; --oxblood:#7a2e2e; --forest:#29493d; --amber:#b27a32; --white:#fbf8f1; }
html,body,[class*="css"] { font-family:'DM Mono',ui-monospace,SFMono-Regular,Menlo,monospace; }
.stApp { background:var(--paper); color:var(--ink); } .block-container { max-width:1420px; padding:2rem 3.2rem 4rem; }
[data-testid="stHeader"] { background:transparent; } #MainMenu,footer { visibility:hidden; }
section[data-testid="stSidebar"] { background:#e8e1d4; border-right:1px solid var(--line); min-width:280px !important; width:280px !important; transform:none !important; visibility:visible !important; } section[data-testid="stSidebar"]>div { padding:1.4rem 1rem; }
[data-testid="stSidebarCollapseButton"] { display:flex !important; visibility:visible !important; opacity:1 !important; }
[data-testid="stSidebarNav"] { display:block !important; }
section[data-testid="stSidebar"] .stRadio label { color:#5f594f !important; font-size:11px !important; font-weight:500 !important; letter-spacing:.02em; }
section[data-testid="stSidebar"] .stRadio label, section[data-testid="stSidebar"] .stRadio label p, section[data-testid="stSidebar"] .stRadio label div, section[data-testid="stSidebar"] .stRadio label span { color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; opacity:1 !important; }
section[data-testid="stSidebar"] .stRadio div[role="radiogroup"] { gap:2px; }
.stRadio label, .stRadio label p, .stRadio label div, .stRadio label span { color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; opacity:1 !important; } section[data-testid="stSidebar"] .stRadio div[role="radiogroup"]>label { border-radius:2px; padding:.52rem .62rem; margin:0; border-left:2px solid transparent; }
section[data-testid="stSidebar"] .stRadio div[role="radiogroup"]>label:hover { background:rgba(25,24,21,.045); color:var(--ink) !important; } section[data-testid="stSidebar"] .stRadio div[role="radiogroup"]>label[data-checked="true"] { background:rgba(122,46,46,.08); border-left-color:var(--oxblood); color:var(--ink) !important; }
.sidebar-brand { padding:.35rem .5rem 1.2rem; } .sidebar-title { color:var(--ink); font-family:'Source Serif 4',Georgia,serif; font-size:24px; font-weight:700; letter-spacing:-.03em; }
.sidebar-subtitle { color:var(--muted); font-size:9px; margin-top:3px; letter-spacing:.14em; text-transform:uppercase; } .sidebar-divider { height:1px; background:var(--line); margin:0 .45rem 1rem; }
.sidebar-status { margin:1.4rem .45rem 0; padding:.7rem .75rem; border-top:1px solid var(--line); } .sidebar-status-title { color:var(--forest); font-size:10px; font-weight:500; } .sidebar-status-note { color:var(--muted); font-size:9px; margin-top:4px; }
.sidebar-admin-label { color:var(--oxblood); font-size:9px; letter-spacing:.13em; margin:1rem .45rem .45rem; }
.hero-box { border-top:4px solid var(--ink); border-bottom:1px solid var(--line); padding:1.1rem 0 1.25rem; margin-bottom:1.8rem; }
.hero-kicker { color:var(--oxblood); text-transform:uppercase; letter-spacing:.16em; font-size:9px; font-weight:500; } .hero-title { color:var(--ink); font-family:'Source Serif 4',Georgia,serif; font-size:42px; line-height:1.02; font-weight:700; letter-spacing:-.045em; margin-top:6px; } .hero-subtitle { color:var(--muted); font-size:11px; line-height:1.65; margin-top:8px; max-width:720px; }
/* Force Streamlit/BaseWeb form controls to remain light regardless of browser or Streamlit theme. */
section[data-testid="stSidebar"], section[data-testid="stSidebar"] *,
div[data-baseweb="input"], div[data-baseweb="input"] > div,
div[data-baseweb="base-input"], div[data-baseweb="base-input"] > div,
div[data-baseweb="textarea"], div[data-baseweb="textarea"] > div,
div[data-baseweb="select"], div[data-baseweb="select"] > div { color-scheme: light !important; }
section[data-testid="stSidebar"] div[data-baseweb="input"],
section[data-testid="stSidebar"] div[data-baseweb="input"] > div,
section[data-testid="stSidebar"] div[data-baseweb="base-input"],
section[data-testid="stSidebar"] div[data-baseweb="base-input"] > div,
div[data-baseweb="input"],
div[data-baseweb="input"] > div,
div[data-baseweb="base-input"],
div[data-baseweb="base-input"] > div,
div[data-baseweb="textarea"],
div[data-baseweb="textarea"] > div,
div[data-baseweb="select"],
div[data-baseweb="select"] > div { background-color:#fbf8f1 !important; background:#fbf8f1 !important; }
section[data-testid="stSidebar"] input,
section[data-testid="stSidebar"] textarea,
div[data-baseweb="input"] input,
div[data-baseweb="base-input"] input,
div[data-baseweb="textarea"] textarea,
div[data-baseweb="select"] input,
input[type="text"], input[type="password"], input[type="number"] { color:#191815 !important; -webkit-text-fill-color:#191815 !important; background-color:#fbf8f1 !important; background:#fbf8f1 !important; caret-color:#7a2e2e !important; opacity:1 !important; color-scheme:light !important; }
section[data-testid="stSidebar"] input::placeholder,
div[data-baseweb="input"] input::placeholder,
div[data-baseweb="base-input"] input::placeholder,
div[data-baseweb="textarea"] textarea::placeholder,
input::placeholder { color:#8a8275 !important; -webkit-text-fill-color:#8a8275 !important; opacity:1 !important; }
section[data-testid="stSidebar"] input:-webkit-autofill,
section[data-testid="stSidebar"] input:-webkit-autofill:hover,
section[data-testid="stSidebar"] input:-webkit-autofill:focus,
input:-webkit-autofill, input:-webkit-autofill:hover, input:-webkit-autofill:focus { -webkit-text-fill-color:#191815 !important; -webkit-box-shadow:0 0 0 1000px #fbf8f1 inset !important; box-shadow:0 0 0 1000px #fbf8f1 inset !important; caret-color:#7a2e2e !important; }

.stCaption { color:var(--muted) !important; }
.section-title { color:var(--ink); font-family:'Source Serif 4',Georgia,serif; font-size:22px; font-weight:600; letter-spacing:-.025em; margin-top:.25rem; } .section-subtitle { color:var(--muted); font-size:9px; margin-top:3px; margin-bottom:.8rem; }
.kpi-card { min-height:92px; padding:13px 14px; border:1px solid var(--line); border-radius:0; background:rgba(251,248,241,.55); position:relative; } .kpi-card::before { content:''; position:absolute; left:-1px; top:-1px; bottom:-1px; width:3px; background:var(--ink); }
.kpi-green::before { background:var(--forest); } .kpi-amber::before { background:var(--amber); } .kpi-red::before { background:var(--oxblood); } .kpi-label { color:var(--muted); font-size:9px; text-transform:uppercase; letter-spacing:.09em; } .kpi-value { color:var(--ink); font-family:'Source Serif 4',Georgia,serif; font-size:27px; font-weight:600; letter-spacing:-.035em; margin-top:7px; } .kpi-note { color:#8a8275; font-size:8px; margin-top:3px; }
div[data-baseweb="input"]>div,div[data-baseweb="select"]>div,textarea { background:var(--white) !important; border:1px solid var(--line) !important; border-radius:0 !important; color:var(--ink) !important; } div[data-baseweb="input"]>div:focus-within,div[data-baseweb="select"]>div:focus-within { border-color:var(--forest) !important; box-shadow:0 0 0 2px rgba(41,73,61,.08) !important; }
section[data-testid="stSidebar"] label[data-testid="stWidgetLabel"],section[data-testid="stSidebar"] label[data-testid="stWidgetLabel"] p { color:var(--ink) !important; }
section[data-testid="stSidebar"] div[data-baseweb="input"] input { color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; caret-color:var(--oxblood) !important; opacity:1 !important; }
section[data-testid="stSidebar"] div[data-baseweb="input"] input::placeholder { color:#8a8275 !important; -webkit-text-fill-color:#8a8275 !important; opacity:1 !important; }
section[data-testid="stSidebar"] div[data-baseweb="input"] svg { color:var(--muted) !important; fill:var(--muted) !important; }
section[data-testid="stSidebar"] div[data-baseweb="input"] > div { background:var(--white) !important; color:var(--ink) !important; }

.stButton>button { border:1px solid #a99f90 !important; border-radius:0 !important; background:transparent !important; color:var(--ink) !important; font-size:10px !important; font-weight:500 !important; } .stButton>button:hover { border-color:var(--ink) !important; background:rgba(25,24,21,.045) !important; } .stButton>button[kind="primary"] { border-color:var(--oxblood) !important; background:var(--oxblood) !important; color:#fffaf2 !important; }
div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:0; overflow:hidden; background:#fffdf8; }
.stVegaLiteChart { background:#fffdf8 !important; border:1px solid var(--line); border-radius:2px; padding:10px 10px 2px; }
div[data-testid="stVegaLiteChart"] { background:#fffdf8 !important; }
div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:0; overflow:hidden; background:#fffdf8 !important; }
div[data-testid="stDataFrame"] *, div[data-testid="stDataFrame"] [role="gridcell"], div[data-testid="stDataFrame"] [role="columnheader"] { color:var(--ink) !important; }
/* Global light-mode form controls: keep typed text and labels readable everywhere. */
div[data-baseweb="input"] input,
div[data-baseweb="input"] textarea,
div[data-baseweb="textarea"] textarea,
div[data-baseweb="select"] input,
div[data-baseweb="select"] div,
div[data-baseweb="select"] span,
div[data-baseweb="select"] p,
div[data-baseweb="select"] svg,
textarea,
input { color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; caret-color:var(--oxblood) !important; opacity:1 !important; }
div[data-baseweb="input"] input::placeholder,
div[data-baseweb="textarea"] textarea::placeholder,
textarea::placeholder,
input::placeholder { color:#8a8275 !important; -webkit-text-fill-color:#8a8275 !important; opacity:1 !important; }
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="textarea"] > div { background:var(--white) !important; color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; }
/* Sidebar navigation and compact controls. */
section[data-testid="stSidebar"] div[role="radiogroup"] label,
section[data-testid="stSidebar"] div[role="radiogroup"] label * ,
section[data-testid="stSidebar"] div[role="radiogroup"] label p,
section[data-testid="stSidebar"] div[role="radiogroup"] label span,
section[data-testid="stSidebar"] div[role="radiogroup"] label div { color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; opacity:1 !important; }
/* List / Grid switch on the catalogue page. */
div[data-testid="stRadio"] label,
div[data-testid="stRadio"] label * { color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; opacity:1 !important; }
/* Give Issue / Return tabs deliberate editorial spacing instead of touching labels. */
div[data-baseweb="tab-list"] { gap:0 !important; padding:0 !important; border-bottom:1px solid var(--line) !important; }
button[data-baseweb="tab"] { color:var(--muted) !important; -webkit-text-fill-color:var(--muted) !important; font-size:11px !important; font-weight:500 !important; border-radius:0 !important; padding:0 1.6rem 0.9rem !important; margin-right:0.25rem !important; min-width:120px !important; justify-content:center !important; }
button[data-baseweb="tab"] p,
button[data-baseweb="tab"] span { color:inherit !important; -webkit-text-fill-color:inherit !important; }
button[data-baseweb="tab"][aria-selected="true"] { color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; border-bottom-color:var(--oxblood) !important; }
label[data-testid="stWidgetLabel"], label[data-testid="stWidgetLabel"] p, label[data-testid="stWidgetLabel"] span { color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; opacity:1 !important; } div[data-baseweb="tab-list"] { gap:0; border-bottom:1px solid var(--line); } button[data-baseweb="tab"] { color:var(--muted) !important; font-size:10px !important; border-radius:0 !important; } button[data-baseweb="tab"][aria-selected="true"] { color:var(--ink) !important; border-bottom-color:var(--oxblood) !important; } div[data-testid="stAlert"] { border-radius:0; }
.catalog-item { border-top:1px solid var(--line); padding:14px 0 13px; } .catalog-item:hover { background:rgba(122,46,46,.035); } .catalog-title { color:var(--ink); font-family:'Source Serif 4',Georgia,serif; font-size:18px; font-weight:600; } .catalog-meta { color:var(--muted); font-size:9px; margin-top:4px; }
.detail-panel { border-left:3px solid var(--forest); padding:0 0 0 18px; margin:8px 0 20px; } .detail-title { color:var(--ink); font-family:'Source Serif 4',Georgia,serif; font-size:30px; line-height:1.08; font-weight:700; } .detail-meta { color:var(--muted); font-size:10px; line-height:1.8; margin-top:7px; } .eyebrow { color:var(--oxblood); font-size:8px; letter-spacing:.15em; text-transform:uppercase; }
</style>""",
unsafe_allow_html=True,
)

# =============================================================================
# TABLE STYLING
# =============================================================================

def styled_dataframe(df, **kwargs):
    """Render Streamlit dataframes with the light editorial table treatment."""
    if df is None:
        return st.dataframe(df, **kwargs)

    styler = (
        df.style
        .set_properties(
            **{
                "background-color": "#fffdf8",
                "color": "#191815",
                "border-color": "#d9d1c4",
                "font-family": "DM Mono, monospace",
                "font-size": "12px",
            }
        )
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", "#eee7da"),
                    ("color", "#4f493f"),
                    ("font-weight", "600"),
                    ("border-color", "#d9d1c4"),
                ],
            },
            {
                "selector": "td",
                "props": [("border-color", "#e1dbd0")],
            },
        ])
    )
    return st.dataframe(styler, **kwargs)


# =============================================================================
# DATABASE
# =============================================================================

def db_config():
    try:
        mysql_secrets = st.secrets.get("mysql")
    except Exception:
        mysql_secrets = None

    if mysql_secrets:
        config = {
            "host": mysql_secrets.get("host", "127.0.0.1"),
            "port": int(mysql_secrets.get("port", 3306)),
            "user": mysql_secrets.get("user", "root"),
            "password": mysql_secrets.get("password", ""),
            "database": mysql_secrets.get(
                "database",
                "library_management"
            ),
        }

        if mysql_secrets.get("ssl_ca"):
            config["ssl_ca"] = mysql_secrets["ssl_ca"]
        elif mysql_secrets.get("ca_cert"):
            config["_ca_cert"] = mysql_secrets["ca_cert"]

        return config

    config = {
        "host": os.getenv("MYSQL_HOST", "127.0.0.1"),
        "port": int(os.getenv("MYSQL_PORT", "3306")),
        "user": os.getenv("MYSQL_USER", "root"),
        "password": os.getenv("MYSQL_PASSWORD", ""),
        "database": os.getenv(
            "MYSQL_DATABASE",
            "library_management"
        ),
    }

    ssl_ca = os.getenv("MYSQL_SSL_CA")

    if ssl_ca:
        config["ssl_ca"] = ssl_ca

    return config


def get_db_connection():
    config = db_config()

    ca_cert = config.pop("_ca_cert", None)

    if ca_cert:
        cert_path = (
            Path(tempfile.gettempdir())
            / "library_management_ca.pem"
        )

        cert_path.write_text(
            ca_cert,
            encoding="utf-8"
        )

        config["ssl_ca"] = str(cert_path)

    return mysql.connector.connect(**config)


def query(sql, params=None):
    conn = get_db_connection()

    try:
        return pd.read_sql(
            sql,
            conn,
            params=params
        )
    finally:
        conn.close()


def execute_transaction(work):
    conn = get_db_connection()
    cur = conn.cursor()

    try:
        conn.start_transaction()
        result = work(cur)
        conn.commit()
        return result

    except Exception:
        conn.rollback()
        raise

    finally:
        cur.close()
        conn.close()


# =============================================================================
# UI HELPERS
# =============================================================================

def hero(kicker, title, subtitle):
    st.markdown(
        f"""
        <div class="hero-box">
            <div class="hero-kicker">{kicker}</div>
            <div class="hero-title">{title}</div>
            <div class="hero-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section_heading(title, subtitle=""):
    st.markdown(
        f"### {title}"
    )

    if subtitle:
        st.caption(subtitle)


def kpi_card(label, value, note, tone=""):
    tone_class = {
        "green": "kpi-green",
        "amber": "kpi-amber",
        "red": "kpi-red"
    }.get(tone, "")

    return f"""
    <div class="kpi-card {tone_class}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-note">{note}</div>
    </div>
    """



def light_line_chart(df, x, y, height=280):
    spec = {
        "height": height,
        "background": "#fffdf8",
        "mark": {
            "type": "line",
            "color": "#2f86eb",
            "strokeWidth": 2.5,
            "point": {
                "filled": True,
                "color": "#2f86eb",
                "size": 42,
            },
        },
        "encoding": {
            "x": {
                "field": x,
                "type": "nominal",
                "sort": None,
                "axis": {
                    "title": None,
                    "labelColor": "#6f6a60",
                    "labelFont": "DM Mono",
                    "labelFontSize": 9,
                    "labelAngle": -45,
                    "tickColor": "#d8d2c7",
                    "domainColor": "#d8d2c7",
                    "grid": False,
                },
            },
            "y": {
                "field": y,
                "type": "quantitative",
                "axis": {
                    "title": None,
                    "labelColor": "#6f6a60",
                    "labelFont": "DM Mono",
                    "labelFontSize": 9,
                    "tickColor": "#d8d2c7",
                    "domainColor": "#d8d2c7",
                    "gridColor": "#e8e4dc",
                    "gridOpacity": 1,
                },
            },
            "tooltip": [
                {"field": x, "type": "nominal", "title": x.replace("_", " ").title()},
                {"field": y, "type": "quantitative", "title": y.replace("_", " ").title(), "format": ",.0f"},
            ],
        },
        "config": {
            "view": {"stroke": "#ded8cc", "strokeWidth": 1},
            "axis": {"gridColor": "#e8e4dc"},
        },
    }
    st.vega_lite_chart(df, spec=spec, use_container_width=True)


def light_bar_chart(df, x, y, height=280, horizontal=False):
    if horizontal:
        encoding = {
            "y": {
                "field": x,
                "type": "nominal",
                "sort": "-x",
                "axis": {
                    "title": None,
                    "labelColor": "#403c36",
                    "labelFont": "DM Mono",
                    "labelFontSize": 9,
                    "domainColor": "#d8d2c7",
                    "tickColor": "#d8d2c7",
                },
            },
            "x": {
                "field": y,
                "type": "quantitative",
                "axis": {
                    "title": None,
                    "labelColor": "#6f6a60",
                    "labelFont": "DM Mono",
                    "labelFontSize": 9,
                    "tickColor": "#d8d2c7",
                    "domainColor": "#d8d2c7",
                    "gridColor": "#e8e4dc",
                },
            },
        }
    else:
        encoding = {
            "x": {
                "field": x,
                "type": "nominal",
                "sort": None,
                "axis": {
                    "title": None,
                    "labelColor": "#403c36",
                    "labelFont": "DM Mono",
                    "labelFontSize": 9,
                    "labelAngle": -45,
                    "domainColor": "#d8d2c7",
                    "tickColor": "#d8d2c7",
                },
            },
            "y": {
                "field": y,
                "type": "quantitative",
                "axis": {
                    "title": None,
                    "labelColor": "#6f6a60",
                    "labelFont": "DM Mono",
                    "labelFontSize": 9,
                    "tickColor": "#d8d2c7",
                    "domainColor": "#d8d2c7",
                    "gridColor": "#e8e4dc",
                },
            },
        }

    encoding["tooltip"] = [
        {"field": x, "type": "nominal", "title": x.replace("_", " ").title()},
        {"field": y, "type": "quantitative", "title": y.replace("_", " ").title(), "format": ",.0f"},
    ]

    spec = {
        "height": height,
        "background": "#fffdf8",
        "mark": {
            "type": "bar",
            "color": "#62a8ef",
            "cornerRadiusTopLeft": 2,
            "cornerRadiusTopRight": 2,
        },
        "encoding": encoding,
        "config": {
            "view": {"stroke": "#ded8cc", "strokeWidth": 1},
            "axis": {"gridColor": "#e8e4dc"},
        },
    }
    st.vega_lite_chart(df, spec=spec, use_container_width=True)


# =============================================================================
# SIDEBAR
# =============================================================================

st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <div class="sidebar-title">▦ &nbsp; Library OS</div>
        <div class="sidebar-subtitle">Management & Analytics</div>
    </div>
    <div class="sidebar-divider"></div>
    """,
    unsafe_allow_html=True
)

if is_admin():
    st.sidebar.markdown('<div class="sidebar-admin-label">SIGNED IN AS STAFF</div>', unsafe_allow_html=True)
    admin_logout()
    pages = ['Overview', 'Books', 'Members', 'Admin', 'Issue / Return', 'Fines', 'Analytics']
else:
    admin_login()
    pages = ['Overview', 'Books', 'Members', 'Fines', 'Analytics']

page = st.sidebar.radio('Navigation', pages, label_visibility='collapsed')

st.sidebar.markdown(
    """
    <div class="sidebar-status">
        <div class="sidebar-status-title">● &nbsp; MySQL database</div>
        <div class="sidebar-status-note">MySQL · Library</div>
    </div>
    """,
    unsafe_allow_html=True
)


# =============================================================================
# CONNECTION CHECK
# =============================================================================

try:
    query("SELECT 1")

except mysql.connector.Error as error:
    st.error(f"Database connection failed (MySQL error {error.errno}). Check the deployment settings.")
    st.stop()


# =============================================================================
# OVERVIEW
# =============================================================================

if page == "Overview":

    st.caption("Library OS  /  Overview")

    hero(
        "LIBRARY OPERATIONS",
        "A clearer view of your library.",
        "Monitor inventory, circulation, members and fines from one focused workspace."
    )

    summary = query(
        """
        SELECT
            (SELECT COUNT(*) FROM books) AS books,
            (SELECT COUNT(*) FROM book_copies) AS copies,
            (SELECT COUNT(*) FROM members) AS members,
            (SELECT COUNT(*) FROM loans) AS loans,
            (SELECT COUNT(*) FROM fines) AS fines,
            (
                SELECT COUNT(*)
                FROM book_copies
                WHERE status='Available'
            ) AS available,
            (
                SELECT COUNT(*)
                FROM loans
                WHERE return_date IS NULL
                  AND due_date < CURDATE()
            ) AS overdue,
            (
                SELECT COALESCE(SUM(amount),0)
                FROM fines
                WHERE paid_status='Unpaid'
            ) AS unpaid
        """
    ).iloc[0]

    cards = [
        ("Books", f"{int(summary.books):,}", "Catalog titles", ""),
        ("Copies", f"{int(summary.copies):,}", "Inventory units", ""),
        ("Members", f"{int(summary.members):,}", "Registered members", ""),
        ("Loans", f"{int(summary.loans):,}", "All-time circulation", ""),
        ("Available", f"{int(summary.available):,}", "Ready to borrow", "green"),
        ("Overdue", f"{int(summary.overdue):,}", "Needs attention", "red"),
        ("Fines", f"{int(summary.fines):,}", "Recorded fines", "amber"),
        ("Unpaid", f"₹{float(summary.unpaid):,.2f}", "Outstanding balance", "amber"),
    ]

    for start in (0, 4):
        cols = st.columns(4, gap="small")

        for col, item in zip(cols, cards[start:start + 4]):
            with col:
                st.markdown(
                    kpi_card(*item),
                    unsafe_allow_html=True
                )

        st.write("")

    left, right = st.columns(
        [1.25, 1],
        gap="medium"
    )

    with left:

        section_heading(
            "Borrowing activity",
            "Monthly circulation across the library"
        )

        trend = query(
            """
            SELECT
                DATE_FORMAT(issue_date,'%Y-%m') AS month,
                COUNT(*) AS loans
            FROM loans
            GROUP BY DATE_FORMAT(issue_date,'%Y-%m')
            ORDER BY month
            """
        )

        if not trend.empty:
            light_line_chart(trend, "month", "loans", height=280)

    with right:

        section_heading(
            "Popular categories",
            "Where borrowing demand is concentrated"
        )

        categories = query(
            """
            SELECT
                c.category_name,
                COUNT(l.loan_id) AS borrowings
            FROM categories c
            JOIN books b
                ON b.category_id = c.category_id
            JOIN book_copies bc
                ON bc.book_id = b.book_id
            JOIN loans l
                ON l.copy_id = bc.copy_id
            GROUP BY
                c.category_id,
                c.category_name
            ORDER BY borrowings DESC
            LIMIT 8
            """
        )

        if not categories.empty:
            light_bar_chart(categories, "category_name", "borrowings", height=280)

    st.write("")

    left, right = st.columns(2, gap="medium")

    with left:

        section_heading(
            "Top borrowed books",
            "Most circulated titles"
        )

        styled_dataframe(
            query(
                """
                SELECT
                    b.title,
                    COUNT(l.loan_id) AS borrowings
                FROM books b
                JOIN book_copies bc
                    ON bc.book_id = b.book_id
                JOIN loans l
                    ON l.copy_id = bc.copy_id
                GROUP BY
                    b.book_id,
                    b.title
                ORDER BY borrowings DESC
                LIMIT 8
                """
            ),
            use_container_width=True,
            hide_index=True
        )

    with right:

        section_heading(
            "Inventory snapshot",
            "Current copy status"
        )

        styled_dataframe(
            query(
                """
                SELECT
                    status,
                    COUNT(*) AS copies
                FROM book_copies
                GROUP BY status
                ORDER BY copies DESC
                """
            ),
            use_container_width=True,
            hide_index=True
        )


# =============================================================================
# BOOKS
# =============================================================================

elif page == "Books":

    st.caption("Library OS  /  Catalog")
    hero("CATALOGUE", "The collection.", "Search the library by title, author or subject. Select a title to inspect its catalogue record and current copy availability.")

    search_col, filter_col, view_col = st.columns([2.2, 1.1, 1.0])
    with search_col:
        search = st.text_input("Search", placeholder="Title, author or category…", label_visibility="collapsed")
    with filter_col:
        category_filter = st.selectbox("Category", ["All categories"] + query("SELECT category_name FROM categories ORDER BY category_name")["category_name"].tolist(), label_visibility="collapsed")
    with view_col:
        view_mode = st.radio("View", ["List", "Grid"], horizontal=True, label_visibility="collapsed")

    sql = '''SELECT b.book_id,b.title,a.author_name AS author,c.category_name AS category,b.publication_year,b.isbn,COUNT(bc.copy_id) AS total_copies,SUM(CASE WHEN bc.status='Available' THEN 1 ELSE 0 END) AS available_copies FROM books b JOIN authors a ON a.author_id=b.author_id JOIN categories c ON c.category_id=b.category_id LEFT JOIN book_copies bc ON bc.book_id=b.book_id'''
    conditions=[]; params=[]
    if search.strip():
        conditions.append("(b.title LIKE %s OR a.author_name LIKE %s OR c.category_name LIKE %s)")
        text=f"%{search.strip()}%"; params.extend([text,text,text])
    if category_filter != "All categories":
        conditions.append("c.category_name=%s"); params.append(category_filter)
    if conditions: sql += " WHERE " + " AND ".join(conditions)
    sql += " GROUP BY b.book_id,b.title,a.author_name,c.category_name,b.publication_year,b.isbn ORDER BY b.title"
    books=query(sql,tuple(params) if params else None)
    st.caption(f"{len(books):,} catalogue records")

    if books.empty:
        st.info("No titles match the current search.")
    elif view_mode == "Grid":
        cols=st.columns(3,gap="large")
        for i,row in enumerate(books.itertuples()):
            with cols[i%3]:
                card = f'<div class="catalog-item"><div class="eyebrow">{row.category}</div><div class="catalog-title">{row.title}</div><div class="catalog-meta">{row.author} — {row.publication_year}</div><div class="catalog-meta">{int(row.available_copies)} available / {int(row.total_copies)} copies</div></div>'
                st.markdown(card,unsafe_allow_html=True)
    else:
        styled_dataframe(books[["book_id","title","author","category","publication_year","total_copies","available_copies"]],use_container_width=True,hide_index=True)

    st.write("")
    section_heading("Catalogue record","Select a book ID to inspect its full record and circulation history.")
    if not books.empty:
        selected_book=st.selectbox("Book ID",books.book_id.tolist(),format_func=lambda x:f"Book {x} — {books.loc[books.book_id==x,'title'].iloc[0]}",label_visibility="collapsed")
        detail=query('''SELECT b.book_id,b.title,a.author_name AS author,c.category_name AS category,b.publication_year,b.isbn,COUNT(bc.copy_id) AS total_copies,SUM(CASE WHEN bc.status='Available' THEN 1 ELSE 0 END) AS available_copies,COUNT(l.loan_id) AS total_loans FROM books b JOIN authors a ON a.author_id=b.author_id JOIN categories c ON c.category_id=b.category_id LEFT JOIN book_copies bc ON bc.book_id=b.book_id LEFT JOIN loans l ON l.copy_id=bc.copy_id WHERE b.book_id=%s GROUP BY b.book_id,b.title,a.author_name,c.category_name,b.publication_year,b.isbn''',(int(selected_book),)).iloc[0]
        detail_html=f'<div class="detail-panel"><div class="eyebrow">BOOK {int(detail.book_id)} · {detail.category}</div><div class="detail-title">{detail.title}</div><div class="detail-meta">By {detail.author} · Published {detail.publication_year}<br>ISBN {detail.isbn or "Not recorded"}<br>{int(detail.available_copies)} of {int(detail.total_copies)} copies available · {int(detail.total_loans)} recorded loans</div></div>'
        st.markdown(detail_html,unsafe_allow_html=True)
        history=query('''SELECT l.loan_id,m.name AS member,l.issue_date,l.due_date,l.return_date,CASE WHEN l.return_date IS NULL AND l.due_date<CURDATE() THEN 'Overdue' WHEN l.return_date IS NULL THEN 'Borrowed' ELSE 'Returned' END AS status FROM loans l JOIN book_copies bc ON bc.copy_id=l.copy_id JOIN members m ON m.member_id=l.member_id WHERE bc.book_id=%s ORDER BY l.issue_date DESC LIMIT 15''',(int(selected_book),))
        styled_dataframe(history,use_container_width=True,hide_index=True)


# =============================================================================
# MEMBERS
# =============================================================================

elif page == "Members":

    st.caption("Library OS  /  Members")

    hero(
        "PEOPLE",
        "Members",
        "Browse members and inspect their borrowing activity."
    )

    search = st.text_input(
        "Search members",
        placeholder="Search by name, email or member ID…",
        label_visibility="collapsed"
    )

    sql = """
        SELECT
            m.member_id,
            m.name,
            m.email,
            m.phone,
            m.join_date,
            COUNT(l.loan_id) AS total_loans,
            SUM(
                CASE
                    WHEN l.return_date IS NULL
                    THEN 1
                    ELSE 0
                END
            ) AS active_loans
        FROM members m
        LEFT JOIN loans l
            ON l.member_id = m.member_id
    """

    params = None

    if search.strip():

        if search.isdigit():

            sql += """
                WHERE m.member_id=%s
            """

            params = (
                int(search),
            )

        else:

            sql += """
                WHERE
                    m.name LIKE %s
                    OR m.email LIKE %s
            """

            text = f"%{search.strip()}%"

            params = (
                text,
                text
            )

    sql += """
        GROUP BY
            m.member_id,
            m.name,
            m.email,
            m.phone,
            m.join_date
        ORDER BY m.name
    """

    styled_dataframe(
        query(sql, params),
        use_container_width=True,
        hide_index=True
    )

    st.write("")

    section_heading(
        "Borrowing history",
        "Select a member to inspect their complete loan record"
    )

    member_id = st.number_input(
        "Member ID",
        min_value=1,
        step=1
    )

    if st.button("Show history"):

        history = query(
            """
            SELECT
                l.loan_id,
                b.title,
                l.issue_date,
                l.due_date,
                l.return_date,
                CASE
                    WHEN l.return_date IS NULL
                         AND l.due_date < CURDATE()
                    THEN 'Overdue'
                    WHEN l.return_date IS NULL
                    THEN 'Borrowed'
                    ELSE 'Returned'
                END AS status
            FROM loans l
            JOIN book_copies bc
                ON bc.copy_id = l.copy_id
            JOIN books b
                ON b.book_id = bc.book_id
            WHERE l.member_id=%s
            ORDER BY l.issue_date DESC
            """,
            (int(member_id),)
        )

        styled_dataframe(
            history,
            use_container_width=True,
            hide_index=True
        )


# =============================================================================
# ISSUE / RETURN
# =============================================================================

elif page == "Issue / Return":

    if not is_admin():
        st.error("Staff authentication is required for circulation actions.")
        st.stop()

    st.caption("Library OS  /  Circulation")

    hero(
        "CIRCULATION",
        "Issue & return",
        "Manage circulation while keeping every copy synchronized with its loan status."
    )

    issue_tab, return_tab = st.tabs(
        [
            "Issue book",
            "Return book"
        ]
    )

    with issue_tab:

        members = query(
            """
            SELECT
                member_id,
                name
            FROM members
            ORDER BY name
            """
        )

        copies = query(
            """
            SELECT
                bc.copy_id,
                b.title
            FROM book_copies bc
            JOIN books b
                ON b.book_id = bc.book_id
            WHERE bc.status='Available'
            ORDER BY
                b.title,
                bc.copy_id
            """
        )

        if copies.empty:

            st.warning(
                "No available copies right now."
            )

        else:

            member_options = {
                f"{row.member_id} — {row.name}":
                    int(row.member_id)
                for row in members.itertuples()
            }

            copy_options = {
                f"Copy {row.copy_id} — {row.title}":
                    int(row.copy_id)
                for row in copies.itertuples()
            }

            c1, c2 = st.columns(2)

            with c1:

                selected_member = st.selectbox(
                    "Member",
                    list(member_options)
                )

            with c2:

                selected_copy = st.selectbox(
                    "Book copy",
                    list(copy_options)
                )

            due_date = st.date_input(
                "Due date",
                date.today() + timedelta(days=14),
                min_value=date.today()
            )

            if st.button(
                "Issue book",
                type="primary"
            ):

                copy_id = copy_options[selected_copy]
                member_id = member_options[selected_member]

                def issue_work(cur):

                    cur.execute(
                        """
                        SELECT status
                        FROM book_copies
                        WHERE copy_id=%s
                        FOR UPDATE
                        """,
                        (copy_id,)
                    )

                    row = cur.fetchone()

                    if not row:
                        raise ValueError(
                            "Copy does not exist."
                        )

                    if row[0] != "Available":
                        raise ValueError(
                            "Copy is no longer available."
                        )

                    cur.execute(
                        """
                        INSERT INTO loans(
                            copy_id,
                            member_id,
                            issue_date,
                            due_date
                        )
                        VALUES(
                            %s,
                            %s,
                            CURDATE(),
                            %s
                        )
                        """,
                        (
                            copy_id,
                            member_id,
                            due_date
                        )
                    )

                    loan_id = cur.lastrowid

                    cur.execute(
                        """
                        UPDATE book_copies
                        SET status='Borrowed'
                        WHERE copy_id=%s
                        """,
                        (copy_id,)
                    )

                    return loan_id

                try:

                    loan_id = execute_transaction(
                        issue_work
                    )

                    st.success(
                        f"Book issued successfully · Loan ID {loan_id}"
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        str(e)
                    )

    with return_tab:

        active_loans = query(
            """
            SELECT
                l.loan_id,
                b.title,
                m.name,
                l.issue_date,
                l.due_date
            FROM loans l
            JOIN book_copies bc
                ON bc.copy_id = l.copy_id
            JOIN books b
                ON b.book_id = bc.book_id
            JOIN members m
                ON m.member_id = l.member_id
            WHERE l.return_date IS NULL
            ORDER BY l.due_date
            """
        )

        styled_dataframe(
            active_loans,
            use_container_width=True,
            hide_index=True
        )

        if not active_loans.empty:

            loan_id = st.selectbox(
                "Loan ID",
                active_loans.loan_id.tolist()
            )

            if st.button(
                "Return book",
                type="primary"
            ):

                def return_work(cur):

                    cur.execute(
                        """
                        SELECT
                            copy_id,
                            return_date
                        FROM loans
                        WHERE loan_id=%s
                        FOR UPDATE
                        """,
                        (int(loan_id),)
                    )

                    row = cur.fetchone()

                    if not row:
                        raise ValueError(
                            "Loan does not exist."
                        )

                    if row[1] is not None:
                        raise ValueError(
                            "Already returned."
                        )

                    cur.execute(
                        """
                        UPDATE loans
                        SET return_date=CURDATE()
                        WHERE loan_id=%s
                        """,
                        (int(loan_id),)
                    )

                    cur.execute(
                        """
                        UPDATE book_copies
                        SET status='Available'
                        WHERE copy_id=%s
                        """,
                        (row[0],)
                    )

                try:

                    execute_transaction(
                        return_work
                    )

                    st.success(
                        "Book returned successfully."
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        str(e)
                    )


# =============================================================================
# FINES
# =============================================================================

elif page == "Fines":

    st.caption("Library OS  /  Fines")

    hero(
        "FINANCE",
        "Fines",
        "Track outstanding charges and payment status without losing the underlying loan context."
    )

    fine_summary = query(
        """
        SELECT
            COUNT(*) AS total_fines,
            SUM(
                CASE
                    WHEN paid_status='Unpaid'
                    THEN 1
                    ELSE 0
                END
            ) AS unpaid_count,
            COALESCE(
                SUM(
                    CASE
                        WHEN paid_status='Unpaid'
                        THEN amount
                        ELSE 0
                    END
                ),
                0
            ) AS unpaid_amount
        FROM fines
        """
    ).iloc[0]

    c1, c2, c3 = st.columns(3)

    with c1:

        st.markdown(
            kpi_card(
                "Recorded fines",
                f"{int(fine_summary.total_fines):,}",
                "All fine records"
            ),
            unsafe_allow_html=True
        )

    with c2:

        st.markdown(
            kpi_card(
                "Unpaid fines",
                f"{int(fine_summary.unpaid_count):,}",
                "Outstanding records",
                "amber"
            ),
            unsafe_allow_html=True
        )

    with c3:

        st.markdown(
            kpi_card(
                "Outstanding",
                f"₹{float(fine_summary.unpaid_amount):,.2f}",
                "Unpaid balance",
                "red"
            ),
            unsafe_allow_html=True
        )

    st.write("")

    fines = query(
        """
        SELECT
            f.fine_id,
            m.name AS member_name,
            b.title,
            f.amount,
            f.paid_status,
            f.paid_date
        FROM fines f
        JOIN loans l
            ON l.loan_id = f.loan_id
        JOIN members m
            ON m.member_id = l.member_id
        JOIN book_copies bc
            ON bc.copy_id = l.copy_id
        JOIN books b
            ON b.book_id = bc.book_id
        ORDER BY
            f.paid_status,
            f.amount DESC
        """
    )

    styled_dataframe(
        fines,
        use_container_width=True,
        hide_index=True
    )

    unpaid = query(
        """
        SELECT fine_id
        FROM fines
        WHERE paid_status='Unpaid'
        ORDER BY fine_id
        """
    )

    if not unpaid.empty and is_admin():

        st.write("")

        fine_id = st.selectbox(
            "Unpaid fine ID",
            unpaid.fine_id.tolist()
        )

        if st.button(
            "Mark as paid",
            type="primary"
        ):

            def pay_work(cur):

                cur.execute(
                    """
                    UPDATE fines
                    SET
                        paid_status='Paid',
                        paid_date=CURDATE()
                    WHERE
                        fine_id=%s
                        AND paid_status='Unpaid'
                    """,
                    (int(fine_id),)
                )

            try:

                execute_transaction(
                    pay_work
                )

                st.success(
                    "Fine marked as paid."
                )

                st.rerun()

            except Exception as e:

                st.error(
                    str(e)
                )


# =============================================================================
# ADMIN
# =============================================================================

elif page == 'Admin':

    if not is_admin():
        st.error('Staff authentication is required.')
        st.stop()

    st.caption('Library OS  /  Staff')
    hero('STAFF DESK', 'Library administration.', 'A restricted workspace for circulation and financial actions. Public visitors only receive the read-only catalogue and analytics.')
    admin_summary=query('''SELECT (SELECT COUNT(*) FROM loans WHERE return_date IS NULL) AS active_loans,(SELECT COUNT(*) FROM loans WHERE return_date IS NULL AND due_date<CURDATE()) AS overdue,(SELECT COUNT(*) FROM fines WHERE paid_status='Unpaid') AS unpaid_fines,(SELECT COALESCE(SUM(amount),0) FROM fines WHERE paid_status='Unpaid') AS unpaid_amount''').iloc[0]
    a,b,c,d=st.columns(4)
    with a: st.metric('Active loans',int(admin_summary.active_loans))
    with b: st.metric('Overdue',int(admin_summary.overdue))
    with c: st.metric('Unpaid fines',int(admin_summary.unpaid_fines))
    with d: st.metric('Outstanding',f'₹{float(admin_summary.unpaid_amount):,.0f}')
    st.write('')
    st.markdown('**Staff actions**')
    st.caption('Issue / Return handles circulation. Fines handles payment updates. These actions modify the cloud database.')


# =============================================================================
# ANALYTICS
# =============================================================================

elif page == "Analytics":

    st.caption("Library OS  /  Analytics")

    hero(
        "INSIGHTS",
        "Analytics",
        "Explore circulation, category, member and fine patterns in the library dataset."
    )

    metric = st.selectbox(
        "Analysis",
        [
            "Monthly Borrowing Trend",
            "Top Authors",
            "Top Categories",
            "Most Active Members",
            "Books Never Borrowed",
            "Loan Duration by Category",
            "Fine Summary"
        ]
    )

    if metric == "Monthly Borrowing Trend":

        df = query(
            """
            SELECT
                DATE_FORMAT(issue_date,'%Y-%m') AS month,
                COUNT(*) AS loans
            FROM loans
            GROUP BY DATE_FORMAT(issue_date,'%Y-%m')
            ORDER BY month
            """
        )

        section_heading(
            "Monthly borrowing",
            "Loan volume over time"
        )

        if not df.empty:
            light_line_chart(df, "month", "loans", height=420)

    elif metric == "Top Authors":

        df = query(
            """
            SELECT
                a.author_name,
                COUNT(l.loan_id) AS borrowings
            FROM authors a
            JOIN books b
                ON b.author_id = a.author_id
            JOIN book_copies bc
                ON bc.book_id = b.book_id
            JOIN loans l
                ON l.copy_id = bc.copy_id
            GROUP BY
                a.author_id,
                a.author_name
            ORDER BY borrowings DESC
            LIMIT 10
            """
        )

        section_heading(
            "Top authors",
            "Authors with the highest circulation"
        )

        if not df.empty:
            light_bar_chart(df, "author_name", "borrowings", height=420, horizontal=True)

    elif metric == "Top Categories":

        df = query(
            """
            SELECT
                c.category_name,
                COUNT(l.loan_id) AS borrowings
            FROM categories c
            JOIN books b
                ON b.category_id = c.category_id
            JOIN book_copies bc
                ON bc.book_id = b.book_id
            JOIN loans l
                ON l.copy_id = bc.copy_id
            GROUP BY
                c.category_id,
                c.category_name
            ORDER BY borrowings DESC
            LIMIT 10
            """
        )

        section_heading(
            "Top categories",
            "Categories generating the most circulation"
        )

        if not df.empty:
            light_bar_chart(df, "category_name", "borrowings", height=420, horizontal=True)

    elif metric == "Most Active Members":

        df = query(
            """
            SELECT
                m.name,
                COUNT(l.loan_id) AS total_loans
            FROM members m
            JOIN loans l
                ON l.member_id = m.member_id
            GROUP BY
                m.member_id,
                m.name
            ORDER BY total_loans DESC
            LIMIT 10
            """
        )

        section_heading(
            "Most active members",
            "Members with the highest number of loans"
        )

        if not df.empty:
            light_bar_chart(df, "name", "total_loans", height=420, horizontal=True)

    elif metric == "Books Never Borrowed":

        df = query(
            """
            SELECT
                b.book_id,
                b.title
            FROM books b
            LEFT JOIN book_copies bc
                ON bc.book_id = b.book_id
            LEFT JOIN loans l
                ON l.copy_id = bc.copy_id
            WHERE l.loan_id IS NULL
            ORDER BY b.title
            """
        )

        section_heading(
            "Books never borrowed",
            "Titles with no recorded circulation"
        )

        styled_dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    elif metric == "Loan Duration by Category":

        df = query(
            """
            SELECT
                c.category_name,
                ROUND(
                    AVG(
                        DATEDIFF(
                            l.return_date,
                            l.issue_date
                        )
                    ),
                    2
                ) AS avg_loan_days
            FROM categories c
            JOIN books b
                ON b.category_id = c.category_id
            JOIN book_copies bc
                ON bc.book_id = b.book_id
            JOIN loans l
                ON l.copy_id = bc.copy_id
            WHERE l.return_date IS NOT NULL
            GROUP BY
                c.category_id,
                c.category_name
            ORDER BY avg_loan_days DESC
            """
        )

        section_heading(
            "Loan duration",
            "Average completed-loan duration by category"
        )

        styled_dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        df = query(
            """
            SELECT
                paid_status,
                COUNT(*) AS fine_count,
                ROUND(
                    SUM(amount),
                    2
                ) AS total_amount
            FROM fines
            GROUP BY paid_status
            ORDER BY paid_status
            """
        )

        section_heading(
            "Fine summary",
            "Paid versus unpaid fine exposure"
        )

        styled_dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

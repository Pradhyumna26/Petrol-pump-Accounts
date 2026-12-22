"""
Petrol Pump - Daily Sales  |  SINGLE FILE:  streamlit run app.py
Needs Streamlit >= 1.46 (top navigation):  pip install -U streamlit requests pandas
"""
import hashlib
import json
import os
import time
import html as _html
import calendar
import requests
import pandas as pd
import streamlit as st
from datetime import date, datetime, timedelta
import streamlit.components.v1 as components


# ---------------------------------------------------------------------
# BRAND  (change these to your own business details)
# ---------------------------------------------------------------------
BRAND_NAME = "PumpDesk India"
BRAND_TAGLINE = "Business suite for petrol pump dealers"
BRAND_SHORT = "Petrol pump business suite"      # small line under the name in the menu bar
CONTACT_EMAIL = ""          # e.g. "support@yourcompany.in"  (shown on the website when filled)
CONTACT_PHONE = ""          # e.g. "+91 98765 43210"

for _k, _v in (("theme.base", "light"), ("theme.primaryColor", "#FF7A1A"),
             ("theme.backgroundColor", "#FFFFFF"), ("theme.secondaryBackgroundColor", "#F6F8FC"),
             ("theme.textColor", "#0F1F3D")):
    try:
        st._config.set_option(_k, _v)
    except Exception:
        pass
try:
    st._config.set_option("theme.base", "light")   # white theme for Streamlit's own widgets
except Exception:
    pass
st.set_page_config(page_title=f"{BRAND_NAME} – Petrol Pump Business Suite", page_icon="⛽", layout="wide")

# =====================================================================
# 1. THEME (all CSS lives here)
# =====================================================================
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

/* =====================================================================
   DESIGN TOKENS
   ===================================================================== */
:root{
  --navy-950:#07152F; --navy-900:#0A1F44; --navy-800:#0E2A5C; --navy-700:#143A7B;
  --bg:#F3F5FA;  --surface:#FFFFFF;  --surface-2:#F6F8FC;  --tint:#FFF3EA;  --line:#E3E8F1;
  --text:#0F1F3D;  --muted:#5F6E88;
  --accent:#FF7A1A;  --accent-2:#FFA94D;  --accent-dark:#E4620A;  --accent-text:#FFFFFF;
  --ok:#12A150;  --danger:#D92D20;
  --sh-sm:0 1px 2px rgba(10,31,68,.06), 0 2px 6px rgba(10,31,68,.05);
  --sh-md:0 10px 28px rgba(10,31,68,.09);
  --sh-lg:0 24px 56px rgba(10,31,68,.16);
  --head:'Plus Jakarta Sans','Inter',system-ui,sans-serif;
}
:root, html, body{ color-scheme:light; }
html, body, [class*="css"], .stApp{ font-family:'Inter',system-ui,-apple-system,'Segoe UI',sans-serif; color:var(--text); }
.stApp{ background:var(--bg); }
[data-testid="stAppViewContainer"]{ background:linear-gradient(180deg,#E8EDF8 0,#F3F5FA 380px); }
[data-testid="stMain"]{ background:transparent; }

h1,h2,h3,h4, p, span, li, label, div{ color:inherit; }
h1,h2,h3,h4{ font-family:var(--head) !important; color:var(--text); letter-spacing:-0.015em; }
h1{ font-weight:800 !important; font-size:2rem !important; }
h2,h3{ font-weight:700 !important; }
.block-container{ padding-top:4.9rem; padding-bottom:2rem; max-width:1240px; }
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"], footer, #MainMenu{ display:none !important; }
[data-testid="InputInstructions"]{ display:none !important; }
section[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"]{ display:none !important; }

/* =====================================================================
   TOP MENU BAR
   ===================================================================== */
header[data-testid="stHeader"]{
  background:linear-gradient(90deg,var(--navy-950) 0%,var(--navy-800) 58%,var(--navy-700) 100%);
  height:4rem; border:none; border-bottom:3px solid var(--accent);
  box-shadow:0 8px 28px rgba(7,21,47,.28);
}
header[data-testid="stHeader"] [data-testid="stToolbar"]{ height:4rem; }
header[data-testid="stHeader"] nav[data-testid="stTopNav"]{ margin-left:300px; gap:6px; }
header[data-testid="stHeader"] a[data-testid="stTopNavLink"]{
  border-radius:999px; padding:.5rem 1.05rem; font-weight:600; font-size:.93rem;
  color:#C9D6EE !important; transition:all .18s ease; border:1px solid transparent;
}
header[data-testid="stHeader"] a[data-testid="stTopNavLink"] *{ color:inherit !important; }
header[data-testid="stHeader"] a[data-testid="stTopNavLink"]:hover{ background:rgba(255,255,255,.10); color:#fff !important; }
header[data-testid="stHeader"] a[data-testid="stTopNavLink"][aria-current="page"]{
  background:linear-gradient(135deg,var(--accent),var(--accent-2)); color:#fff !important;
  box-shadow:0 8px 18px rgba(255,122,26,.40);
}
header[data-testid="stHeader"] button{ color:#C9D6EE !important; }

/* brand lock-up, fixed at the left of the bar */
.element-container:has(.brand-fixed){ height:0 !important; margin:0 !important; padding:0 !important; }
.brand-fixed{ position:fixed; top:0; left:1.4rem; height:4rem; z-index:1000001; display:flex; align-items:center; gap:12px; text-decoration:none; }
.brand-fixed .mark{ width:40px; height:40px; border-radius:12px; display:flex; align-items:center; justify-content:center;
  background:linear-gradient(135deg,var(--accent),var(--accent-2)); box-shadow:0 8px 18px rgba(255,122,26,.45); font-size:1.35rem; }
.brand-fixed .name{ font-family:var(--head); font-weight:800; font-size:1.08rem; color:#fff; line-height:1.1; letter-spacing:-.01em; }
.brand-fixed .tag{ font-size:.68rem; color:#9FB4DA; letter-spacing:.06em; text-transform:uppercase; font-weight:600; margin-top:2px; }

/* user menu: who-chip + round avatar fixed at the right of the bar */
.st-key-user_menu{ position:fixed; top:.6rem; right:1.4rem; z-index:1000001; width:auto !important;
  display:flex !important; flex-direction:row !important; align-items:center; gap:12px; }
.st-key-user_menu .element-container:has(.who){ width:auto !important; }
.who{ text-align:right; line-height:1.15; }
.who b{ display:block; color:#fff; font-size:.86rem; font-weight:700; max-width:230px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.who span{ color:#9FB4DA; font-size:.7rem; letter-spacing:.06em; text-transform:uppercase; font-weight:600; }
.st-key-user_menu [data-testid="stPopover"] button{
  width:42px; height:42px; min-height:42px; min-width:42px; padding:0 !important; border-radius:50%;
  background:linear-gradient(135deg,var(--accent),var(--accent-2)); border:2px solid rgba(255,255,255,.55);
  display:flex; align-items:center; justify-content:center; box-shadow:0 6px 16px rgba(0,0,0,.28);
}
.st-key-user_menu [data-testid="stPopover"] button > *{ display:none !important; }
.st-key-user_menu [data-testid="stPopover"] button::after{ font-weight:800; font-size:1.05rem; line-height:1; color:#fff; font-family:var(--head); }
.st-key-user_menu [data-testid="stPopover"] button:hover{ filter:brightness(1.08); transform:translateY(-1px); }

[data-testid="stPopoverBody"]{
  background:var(--surface) !important; border:1px solid var(--line) !important; border-radius:16px !important;
  min-width:260px; max-width:290px; padding:12px 10px !important; margin:10px 10px 0 0; box-shadow:var(--sh-lg) !important;
}
[data-testid="stPopoverBody"] [data-testid="stVerticalBlock"]{ gap:.25rem !important; }
[data-testid="stPopoverBody"] hr{ margin:.5rem 0 !important; }
[data-testid="stPopoverBody"] [data-testid="stMarkdownContainer"] p{ margin:0; }
[data-testid="stPopoverBody"] a[data-testid="stPageLink-NavLink"]{ padding:.5rem .7rem; border-radius:10px; justify-content:flex-start; }
[data-testid="stPopoverBody"] a[data-testid="stPageLink-NavLink"] *{ color:var(--text) !important; }
[data-testid="stPopoverBody"] a[data-testid="stPageLink-NavLink"]:hover{ background:var(--tint); }
[data-testid="stPopoverBody"] a[data-testid="stPageLink-NavLink"][aria-current="page"]{ background:var(--tint); box-shadow:inset 3px 0 0 var(--accent); }
[data-testid="stPopoverBody"] a[data-testid="stPageLink-NavLink"][aria-current="page"] *{ color:var(--accent-dark) !important; font-weight:700; }
.user-name{ font-weight:700; font-size:1.02rem; color:var(--text); padding:2px 8px 0; font-family:var(--head); }
.user-email{ color:var(--muted); font-size:.84rem; padding:0 8px 2px; word-break:break-all; }
.st-key-profile_btn button{ width:100%; justify-content:flex-start; background:transparent; border:none; padding:.5rem .7rem; border-radius:10px; box-shadow:none; }
.st-key-profile_btn button:hover{ background:var(--tint); color:var(--text); }
.st-key-profile_btn button p{ color:var(--text) !important; }
.st-key-logout_btn button{ color:var(--danger); }
.st-key-logout_btn button p{ color:var(--danger) !important; }

/* =====================================================================
   PAGE HERO + SECTIONS
   ===================================================================== */
.page-hero{ position:relative; overflow:hidden; border-radius:22px; padding:28px 32px; margin:0 0 22px;
  background:linear-gradient(120deg,var(--navy-900) 0%,var(--navy-800) 55%,var(--navy-700) 100%); box-shadow:var(--sh-md); }
.page-hero::before{ content:""; position:absolute; inset:0; opacity:.55;
  background:radial-gradient(520px 220px at 100% 0%,rgba(255,122,26,.55),transparent 70%),
             radial-gradient(380px 200px at 0% 120%,rgba(60,120,255,.35),transparent 70%); }
.page-hero::after{ content:""; position:absolute; right:-40px; bottom:-60px; width:220px; height:220px; border-radius:50%;
  border:28px solid rgba(255,255,255,.05); }
.page-hero > *{ position:relative; z-index:1; }
.page-hero .crumb{ color:#FFB878; font-size:.74rem; font-weight:700; letter-spacing:.12em; text-transform:uppercase; }
.page-hero h1{ color:#fff !important; margin:.35rem 0 .3rem; padding:0 !important; font-size:2rem !important; line-height:1.15; }
.page-hero p{ color:#C5D3EC; margin:0; max-width:640px; font-size:.98rem; }
.page-hero .pump-chip{ position:absolute; right:28px; top:50%; transform:translateY(-50%); z-index:1; text-align:right;
  background:rgba(255,255,255,.10); border:1px solid rgba(255,255,255,.22); border-radius:16px; padding:12px 18px; backdrop-filter:blur(6px); }
.page-hero .pump-chip b{ display:block; color:#fff; font-size:.98rem; font-weight:700; font-family:var(--head); }
.page-hero .pump-chip span{ color:#B7C8E8; font-size:.74rem; letter-spacing:.08em; text-transform:uppercase; font-weight:600; }
.page-title{ margin-bottom:4px; }  .page-sub{ color:var(--muted); margin-bottom:22px; }

.greet{ margin:4px 0 22px; }
.greet h1{ margin:0 0 4px; font-size:2.1rem !important; }
.greet p{ margin:0; color:var(--muted); }
.section-title{ font-family:var(--head); font-size:1.12rem; font-weight:700; margin:30px 0 12px; color:var(--text); display:flex; align-items:center; gap:10px; }
.section-title::before{ content:""; width:5px; height:22px; border-radius:4px; background:linear-gradient(180deg,var(--accent),var(--accent-2)); }
.card-title{ font-family:var(--head); font-weight:700; font-size:1.12rem; margin:.2rem 0 .3rem; color:var(--text); }
.card-text{ color:var(--muted); font-size:.93rem; min-height:48px; }
.icon-tile{ width:48px; height:48px; border-radius:14px; background:var(--tint); border:1px solid #FFD9BD; display:flex; align-items:center; justify-content:center; font-size:1.5rem; margin-bottom:10px; }
.empty-box{ color:var(--muted); padding:14px 16px; background:var(--surface-2); border-radius:12px; border:1px dashed var(--line); }
.empty-box b{ color:var(--text); font-weight:600; }

/* =====================================================================
   CARDS, METRICS, TABLES
   ===================================================================== */
[data-testid="stVerticalBlockBorderWrapper"]{
  background:var(--surface); border:1px solid var(--line) !important; border-radius:18px !important; box-shadow:var(--sh-sm);
}
[data-testid="stMetric"]{
  background:linear-gradient(180deg,#fff,var(--surface-2)); border:1px solid var(--line); border-top:3px solid var(--accent);
  border-radius:16px; padding:14px 18px; box-shadow:var(--sh-sm);
}
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] *{ color:var(--muted) !important; font-weight:600; font-size:.8rem; letter-spacing:.02em; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] *{ color:var(--text) !important; font-weight:800; font-family:var(--head); }
[data-testid="stMetricValue"]{ font-size:clamp(1.15rem,2.1vw,2.1rem) !important; line-height:1.2 !important; }
[data-testid="stMetricValue"] > div, [data-testid="stMetricValue"] div, [data-testid="stMetricValue"] p{
  overflow:visible !important; text-overflow:clip !important; white-space:normal !important; word-break:break-word; font-size:inherit !important; }

[data-testid="stDataFrame"]{ border:1px solid var(--line); border-radius:14px; overflow:hidden; box-shadow:var(--sh-sm); }
[data-testid="stExpander"]{ border:1px solid var(--line); border-radius:14px; background:var(--surface); box-shadow:var(--sh-sm); }
[data-testid="stExpander"] summary{ font-weight:600; }
[data-testid="stAlert"]{ border-radius:14px; border:1px solid var(--line); }
hr{ border-color:var(--line); }

/* in-card links */
[data-testid="stVerticalBlockBorderWrapper"] a[data-testid="stPageLink-NavLink"]{
  background:var(--surface-2); border:1px solid var(--line); border-radius:10px; justify-content:center; transition:all .15s ease; }
[data-testid="stVerticalBlockBorderWrapper"] a[data-testid="stPageLink-NavLink"] *{ color:var(--text) !important; font-weight:600; }
[data-testid="stVerticalBlockBorderWrapper"] a[data-testid="stPageLink-NavLink"]:hover{ border-color:var(--accent); background:var(--tint); transform:translateY(-1px); }
[data-testid="stVerticalBlockBorderWrapper"] a[data-testid="stPageLink-NavLink"]:hover *{ color:var(--accent-dark) !important; }
[class*="st-key-qa_"] a[data-testid="stPageLink-NavLink"]{ padding:0 !important; background:transparent !important; border:none !important; min-height:0 !important; margin:.2rem 0 .3rem; }
[class*="st-key-qa_"] a[data-testid="stPageLink-NavLink"] p{ font-weight:700 !important; font-size:1.15rem !important; color:var(--text) !important; }
[class*="st-key-qa_"] a[data-testid="stPageLink-NavLink"]:hover p{ color:var(--accent-dark) !important; text-decoration:underline; }

/* =====================================================================
   BUTTONS, INPUTS, TABS
   ===================================================================== */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button{
  border-radius:11px; font-weight:600; padding:.55rem 1.2rem; background:var(--surface); color:var(--text);
  border:1px solid var(--line); box-shadow:var(--sh-sm); transition:all .16s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover{ border-color:var(--accent); color:var(--accent-dark); background:var(--tint); transform:translateY(-1px); }
.stButton > button:active, .stButton > button:focus:not(:active){ border-color:var(--accent); color:var(--accent-dark); }
.stButton > button[kind="primary"], .stFormSubmitButton > button{
  background:linear-gradient(135deg,var(--accent),var(--accent-2)); color:var(--accent-text); border:none;
  box-shadow:0 10px 22px rgba(255,122,26,.36); }
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button:hover{
  background:linear-gradient(135deg,var(--accent-dark),var(--accent)); color:var(--accent-text); box-shadow:0 14px 28px rgba(255,122,26,.44); }
.stButton > button p, .stFormSubmitButton > button p{ color:inherit; }

.stTextInput input, .stNumberInput input, .stDateInput input, .stTextArea textarea,
[data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="base-input"]{
  background:var(--surface) !important; color:var(--text) !important; border-color:var(--line) !important; border-radius:11px !important; }
[data-testid="stTextInputRootElement"], [data-baseweb="base-input"], [data-baseweb="input"]{
  background:#fff !important; border:1px solid var(--line) !important; border-radius:11px !important; box-shadow:none !important; }
[data-testid="stTextInputRootElement"]:focus-within, [data-baseweb="input"]:focus-within{
  border-color:var(--accent) !important; box-shadow:0 0 0 4px rgba(255,122,26,.16) !important; }
[data-testid="stTextInputRootElement"] input, [data-baseweb="input"] input{ border:none !important; box-shadow:none !important; background:#fff !important; color:var(--text) !important; }
[data-testid="stTextInputRootElement"] button{ background:#fff !important; color:var(--muted) !important; border:none !important; }
[data-testid="stTextInputRootElement"] button svg{ fill:currentColor; }
[data-testid="stNumberInput"] button{ background:var(--surface-2) !important; color:var(--text) !important; }
label, [data-testid="stWidgetLabel"] p{ color:var(--text) !important; font-weight:600; font-size:.86rem; }
[data-baseweb="popover"] ul, [data-baseweb="menu"]{ background:var(--surface) !important; border-radius:12px; }
[data-baseweb="popover"] li{ color:var(--text) !important; }
[data-baseweb="popover"] > div, [data-baseweb="calendar"], [data-baseweb="calendar"] *{ background-color:#FFFFFF; color:var(--text); }
[data-baseweb="calendar"] [aria-selected="true"], [data-baseweb="calendar"] [aria-selected="true"] *{ background-color:var(--accent) !important; color:#fff !important; }
[data-baseweb="menu"] li:hover, [role="option"]:hover{ background:var(--tint) !important; }
[data-baseweb="menu"] [aria-selected="true"]{ background:var(--tint) !important; color:var(--accent-dark) !important; }

/* tabs -> segmented control */
.stTabs [data-baseweb="tab-list"]{ gap:4px; background:var(--surface-2); padding:5px; border-radius:14px; border:1px solid var(--line); width:fit-content; max-width:100%; }
.stTabs [data-baseweb="tab"]{ height:2.5rem; padding:0 1.1rem; border-radius:10px; background:transparent; }
.stTabs [role="tab"], .stTabs [role="tab"] *{ color:var(--muted) !important; opacity:1 !important; font-weight:600 !important; }
.stTabs [role="tab"][aria-selected="true"]{ background:#fff; box-shadow:var(--sh-sm); }
.stTabs [role="tab"][aria-selected="true"], .stTabs [role="tab"][aria-selected="true"] *{ color:var(--accent-dark) !important; }
.stTabs [role="tab"]:hover, .stTabs [role="tab"]:hover *{ color:var(--accent-dark) !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"]{ display:none !important; }

[data-testid="stDialog"] div[role="dialog"]{ background:var(--surface); border:1px solid var(--line); border-radius:20px; box-shadow:var(--sh-lg); }
[data-testid="stDialog"] h2{ font-size:1.3rem !important; }

/* =====================================================================
   DAILY REPORT PIECES
   ===================================================================== */
.step{ display:flex; gap:12px; align-items:flex-start; padding:8px 0; }
.step .n{ flex:0 0 30px; height:30px; border-radius:50%; background:linear-gradient(135deg,var(--accent),var(--accent-2)); color:#fff; font-weight:700; display:flex; align-items:center; justify-content:center; font-size:.9rem; }
.step b{ display:block; color:var(--text); } .step span{ color:var(--muted); font-size:.9rem; }
.tip{ display:flex; gap:10px; padding:8px 0; color:var(--muted); font-size:.92rem; }
.empty-state{ text-align:center; padding:34px 16px; border:1px dashed #FFCBA3; background:linear-gradient(180deg,#FFFAF5,#fff); border-radius:18px; }
.es-icon{ font-size:2rem; width:64px; height:64px; margin:0 auto 10px; border-radius:50%; background:var(--tint); display:flex; align-items:center; justify-content:center; }
.es-title{ font-family:var(--head); font-weight:700; font-size:1.05rem; color:var(--text); margin-bottom:4px; }
.es-text{ color:var(--muted); font-size:.92rem; }

/* =====================================================================
   LANDING / LOGIN  (business profile)
   ===================================================================== */
.lp-top{ display:flex; align-items:center; justify-content:space-between; margin:-.4rem 0 2.2rem; }
.lp-brand{ display:flex; align-items:center; gap:12px; }
.lp-brand .mark{ width:44px; height:44px; border-radius:13px; display:flex; align-items:center; justify-content:center; font-size:1.45rem;
  background:linear-gradient(135deg,var(--accent),var(--accent-2)); box-shadow:0 10px 22px rgba(255,122,26,.45); }
.lp-brand .name{ font-family:var(--head); font-weight:800; font-size:1.25rem; color:#fff; line-height:1.05; }
.lp-brand .tag{ font-size:.7rem; color:#9FB4DA; letter-spacing:.08em; text-transform:uppercase; font-weight:600; margin-top:3px; }
.lp-contact{ color:#B7C8E8; font-size:.88rem; text-align:right; line-height:1.5; }
.lp-contact b{ color:#fff; }
.lp-eyebrow{ display:inline-flex; align-items:center; gap:8px; background:rgba(255,255,255,.10); border:1px solid rgba(255,255,255,.22);
  color:#FFD2AE; padding:6px 14px; border-radius:999px; font-size:.78rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }
.lp-hero h1{ color:#fff !important; font-size:3rem !important; line-height:1.08; margin:1rem 0 .9rem; letter-spacing:-.03em; }
.lp-hero h1 em{ font-style:normal; background:linear-gradient(135deg,var(--accent),var(--accent-2)); -webkit-background-clip:text; background-clip:text; color:transparent; }
.lp-hero p{ color:#C5D3EC; font-size:1.08rem; line-height:1.6; max-width:600px; margin:0 0 1.2rem; }
.lp-points{ display:grid; grid-template-columns:1fr 1fr; gap:10px 18px; max-width:600px; margin:0 0 1.4rem; }
.lp-points div{ color:#E4ECFA; font-size:.95rem; font-weight:500; display:flex; gap:10px; align-items:center; }
.lp-points i{ font-style:normal; width:22px; height:22px; border-radius:50%; background:rgba(255,122,26,.22); color:#FFB27A; display:inline-flex; align-items:center; justify-content:center; font-size:.78rem; font-weight:800; flex:0 0 22px; }
.lp-badges{ display:flex; flex-wrap:wrap; gap:10px; }
.lp-badges span{ background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.16); color:#D8E3F8; padding:7px 14px; border-radius:12px; font-size:.82rem; font-weight:600; }
.lp-card-title{ font-family:var(--head); font-size:1.55rem; font-weight:800; margin:2px 0 2px; color:var(--text); }
.lp-card-sub{ color:var(--muted); margin-bottom:8px; font-size:.95rem; }
.lp-trust{ margin-top:14px; display:flex; flex-direction:column; gap:9px; }
.lp-trust div{ display:flex; align-items:center; gap:10px; color:#C5D3EC; font-size:.88rem; }
.lp-trust i{ font-style:normal; width:30px; height:30px; border-radius:50%; background:rgba(255,255,255,.10); display:inline-flex; align-items:center; justify-content:center; }
.st-key-login_card{ box-shadow:var(--sh-lg) !important; border-radius:22px !important; padding:.4rem .6rem; }

.lp-stats{ display:grid; grid-template-columns:repeat(4,1fr); gap:14px; margin:2.6rem 0 0; }
.lp-stat{ background:#fff; border:1px solid var(--line); border-radius:18px; padding:18px 20px; box-shadow:var(--sh-md); }
.lp-stat b{ display:block; font-family:var(--head); font-size:1.15rem; color:var(--text); }
.lp-stat span{ color:var(--muted); font-size:.86rem; }
.lp-stat .ic{ font-size:1.5rem; margin-bottom:6px; display:block; }
.lp-head{ text-align:center; margin:4.2rem auto 1.6rem; max-width:720px; }
.lp-head .k{ color:var(--accent-dark); font-size:.78rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase; }
.lp-head h2{ font-size:2.1rem !important; margin:.4rem 0 .5rem; letter-spacing:-.025em; }
.lp-head p{ color:var(--muted); font-size:1.02rem; margin:0; }
.lp-grid{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; }
.lp-svc{ background:#fff; border:1px solid var(--line); border-radius:20px; padding:22px; box-shadow:var(--sh-sm); transition:all .2s ease; }
.lp-svc:hover{ transform:translateY(-5px); box-shadow:var(--sh-lg); border-color:#FFD2AE; }
.lp-svc .ic{ width:50px; height:50px; border-radius:15px; background:linear-gradient(135deg,#FFF3EA,#FFE2CC); display:flex; align-items:center; justify-content:center; font-size:1.55rem; margin-bottom:14px; }
.lp-svc h3{ font-size:1.08rem !important; margin:0 0 6px; }
.lp-svc p{ color:var(--muted); font-size:.92rem; line-height:1.55; margin:0; }
.lp-steps{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; counter-reset:s; }
.lp-step{ position:relative; background:linear-gradient(160deg,var(--navy-900),var(--navy-800)); border-radius:20px; padding:24px 22px; color:#fff; box-shadow:var(--sh-md); overflow:hidden; }
.lp-step::after{ content:""; position:absolute; right:-30px; top:-30px; width:110px; height:110px; border-radius:50%; background:rgba(255,122,26,.20); }
.lp-step .no{ font-family:var(--head); font-weight:800; font-size:2.1rem; background:linear-gradient(135deg,var(--accent),var(--accent-2)); -webkit-background-clip:text; background-clip:text; color:transparent; }
.lp-step b{ display:block; color:#fff; font-size:1.02rem; margin:.2rem 0 .3rem; font-family:var(--head); }
.lp-step span{ color:#B7C8E8; font-size:.9rem; line-height:1.5; }
.lp-band{ margin:3.4rem 0 0; border-radius:24px; padding:34px 38px; color:#fff; display:flex; align-items:center; justify-content:space-between; gap:20px;
  background:linear-gradient(120deg,var(--navy-900),var(--navy-700)); box-shadow:var(--sh-md); position:relative; overflow:hidden; }
.lp-band::before{ content:""; position:absolute; right:-60px; top:-80px; width:300px; height:300px; border-radius:50%; background:radial-gradient(circle,rgba(255,122,26,.5),transparent 70%); }
.lp-band h3{ color:#fff !important; font-size:1.6rem !important; margin:0 0 6px; position:relative; }
.lp-band p{ color:#C5D3EC; margin:0; position:relative; max-width:640px; }
.lp-band .cta{ position:relative; background:linear-gradient(135deg,var(--accent),var(--accent-2)); color:#fff; font-weight:700; padding:12px 22px; border-radius:12px; white-space:nowrap; box-shadow:0 10px 22px rgba(255,122,26,.4); }

.site-footer{ margin:3.6rem 0 .4rem; padding:26px 4px 6px; border-top:1px solid var(--line); display:flex; flex-wrap:wrap; justify-content:space-between; gap:18px; color:var(--muted); font-size:.86rem; }
.site-footer .l{ display:flex; align-items:center; gap:12px; }
.site-footer .mark{ width:34px; height:34px; border-radius:10px; background:linear-gradient(135deg,var(--accent),var(--accent-2)); display:flex; align-items:center; justify-content:center; font-size:1.05rem; }
.site-footer b{ color:var(--text); font-family:var(--head); }
.site-footer .r{ text-align:right; line-height:1.55; }
.site-footer.dark{ border-top-color:rgba(255,255,255,.14); }

@media (max-width: 980px){
  .lp-hero h1{ font-size:2.2rem !important; } .lp-stats{ grid-template-columns:1fr 1fr; } .lp-grid{ grid-template-columns:1fr 1fr; }
  .lp-steps{ grid-template-columns:1fr 1fr; } .lp-band{ flex-direction:column; align-items:flex-start; }
  header[data-testid="stHeader"] nav[data-testid="stTopNav"]{ margin-left:64px; }
  .brand-fixed .name, .brand-fixed .tag, .who{ display:none; }
  .page-hero .pump-chip{ display:none; }
}
@media (max-width: 640px){
  .lp-grid, .lp-steps, .lp-stats, .lp-points{ grid-template-columns:1fr; } h1{ font-size:1.6rem !important; }
  .page-hero{ padding:22px 18px; } .block-container{ padding-top:5rem; }
  .lp-contact{ display:none; }
}

/* landing hero panel */
.st-key-lp_hero{ position:relative; overflow:hidden; border-radius:30px; padding:26px 38px 38px;
  background:linear-gradient(125deg,var(--navy-950) 0%,var(--navy-900) 45%,var(--navy-700) 100%); box-shadow:var(--sh-lg); }
.st-key-lp_hero::before{ content:""; position:absolute; inset:0; pointer-events:none;
  background:radial-gradient(620px 320px at 92% 0%,rgba(255,122,26,.45),transparent 70%),
             radial-gradient(520px 300px at 0% 100%,rgba(70,130,255,.30),transparent 70%); }
.st-key-lp_hero::after{ content:""; position:absolute; right:-90px; bottom:-120px; width:380px; height:380px; border-radius:50%; border:44px solid rgba(255,255,255,.04); pointer-events:none; }
.st-key-lp_hero > *{ position:relative; z-index:1; }
@media (max-width:640px){ .st-key-lp_hero{ padding:20px 18px 26px; border-radius:22px; } }
.st-key-login_card{ background:#fff !important; border:none !important; border-radius:24px !important; padding:1.5rem 1.6rem 1.2rem !important; box-shadow:var(--sh-lg) !important; }
.st-key-login_card [data-baseweb="tab"] p{ color:var(--muted) !important; }
/* sticky live bar + numbered sections (daily report) */
.st-key-live_bar{ position:sticky; top:4.3rem; z-index:90; padding:10px 0; background:linear-gradient(180deg,rgba(243,245,250,.97) 75%,rgba(243,245,250,0)); }
.chips{ display:grid; grid-template-columns:repeat(5,1fr); gap:12px; }
.chip{ position:relative; overflow:hidden; background:#fff; border:1px solid var(--line); border-radius:16px; padding:10px 16px 10px 20px; box-shadow:var(--sh-sm); }
.chip::before{ content:""; position:absolute; left:0; top:0; bottom:0; width:5px; background:linear-gradient(180deg,var(--accent),var(--accent-2)); }
.chip span{ display:block; color:var(--muted); font-size:.68rem; font-weight:700; letter-spacing:.08em; text-transform:uppercase; }
.chip b{ font-family:var(--head); font-size:1.2rem; color:var(--text); }
.chip.cash{ background:linear-gradient(135deg,var(--navy-900),var(--navy-700)); border-color:transparent; }
.chip.cash span{ color:#9FB4DA; } .chip.cash b{ color:#fff; }
.sec-title{ display:flex; align-items:center; gap:12px; font-family:var(--head); font-size:1.25rem; font-weight:800; margin:0 0 2px; color:var(--text); }
.sec-title .n{ width:32px; height:32px; border-radius:10px; background:linear-gradient(135deg,var(--accent),var(--accent-2)); color:#fff; display:flex;
  align-items:center; justify-content:center; font-size:.95rem; font-weight:800; flex:0 0 32px; box-shadow:0 6px 14px rgba(255,122,26,.35); }
.sec-help{ color:var(--muted); font-size:.9rem; margin:0 0 12px 44px; }
@media (max-width:980px){ .chips{ grid-template-columns:repeat(2,1fr); } .sec-help{ margin-left:0; } }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def empty_state(icon: str, title: str, text: str):
    st.markdown(f"<div class='empty-state'><div class='es-icon'>{icon}</div>"
                f"<div class='es-title'>{title}</div><div class='es-text'>{text}</div></div>",
                unsafe_allow_html=True)


def pump_name():
    return (st.session_state.get("profile", {}).get("pump") or "").strip()


def page_header(title: str, subtitle: str = ""):
    pump = _html.escape(pump_name())
    role = {"owner": "Owner", "employee": "Employee"}.get(st.session_state.get("role"), "")
    chip = (f"<div class='pump-chip'><b>{pump}</b><span>{role or 'Dealer'}</span></div>" if pump else "")
    st.markdown(f"<div class='page-hero'><div class='crumb'>{_html.escape(BRAND_NAME)} &rsaquo; {title}</div>"
                f"<h1>{title}</h1><p>{subtitle}</p>{chip}</div>", unsafe_allow_html=True)


def site_footer():
    year = datetime.now().year
    contact = " &middot; ".join(x for x in (_html.escape(CONTACT_EMAIL), _html.escape(CONTACT_PHONE)) if x)
    st.markdown(
        "<div class='site-footer'><div class='l'><div class='mark'>⛽</div>"
        f"<div><b>{BRAND_NAME}</b><br>{BRAND_TAGLINE}</div></div>"
        f"<div class='r'>&copy; {year} {BRAND_NAME}. Serving petrol pump dealers across India."
        + (f"<br>{contact}" if contact else "<br>Secure sign-in &middot; Cloud-saved reports") + "</div></div>",
        unsafe_allow_html=True)


# =====================================================================
# 2. LOGIN  -> plug your Firebase code in where marked
#    On success it must set st.session_state["user_email"]
# =====================================================================
SLIDES = [
    ("""<svg viewBox="0 0 600 340" xmlns="http://www.w3.org/2000/svg"><rect width="600" height="340" fill="#FFF8F3"/>
      <rect x="205" y="45" width="150" height="245" rx="14" fill="#FFFFFF" stroke="#F26B1D" stroke-width="3"/>
      <rect x="223" y="65" width="114" height="64" rx="8" fill="#1B2A41"/>
      <text x="280" y="108" text-anchor="middle" fill="#F26B1D" font-size="28" font-family="monospace">105.40</text>
      <rect x="223" y="148" width="114" height="12" rx="4" fill="#E4E7EC"/><rect x="223" y="170" width="80" height="12" rx="4" fill="#E4E7EC"/>
      <circle cx="245" cy="225" r="14" fill="#E4E7EC"/><circle cx="315" cy="225" r="14" fill="#F26B1D"/>
      <rect x="190" y="290" width="180" height="16" rx="4" fill="#E4E7EC"/>
      <path d="M355 175 C 430 175, 415 262, 452 262" stroke="#667085" stroke-width="9" fill="none" stroke-linecap="round"/>
      <rect x="445" y="245" width="26" height="44" rx="6" fill="#F26B1D"/></svg>""",
     "Nozzle readings", "Record opening and closing readings for every nozzle and see litres and sales instantly."),
    ("""<svg viewBox="0 0 600 340" xmlns="http://www.w3.org/2000/svg"><rect width="600" height="340" fill="#FFF8F3"/>
      <line x1="80" y1="280" x2="530" y2="280" stroke="#E4E7EC" stroke-width="2"/>
      <rect x="110" y="190" width="50" height="90" rx="6" fill="#E4E7EC"/><rect x="190" y="150" width="50" height="130" rx="6" fill="#E4E7EC"/>
      <rect x="270" y="170" width="50" height="110" rx="6" fill="#E4E7EC"/><rect x="350" y="110" width="50" height="170" rx="6" fill="#F26B1D"/>
      <rect x="430" y="130" width="50" height="150" rx="6" fill="#E4E7EC"/>
      <text x="80" y="70" fill="#1B2A41" font-size="30" font-family="sans-serif" font-weight="700">₹ 1,03,819</text>
      <text x="80" y="98" fill="#667085" font-size="16" font-family="sans-serif">Today's sale</text></svg>""",
     "Daily sales", "Enter oils, dips and expenses in one place and save the day's report in a minute."),
    ("""<svg viewBox="0 0 600 340" xmlns="http://www.w3.org/2000/svg"><rect width="600" height="340" fill="#FFF8F3"/>
      <rect x="110" y="50" width="380" height="250" rx="14" fill="#FFFFFF" stroke="#E4E7EC" stroke-width="2"/>
      <rect x="110" y="50" width="380" height="50" rx="14" fill="#E4E7EC"/>
      <text x="136" y="83" fill="#1B2A41" font-size="20" font-family="sans-serif" font-weight="700">December 2026</text>
      <g fill="#E4E7EC">
      <rect x="132" y="120" width="40" height="30" rx="6"/><rect x="182" y="120" width="40" height="30" rx="6"/><rect x="232" y="120" width="40" height="30" rx="6"/><rect x="282" y="120" width="40" height="30" rx="6"/><rect x="332" y="120" width="40" height="30" rx="6"/><rect x="382" y="120" width="40" height="30" rx="6"/><rect x="432" y="120" width="40" height="30" rx="6"/>
      <rect x="132" y="162" width="40" height="30" rx="6"/><rect x="182" y="162" width="40" height="30" rx="6"/><rect x="232" y="162" width="40" height="30" rx="6"/><rect x="282" y="162" width="40" height="30" rx="6"/><rect x="332" y="162" width="40" height="30" rx="6"/><rect x="382" y="162" width="40" height="30" rx="6"/><rect x="432" y="162" width="40" height="30" rx="6"/>
      <rect x="132" y="204" width="40" height="30" rx="6"/><rect x="182" y="204" width="40" height="30" rx="6"/><rect x="232" y="204" width="40" height="30" rx="6"/><rect x="282" y="204" width="40" height="30" rx="6"/><rect x="332" y="204" width="40" height="30" rx="6"/><rect x="382" y="204" width="40" height="30" rx="6"/>
      <rect x="132" y="246" width="40" height="30" rx="6"/><rect x="182" y="246" width="40" height="30" rx="6"/><rect x="232" y="246" width="40" height="30" rx="6"/></g>
      <rect x="432" y="204" width="40" height="30" rx="6" fill="#F26B1D"/></svg>""",
     "Monthly reports", "Totals for litres, sales and expenses for any month, with a day-wise breakdown."),
    ("""<svg viewBox="0 0 600 340" xmlns="http://www.w3.org/2000/svg"><rect width="600" height="340" fill="#FFF8F3"/>
      <g stroke="#E4E7EC" stroke-width="1"><line x1="70" y1="90" x2="540" y2="90"/><line x1="70" y1="150" x2="540" y2="150"/><line x1="70" y1="210" x2="540" y2="210"/><line x1="70" y1="270" x2="540" y2="270"/></g>
      <polyline points="80,250 150,230 220,238 290,185 360,170 430,120 520,85" fill="none" stroke="#F26B1D" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>
      <g fill="#F26B1D"><circle cx="80" cy="250" r="7"/><circle cx="220" cy="238" r="7"/><circle cx="360" cy="170" r="7"/><circle cx="520" cy="85" r="7"/></g>
      <text x="70" y="312" fill="#667085" font-size="15" font-family="sans-serif">Jan</text><text x="300" y="312" fill="#667085" font-size="15" font-family="sans-serif">Jun</text><text x="500" y="312" fill="#667085" font-size="15" font-family="sans-serif">Dec</text></svg>""",
     "Annual report", "See the whole year by month and fuel type, and compare how your pump is growing."),
]

CAROUSEL_HTML = """
<style>
  *{box-sizing:border-box;margin:0;font-family:Inter,'Segoe UI',sans-serif}
  body{background:transparent;color-scheme:light;padding:2px 2px 14px}
  .wrap{position:relative;border:1px solid #E3E8F1;border-radius:22px;overflow:hidden;background:#FFFFFF;box-shadow:0 18px 44px rgba(10,31,68,.14)}
  .track{display:flex;transition:transform .55s cubic-bezier(.4,0,.2,1)}
  .slide{min-width:100%}
  .slide{background:#FFF8F3}
  .slide svg{display:block;width:100%;height:250px}
  .cap{padding:16px 24px 54px;background:#FFFFFF}
  .cap h3{color:#0F1F3D;font-size:19px;margin-bottom:4px;font-weight:700}
  .cap p{color:#5F6E88;font-size:14px;line-height:1.5}
  .arrow{position:absolute;top:38%;transform:translateY(-50%);width:42px;height:42px;border-radius:50%;
         border:1px solid #E3E8F1;background:rgba(255,255,255,.96);color:#0F1F3D;font-size:20px;cursor:pointer;box-shadow:0 6px 16px rgba(10,31,68,.14)}
  .arrow:hover{background:#FF7A1A;color:#FFFFFF;border-color:#FF7A1A}
  .prev{left:12px}.next{right:12px}
  .dots{position:absolute;bottom:18px;left:24px;display:flex;gap:7px}
  .dot{width:8px;height:8px;border-radius:50%;background:#D5DAE3;cursor:pointer}
  .dot.on{background:#FF7A1A;width:24px;border-radius:6px}
</style>
<div class="wrap" id="w">
  <div class="track" id="t">__SLIDES__</div>
  <button class="arrow prev" id="p" aria-label="Previous">&#8249;</button>
  <button class="arrow next" id="n" aria-label="Next">&#8250;</button>
  <div class="dots" id="d"></div>
</div>
<script>
  const t=document.getElementById('t'), n=t.children.length, d=document.getElementById('d');
  let i=0, timer;
  for(let k=0;k<n;k++){const e=document.createElement('div');e.className='dot';e.onclick=()=>go(k);d.appendChild(e);}
  function go(k){i=(k+n)%n;t.style.transform='translateX(-'+(i*100)+'%)';
    [...d.children].forEach((e,j)=>e.classList.toggle('on',j===i));}
  document.getElementById('p').onclick=()=>{go(i-1);reset()};
  document.getElementById('n').onclick=()=>{go(i+1);reset()};
  function reset(){clearInterval(timer);timer=setInterval(()=>go(i+1),5000);}
  go(0);reset();
</script>
"""


def carousel():
    slides_html = "".join(
        f"<div class='slide'>{svg}<div class='cap'><h3>{title}</h3><p>{text}</p></div></div>"
        for svg, title, text in SLIDES
    )
    html = CAROUSEL_HTML.replace("__SLIDES__", slides_html)
    if hasattr(st, "iframe"):          # newer Streamlit
        st.iframe(html, height=385)
    else:                              # older Streamlit
        components.html(html, height=385)


def cfg(name: str) -> str:
    """Finds a setting (FIREBASE_API_KEY, FIREBASE_PROJECT_ID) in this order:
       1) Streamlit's Secrets box / .streamlit/secrets.toml
       2) a plain secrets.toml file sitting NEXT TO app.py (no folder needed)
       3) an environment variable
       Raises KeyError if it is not found anywhere."""
    try:
        if name in st.secrets:
            return str(st.secrets[name])
    except Exception:
        pass
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "secrets.toml")
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8-sig") as fh:
                for line in fh:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, val = line.split("=", 1)
                    if key.strip() == name:
                        val = val.strip()
                        val = val[1:].split(val[0], 1)[0] if val[:1] in "\"'" else val.split("#")[0].strip()
                        if val:
                            return val
        except Exception:
            pass
    if os.environ.get(name):
        return os.environ[name]
    raise KeyError(name)


def firebase_auth(action: str, email: str, password: str):
    """action = 'signUp' or 'signInWithPassword'. Returns (ok, data_or_message)."""
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:{action}"
    try:
        r = requests.post(url,
                          params={"key": cfg("FIREBASE_API_KEY")},
                          json={"email": email, "password": password,
                                "returnSecureToken": True},
                          timeout=15)
        data = r.json()
    except KeyError:
        return False, "FIREBASE_API_KEY is missing. Add it to the Streamlit Secrets box or to a secrets.toml file next to app.py."
    except Exception as e:
        return False, f"Could not reach Firebase: {e}"
    if r.ok:
        return True, data
    msg = data.get("error", {}).get("message", "Unknown error")
    if msg.startswith("WEAK_PASSWORD"):
        return False, "Password must be at least 6 characters."
    friendly = {
        "EMAIL_EXISTS": "This email already has an account. Please log in.",
        "INVALID_LOGIN_CREDENTIALS": "Wrong email or password.",
        "INVALID_EMAIL": "Enter a valid email address.",
        "OPERATION_NOT_ALLOWED": "Email/Password sign-in is not enabled in Firebase.",
    }
    return False, friendly.get(msg, msg)


# =====================================================================
# 2b. FIREBASE SESSION + FIRESTORE DATABASE (saved online per dealer)
# =====================================================================
def start_session(res):
    st.session_state["fresh_login"] = True          # hides the old login screen while the first page loads
    st.session_state["user_email"] = res["email"]
    st.session_state["firebase_uid"] = res["localId"]
    st.session_state["id_token"] = res["idToken"]
    st.session_state["refresh_token"] = res["refreshToken"]
    st.session_state["token_expiry"] = time.time() + int(res.get("expiresIn", 3600))


def own_uid():
    """The logged-in person's own Firebase user id."""
    return st.session_state["firebase_uid"]


def uid():
    """Whose data we read/write. Owner = own id. Employee = the OWNER's id (so both see the same pump data)."""
    return st.session_state.get("data_uid") or st.session_state["firebase_uid"]


def is_owner():
    """Fail-closed: anything other than a confirmed owner is treated as an employee."""
    return st.session_state.get("role") == "owner"


# How many days back an employee may enter a report (0 = today only). Owner has no limit.
EMPLOYEE_BACKDATE_DAYS = 2


def get_token():
    """Returns a valid login token, refreshing it quietly when it is about to expire."""
    if time.time() > st.session_state.get("token_expiry", 0) - 60:
        r = requests.post("https://securetoken.googleapis.com/v1/token",
                          params={"key": cfg("FIREBASE_API_KEY")},
                          data={"grant_type": "refresh_token",
                                "refresh_token": st.session_state.get("refresh_token", "")},
                          timeout=15)
        if not r.ok:
            raise RuntimeError("Your session expired. Please logout and login again.")
        d = r.json()
        st.session_state["id_token"] = d["id_token"]
        st.session_state["refresh_token"] = d["refresh_token"]
        st.session_state["token_expiry"] = time.time() + int(d["expires_in"])
    return st.session_state["id_token"]


def _fs(method, path, **kw):
    try:
        pid = cfg("FIREBASE_PROJECT_ID")
    except Exception:
        raise RuntimeError("FIREBASE_PROJECT_ID is missing. Add it to the Streamlit Secrets box or to a secrets.toml file next to app.py.")
    url = f"https://firestore.googleapis.com/v1/projects/{pid}/databases/(default)/documents/{path}"
    return requests.request(method, url, headers={"Authorization": f"Bearer {get_token()}"},
                            timeout=20, **kw)


def _check(r):
    if r.ok:
        return
    try:
        msg = r.json()["error"]["message"]
    except Exception:
        msg = r.text[:200]
    if r.status_code == 403:
        msg = "Permission denied - check your Firestore rules. (" + msg + ")"
    raise RuntimeError(msg)


def _jdefault(o):
    try:
        return float(o)
    except Exception:
        return str(o)


def fs_set_json(path, obj):
    body = {"fields": {"json": {"stringValue": json.dumps(obj, default=_jdefault)}}}
    _check(_fs("PATCH", path, json=body))


def fs_get_json(path):
    r = _fs("GET", path)
    if r.status_code == 404 and "does not exist" not in r.text:
        return None
    _check(r)
    return json.loads(r.json()["fields"]["json"]["stringValue"])


def fs_list_json(collection):
    out, token = {}, None
    while True:
        params = {"pageSize": 300}
        if token:
            params["pageToken"] = token
        r = _fs("GET", collection, params=params)
        _check(r)
        j = r.json()
        for d in j.get("documents", []):
            try:
                out[d["name"].split("/")[-1]] = json.loads(d["fields"]["json"]["stringValue"])
            except Exception:
                pass
        token = j.get("nextPageToken")
        if not token:
            break
    return out


def fs_delete(path):
    r = _fs("DELETE", path)
    if r.status_code != 404:
        _check(r)


def fs_set_fields(path, fields, only_these=False):
    """Writes REAL Firestore fields (strings / booleans) so the security rules can read them.
    only_these=True changes just the given fields and leaves the others alone."""
    def enc(v):
        return {"booleanValue": v} if isinstance(v, bool) else {"stringValue": str(v)}
    params = [("updateMask.fieldPaths", k) for k in fields] if only_these else None
    _check(_fs("PATCH", path, params=params, json={"fields": {k: enc(v) for k, v in fields.items()}}))


def fs_get_fields(path):
    """Returns {field: value} or None when the document does not exist."""
    r = _fs("GET", path)
    if r.status_code == 404:
        return None
    _check(r)
    out = {}
    for k, v in r.json().get("fields", {}).items():
        out[k] = v["booleanValue"] if "booleanValue" in v else v.get("stringValue", "")
    return out


def get_reports(force=False):
    """All saved daily reports of this dealer: {'2026-12-20': {...}, ...} (cached per session)."""
    if force or "reports" not in st.session_state:
        try:
            st.session_state["reports"] = fs_list_json(f"users/{uid()}/daily")
        except Exception as e:
            st.error(f"Could not load your saved reports: {e}")
            return {}
    return st.session_state["reports"]


def get_saved(kind):
    """Saved monthly / annual reports (cached per session)."""
    k = f"{kind}_saved"
    if k not in st.session_state:
        try:
            st.session_state[k] = fs_list_json(f"users/{uid()}/{kind}")
        except Exception as e:
            st.error(f"Could not load saved reports: {e}")
            return {}
    return st.session_state[k]


# =====================================================================
# 2c. CALCULATIONS + SMALL HELPERS
# =====================================================================
UPI_TYPES = ["Google Pay", "PhonePe", "Paytm", "Paytm Business", "PhonePe Business", "Card"]
FUELS = ["Petrol", "Diesel", "Power Petrol", "Power Diesel"]
FUEL_GROUP = {"Petrol": "Petrol", "Power Petrol": "Petrol", "Diesel": "Diesel", "Power Diesel": "Diesel"}
LCOLS = [f"{f} (L)" for f in FUELS]


def num(x):
    try:
        v = float(x)
        return 0.0 if v != v else v
    except Exception:
        return 0.0


def txt(x):
    if x is None or (isinstance(x, float) and x != x):
        return ""
    return str(x).strip()


def money(x):
    return f"₹{x:,.2f}"


def table(df):
    try:
        st.dataframe(df, width="stretch", hide_index=True)
    except Exception:
        st.dataframe(df, use_container_width=True, hide_index=True)


def editor(df, key, config, fixed=False, disabled=None):
    kw = dict(num_rows="fixed" if fixed else "dynamic", hide_index=True, key=key, column_config=config)
    if disabled:
        kw["disabled"] = disabled
    try:
        return st.data_editor(df, width="stretch", **kw)
    except Exception:
        return st.data_editor(df, use_container_width=True, **kw)


PAY_MODES = ["Cash received", "UPI", "Bank transfer"]
CASH_MODES = {"", "cash", "cash received"}


def is_cash_mode(m):
    return txt(m).lower() in CASH_MODES


def day_row(ds, r):
    c = compute_day(r)
    row = {"Date": ds}
    for f in FUELS:
        row[f"{f} (L)"] = round(c["litres"][f], 2)
    row["Fuel sales (₹)"] = round(c["fuel_total"], 2)
    row["Oil sales (₹)"] = round(c["oil_total"], 2)
    row["Total sales (₹)"] = round(c["total"], 2)
    row["Expenses (₹)"] = round(c["exp_total"], 2)
    row["Net (₹)"] = round(c["net"], 2)
    for f in FUELS:                      # hidden helper columns (start with _)
        row[f"_sales_{f}"] = round(c["sales"][f], 2)
    return row


def rows_df(reports, keep):
    rows = [day_row(d, reports[d]) for d in sorted(reports) if keep(d)]
    return pd.DataFrame(rows)


def make_result(title, df, first_col, count):
    totals = {"litres": float(sum(df[c].sum() for c in LCOLS)),
              "sales": float(df["Total sales (₹)"].sum()),
              "expenses": float(df["Expenses (₹)"].sum()),
              "net": float(df["Net (₹)"].sum())}
    by_fuel = [{"Fuel": f, "Litres sold": round(float(df[f"{f} (L)"].sum()), 2),
                "Sales (₹)": round(float(df[f"_sales_{f}"].sum()), 2)} for f in FUELS]
    return {"title": title, "first_col": first_col, "count": int(count), "totals": totals,
            "by_fuel": by_fuel, "table": df.to_dict("records"),
            "saved_on": datetime.now().strftime("%d %b %Y, %H:%M")}


def render_result(res, key):
    df = pd.DataFrame(res["table"])
    t = res["totals"]
    st.markdown(f"<div class='section-title'>{res['title']}</div>", unsafe_allow_html=True)
    m = st.columns(4, gap="medium")
    m[0].metric("Total litres", f"{t['litres']:,.2f}")
    m[1].metric("Total sales (₹)", f"{t['sales']:,.2f}")
    m[2].metric("Total expenses (₹)", f"{t['expenses']:,.2f}")
    m[3].metric("Net (₹)", f"{t['net']:,.2f}")
    st.caption(f"Based on {res['count']} saved daily report(s). Calculated on {res.get('saved_on', '')}.")
    bf = pd.DataFrame(res["by_fuel"])
    bf = bf[(bf["Litres sold"] != 0) | (bf["Sales (₹)"] != 0)]
    if not bf.empty:
        st.markdown("**By fuel type**")
        table(bf)
    show = df[[c for c in df.columns if not c.startswith("_")]]
    for c in LCOLS:
        if c in show.columns and show[c].sum() == 0:
            show = show.drop(columns=[c])
    st.markdown("**Breakdown**")
    table(show)
    fc = res["first_col"]
    chart_df = show[[fc, "Total sales (₹)"]]
    try:
        st.bar_chart(chart_df, x=fc, y="Total sales (₹)", sort=False)
    except Exception:
        st.bar_chart(chart_df, x=fc, y="Total sales (₹)")
    st.download_button("Download as CSV", show.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"{res['title'].replace(' ', '_')}.csv", mime="text/csv",
                       key=f"dl_{key}")


def login_screen():
    # the website landing page has its own look: no menu bar
    st.markdown("<style>header[data-testid='stHeader']{display:none}"
                ".block-container{padding-top:1.4rem;max-width:1240px}</style>", unsafe_allow_html=True)
    contact_bits = "".join(f"<div>{_html.escape(x)}</div>" for x in (CONTACT_EMAIL, CONTACT_PHONE) if x)
    contact = f"<div class='lp-contact'><b>Talk to us</b>{contact_bits}</div>" if contact_bits else \
        "<div class='lp-contact'><b>Secure dealer login</b><div>Owner &amp; employee access</div></div>"

    with st.container(key="lp_hero"):
        st.markdown(
            "<div class='lp-top'><div class='lp-brand'><div class='mark'>⛽</div><div>"
            f"<div class='name'>{BRAND_NAME}</div><div class='tag'>{BRAND_TAGLINE}</div></div></div>"
            f"{contact}</div>", unsafe_allow_html=True)
        left, right = st.columns([1.3, 1], gap="large")
        with left:
            st.markdown(
                "<div class='lp-hero'><span class='lp-eyebrow'>★ Built for petrol pump dealers across India</span>"
                "<h1>Run your petrol pump's daily business <em>smarter</em>.</h1>"
                "<p>One simple system for nozzle sales, pump boy cash, oils, tank dips, credit customers and "
                "monthly &amp; annual reports. Replace the paper sheets and the manual totals.</p>"
                "<div class='lp-points'>"
                "<div><i>✓</i>Nozzle-wise daily sales</div><div><i>✓</i>Pump boy duty sheets</div>"
                "<div><i>✓</i>Credit customer ledger</div><div><i>✓</i>Monthly &amp; annual reports</div></div>"
                "<div class='lp-badges'><span>Works for any oil company dealership</span>"
                "<span>₹ INR &amp; Indian date formats</span><span>Owner &amp; employee logins</span></div></div>",
                unsafe_allow_html=True)
        with right:
            with st.container(border=True, key="login_card"):
                st.markdown("<div class='lp-card-title'>Welcome back</div>"
                            "<div class='lp-card-sub'>Log in to continue to your dashboard.</div>",
                            unsafe_allow_html=True)
                try:
                    allow_signup = cfg("ALLOW_SIGNUP").strip().lower() not in ("no", "false", "0")
                except KeyError:
                    allow_signup = True
                if allow_signup:
                    tab_login, tab_new = st.tabs(["Login", "Create owner account"])
                else:
                    tab_login, tab_new = st.container(), None
                with tab_login:
                    # st.form => pressing Enter inside a field submits the form in one go
                    with st.form("login_form", border=False):
                        email = st.text_input("Email", key="login_email")
                        password = st.text_input("Password", type="password", key="login_pw")
                        submitted = st.form_submit_button("Login", type="primary", use_container_width=True)
                    if submitted:
                        if not (email and password):
                            st.error("Enter your email and password.")
                        else:
                            ok, res = firebase_auth("signInWithPassword", email.strip(), password)
                            if ok:
                                start_session(res)
                                st.rerun()
                            else:
                                st.error(res)
                if tab_new is not None:
                    with tab_new:
                        with st.form("signup_form", border=False):
                            new_pump = st.text_input("Petrol pump name", key="new_pump",
                                                     placeholder="e.g. Aditya Filling Station")
                            new_email = st.text_input("Email", key="new_email")
                            new_pw = st.text_input("Password", type="password", key="new_pw")
                            created = st.form_submit_button("Create account", type="primary", use_container_width=True)
                        if created:
                            if not (new_pump.strip() and new_email and new_pw):
                                st.error("Enter your petrol pump name, an email and a password.")
                            else:
                                ok, res = firebase_auth("signUp", new_email.strip(), new_pw)
                                if ok:
                                    start_session(res)
                                    prof = {"name": "", "phone": "", "pump": new_pump.strip(), "address": ""}
                                    try:
                                        fs_set_json(f"users/{res['localId']}/meta/profile", prof)
                                        st.session_state["profile"] = prof
                                        st.session_state["profile_loaded"] = True
                                    except Exception:
                                        pass   # you can add the pump name later from the Profile menu
                                    st.rerun()
                                else:
                                    st.error(res)

            st.markdown(
                "<div class='lp-trust'>"
                "<div><i>🔒</i>Secure login for every dealer account</div>"
                "<div><i>☁️</i>Reports are saved online and open from any device</div>"
                "<div><i>📱</i>Works on phone, tablet and computer</div></div>", unsafe_allow_html=True)

    st.markdown(
        "<div class='lp-stats'>"
        "<div class='lp-stat'><span class='ic'>☁️</span><b>Cloud saved</b><span>Every report backed up online</span></div>"
        "<div class='lp-stat'><span class='ic'>📱</span><b>Any device</b><span>Phone, tablet or computer</span></div>"
        "<div class='lp-stat'><span class='ic'>👥</span><b>Owner &amp; staff access</b><span>You decide who can see what</span></div>"
        "<div class='lp-stat'><span class='ic'>🔒</span><b>Secure sign-in</b><span>Protected by Firebase authentication</span></div></div>"
        "<div class='lp-head'><div class='k'>What we provide</div><h2>Everything your pump needs, in one place</h2>"
        "<p>Designed with dealers, for the way a petrol pump really runs every day.</p></div>"
        "<div class='lp-grid'>"
        "<div class='lp-svc'><div class='ic'>⛽</div><h3>Nozzle sales &amp; testing</h3><p>Opening and closing readings for every nozzle, test litres, and instant litres sold, rate and amount.</p></div>"
        "<div class='lp-svc'><div class='ic'>👷</div><h3>Pump boy duty sheets</h3><p>Sale less testing, online payments, credits and expenses give each pump boy's cash due, checked against the cash he counts.</p></div>"
        "<div class='lp-svc'><div class='ic'>🛢️</div><h3>Oils &amp; lubricants stock</h3><p>Opening stock, receipts and sales for 2T and engine oils, carried forward automatically each day.</p></div>"
        "<div class='lp-svc'><div class='ic'>📏</div><h3>Tank dips &amp; stock check</h3><p>Record the morning dips and compare book stock with the physical stock in every tank.</p></div>"
        "<div class='lp-svc'><div class='ic'>👥</div><h3>Customers &amp; credit ledger</h3><p>Track credit sales, repayments and the outstanding balance of every customer.</p></div>"
        "<div class='lp-svc'><div class='ic'>📊</div><h3>Monthly &amp; annual reports</h3><p>Day-wise breakdowns, totals by fuel and a salary register, calculated for you with no manual totals.</p></div></div>"
        "<div class='lp-head'><div class='k'>See it in action</div><h2>A quick look inside</h2>"
        "<p>The screens your team will use every day.</p></div>", unsafe_allow_html=True)
    _, mid, _ = st.columns([1, 2.2, 1])
    with mid:
        carousel()
    st.markdown(
        "<div class='lp-head'><div class='k'>How it works</div><h2>Up and running in four steps</h2></div>"
        "<div class='lp-steps'>"
        "<div class='lp-step'><div class='no'>01</div><b>Create your account</b><span>Sign up as the owner with your petrol pump name.</span></div>"
        "<div class='lp-step'><div class='no'>02</div><b>Set up once</b><span>Add your nozzles and pump boys, then save the list for every new day.</span></div>"
        "<div class='lp-step'><div class='no'>03</div><b>Enter the day</b><span>Fill readings, oils, dips and expenses, then press Save.</span></div>"
        "<div class='lp-step'><div class='no'>04</div><b>Review anytime</b><span>Open monthly and annual reports, customers and staff whenever you need.</span></div></div>"
        "<div class='lp-band'><div><h3>Ready to run your pump the smart way?</h3>"
        "<p>Log in or create your owner account in the panel at the top of this page. It takes less than a minute.</p></div>"
        "<div class='cta'>↑ Get started</div></div>", unsafe_allow_html=True)
    site_footer()


def logout():
    st.session_state.clear()
    st.rerun()


# =====================================================================
# 3. PAGES
# =====================================================================
def get_setup(force=False):
    """Permanent pump setup (nozzle names and fuels) - the same every day until the dealer changes it."""
    if force or "pump_setup" not in st.session_state:
        try:
            st.session_state["pump_setup"] = fs_get_json(f"users/{uid()}/meta/setup") or {}
        except Exception:
            st.session_state["pump_setup"] = {}
    return st.session_state["pump_setup"]


def save_setup(nozzles):
    """nozzles: list of {name, fuel}. Saved online so every new day starts with these nozzles."""
    clean = [{"name": txt(n.get("name")), "fuel": txt(n.get("fuel")), "boy": txt(n.get("boy"))}
             for n in nozzles if txt(n.get("fuel")) in FUELS]
    setup = dict(get_setup())
    setup["nozzles"] = clean
    fs_set_json(f"users/{uid()}/meta/setup", setup)
    st.session_state["pump_setup"] = setup
    # days that are not saved yet must pick up the new nozzle list
    reps = get_reports()
    for k in [k for k in list(st.session_state.keys()) if k.startswith("base_")]:
        if k[5:] not in reps:
            reset_date_state(k[5:])


def today_ist():
    """Today's date in India (the server clock may still be on yesterday early in the morning)."""
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Asia/Kolkata")).date()
    except Exception:
        return date.today()


# =====================================================================
# DAILY REPORT: constants + helpers (everything is entered on ONE page)
# =====================================================================
ONLINE_TYPES = ["Paytm 1 / BPe 1", "Paytm 2 / BPe 2", "PhonePe", "Google Pay", "ONGO / Card swipe"]
LEGACY_ONLINE = {"google pay": "Google Pay", "phonepe": "PhonePe", "phonepe business": "PhonePe",
                 "paytm": "Paytm 1 / BPe 1", "paytm business": "Paytm 1 / BPe 1", "card": "ONGO / Card swipe"}
LEGACY_ROW = "Earlier entry (not split by pump boy)"
NOTE_VALUES = [500, 200, 100, 50, 20, 10]
SAL_TYPES = ["Salary", "Advance", "Bonus", "Other"]
SAL_MODES = ["Cash from drawer", "Bank / UPI"]
DIP_COLS = ["tank", "fuel", "open_dip", "open_stock", "receipt", "close_dip", "close_stock"]
DIP_NUM = ["open_dip", "open_stock", "receipt", "close_dip", "close_stock"]


def blank_dips():
    return [{"tank": "Tank 1", "fuel": "Petrol", "open_dip": 0.0, "open_stock": 0.0, "receipt": 0.0, "close_dip": 0.0, "close_stock": 0.0},
            {"tank": "Tank 2", "fuel": "Diesel", "open_dip": 0.0, "open_stock": 0.0, "receipt": 0.0, "close_dip": 0.0, "close_stock": 0.0}]


def norm_dips(rows, carry=False):
    """Bring dip rows to the open / received / close layout.
    Old reports (single dip/stock) are treated as the closing (9 AM) reading.
    carry=True -> yesterday's closing becomes today's opening, the rest is left blank."""
    out = []
    for r in rows or []:
        if "close_dip" in r or "open_dip" in r:
            o_dip, o_stk = num(r.get("open_dip")), num(r.get("open_stock"))
            c_dip, c_stk = num(r.get("close_dip")), num(r.get("close_stock"))
            rec = num(r.get("receipt"))
        else:
            o_dip, o_stk, rec = 0.0, 0.0, 0.0
            c_dip, c_stk = num(r.get("dip")), num(r.get("stock"))
        if carry:
            o_dip, o_stk, c_dip, c_stk, rec = c_dip, c_stk, 0.0, 0.0, 0.0
        out.append({"tank": r.get("tank", ""), "fuel": r.get("fuel"), "open_dip": o_dip, "open_stock": o_stk,
                    "receipt": rec, "close_dip": c_dip, "close_stock": c_stk})
    return out


def mkdf(rows, cols, numeric):
    df = pd.DataFrame(rows, columns=cols)
    for c in numeric:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype(float)
    return df


def boy_col(opts, help_text=""):
    if opts:
        return st.column_config.SelectboxColumn("Pump boy", options=opts, help=help_text)
    return st.column_config.TextColumn("Pump boy", help=help_text)


def fix_sel(df, col, options):
    """Selectbox columns need None (not NaN / unknown text) for empty cells. Returns (df, options)."""
    vals = [txt(x) for x in df[col]]
    opts = list(options) + [v for v in dict.fromkeys(vals) if v and v not in options]
    df[col] = pd.Series([v or None for v in vals], index=df.index, dtype="object")
    return df, opts


_STATE_PREFIXES = ("base_", "noz_", "nozver_", "oil_", "dip_", "exp_", "upi_", "cred_", "sal_", "dutyon_", "dutycash_", "rate_")


def reset_date_state(ds):
    for k in list(st.session_state.keys()):
        if isinstance(k, str) and ds in k and k.startswith(_STATE_PREFIXES):
            try:
                del st.session_state[k]
            except Exception:
                pass


def _boy_key(b):
    return " ".join(txt(b).lower().split())


def build_base(ds, reports):
    """Starting values for a date: the saved report, or yesterday's closing as today's opening."""
    if ds in reports:
        return json.loads(json.dumps(reports[ds])), "saved"
    setup_noz = get_setup().get("nozzles") or []
    earlier = [k for k in reports if k < ds]
    if earlier:
        prev_date = max(earlier)
        p = reports[prev_date]
        prev_close = {norm_name(n.get("name")): num(n.get("closing")) for n in p.get("nozzles", [])}
        prev_boy = {norm_name(n.get("name")): txt(n.get("boy")) for n in p.get("nozzles", [])}
        names = setup_noz or [{"name": n.get("name", ""), "fuel": n.get("fuel"), "boy": n.get("boy", "")} for n in p.get("nozzles", [])]
        noz = []
        for n in names:
            o = prev_close.get(norm_name(n.get("name")), 0.0)
            boy = txt(n.get("boy")) or prev_boy.get(norm_name(n.get("name")), "")
            noz.append({"name": n.get("name", ""), "fuel": n.get("fuel"), "boy": boy,
                        "opening": o, "closing": o, "test": 0.0})
        oils = []
        for o in p.get("oils", []):
            left = num(o.get("open")) + num(o.get("recv")) - num(o.get("qty"))   # yesterday's closing stock
            oils.append({"item": o.get("item", ""), "boy": txt(o.get("boy")), "open": max(0.0, left),
                         "recv": 0.0, "qty": 0.0, "rate": num(o.get("rate"))})
        return {"rates": p.get("rates", {}), "nozzles": noz, "oils": oils,
                "dips": norm_dips(p.get("dips", []), carry=True) or blank_dips(),
                "expenses": [], "upi": [], "credits": [], "salaries": [], "duty": []}, prev_date
    if setup_noz:
        noz = [{"name": n.get("name", ""), "fuel": n.get("fuel"), "boy": txt(n.get("boy")),
                "opening": 0.0, "closing": 0.0, "test": 0.0} for n in setup_noz]
    else:
        noz = [{"name": f"Nozzle {i}", "fuel": f, "boy": "", "opening": 0.0, "closing": 0.0, "test": 0.0}
               for i, f in enumerate(["Petrol", "Petrol", "Diesel", "Diesel"], start=1)]
    return {"rates": {}, "nozzles": noz, "oils": [], "dips": blank_dips(),
            "expenses": [], "upi": [], "credits": [], "salaries": [], "duty": []}, None


# ---------- calculations that are new in the one-page layout ----------
def compute_day(r, recovered=0.0):
    rates = {f: num(r.get("rates", {}).get(f)) for f in FUELS}
    litres = {f: 0.0 for f in FUELS}
    sales = {f: 0.0 for f in FUELS}
    noz_rows, errors, warnings = [], [], []
    for n in r.get("nozzles", []):
        f = n.get("fuel")
        if f not in litres:
            continue
        o, c, t = num(n.get("opening")), num(n.get("closing")), num(n.get("test"))
        sold = c - o - t
        if c < o:
            errors.append(f"Nozzle '{n.get('name') or '?'}': closing reading is less than opening reading.")
        amt = sold * rates[f]
        litres[f] += sold
        sales[f] += amt
        noz_rows.append({"Nozzle": n.get("name", ""), "Pump boy": txt(n.get("boy")), "Fuel": f, "Opening": o, "Closing": c,
                         "Test (L)": t, "Litres sold": round(sold, 2),
                         "Rate (₹)": rates[f], "Amount (₹)": round(amt, 2)})
    for f in FUELS:
        if litres[f] > 0 and rates[f] == 0:
            warnings.append(f"{f} rate is 0, so {f} sales show as ₹0.")
    oil_rows, oil_total = [], 0.0
    for o in r.get("oils", []):
        q, rt = num(o.get("qty")), num(o.get("rate"))
        if not txt(o.get("item")) and q == 0:
            continue
        a = q * rt
        oil_total += a
        left = num(o.get("open")) + num(o.get("recv")) - q
        if left < -1e-9:
            warnings.append(f"Oil '{txt(o.get('item'))}': sold more than opening stock + received.")
        oil_rows.append({"Item": txt(o.get("item")), "Pump boy": txt(o.get("boy")), "Opening": num(o.get("open")),
                         "Received": num(o.get("recv")), "Sold": q, "Closing": left,
                         "Qty": q, "Rate (₹)": rt, "Amount (₹)": round(a, 2)})
    exp_other = sum(num(e.get("amount")) for e in r.get("expenses", []))
    sal_total = sum(num(s.get("amount")) for s in r.get("salaries", []))
    sal_cash = sum(num(s.get("amount")) for s in r.get("salaries", [])
                   if txt(s.get("mode")).lower() != "bank / upi")
    exp_total = exp_other + sal_cash            # salaries paid from the drawer are money going out, like expenses
    fuel_total = sum(sales.values())
    total = fuel_total + oil_total
    upi_total = sum(num(u.get("amount")) for u in r.get("upi", []))
    credit_total = sum(num(u.get("amount")) for u in r.get("credits", []))
    repaid_cash = sum(num(u.get("repaid")) for u in r.get("credits", []) if is_cash_mode(u.get("mode")))
    repaid_other = sum(num(u.get("repaid")) for u in r.get("credits", []) if not is_cash_mode(u.get("mode")))
    recovered = recovered + repaid_cash          # only cash repayments go into the cash to deposit
    cash_total = total - exp_total - upi_total - credit_total + recovered   # cash to be deposited in bank
    return {"recovered": recovered, "repaid_other": repaid_other, "upi_total": upi_total, "credit_total": credit_total,
            "cash_total": cash_total, "litres": litres, "sales": sales, "noz_rows": noz_rows, "oil_rows": oil_rows,
            "oil_total": oil_total, "exp_total": exp_total, "exp_other": exp_other, "sal_total": sal_total,
            "sal_cash": sal_cash, "fuel_total": fuel_total,
            "total": total, "net": total - exp_total, "errors": errors, "warnings": warnings}


def duty_calc(report, c):
    """Pump boy duty sheets, like the paper sheet: sale - testing - online - credits - expenses = cash expected,
    compared with the cash the pump boy actually counted (notes x denomination + coins)."""
    order, g = [], {}

    def grp(name):
        raw = txt(name)
        k = _boy_key(raw) or "not assigned"
        if k not in g:
            g[k] = {"name": raw or "Not assigned", "fuel": 0.0, "oil": 0.0, "test": 0.0, "online": 0.0,
                    "credits": 0.0, "exp": 0.0, "cash": 0.0}
            order.append(k)
        return g[k]

    for n in c["noz_rows"]:
        x = grp(n.get("Pump boy"))
        rate = num(n.get("Rate (₹)"))
        x["fuel"] += (num(n.get("Closing")) - num(n.get("Opening"))) * rate
        x["test"] += num(n.get("Test (L)")) * rate
    ex = {"counter_oil": 0.0, "free_credits": 0.0, "free_exp": 0.0, "legacy_online": 0.0}
    for o in report.get("oils", []):
        a = num(o.get("qty")) * num(o.get("rate"))
        if txt(o.get("boy")):
            grp(o.get("boy"))["oil"] += a
        else:
            ex["counter_oil"] += a
    for cr in report.get("credits", []):
        a = num(cr.get("amount"))
        if txt(cr.get("boy")):
            grp(cr.get("boy"))["credits"] += a
        else:
            ex["free_credits"] += a
    for e in report.get("expenses", []):
        a = num(e.get("amount"))
        if txt(e.get("boy")):
            grp(e.get("boy"))["exp"] += a
        else:
            ex["free_exp"] += a
    for d in report.get("duty", []):
        online = sum(num(v) for v in (d.get("online") or {}).values())
        if txt(d.get("boy")) == LEGACY_ROW:
            ex["legacy_online"] += online
            continue
        x = grp(d.get("boy"))
        x["online"] += online
        x["cash"] += sum(num((d.get("notes") or {}).get(str(v))) * v for v in NOTE_VALUES) + num(d.get("coins"))
    rows = []
    for k in order:
        x = g[k]
        sale = x["fuel"] + x["oil"]
        expected = sale - x["test"] - x["online"] - x["credits"] - x["exp"]
        diff = x["cash"] - expected
        if x["cash"] == 0:
            status = "Cash not counted"
        elif abs(diff) < 0.005:
            status = "✅ Tallied"
        elif diff < 0:
            status = f"🔻 Short ₹{abs(diff):,.2f}"
        else:
            status = f"🔺 Excess ₹{diff:,.2f}"
        rows.append({"Pump boy": x["name"], "Total sale (₹)": round(sale, 2), "Testing (₹)": round(x["test"], 2),
                     "Online (₹)": round(x["online"], 2), "Credits (₹)": round(x["credits"], 2),
                     "Expenses (₹)": round(x["exp"], 2), "Cash expected (₹)": round(expected, 2),
                     "Cash counted (₹)": round(x["cash"], 2), "Status": status})
    if rows:
        tot = {"Pump boy": "ALL PUMP BOYS"}
        for col in ["Total sale (₹)", "Testing (₹)", "Online (₹)", "Credits (₹)", "Expenses (₹)",
                    "Cash expected (₹)", "Cash counted (₹)"]:
            tot[col] = round(sum(r_[col] for r_ in rows), 2)
        counted_rows = [r_ for r_ in rows if r_["Cash counted (₹)"]]
        d_all = sum(r_["Cash counted (₹)"] - r_["Cash expected (₹)"] for r_ in counted_rows)
        tot["Status"] = ("" if not counted_rows else "✅ Tallied" if abs(d_all) < 0.005
                         else f"🔻 Short ₹{abs(d_all):,.2f}" if d_all < 0 else f"🔺 Excess ₹{d_all:,.2f}")
        rows.append(tot)
    return pd.DataFrame(rows), ex


MONEY_COLS_DUTY = ["Total sale (₹)", "Testing (₹)", "Online (₹)", "Credits (₹)", "Expenses (₹)",
                   "Cash expected (₹)", "Cash counted (₹)"]


def render_duty_sheets(report, c):
    df, ex = duty_calc(report, c)
    if df.empty:
        empty_state("👷", "No pump boys yet", "Add nozzles with a pump boy name in section 1.")
        return
    show_money_table(df, MONEY_COLS_DUTY)
    notes = []
    if ex["counter_oil"]:
        notes.append(f"Oil sales with no pump boy (counter sales): ₹{ex['counter_oil']:,.2f}")
    if ex["free_credits"]:
        notes.append(f"Credits with no pump boy: ₹{ex['free_credits']:,.2f}")
    if ex["free_exp"]:
        notes.append(f"Expenses with no pump boy: ₹{ex['free_exp']:,.2f}")
    if ex["legacy_online"]:
        notes.append(f"Online payments from an older entry: ₹{ex['legacy_online']:,.2f}")
    if notes:
        st.caption(" · ".join(notes) + ". These are counted in the day total but not in any pump boy's sheet.")
    st.caption("Cash expected = Total sale - Testing - Online - Credits - Expenses (same as the paper duty sheet). "
               "Cash counted = notes x denomination + coins.")


def stock_recon(dips, litres):
    agg = {}
    for r in dips or []:
        f = txt(r.get("fuel"))
        if f not in FUELS:
            continue
        a = agg.setdefault(f, {"open": 0.0, "rec": 0.0, "close": 0.0})
        a["open"] += num(r.get("open_stock"))
        a["rec"] += num(r.get("receipt"))
        a["close"] += num(r.get("close_stock"))
    rows = []
    for f in FUELS:
        if f not in agg:
            continue
        a = agg[f]
        sold = litres.get(f, 0.0)
        expected = a["open"] + a["rec"] - sold
        rows.append({"Fuel": f, "Opening stock (L)": round(a["open"], 2), "Received (L)": round(a["rec"], 2),
                     "Sold on meters (L)": round(sold, 2), "Expected closing (L)": round(expected, 2),
                     "Actual closing (L)": round(a["close"], 2), "Gain / loss (L)": round(a["close"] - expected, 2)})
    return pd.DataFrame(rows)


def salary_register(reports, prefix):
    rows = {}
    for d in sorted(reports):
        if not d.startswith(prefix):
            continue
        for s in reports[d].get("salaries", []) or []:
            who = txt(s.get("staff")) or "(no name)"
            t = txt(s.get("type")) or "Salary"
            x = rows.setdefault(who, {k: 0.0 for k in SAL_TYPES})
            x[t if t in SAL_TYPES else "Other"] += num(s.get("amount"))
    out = []
    for who, x in sorted(rows.items(), key=lambda kv: kv[0].lower()):
        out.append({"Staff": who, **{f"{k} (₹)": round(v, 2) for k, v in x.items()}, "Total paid (₹)": round(sum(x.values()), 2)})
    return pd.DataFrame(out)


# =====================================================================
# DAILY REPORT PAGE  (one page, top to bottom)
# =====================================================================
PAGE_CSS = ""   # the daily-report styles now live in the main CSS above


def section(n, title, help_text=""):
    st.markdown(f"<div class='sec-title'><span class='n'>{n}</span>{title}</div>"
                + (f"<div class='sec-help'>{help_text}</div>" if help_text else ""), unsafe_allow_html=True)


def daily_page():
    st.markdown(PAGE_CSS, unsafe_allow_html=True)
    page_header("Daily report", "Everything for the day on one page. Fill it from top to bottom, then press Save at the end.")
    reports = get_reports()
    if st.session_state.get("flash"):
        st.success(st.session_state.pop("flash"))
    live = st.container(key="live_bar")          # filled at the end, stays visible while scrolling

    # ---------------------------------------------------------------- date + rates
    with st.container(border=True):
        c1, c2, _ = st.columns([1, 1, 2])
        if is_owner():
            d = c1.date_input("Date", value=today_ist(), format="DD/MM/YYYY", key="daily_date")
        else:
            t0 = today_ist()
            d = c1.date_input("Date", value=t0, min_value=t0 - timedelta(days=EMPLOYEE_BACKDATE_DAYS),
                              max_value=t0, format="DD/MM/YYYY", key="daily_date")
        ds = d.isoformat()
        c2.markdown(f"<div style='margin-top:1.9rem;font-weight:600'>{d:%A}</div>", unsafe_allow_html=True)

        bkey = f"base_{ds}"
        if bkey not in st.session_state:
            st.session_state[bkey] = build_base(ds, reports)
        base, source = st.session_state[bkey]
        if source == "saved" and not is_owner():
            st.info("A report is already saved for this date. Only the owner can change it. You can view it below.")
            day_detail(reports[ds], ds)
            return
        if source == "saved":
            st.info("A report is already saved for this date. Saving again will update it.")
        elif source:
            st.caption(f"Opening readings, rates, oil stock and tanks were loaded from your last report "
                       f"({date.fromisoformat(source):%d %b %Y}).")
        st.markdown("**Fuel rates (₹ per litre)**")
        rc = st.columns(4)
        rates = {}
        for col, f in zip(rc, FUELS):
            rates[f] = col.number_input(f, min_value=0.0, value=num(base["rates"].get(f)), step=0.01,
                                        format="%.2f", key=f"rate_{f}_{ds}")

    # ---------------------------------------------------------------- 1. nozzle sales
    with st.container(border=True):
        section(1, "⛽ Nozzle sales", "One row per nozzle. Fill in the pump boy, opening, closing and test litres. "
                                      "Difference, litres sold, rate and amount are calculated for you.")
        nver = st.session_state.get(f"nozver_{ds}", 0)
        nkey = f"noz_{ds}_{nver}"
        in_df = mkdf(base["nozzles"], ["name", "fuel", "boy", "opening", "closing", "test"], ["opening", "closing", "test"])
        # apply the edits already made in the table, so the calculated columns update immediately
        state = st.session_state.get(nkey)
        if isinstance(state, dict):
            for ri, ch in (state.get("edited_rows") or {}).items():
                for col, val in ch.items():
                    if col in in_df.columns and int(ri) < len(in_df):
                        in_df.at[int(ri), col] = val
        diffs, solds, rts, amts = [], [], [], []
        for r in in_df.to_dict("records"):
            f_ = txt(r["fuel"])
            o_, c_, t_ = num(r["opening"]), num(r["closing"]), num(r["test"])
            rt_ = rates.get(f_, 0.0) if f_ in FUELS else 0.0
            diffs.append(round(c_ - o_, 2))
            solds.append(round(c_ - o_ - t_, 2))
            rts.append(rt_)
            amts.append(round((c_ - o_ - t_) * rt_, 2))
        in_df["diff"], in_df["sold"], in_df["rate_"], in_df["amount"] = diffs, solds, rts, amts
        in_df = in_df[["name", "fuel", "boy", "opening", "closing", "diff", "test", "sold", "rate_", "amount"]]
        noz_df = editor(
            in_df, nkey,
            {"name": st.column_config.TextColumn("Nozzle"),
             "fuel": st.column_config.SelectboxColumn("Fuel", options=FUELS),
             "boy": st.column_config.TextColumn("Pump boy", help="Who handled this nozzle today. Type the same name on every nozzle he handled."),
             "opening": st.column_config.NumberColumn("Opening reading", min_value=0.0, step=0.01, format="%.2f"),
             "closing": st.column_config.NumberColumn("Closing reading", min_value=0.0, step=0.01, format="%.2f"),
             "diff": st.column_config.NumberColumn("Difference (L)", format="%.2f", help="Closing - opening"),
             "test": st.column_config.NumberColumn("Test litres", min_value=0.0, step=0.01, format="%.2f"),
             "sold": st.column_config.NumberColumn("Litres sold", format="%.2f", help="Difference - test litres"),
             "rate_": st.column_config.NumberColumn("Rate (₹)", format="%.2f", help="Taken from the fuel rates above"),
             "amount": st.column_config.NumberColumn("Amount (₹)", format="%.2f", help="Litres sold x rate")},
            fixed=True, disabled=["diff", "sold", "rate_", "amount"])
        valid = [i for i, r in enumerate(in_df.to_dict("records")) if txt(r["fuel"]) in FUELS]
        for i in valid:
            r = in_df.iloc[i]
            if num(r["closing"]) < num(r["opening"]):
                st.error(f"Nozzle '{txt(r['name']) or '?'}': closing reading is less than opening reading.")
        if valid:
            tt = st.columns(4)
            tt[0].metric("Difference (L)", f"{sum(diffs[i] for i in valid):,.2f}")
            tt[1].metric("Test litres", f"{sum(num(in_df.iloc[i]['test']) for i in valid):,.2f}")
            tt[2].metric("Litres sold", f"{sum(solds[i] for i in valid):,.2f}")
            tt[3].metric("Amount (₹)", f"{sum(amts[i] for i in valid):,.2f}")

        cur = [{"name": txt(r["name"]), "fuel": txt(r["fuel"]) or None, "boy": txt(r["boy"]),
                "opening": num(r["opening"]), "closing": num(r["closing"]), "test": num(r["test"])}
               for r in noz_df.to_dict("records")]
        b1, b2, b3 = st.columns(3)
        if b1.button("➕ Add nozzle", key=f"add_noz_{ds}"):
            base["nozzles"] = cur + [{"name": f"Nozzle {len(cur) + 1}", "fuel": FUELS[0], "boy": "",
                                      "opening": 0.0, "closing": 0.0, "test": 0.0}]
            st.session_state[f"nozver_{ds}"] = nver + 1
            st.rerun()
        with b2.popover("🗑 Remove nozzle"):
            names_ = [f"{i + 1}. {x['name'] or '(no name)'}" for i, x in enumerate(cur)]
            if names_:
                pick = st.selectbox("Nozzle to remove", names_, key=f"rm_noz_sel_{ds}_{nver}")
                if st.button("Remove this nozzle", key=f"rm_noz_btn_{ds}", type="primary"):
                    idx = names_.index(pick)
                    base["nozzles"] = [x for i, x in enumerate(cur) if i != idx]
                    st.session_state[f"nozver_{ds}"] = nver + 1
                    st.rerun()
        if is_owner():
            with b3.popover("💾 Save nozzle list"):
                st.caption("Nozzles and their pump boys stay the same every day. After adding or renaming nozzles, "
                           "or changing a pump boy, save the list so all new days start with it "
                           "(opening readings still come from the previous day).")
                if st.button("Save nozzle list", key=f"save_noz_setup_{ds}", type="primary"):
                    rows_ = [{"name": txt(r["name"]), "fuel": txt(r["fuel"]), "boy": txt(r["boy"])} for r in noz_df.to_dict("records")]
                    if not any(r["fuel"] in FUELS for r in rows_):
                        st.error("Add at least one nozzle with a fuel type.")
                    else:
                        try:
                            save_setup(rows_)
                            st.toast("Nozzle list saved")
                            st.success("Nozzle list saved. New days will start with these nozzles.")
                        except Exception as e:
                            st.error(f"Could not save: {e}")

        boy_sum_box = st.container()      # filled further down, once online + cash are known

    # pump boy names (used in several sections below)
    boys, seen = [], set()
    for r in noz_df.to_dict("records"):
        if txt(r["fuel"]) not in FUELS:
            continue
        k = _boy_key(r["boy"]) or "not assigned"
        if k not in seen:
            seen.add(k)
            boys.append(txt(r["boy"]) or "Not assigned")
    boy_opts = [b for b in boys if b != "Not assigned"]

    # ---------------------------------------------------------------- 2. oils
    with st.container(border=True):
        section(2, "🛢️ 2T / Oils", "Lubricants and other items. Opening stock comes from yesterday's closing. "
                                    "Closing stock = opening + received - sold.")
        oil_in = mkdf(base["oils"], ["item", "boy", "open", "recv", "qty", "rate"], ["open", "recv", "qty", "rate"])
        oil_in, oil_boy_opts = fix_sel(oil_in, "boy", boy_opts)
        oil_df = editor(
            oil_in, f"oil_{ds}",
            {"item": st.column_config.TextColumn("Item"),
             "boy": boy_col(oil_boy_opts, "Leave empty for counter sales."),
             "open": st.column_config.NumberColumn("Opening stock", min_value=0.0, step=1.0, format="%.2f"),
             "recv": st.column_config.NumberColumn("Received today", min_value=0.0, step=1.0, format="%.2f"),
             "qty": st.column_config.NumberColumn("Sold today", min_value=0.0, step=1.0, format="%.2f"),
             "rate": st.column_config.NumberColumn("Rate (₹)", min_value=0.0, step=0.01, format="%.2f")})
        o_rows = []
        for r in oil_df.to_dict("records"):
            if not txt(r["item"]) and not num(r["qty"]):
                continue
            left = num(r["open"]) + num(r["recv"]) - num(r["qty"])
            o_rows.append({"Item": txt(r["item"]), "Sold": num(r["qty"]), "Closing stock": round(left, 2),
                           "Rate (₹)": num(r["rate"]), "Amount (₹)": round(num(r["qty"]) * num(r["rate"]), 2)})
        if o_rows:
            odf = pd.DataFrame(o_rows)
            odf.loc[len(odf)] = {"Item": "TOTAL", "Sold": round(odf["Sold"].sum(), 2), "Closing stock": None,
                                 "Rate (₹)": None, "Amount (₹)": round(odf["Amount (₹)"].sum(), 2)}
            show_money_table(odf, ["Sold", "Closing stock", "Rate (₹)", "Amount (₹)"])

    # ---------------------------------------------------------------- 3. credits
    with st.container(border=True):
        book_now = customer_book()
        cust_names = sorted({c_["name"] for c_ in book_now.values()}, key=str.lower)
        section(3, "💳 Credits (customers)", "Customer took fuel on credit and/or repaid today. Taken is added to his account, "
                                              "repaid is deducted. Only cash repayments go into Cash to deposit. "
                                              "New customers are added on the Customers page.")
        cred_in = mkdf(base.get("credits", []), ["party", "desc", "boy", "amount", "repaid", "mode"], ["amount", "repaid"])
        cred_in, cred_boy_opts = fix_sel(cred_in, "boy", boy_opts)
        cred_df = editor(
            cred_in, f"cred_{ds}",
            {"party": (st.column_config.SelectboxColumn("Customer / party", options=cust_names)
                       if cust_names else st.column_config.TextColumn("Customer / party")),
             "desc": st.column_config.TextColumn("Details (vehicle, item, etc.)"),
             "boy": boy_col(cred_boy_opts, "Pump boy who gave this credit"),
             "amount": st.column_config.NumberColumn("Amount taken (₹)", min_value=0.0, step=0.01, format="%.2f"),
             "repaid": st.column_config.NumberColumn("Amount repaid (₹)", min_value=0.0, step=0.01, format="%.2f"),
             "mode": st.column_config.SelectboxColumn("Repaid by", options=PAY_MODES,
                                                      help="Cash received is added to Cash to deposit. UPI and Bank transfer are not cash.")})
        credits_list = [{"party": txt(r["party"]), "desc": txt(r["desc"]), "boy": txt(r["boy"]),
                         "amount": num(r["amount"]), "repaid": num(r["repaid"]),
                         "mode": (txt(r["mode"]) or "Cash received") if num(r["repaid"]) else ""}
                        for r in cred_df.to_dict("records")
                        if txt(r["party"]) or txt(r["desc"]) or num(r["amount"]) or num(r["repaid"])]
        if any(x["party"] == "" and (x["amount"] or x["repaid"]) for x in credits_list):
            st.warning("Some rows have an amount but no customer. Choose the customer so the amount reaches his account.")
        today_by = {}
        for x in credits_list:
            k = norm_name(x["party"])
            if k:
                t_ = today_by.setdefault(k, {"name": x["party"], "taken": 0.0, "repaid": 0.0})
                t_["taken"] += x["amount"]
                t_["repaid"] += x["repaid"]
        if today_by:
            pays_today = payments_on(ds)[0]
            bal_rows = []
            for k, t_ in sorted(today_by.items(), key=lambda kv: kv[1]["name"].lower()):
                opening = book_now[k]["opening"] if k in book_now else 0.0
                before = opening + sum(e["purchase"] - e["paid"] for e in customer_entries(k) if e["date"] < ds)
                extra_paid = sum(pp["amount"] for pp in pays_today if norm_name(pp["customer"]) == k)
                bal_rows.append({"Customer": t_["name"], "Balance before today (₹)": round(before, 2),
                                 "Taken today (₹)": round(t_["taken"], 2),
                                 "Repaid today (₹)": round(t_["repaid"] + extra_paid, 2),
                                 "Balance now (₹)": round(before + t_["taken"] - t_["repaid"] - extra_paid, 2)})
            st.markdown("**Customer balances after today's entries**")
            show_money_table(pd.DataFrame(bal_rows), ["Balance before today (₹)", "Taken today (₹)",
                                                      "Repaid today (₹)", "Balance now (₹)"])

    # ---------------------------------------------------------------- 4. expenses
    with st.container(border=True):
        section(4, "🧾 Other expenses", "Expenses paid from the cash today (tea, electricity, repairs, etc.). Salaries go in section 7.")
        exp_in = mkdf(base["expenses"], ["desc", "boy", "amount"], ["amount"])
        exp_in, exp_boy_opts = fix_sel(exp_in, "boy", boy_opts)
        exp_df = editor(
            exp_in, f"exp_{ds}",
            {"desc": st.column_config.TextColumn("Description"),
             "boy": boy_col(exp_boy_opts, "Whose cash it was paid from. Empty = general."),
             "amount": st.column_config.NumberColumn("Amount (₹)", min_value=0.0, step=0.01, format="%.2f")})

    # ---------------------------------------------------------------- 5. online + cash per pump boy
    with st.container(border=True):
        section(5, "👷 Pump boy duty sheets", "Like the paper duty sheet: online payments and the cash counted by each pump boy.")
        legacy_upi = {}
        if not base.get("duty"):
            for u in base.get("upi", []):
                tname = LEGACY_ONLINE.get(txt(u.get("desc")).lower(), txt(u.get("desc")) or "Paytm 1 / BPe 1")
                if tname not in ONLINE_TYPES:
                    tname = "Paytm 1 / BPe 1"
                legacy_upi[tname] = legacy_upi.get(tname, 0.0) + num(u.get("amount"))
        saved_duty = {_boy_key(x.get("boy")): x for x in base.get("duty", [])}
        on_names = boys + ([LEGACY_ROW] if legacy_upi else [])
        on_report, cash_report = {}, {}
        if not boys:
            st.info("Add nozzles with a fuel type in section 1 first. The pump boys are taken from there.")
        else:
            hkey = hashlib.md5("|".join(on_names).encode("utf-8")).hexdigest()[:8]
            st.markdown("**Online payments received (₹)**")
            on_rows = []
            for nm in on_names:
                row = {"boy": nm}
                src = (saved_duty.get(_boy_key(nm), {}).get("online") or {}) if nm != LEGACY_ROW else legacy_upi
                for t_ in ONLINE_TYPES:
                    row[t_] = num(src.get(t_))
                on_rows.append(row)
            on_cfg = {"boy": st.column_config.TextColumn("Pump boy")}
            for t_ in ONLINE_TYPES:
                on_cfg[t_] = st.column_config.NumberColumn(t_, min_value=0.0, step=0.01, format="%.2f")
            on_df = editor(pd.DataFrame(on_rows), f"dutyon_{ds}_{hkey}", on_cfg, fixed=True, disabled=["boy"])
            on_report = {r["boy"]: r for r in on_df.to_dict("records")}

            st.markdown("**Cash counted (number of notes of each denomination)**")
            cash_rows = []
            for nm in boys:
                sd = saved_duty.get(_boy_key(nm), {})
                row = {"boy": nm}
                for v in NOTE_VALUES:
                    row[f"n{v}"] = num((sd.get("notes") or {}).get(str(v)))
                row["coins"] = num(sd.get("coins"))
                cash_rows.append(row)
            cash_cfg = {"boy": st.column_config.TextColumn("Pump boy")}
            for v in NOTE_VALUES:
                cash_cfg[f"n{v}"] = st.column_config.NumberColumn(f"₹{v} x", min_value=0.0, step=1.0, format="%d")
            cash_cfg["coins"] = st.column_config.NumberColumn("Change / coins (₹)", min_value=0.0, step=1.0, format="%.2f")
            cash_df = editor(pd.DataFrame(cash_rows), f"dutycash_{ds}_{hkey}", cash_cfg, fixed=True, disabled=["boy"])
            cash_report = {r["boy"]: r for r in cash_df.to_dict("records")}

    duty = []
    for nm in on_names if boys else []:
        orow = on_report.get(nm, {})
        crow = cash_report.get(nm, {})
        duty.append({"boy": nm,
                     "online": {t_: num(orow.get(t_)) for t_ in ONLINE_TYPES},
                     "notes": {str(v): num(crow.get(f"n{v}")) for v in NOTE_VALUES},
                     "coins": num(crow.get("coins"))})
    upi_list = [{"desc": t_, "amount": round(sum(x["online"][t_] for x in duty), 2)}
                for t_ in ONLINE_TYPES if sum(x["online"][t_] for x in duty)]

    # ---- pump boy wise totals under the nozzle table (all nozzles of one pump boy added into ONE row) ----
    with boy_sum_box:
        by_boy = {}
        for i in valid:
            r_ = in_df.iloc[i]
            k_ = _boy_key(r_["boy"]) or "not assigned"
            g_ = by_boy.setdefault(k_, {"Pump boy": txt(r_["boy"]) or "Not assigned", "Nozzles": 0,
                                        "Litres sold": 0.0, "Amount (₹)": 0.0})
            g_["Nozzles"] += 1
            g_["Litres sold"] += solds[i]
            g_["Amount (₹)"] += amts[i]
        if by_boy:
            duty_by = {(_boy_key(x["boy"]) or "not assigned"): x for x in duty}
            sum_rows = []
            for k_, g_ in by_boy.items():
                dd_ = duty_by.get(k_, {})
                online_ = sum(num(v) for v in (dd_.get("online") or {}).values())
                cash_ = (sum(num((dd_.get("notes") or {}).get(str(v))) * v for v in NOTE_VALUES)
                         + num(dd_.get("coins")))
                sum_rows.append({"Pump boy": g_["Pump boy"], "Nozzles": g_["Nozzles"],
                                 "Litres sold": round(g_["Litres sold"], 2), "Amount (₹)": round(g_["Amount (₹)"], 2),
                                 "Online payments (₹)": round(online_, 2), "Cash taken (₹)": round(cash_, 2)})
            if len(sum_rows) > 1:
                sum_rows.append({"Pump boy": "ALL PUMP BOYS", "Nozzles": sum(r["Nozzles"] for r in sum_rows),
                                 "Litres sold": round(sum(r["Litres sold"] for r in sum_rows), 2),
                                 "Amount (₹)": round(sum(r["Amount (₹)"] for r in sum_rows), 2),
                                 "Online payments (₹)": round(sum(r["Online payments (₹)"] for r in sum_rows), 2),
                                 "Cash taken (₹)": round(sum(r["Cash taken (₹)"] for r in sum_rows), 2)})
            st.markdown("**Pump boy wise totals** (all nozzles of one pump boy added together)")
            show_money_table(pd.DataFrame(sum_rows), ["Litres sold", "Amount (₹)", "Online payments (₹)", "Cash taken (₹)"])
            st.caption("Online payments and Cash taken are filled from section 5 (Pump boy duty sheets).")

    # ---------------------------------------------------------------- 6. salaries
    with st.container(border=True):
        section(6, "💰 Salaries & advances", "Staff salary or advance paid today. 'Cash from drawer' is deducted from the cash; "
                                              "'Bank / UPI' is only recorded.")
        sal_df = editor(
            mkdf(base.get("salaries", []), ["staff", "type", "amount", "mode", "note"], ["amount"]),
            f"sal_{ds}",
            {"staff": st.column_config.TextColumn("Staff name"),
             "type": st.column_config.SelectboxColumn("Type", options=SAL_TYPES),
             "amount": st.column_config.NumberColumn("Amount (₹)", min_value=0.0, step=0.01, format="%.2f"),
             "mode": st.column_config.SelectboxColumn("Paid from", options=SAL_MODES),
             "note": st.column_config.TextColumn("Note")})
        sal_reg_box = st.container()

    # ---------------------------------------------------------------- 7. stock
    with st.container(border=True):
        section(7, "📏 Stock (tank dips)", "Dip readings are taken at 9 AM. Opening = 9 AM yesterday, Closing = 9 AM today. "
                                           "Opening is filled from yesterday's closing. Enter fuel received from the tanker in 'Received'.")
        dip_df = editor(
            mkdf(norm_dips(base["dips"]), DIP_COLS, DIP_NUM), f"dip_{ds}",
            {"tank": st.column_config.TextColumn("Tank"),
             "fuel": st.column_config.SelectboxColumn("Fuel", options=FUELS),
             "open_dip": st.column_config.NumberColumn("Opening dip (cm)", help="9 AM previous day", min_value=0.0, step=0.01, format="%.2f"),
             "open_stock": st.column_config.NumberColumn("Opening stock (L)", help="9 AM previous day", min_value=0.0, step=0.01, format="%.2f"),
             "receipt": st.column_config.NumberColumn("Received (L)", help="Fuel decanted from the tanker today", min_value=0.0, step=0.01, format="%.2f"),
             "close_dip": st.column_config.NumberColumn("Closing dip (cm)", help="9 AM today", min_value=0.0, step=0.01, format="%.2f"),
             "close_stock": st.column_config.NumberColumn("Closing stock (L)", help="9 AM today", min_value=0.0, step=0.01, format="%.2f")})
        stock_box = st.container()

    # ---------------------------------------------------------------- assemble the report
    report = {
        "date": ds,
        "rates": rates,
        "nozzles": [{"name": txt(r["name"]), "fuel": txt(r["fuel"]), "boy": txt(r["boy"]), "opening": num(r["opening"]),
                     "closing": num(r["closing"]), "test": num(r["test"])}
                    for r in noz_df.to_dict("records") if txt(r["fuel"]) in FUELS],
        "oils": [{"item": txt(r["item"]), "boy": txt(r["boy"]), "open": num(r["open"]), "recv": num(r["recv"]),
                  "qty": num(r["qty"]), "rate": num(r["rate"])}
                 for r in oil_df.to_dict("records") if txt(r["item"]) or num(r["qty"]) or num(r["open"]) or num(r["recv"])],
        "dips": [{"tank": txt(r["tank"]), "fuel": txt(r["fuel"]), "open_dip": num(r["open_dip"]),
                  "open_stock": num(r["open_stock"]), "receipt": num(r["receipt"]),
                  "close_dip": num(r["close_dip"]), "close_stock": num(r["close_stock"])}
                 for r in dip_df.to_dict("records")
                 if txt(r["tank"]) or any(num(r[k]) for k in DIP_NUM)],
        "expenses": [{"desc": txt(r["desc"]), "boy": txt(r["boy"]), "amount": num(r["amount"])}
                     for r in exp_df.to_dict("records") if txt(r["desc"]) or num(r["amount"])],
        "salaries": [{"staff": txt(r["staff"]), "type": txt(r["type"]) or "Salary", "amount": num(r["amount"]),
                      "mode": txt(r["mode"]) or "Cash from drawer", "note": txt(r["note"])}
                     for r in sal_df.to_dict("records") if txt(r["staff"]) or num(r["amount"])],
        "duty": duty,
        "upi": upi_list,
        "credits": credits_list,
    }
    pay_rows, cash_recovered = payments_on(ds)
    c = compute_day(report, cash_recovered)

    with sal_reg_box:
        reg = salary_register({**reports, ds: report}, ds[:7])
        if not reg.empty:
            st.markdown(f"**Salary register for {d:%B %Y}** (saved days + today's entries)")
            show_money_table(reg, [c_ for c_ in reg.columns if c_.endswith("(₹)")])
    with stock_box:
        sr = stock_recon(report["dips"], c["litres"])
        if not sr.empty:
            st.markdown("**Stock check**")
            show_money_table(sr, [c_ for c_ in sr.columns if c_ != "Fuel"])
            st.caption("Expected closing = opening + received - litres sold on the meters (test litres go back to the tank). "
                       "A big gain / loss means a dip or meter reading needs to be checked.")

    # ---------------------------------------------------------------- 8. summary + save
    with st.container(border=True):
        section(8, "✅ Summary & save", f"Report for {d:%d %B %Y}")
        st.markdown("**Pump boy duty sheets**")
        render_duty_sheets(report, c)

        m = st.columns(4, gap="medium")
        m[0].metric("Fuel sales (₹)", f"{c['fuel_total']:,.2f}")
        m[1].metric("Oil sales (₹)", f"{c['oil_total']:,.2f}")
        m[2].metric("Total sale (₹)", f"{c['total']:,.2f}")
        m[3].metric("Cash to deposit (₹)", f"{c['cash_total']:,.2f}")
        lit = [{"Fuel": f, "Litres sold": round(c["litres"][f], 2), "Sales (₹)": round(c["sales"][f], 2)}
               for f in FUELS if c["litres"][f] or c["sales"][f]]
        if lit:
            show_money_table(pd.DataFrame(lit), ["Litres sold", "Sales (₹)"])
        bridge = pd.DataFrame([
            {"Item": "Fuel sales (after testing)", "Amount (₹)": round(c["fuel_total"], 2)},
            {"Item": "+ Oil sales", "Amount (₹)": round(c["oil_total"], 2)},
            {"Item": "- Credits given", "Amount (₹)": round(-c["credit_total"], 2)},
            {"Item": "- Online payments received", "Amount (₹)": round(-c["upi_total"], 2)},
            {"Item": "- Other expenses", "Amount (₹)": round(-c["exp_other"], 2)},
            {"Item": "- Salaries paid in cash", "Amount (₹)": round(-c["sal_cash"], 2)},
            {"Item": "+ Cash received from credit customers", "Amount (₹)": round(c["recovered"], 2)},
            {"Item": "= CASH TO DEPOSIT IN BANK", "Amount (₹)": round(c["cash_total"], 2)},
        ])
        st.markdown("**How the cash to deposit is worked out**")
        show_money_table(bridge, ["Amount (₹)"])
        non_cash_pay = sum(x["amount"] for x in pay_rows if not is_cash_mode(x["mode"]))
        st.caption(f"Repayments by UPI / bank (not cash, for your records): ₹{c['repaid_other'] + non_cash_pay:,.2f}")
        if pay_rows:
            st.markdown("**Received from credit customers today** (only Cash received is added to the cash above)")
            table(pd.DataFrame(pay_rows).rename(columns={"customer": "Customer", "mode": "Paid by",
                                                         "note": "Note", "amount": "Amount (₹)"}))
        for msg in c["errors"]:
            st.error(msg)
        for msg in c["warnings"]:
            st.warning(msg)
        if not is_owner():
            st.caption("Check everything before saving. Once saved, only the owner can change this report.")
        if st.button("💾 Save report", type="primary", key=f"save_{ds}"):
            if not report["nozzles"]:
                st.error("Add at least one nozzle with a fuel type.")
            elif c["errors"]:
                st.error("Fix the errors above before saving.")
            else:
                try:
                    fs_set_json(f"users/{uid()}/daily/{ds}", report)
                    latest_before = max(get_reports().keys(), default="")
                    get_reports(force=True)
                    if is_owner() and ds >= latest_before:   # newest day decides the permanent nozzle list
                        try:
                            save_setup([{"name": n["name"], "fuel": n["fuel"], "boy": n.get("boy", "")} for n in report["nozzles"]])
                        except Exception:
                            pass
                    # later days without a saved report must pick up this day's closing readings
                    for k in [k for k in list(st.session_state.keys()) if k.startswith("base_")]:
                        other = k[5:]
                        if other > ds and other not in st.session_state["reports"]:
                            reset_date_state(other)
                    st.session_state.pop("monthly_saved", None)
                    if is_owner():
                        st.toast("Report saved")
                        st.success(f"Report for {d:%d %B %Y} saved online.")
                    else:
                        # reload this date so it switches to the read-only view
                        reset_date_state(ds)
                        st.session_state["flash"] = f"Report for {d:%d %B %Y} saved. Thank you."
                        st.rerun()
                except Exception as e:
                    if not is_owner() and "Permission denied" in str(e):
                        get_reports(force=True)
                        reset_date_state(ds)
                        st.session_state["flash"] = ("This date was already saved by someone else, so it was not changed. "
                                                     "Only the owner can change a saved report.")
                        st.rerun()
                    st.error(f"Could not save: {e}")

    # ---------------------------------------------------------------- live bar (top)
    with live:
        st.markdown(
            "<div class='chips'>"
            f"<div class='chip'><span>Total sale</span><b>₹{c['total']:,.2f}</b></div>"
            f"<div class='chip'><span>Online payments</span><b>₹{c['upi_total']:,.2f}</b></div>"
            f"<div class='chip'><span>Credits given</span><b>₹{c['credit_total']:,.2f}</b></div>"
            f"<div class='chip'><span>Expenses + salaries (cash)</span><b>₹{c['exp_total']:,.2f}</b></div>"
            f"<div class='chip cash'><span>Cash to deposit</span><b>₹{c['cash_total']:,.2f}</b></div>"
            "</div>", unsafe_allow_html=True)

    # ---------------------------------------------------------------- past reports, monthly, annual
    if is_owner():
        st.markdown("<div class='section-title'>📚 Past reports & summaries</div>", unsafe_allow_html=True)
        with st.expander("📒 Past daily reports"):
            past_daily_section(reports)
        with st.expander("📅 Monthly report"):
            monthly_section()
        with st.expander("📊 Annual report"):
            annual_section()


def day_detail(r, sel):
    """Read-only view of one saved day (used by the owner's 'Past reports' and by employees)."""
    c = compute_day(r, payments_on(sel)[1])
    m = st.columns(4, gap="medium")
    m[0].metric("Fuel sales (₹)", f"{c['fuel_total']:,.2f}")
    m[1].metric("Oil sales (₹)", f"{c['oil_total']:,.2f}")
    m[2].metric("Expenses + salaries (₹)", f"{c['exp_total']:,.2f}")
    m[3].metric("Net (₹)", f"{c['net']:,.2f}")
    m2 = st.columns(4, gap="medium")
    m2[0].metric("Credits (₹)", f"{c['credit_total']:,.2f}")
    m2[1].metric("Online payments (₹)", f"{c['upi_total']:,.2f}")
    m2[2].metric("Cash from customers (₹)", f"{c['recovered']:,.2f}")
    m2[3].metric("Cash to deposit (₹)", f"{c['cash_total']:,.2f}")
    if c["noz_rows"]:
        st.markdown("**Nozzles**")
        table(pd.DataFrame(c["noz_rows"]))
        st.markdown("**Pump boy duty sheets**")
        render_duty_sheets(r, c)
    if c["oil_rows"]:
        st.markdown("**Oils**")
        table(pd.DataFrame(c["oil_rows"])[["Item", "Pump boy", "Opening", "Received", "Sold", "Closing", "Rate (₹)", "Amount (₹)"]])
    if r.get("dips"):
        st.markdown("**Stock (dips)**")
        table(pd.DataFrame(norm_dips(r["dips"]), columns=DIP_COLS).rename(columns={
            "tank": "Tank", "fuel": "Fuel", "open_dip": "Opening dip (cm)", "open_stock": "Opening stock (L)",
            "receipt": "Received (L)", "close_dip": "Closing dip (cm)", "close_stock": "Closing stock (L)"}))
        sr = stock_recon(norm_dips(r["dips"]), c["litres"])
        if not sr.empty:
            table(sr)
    if r.get("expenses"):
        st.markdown("**Other expenses**")
        edf = pd.DataFrame(r["expenses"])
        if "boy" not in edf.columns:
            edf["boy"] = ""
        table(edf[["desc", "boy", "amount"]].rename(columns={"desc": "Description", "boy": "Pump boy", "amount": "Amount (₹)"}))
    if r.get("salaries"):
        st.markdown("**Salaries & advances**")
        table(pd.DataFrame(r["salaries"]).rename(columns={"staff": "Staff", "type": "Type", "amount": "Amount (₹)",
                                                          "mode": "Paid from", "note": "Note"}))
    if r.get("credits"):
        st.markdown("**Credits**")
        cdf = pd.DataFrame(r["credits"])
        for col in ["party", "desc", "amount", "repaid", "mode"]:
            if col not in cdf.columns:
                cdf[col] = 0.0 if col in ("amount", "repaid") else ""
        table(cdf[["party", "desc", "amount", "repaid", "mode"]].rename(
            columns={"party": "Customer / party", "desc": "Details", "amount": "Amount taken (₹)",
                     "repaid": "Amount repaid (₹)", "mode": "Repaid by"}))
    if r.get("upi") and not r.get("duty"):
        st.markdown("**Online payments received**")
        table(pd.DataFrame(r["upi"]).rename(columns={"desc": "Payment type", "amount": "Total amount (₹)"}))


def past_daily_section(reports):
    if not reports:
        empty_state("📒", "No saved reports yet", "Save a report above and it will be listed here.")
        return
    df = rows_df(reports, lambda d: True).sort_values("Date", ascending=False)
    df["Litres"] = df[LCOLS].sum(axis=1)
    table(df[["Date", "Litres", "Total sales (₹)", "Expenses (₹)", "Net (₹)"]])

    sel = st.selectbox("Open a day", sorted(reports, reverse=True), key="past_sel",
                       format_func=lambda s: date.fromisoformat(s).strftime("%d %b %Y, %A"))
    day_detail(reports[sel], sel)
    st.caption("To change this day, choose the same date at the top of the page.")

    sure = st.checkbox("Yes, I want to delete the report for this date", key=f"del_ok_{sel}")
    if st.button("Delete report", disabled=not sure, key=f"del_{sel}"):
        try:
            fs_delete(f"users/{uid()}/daily/{sel}")
            get_reports(force=True)
            st.session_state.pop("monthly_saved", None)
            st.session_state.pop("annual_saved", None)
            reset_date_state(sel)
            st.rerun()
        except Exception as e:
            st.error(f"Could not delete: {e}")


def monthly_section():
    st.caption("Calculate a monthly report, or open one you saved earlier.")
    c1, c2 = st.columns(2)
    month = c1.selectbox("Month", range(1, 13), index=today_ist().month - 1, key="month_sel",
                         format_func=lambda m: date(2000, m, 1).strftime("%B"))
    year = int(c2.number_input("Year", 2020, 2100, today_ist().year, step=1, key="month_year"))
    if st.button("Calculate monthly report", type="primary", key="month_calc"):
        reports = get_reports()
        prefix = f"{year}-{month:02d}"
        df = rows_df(reports, lambda d: d.startswith(prefix))
        if df.empty:
            st.session_state["month_res"] = None
            st.warning("No saved daily reports for this month.")
        else:
            res = make_result(f"{calendar.month_name[month]} {year}", df, "Date", len(df))
            st.session_state["month_res"] = res
            try:
                fs_set_json(f"users/{uid()}/monthly/{prefix}", res)
                st.session_state.pop("monthly_saved", None)
                st.toast("Monthly report saved")
            except Exception as e:
                st.error(f"Calculated, but could not save: {e}")
    res = st.session_state.get("month_res")
    if res:
        render_result(res, "month_new")
    saved = get_saved("monthly")
    if saved:
        st.markdown("**Saved monthly reports**")
        key = st.selectbox("Saved report", sorted(saved, reverse=True), key="month_past_sel",
                           format_func=lambda k: saved[k]["title"])
        render_result(saved[key], "month_past")


def annual_section():
    st.caption("Year summary by month and fuel type.")
    year = int(st.number_input("Year", 2020, 2100, today_ist().year, step=1, key="annual_year"))
    if st.button("Calculate annual report", type="primary", key="annual_calc"):
        reports = get_reports()
        df = rows_df(reports, lambda d: d.startswith(f"{year}-"))
        if df.empty:
            st.session_state["annual_res"] = None
            st.warning("No saved daily reports for this year.")
        else:
            df["_m"] = df["Date"].str[:7]
            counts = df.groupby("_m").size().values
            agg = df.drop(columns=["Date"]).groupby("_m", as_index=False).sum(numeric_only=True)
            agg.insert(0, "Month", [calendar.month_name[int(m[5:7])] for m in agg["_m"]])
            agg.insert(1, "Days", counts)
            agg = agg.drop(columns=["_m"])
            res = make_result(f"Year {year}", agg, "Month", len(df))
            st.session_state["annual_res"] = res
            try:
                fs_set_json(f"users/{uid()}/annual/{year}", res)
                st.session_state.pop("annual_saved", None)
                st.toast("Annual report saved")
            except Exception as e:
                st.error(f"Calculated, but could not save: {e}")
    res = st.session_state.get("annual_res")
    if res:
        render_result(res, "annual_new")
    saved = get_saved("annual")
    if saved:
        st.markdown("**Saved annual reports**")
        key = st.selectbox("Saved report", sorted(saved, reverse=True), key="annual_past_sel",
                           format_func=lambda k: saved[k]["title"])
        render_result(saved[key], "annual_past")


# =====================================================================
# 4. ROUTER
# =====================================================================
def payments_on(ds):
    """Payments received from credit customers on a given day (live from the Customers ledger)."""
    out = [{"customer": txt(p.get("customer")), "mode": txt(p.get("mode")) or "Cash received",
            "note": txt(p.get("note")), "amount": num(p.get("amount"))}
           for p in get_payments().values() if txt(p.get("date")) == ds and num(p.get("amount"))]
    cash = sum(x["amount"] for x in out if is_cash_mode(x["mode"]))
    return out, cash


# =====================================================================
# CUSTOMERS (credit customers / debtors ledger)
# =====================================================================


def norm_name(n):
    return " ".join(txt(n).lower().split())


def cust_id(key):
    import hashlib
    return hashlib.md5(key.encode("utf-8")).hexdigest()[:12]


def get_customers(force=False):
    if force or "customers" not in st.session_state:
        try:
            st.session_state["customers"] = fs_list_json(f"users/{uid()}/customers")
        except Exception as e:
            st.error(f"Could not load customers: {e}")
            return {}
    return st.session_state["customers"]


def get_payments(force=False):
    if force or "payments" not in st.session_state:
        try:
            st.session_state["payments"] = fs_list_json(f"users/{uid()}/payments")
        except Exception as e:
            st.error(f"Could not load payments: {e}")
            return {}
    return st.session_state["payments"]


def customer_book():
    """{name_key: {name, phone, opening, registered, cid}} - registered customers plus any
    name that already appears in a daily-report credit entry or a payment."""
    book = {}
    for cid, c in get_customers().items():
        k = norm_name(c.get("name"))
        if k:
            book[k] = {"name": txt(c.get("name")), "phone": txt(c.get("phone")),
                       "opening": num(c.get("opening")), "registered": True, "cid": cid}
    for ds in sorted(get_reports()):
        for cr in get_reports()[ds].get("credits", []):
            k = norm_name(cr.get("party"))
            if k and k not in book:
                book[k] = {"name": txt(cr.get("party")), "phone": "", "opening": 0.0,
                           "registered": False, "cid": cust_id(k)}
    for p in get_payments().values():
        k = norm_name(p.get("customer"))
        if k and k not in book:
            book[k] = {"name": txt(p.get("customer")), "phone": "", "opening": 0.0,
                       "registered": False, "cid": cust_id(k)}
    return book


def customer_entries(key):
    """All transactions of one customer, oldest first, with a running balance.
    Balance = what the customer owes us (opening + purchases - payments)."""
    rows = []
    for ds, rep in get_reports().items():
        for cr in rep.get("credits", []):
            if norm_name(cr.get("party")) != key:
                continue
            if num(cr.get("amount")):
                rows.append({"date": ds, "order": 0, "pid": None,
                             "details": txt(cr.get("desc")) or "Credit taken",
                             "purchase": num(cr.get("amount")), "paid": 0.0})
            if num(cr.get("repaid")):
                rows.append({"date": ds, "order": 1, "pid": None,
                             "details": f"Amount repaid ({txt(cr.get('mode')) or 'Cash received'})"
                                          + (f" - {txt(cr.get('desc'))}" if txt(cr.get("desc")) else ""),
                             "purchase": 0.0, "paid": num(cr.get("repaid"))})
    for pid, p in get_payments().items():
        if norm_name(p.get("customer")) == key and num(p.get("amount")):
            label = "Payment received"
            if txt(p.get("mode")):
                label += f" ({txt(p.get('mode'))})"
            if txt(p.get("note")):
                label += f" - {txt(p.get('note'))}"
            rows.append({"date": txt(p.get("date")), "order": 1, "pid": pid, "details": label,
                         "purchase": 0.0, "paid": num(p.get("amount"))})
    rows.sort(key=lambda r: (r["date"], r["order"]))
    return rows


def fmt_date(ds):
    try:
        return date.fromisoformat(ds).strftime("%d-%m-%Y")
    except Exception:
        return ds


def show_money_table(df, money_cols):
    cfg = {c: st.column_config.NumberColumn(c, format="%.2f") for c in money_cols}
    try:
        st.dataframe(df, width="stretch", hide_index=True, column_config=cfg)
    except Exception:
        st.dataframe(df, use_container_width=True, hide_index=True, column_config=cfg)


def customers_page():
    if not is_owner():
        st.error("Only the owner can open the Customers page.")
        return
    page_header("Customers", "Credit customers: what they purchased, what they paid back and what is outstanding.")
    book = customer_book()
    sel = st.session_state.get("cust_sel")
    if sel and sel in book:
        customer_detail(sel, book[sel])
    else:
        st.session_state.pop("cust_sel", None)
        customer_list(book)


def customer_list(book):
    with st.expander("➕ Add a customer"):
        with st.form("add_cust_form", clear_on_submit=True, border=False):
            a, b, c = st.columns([2, 1.3, 1.3])
            nm = a.text_input("Customer name")
            ph = b.text_input("Phone (optional)")
            ob = c.number_input("Outstanding already due (₹)", value=0.0, step=100.0, format="%.2f",
                                help="Amount the customer already owed before you started using this app.")
            go = st.form_submit_button("Add customer", type="primary")
        if go:
            k = norm_name(nm)
            if not k:
                st.error("Enter the customer name.")
            elif k in book and book[k]["registered"]:
                st.error("This customer already exists.")
            else:
                try:
                    cid = book[k]["cid"] if k in book else cust_id(k)
                    fs_set_json(f"users/{uid()}/customers/{cid}",
                                {"name": nm.strip(), "phone": ph.strip(), "opening": float(ob)})
                    get_customers(force=True)
                    st.toast("Customer added")
                    st.rerun()
                except Exception as e:
                    st.error(f"Could not save: {e}")

    if not book:
        empty_state("👥", "No customers yet",
                    "Add a customer above, or enter credit sales in Daily records and customers will appear here.")
        return

    asof = st.date_input("Balance as on", value=date.today(), format="DD/MM/YYYY", key="cust_asof")
    asof_iso = asof.isoformat()
    summary = []
    for k, c in book.items():
        ents = [e for e in customer_entries(k) if e["date"] <= asof_iso]
        pur = sum(e["purchase"] for e in ents)
        paid = sum(e["paid"] for e in ents)
        summary.append({"key": k, "name": c["name"], "phone": c["phone"], "opening": c["opening"],
                        "purchases": pur, "paid": paid, "outstanding": c["opening"] + pur - paid})
    total_out = sum(x["outstanding"] for x in summary)
    has_open = any(abs(x["opening"]) > 0.005 for x in summary)
    m = st.columns(3, gap="medium")
    m[0].metric("Customers", str(len(summary)))
    m[1].metric(f"Outstanding as on {asof:%d-%m-%Y} (₹)", f"{total_out:,.2f}")
    m[2].metric("With balance due", str(sum(1 for x in summary if x["outstanding"] > 0.005)))

    f1, f2 = st.columns([2, 1])
    q = f1.text_input("Search customer", placeholder="Type a name", key="cust_search").strip().lower()
    only_due = f2.checkbox("Only with balance due", key="cust_only_due")
    rows = [x for x in summary if (not q or q in x["name"].lower()) and (not only_due or x["outstanding"] > 0.005)]
    rows.sort(key=lambda x: (-x["outstanding"], x["name"].lower()))

    widths = [2.6, 1.4, 1.5, 1.5, 1.7] if has_open else [3, 1.6, 1.6, 1.8]

    def right(text, bold=False, color="inherit", pad=6):
        w = "font-weight:700;" if bold else ""
        return f"<div style='text-align:right;padding-top:{pad}px;{w}color:{color}'>{text}</div>"

    st.markdown("<div class='section-title'>Customer list</div>", unsafe_allow_html=True)
    with st.container(border=True):
        h = st.columns(widths)
        heads = ["**Customer name** (click to open)"] + (["Earlier balance (₹)"] if has_open else []) + \
                ["Credit taken (₹)", "Amount repaid (₹)", f"Balance as on {asof:%d-%m-%Y} (₹)"]
        for i, t in enumerate(heads):
            if i == 0:
                h[0].markdown(t)
            else:
                h[i].markdown(right(t, bold=True, pad=0), unsafe_allow_html=True)
        if not rows:
            st.caption("No customers match.")
        for x in rows:
            cols = st.columns(widths)
            if cols[0].button(x["name"], key=f"open_cust_{book[x['key']]['cid']}", type="tertiary"):
                st.session_state["cust_sel"] = x["key"]
                st.rerun()
            j = 1
            if has_open:
                cols[j].markdown(right(f"{x['opening']:,.2f}"), unsafe_allow_html=True)
                j += 1
            cols[j].markdown(right(f"{x['purchases']:,.2f}"), unsafe_allow_html=True)
            cols[j + 1].markdown(right(f"{x['paid']:,.2f}"), unsafe_allow_html=True)
            colr = "#B42318" if x["outstanding"] > 0.005 else "inherit"
            cols[j + 2].markdown(right(f"{x['outstanding']:,.2f}", bold=True, color=colr), unsafe_allow_html=True)
        if rows:
            st.divider()
            t = st.columns(widths)
            t[0].markdown("**TOTAL**")
            j = 1
            if has_open:
                t[j].markdown(right(f"{sum(x['opening'] for x in rows):,.2f}", bold=True, pad=0), unsafe_allow_html=True)
                j += 1
            t[j].markdown(right(f"{sum(x['purchases'] for x in rows):,.2f}", bold=True, pad=0), unsafe_allow_html=True)
            t[j + 1].markdown(right(f"{sum(x['paid'] for x in rows):,.2f}", bold=True, pad=0), unsafe_allow_html=True)
            t[j + 2].markdown(right(f"{sum(x['outstanding'] for x in rows):,.2f}", bold=True, pad=0), unsafe_allow_html=True)
    st.caption("Credit taken and amount repaid are entered in the Credits tab of Daily records "
               "(repayments can also be recorded inside each customer). Cash repayments are added to that day's Cash to deposit.")


def customer_detail(key, c):
    cid = c["cid"]
    if st.button("← Back to customers", key="cust_back"):
        st.session_state.pop("cust_sel", None)
        st.rerun()

    ents = customer_entries(key)
    pur_all = sum(e["purchase"] for e in ents)
    paid_all = sum(e["paid"] for e in ents)
    outstanding = c["opening"] + pur_all - paid_all
    st.markdown(f"<div class='greet'><h1>{_html.escape(c['name'])}</h1>"
                f"<p>{_html.escape(c['phone']) if c['phone'] else 'No phone number saved'}</p></div>",
                unsafe_allow_html=True)
    m = st.columns(4, gap="medium")
    m[0].metric("Outstanding (₹)", f"{outstanding:,.2f}")
    m[1].metric("Total credit taken (₹)", f"{pur_all:,.2f}")
    m[2].metric("Total repaid (₹)", f"{paid_all:,.2f}")
    m[3].metric("Earlier balance (₹)", f"{c['opening']:,.2f}")

    t_stmt, t_pay, t_edit = st.tabs(["📒 Statement", "💵 Record payment", "✏️ Edit details"])

    with t_stmt:
        months = sorted({e["date"][:7] for e in ents if len(e["date"]) >= 7} | {date.today().strftime("%Y-%m")},
                        reverse=True)
        opts = months + ["All"]
        pick = st.selectbox("Month", opts, key=f"stmt_month_{cid}",
                            format_func=lambda v: "All transactions" if v == "All"
                            else f"{calendar.month_name[int(v[5:7])]} {v[:4]}")
        if pick == "All":
            bf = c["opening"]
            shown = ents
        else:
            bf = c["opening"] + sum(e["purchase"] - e["paid"] for e in ents if e["date"][:7] < pick)
            shown = [e for e in ents if e["date"][:7] == pick]
        rows = [{"Date": "", "Details": "Balance brought forward", "Credit taken (₹)": None,
                 "Amount repaid (₹)": None, "Balance (₹)": round(bf, 2)}]
        bal = bf
        for e in shown:
            bal += e["purchase"] - e["paid"]
            rows.append({"Date": fmt_date(e["date"]), "Details": e["details"],
                         "Credit taken (₹)": e["purchase"] or None, "Amount repaid (₹)": e["paid"] or None,
                         "Balance (₹)": round(bal, 2)})
        rows.append({"Date": "", "Details": "TOTAL / Closing balance",
                     "Credit taken (₹)": round(sum(e["purchase"] for e in shown), 2),
                     "Amount repaid (₹)": round(sum(e["paid"] for e in shown), 2),
                     "Balance (₹)": round(bal, 2)})
        df = pd.DataFrame(rows)
        if not shown:
            st.info("No transactions in this period.")
        show_money_table(df, ["Credit taken (₹)", "Amount repaid (₹)", "Balance (₹)"])
        st.caption("Balance = amount the customer owes you after that entry. Purchases come from the Credits tab "
                   "of Daily records (the day's date).")
        st.download_button("Download statement (CSV)", df.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"{c['name']}_{pick}.csv".replace(" ", "_"), mime="text/csv",
                           key=f"dl_{cid}_{pick}")

        pays = [e for e in shown if e["pid"]]
        if pays:
            with st.expander("Delete a payment entry"):
                choice = st.selectbox("Payment", [e["pid"] for e in pays], key=f"delpay_{cid}",
                                      format_func=lambda pid: next(
                                          f"{fmt_date(e['date'])} - ₹{e['paid']:,.2f}" for e in pays if e["pid"] == pid))
                ok = st.checkbox("Yes, delete this payment", key=f"delpay_ok_{cid}")
                if st.button("Delete payment", disabled=not ok, key=f"delpay_btn_{cid}"):
                    try:
                        fs_delete(f"users/{uid()}/payments/{choice}")
                        get_payments(force=True)
                        st.toast("Payment deleted")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Could not delete: {e}")

    with t_pay:
        st.caption("Record money received back from this customer.")
        with st.form(f"pay_form_{cid}", clear_on_submit=True, border=False):
            a, b = st.columns(2)
            pd_ = a.date_input("Date", value=date.today(), format="DD/MM/YYYY")
            amt = b.number_input("Amount received (₹)", min_value=0.0, step=100.0, format="%.2f")
            a2, b2 = st.columns(2)
            mode = a2.selectbox("Paid by", PAY_MODES)
            note = b2.text_input("Note (optional)", placeholder="Receipt no., cheque no., etc.")
            go = st.form_submit_button("Save payment", type="primary")
        if go:
            if amt <= 0:
                st.error("Enter an amount greater than 0.")
            else:
                try:
                    pid = datetime.now().strftime("%Y%m%d%H%M%S%f")
                    fs_set_json(f"users/{uid()}/payments/{pid}",
                                {"customer": c["name"], "date": pd_.isoformat(), "amount": float(amt),
                                 "mode": mode, "note": note.strip()})
                    get_payments(force=True)
                    st.toast("Payment saved")
                    st.rerun()
                except Exception as e:
                    st.error(f"Could not save: {e}")

    with t_edit:
        with st.form(f"edit_cust_{cid}", border=False):
            new_name = st.text_input("Customer name", value=c["name"])
            ph = st.text_input("Phone", value=c["phone"])
            ob = st.number_input("Earlier balance already due before using this app (₹)", value=float(c["opening"]),
                                 step=100.0, format="%.2f",
                                 help="Use a negative number if the customer has paid in advance.")
            go = st.form_submit_button("Save details", type="primary")
        if go:
            new_name = " ".join(new_name.split())
            new_key = norm_name(new_name)
            all_book = customer_book()
            if not new_key:
                st.error("Customer name cannot be empty.")
            elif new_key != key and new_key in all_book:
                st.error(f"Another customer named '{all_book[new_key]['name']}' already exists.")
            else:
                try:
                    if new_name != c["name"]:
                        # rename everywhere: daily-report credits and payments
                        changed_days = []
                        for ds_, rep_ in list(get_reports().items()):
                            hit = False
                            for cr in rep_.get("credits", []):
                                if norm_name(cr.get("party")) == key:
                                    cr["party"] = new_name
                                    hit = True
                            if hit:
                                fs_set_json(f"users/{uid()}/daily/{ds_}", rep_)
                                changed_days.append(ds_)
                        for pid_, pay_ in list(get_payments().items()):
                            if norm_name(pay_.get("customer")) == key:
                                pay_["customer"] = new_name
                                fs_set_json(f"users/{uid()}/payments/{pid_}", pay_)
                    fs_set_json(f"users/{uid()}/customers/{cid}",
                                {"name": new_name, "phone": ph.strip(), "opening": float(ob)})
                    get_customers(force=True)
                    get_payments(force=True)
                    get_reports(force=True)
                    if new_name != c["name"]:
                        for ds_ in changed_days:
                            reset_date_state(ds_)
                    st.session_state["cust_sel"] = new_key
                    st.toast("Customer details saved")
                    st.rerun()
                except Exception as e:
                    st.error(f"Could not save: {e}")



# =====================================================================
# OWNER / EMPLOYEE
#   Owner    = any login that is NOT listed in the Firestore collection "staff_index". Sees everything.
#   Employee = a login listed in staff_index/<their uid> with {owner: <owner uid>, active: true}.
#              Works on the owner's data but can only ADD a daily report (Firestore rules enforce this).
# =====================================================================
def resolve_role():
    """Runs once after login. Sets st.session_state: role, data_uid, staff_name. Returns False on a problem."""
    st.session_state.pop("role_error", None)
    try:
        link = fs_get_fields(f"staff_index/{own_uid()}")
    except Exception as e:
        st.session_state["role_error"] = f"Could not check your account type: {e}"
        return False
    if link is None:
        st.session_state["role"] = "owner"
        st.session_state["data_uid"] = own_uid()
        return True
    if link.get("active") is not True or not link.get("owner"):
        st.session_state["role_error"] = ("Your login has been switched off by the owner. "
                                          "Please contact the owner if this is a mistake.")
        return False
    st.session_state["role"] = "employee"
    st.session_state["data_uid"] = link["owner"]
    st.session_state["staff_name"] = link.get("name", "")
    return True


def account_problem_page():
    page_header("Cannot open your account")
    st.error(st.session_state.get("role_error", "Unknown problem."))
    c1, c2, _ = st.columns([1, 1, 3])
    if c1.button("Try again", key="role_retry"):
        st.rerun()
    if c2.button("Logout", key="role_logout"):
        logout()


def send_password_reset(email):
    try:
        r = requests.post("https://identitytoolkit.googleapis.com/v1/accounts:sendOobCode",
                          params={"key": cfg("FIREBASE_API_KEY")},
                          json={"requestType": "PASSWORD_RESET", "email": email}, timeout=15)
        return r.ok, ("" if r.ok else r.json().get("error", {}).get("message", "Unknown error"))
    except Exception as e:
        return False, str(e)


def link_employee(emp_uid, name, email):
    """Connects an existing Firebase login to this owner as an employee."""
    fs_set_fields(f"staff_index/{emp_uid}", {"owner": own_uid(), "active": True,
                                             "name": name, "email": email})
    fs_set_json(f"users/{own_uid()}/staff/{emp_uid}",
                {"name": name, "email": email, "active": True, "added": today_ist().isoformat()})


def set_employee_active(emp_uid, rec, active):
    fs_set_fields(f"staff_index/{emp_uid}", {"active": active}, only_these=True)
    rec = dict(rec)
    rec["active"] = active
    fs_set_json(f"users/{own_uid()}/staff/{emp_uid}", rec)


def staff_page():
    if not is_owner():
        st.error("Only the owner can open this page.")
        return
    page_header("Staff", "Create logins for your employees. They can enter the daily report, "
                         "but cannot change or delete anything that is saved.")
    t_new, t_link = st.tabs(["➕ Create employee login", "🔗 Link a user made in Firebase console"])
    with t_new:
        with st.form("new_staff_form", clear_on_submit=True, border=False):
            a, b, c = st.columns([1.2, 1.5, 1.2])
            nm = a.text_input("Employee name")
            em = b.text_input("Employee email (used to log in)")
            pw = c.text_input("Password (min 6 characters)", type="password")
            go = st.form_submit_button("Create employee login", type="primary")
        if go:
            nm, em = nm.strip(), em.strip()
            if not (nm and em and pw):
                st.error("Enter the name, email and password.")
            else:
                ok, res = firebase_auth("signUp", em, pw)     # does NOT log you out: we only use the returned id
                if not ok:
                    st.error(res)
                else:
                    try:
                        link_employee(res["localId"], nm, em)
                        st.success(f"Login created for {nm}. Give them the email and password. "
                                   "They will see the employee screen when they log in.")
                    except Exception as e:
                        st.error(f"The login was created, but linking it to you failed: {e}. "
                                 f"Use the 'Link' tab with this user id: {res['localId']}")
    with t_link:
        st.caption("In Firebase console go to Authentication > Users, find the user and copy the **User UID**. "
                   "Link the user before they log in for the first time.")
        with st.form("link_staff_form", clear_on_submit=True, border=False):
            a, b, c = st.columns([1.5, 1.2, 1.5])
            u = a.text_input("User UID")
            nm2 = b.text_input("Employee name")
            em2 = c.text_input("Email (optional, for your reference)")
            go2 = st.form_submit_button("Link as employee", type="primary")
        if go2:
            u = u.strip()
            if not (u and nm2.strip()):
                st.error("Enter the User UID and the employee name.")
            elif u == own_uid():
                st.error("That is your own owner login.")
            else:
                try:
                    link_employee(u, nm2.strip(), em2.strip())
                    st.success("Linked. They will see the employee screen when they log in.")
                except Exception as e:
                    st.error(f"Could not link: {e}  (If this user has already logged in and saved a profile, "
                             "create a fresh login for them instead.)")

    try:
        staff = fs_list_json(f"users/{own_uid()}/staff")
    except Exception as e:
        st.error(f"Could not load your staff list: {e}")
        staff = {}
    st.markdown("<div class='section-title'>Your employees</div>", unsafe_allow_html=True)
    if not staff:
        empty_state("🧑‍💼", "No employees yet", "Create a login above and it will be listed here.")
        return
    with st.container(border=True):
        for eid, rec in sorted(staff.items(), key=lambda kv: txt(kv[1].get("name")).lower()):
            active = rec.get("active", True)
            c1, c2, c3, c4 = st.columns([2.2, 2.6, 1.2, 2.4])
            c1.markdown(f"**{_html.escape(txt(rec.get('name')) or '(no name)')}**")
            c2.caption(txt(rec.get("email")) or eid)
            c3.markdown("🟢 Active" if active else "🔴 Switched off")
            with c4:
                b1, b2 = st.columns(2)
                if b1.button("Switch off" if active else "Switch on", key=f"tgl_{eid}", use_container_width=True):
                    try:
                        set_employee_active(eid, rec, not active)
                        st.rerun()
                    except Exception as e:
                        st.error(f"Could not change: {e}")
                if txt(rec.get("email")) and b2.button("Reset pw", key=f"rst_{eid}", use_container_width=True,
                                                       help="Sends a password-reset email to this employee."):
                    ok, msg = send_password_reset(txt(rec.get("email")))
                    st.toast("Reset email sent" if ok else f"Could not send: {msg}")
    st.caption("'Switch off' stops the employee from using the app straight away. "
               "To delete the login completely, remove the user in Firebase console > Authentication.")


import functools


def _with_footer(fn):
    @functools.wraps(fn)
    def page():
        fn()
        site_footer()
    return page


PG_DAILY     = st.Page(_with_footer(daily_page), title="Daily report", icon=":material/local_gas_station:", url_path="daily", default=True)
PG_CUSTOMERS = st.Page(_with_footer(customers_page), title="Customers", icon=":material/groups:", url_path="customers")
PG_STAFF     = st.Page(_with_footer(staff_page), title="Staff", icon=":material/badge:", url_path="staff")

if "user_email" not in st.session_state:
    # logged out: no navigation menu at all (position="hidden")
    st.navigation([st.Page(login_screen, title="Login", url_path="login")], position="hidden").run()
    st.stop()

if "role" not in st.session_state and not resolve_role():
    st.navigation([st.Page(account_problem_page, title="Account", url_path="account")], position="hidden").run()
    st.stop()

if is_owner():
    nav = st.navigation([PG_DAILY, PG_CUSTOMERS, PG_STAFF], position="top")
else:
    nav = st.navigation([PG_DAILY], position="top")

if st.session_state.pop("fresh_login", False):
    # first run after login: Streamlit keeps the old login screen faded on screen until the new page
    # finishes loading, so hide those left-over elements for this one run
    st.markdown("<style>[data-stale='true'], [data-testid='stale-element']{display:none !important;}</style>",
                unsafe_allow_html=True)

if not st.session_state.get("profile_loaded"):
    try:
        _p = fs_get_json(f"users/{uid()}/meta/profile") or {}      # owner: own profile, employee: owner's profile
    except Exception:
        _p = {}
    if is_owner():
        st.session_state["profile"] = _p
        if _p.get("name"):
            st.session_state["user_name"] = _p["name"]
    else:
        st.session_state["profile"] = {"pump": _p.get("pump", "")}      # employees only need the pump name
        if st.session_state.get("staff_name"):
            st.session_state["user_name"] = st.session_state["staff_name"]
    st.session_state["profile_loaded"] = True

def default_name():
    return st.session_state["user_email"].split("@")[0].replace(".", " ").title()


@st.dialog("Your profile")
def profile_dialog():
    email = st.session_state["user_email"]
    p = st.session_state.get("profile", {})
    with st.form("profile_form", border=False):
        name = st.text_input("Full name", value=p.get("name") or default_name())
        phone = st.text_input("Phone number", value=p.get("phone", ""))
        pump = st.text_input("Petrol pump / dealer name", value=p.get("pump", ""))
        address = st.text_area("Address", value=p.get("address", ""), height=90)
        st.text_input("Email (cannot be changed)", value=email, disabled=True)
        saved = st.form_submit_button("Save changes", type="primary", use_container_width=True)
    if saved:
        st.session_state["profile"] = {"name": name.strip(), "phone": phone.strip(),
                                       "pump": pump.strip(), "address": address.strip()}
        st.session_state["user_name"] = name.strip() or default_name()
        try:
            fs_set_json(f"users/{own_uid()}/meta/profile", st.session_state["profile"])
        except Exception as e:
            st.error(f"Could not save profile online: {e}")
            return
        st.toast("Profile updated")
        st.rerun()


def user_menu():
    email = st.session_state["user_email"]
    name = st.session_state.get("user_name") or default_name()
    initial = (name.strip()[:1] or "U").upper().replace("'", "").replace("\\", "")
    # draws the letter inside the round button
    st.markdown(
        "<style>.st-key-user_menu [data-testid='stPopover'] button::after{content:'" + initial + "';}</style>",
        unsafe_allow_html=True,
    )
    st.markdown(f"<div class='brand-fixed'><div class='mark'>⛽</div><div><div class='name'>{BRAND_NAME}</div>"
                f"<div class='tag'>{BRAND_SHORT}</div></div></div>", unsafe_allow_html=True)
    with st.container(key="user_menu"):
        st.markdown(f"<div class='who'><b>{_html.escape(name)}</b>"
                    f"<span>{'Owner' if is_owner() else 'Employee'}</span></div>", unsafe_allow_html=True)
        with st.popover("Account"):
            pump_line = f"<p class='user-email'><b>{_html.escape(pump_name())}</b></p>" if pump_name() else ""
            role_line = "Owner" if is_owner() else "Employee"
            st.markdown(f"<p class='user-name'>{_html.escape(name)}</p>{pump_line}"
                        f"<p class='user-email'>{email}</p><p class='user-email'><b>{role_line}</b></p>",
                        unsafe_allow_html=True)
            st.divider()
            if is_owner() and st.button("Profile", icon="👤", key="profile_btn", use_container_width=True):
                profile_dialog()
            st.page_link(PG_DAILY, label="Daily report", icon=":material/local_gas_station:", use_container_width=True)
            if is_owner():
                st.page_link(PG_CUSTOMERS, label="Customers", icon=":material/groups:", use_container_width=True)
                st.page_link(PG_STAFF, label="Staff", icon=":material/badge:", use_container_width=True)
            st.divider()
            if st.button("Logout", use_container_width=True, key="logout_btn"):
                logout()


user_menu()
nav.run()
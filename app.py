import math
import time

import plotly.graph_objects as go
import streamlit as st

for _k, _v in {"theme.base": "light", "theme.primaryColor": "#17999B", "theme.backgroundColor": "#F3F6FA",
               "theme.secondaryBackgroundColor": "#FFFFFF", "theme.textColor": "#0F1B2D"}.items():
    try:
        st._config.set_option(_k, _v)
    except Exception:
        pass

st.set_page_config(page_title="Ditto Growth Desk", page_icon="🛡️", layout="wide",
                   initial_sidebar_state="collapsed")

NAVY, TEAL, BLUE, SKY, VIOLET, CORAL = "#12263F", "#17999B", "#4F7FC0", "#8FB5E3", "#7B6BC9", "#D9665B"
RED, GREEN, AMBER, INK, MUTED, LINE = "#C8413B", "#1E9E62", "#E2A33B", "#0F1B2D", "#5B6B7F", "#E3E9F0"

CH = {
    "ex": dict(name="Existing customers", short="Existing", color=TEAL, conv=0.35, lead=100, keep=1.0, ret=0.90),
    "emp": dict(name="Employer desk", short="Employer", color=BLUE, conv=0.25, lead=300, keep=0.85, ret=0.75),
    "fin": dict(name="Fintech app", short="Fintech", color=SKY, conv=0.25, lead=300, keep=0.85, ret=0.75),
    "p3": dict(name="Fintech app 2", short="Fintech 2", color="#B7CDEB", conv=0.25, lead=300, keep=0.85, ret=0.75),
    "p2": dict(name="Partner 2", short="Partner 2", color=VIOLET, conv=0.25, lead=300, keep=0.85, ret=0.75),
    "ads": dict(name="Digital ads", short="Ads", color=CORAL, conv=0.15, lead=700, keep=1.0, ret=0.70),
}
ORDER = ["ex", "emp", "fin", "p3", "p2", "ads"]
P = 16          # fortnights: 0-11 = months 1-6, 12-15 = months 7-8
BUDGET = 2e7

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@600;700;800&family=Open+Sans:wght@400;600;700&display=swap');
html, body, [data-testid="stAppViewContainer"], .stApp { background:#F3F6FA !important; color:#0F1B2D !important;
  font-family:'Open Sans',sans-serif; }
[data-testid="stHeader"] { background:transparent; }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display:none !important; }
.block-container { padding-top:1.1rem; padding-bottom:2rem; max-width:1340px; }
h1,h2,h3,h4 { font-family:'Montserrat',sans-serif !important; color:#12263F !important; }
[data-testid="stWidgetLabel"] p { color:#12263F !important; font-weight:700 !important; font-size:.86rem !important; }
div[data-baseweb="select"] > div, div[data-baseweb="input"] > div { background:#fff !important; color:#0F1B2D !important;
  border-color:#CBD6E2 !important; border-radius:10px !important; }
div[data-baseweb="select"] span, div[data-baseweb="select"] div { color:#0F1B2D !important; }
ul[role="listbox"], div[data-baseweb="popover"] li { background:#fff !important; color:#0F1B2D !important; }
[data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"], [data-testid="stThumbValue"] { color:#12263F !important; }
.stButton > button { background:linear-gradient(135deg,#17999B,#0E7C83); color:#fff !important; border:0;
  border-radius:12px; font-family:'Montserrat'; font-weight:700; padding:.62rem 1.1rem;
  box-shadow:0 6px 16px rgba(23,153,155,.28); transition:transform .15s; width:100%; }
.stButton > button:hover { transform:translateY(-1px); color:#fff !important; }
.stButton > button p { color:#fff !important; font-weight:700; }
.st-key-nn button { background:#fff; color:#12263F !important; border:1.5px solid #CBD6E2; box-shadow:none; }
.st-key-nn button p { color:#12263F !important; }
[data-testid="stTabs"] [data-orientation="horizontal"]:has(> [data-testid="stTab"]) { gap:6px; background:#fff;
  padding:6px; border-radius:14px; box-shadow:0 2px 10px rgba(18,38,63,.06); border:0; width:fit-content; }
[data-testid="stTab"] { border-radius:10px !important; padding:10px 22px !important; background:transparent;
  border:0 !important; height:auto !important; }
[data-testid="stTab"] p { font-family:'Montserrat' !important; font-weight:700 !important; color:#5B6B7F !important;
  font-size:.98rem !important; }
[data-testid="stTab"][aria-selected="true"] { background:#12263F !important; }
[data-testid="stTab"][aria-selected="true"] p { color:#fff !important; }
[data-testid="stTabs"] [data-baseweb="tab-highlight"], [data-testid="stTabs"] [data-baseweb="tab-border"] { display:none; }
[data-testid="stVerticalBlockBorderWrapper"] { background:#fff; border-radius:18px !important; border:1px solid #E3E9F0 !important;
  box-shadow:0 6px 20px rgba(18,38,63,.06); }
[data-testid="stExpander"] details { background:#fff; border-radius:14px; border:1px solid #E3E9F0; }
[data-testid="stExpander"] summary p { font-family:'Montserrat'; font-weight:700; color:#12263F !important; }
div[role="radiogroup"] label p { color:#12263F !important; font-weight:600; }
[data-testid="stCheckbox"] label p, [data-testid="stToggle"] label p { color:#12263F !important; font-weight:600; }

.topbar { background:linear-gradient(120deg,#12263F 0%,#1B3A5E 55%,#14607A 100%); border-radius:18px;
  padding:18px 24px; display:flex; align-items:center; justify-content:space-between; color:#fff;
  box-shadow:0 10px 28px rgba(18,38,63,.22); margin-bottom:14px; }
.brand { display:flex; align-items:center; gap:15px; }
.logo { width:50px; height:50px; border-radius:14px; background:linear-gradient(135deg,#17999B,#5FD0C8);
  display:flex; align-items:center; justify-content:center; font-family:'Montserrat'; font-weight:800;
  font-size:1.5rem; color:#fff; box-shadow:inset 0 -3px 0 rgba(0,0,0,.15); }
.brand h1 { color:#fff !important; margin:0; font-size:1.65rem; line-height:1.1; padding:0; }
.brand small { color:#B9D3E6; font-size:.9rem; }
.chips { display:flex; gap:8px; flex-wrap:wrap; justify-content:flex-end; }
.chip { background:rgba(255,255,255,.12); border:1px solid rgba(255,255,255,.25); color:#fff;
  padding:6px 12px; border-radius:999px; font-size:.8rem; font-weight:600; }
.chip.live { background:rgba(30,158,98,.25); border-color:rgba(120,230,170,.6); }
.dot { display:inline-block; width:8px; height:8px; border-radius:50%; background:#5CF0A4; margin-right:6px;
  animation:pulse 1.4s infinite; }
@keyframes pulse { 0%{opacity:1} 50%{opacity:.25} 100%{opacity:1} }

.kpis { display:grid; grid-template-columns:1.25fr 1fr 1fr 1fr; gap:12px; margin-bottom:12px; }
.kpi { background:#fff; border-radius:16px; padding:14px 16px; border:1px solid #E3E9F0;
  box-shadow:0 4px 14px rgba(18,38,63,.06); position:relative; overflow:hidden; }
.kpi:before { content:''; position:absolute; left:0; top:0; height:4px; width:100%; background:var(--c); }
.kpi .v { font-family:'Montserrat'; font-weight:800; font-size:1.75rem; color:#12263F; line-height:1.1; white-space:nowrap; }
.kpi .v small { font-size:.95rem; color:#5B6B7F; font-weight:700; }
.kpi .l { color:#5B6B7F; font-size:.82rem; margin-top:3px; }
.meter { height:9px; background:#E3E9F0; border-radius:99px; overflow:hidden; margin-top:8px; position:relative; }
.meter span { display:block; height:100%; border-radius:99px; }
.meter i { position:absolute; top:-3px; width:2px; height:15px; background:#C8413B; }
.when { font-family:'Montserrat'; font-weight:800; color:#17999B; font-size:.8rem; letter-spacing:.08em; text-transform:uppercase; }

.sec { font-family:'Montserrat'; font-weight:800; color:#12263F; font-size:1.02rem; margin:0 0 2px 0; }
.secsub { color:#5B6B7F; font-size:.84rem; margin-bottom:10px; }
.floor { display:grid; grid-template-columns:repeat(15, 1fr); gap:7px 6px; padding:4px 2px 2px; }
.seat { width:100%; aspect-ratio:22/26; position:relative; }
.seat:before { content:''; position:absolute; left:28%; top:0; width:44%; aspect-ratio:1; border-radius:50%; background:var(--c); }
.seat:after { content:''; position:absolute; left:8%; top:46%; width:84%; height:50%; border-radius:999px 999px 5px 5px; background:var(--c); }
.seat.tr:before, .seat.tr:after { background:repeating-linear-gradient(45deg,#F4C766 0 3px,#FBE7B8 3px 6px); }
.seat.off:before, .seat.off:after { background:#E3E9F0; }
.seat.gap:before, .seat.gap:after { background:#C8413B; animation:pulse 1s infinite; }
.legend { display:flex; gap:14px; flex-wrap:wrap; margin-top:10px; font-size:.78rem; color:#5B6B7F; }
.legend b { display:inline-block; width:11px; height:11px; border-radius:3px; margin-right:5px; vertical-align:-1px; }

.lanes { display:grid; grid-template-columns:118px repeat(16, 1fr); gap:3px; align-items:center; font-size:.74rem; }
.lanes .lh { font-weight:700; color:#12263F; font-size:.78rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.lanes .mh { text-align:center; color:#5B6B7F; font-weight:700; font-size:.7rem; }
.lanes .c { height:18px; border-radius:5px; background:#F1F4F8; }
.lanes .c.now { outline:2px solid #12263F; outline-offset:1px; }
.lanes .c.fut { opacity:.35; }

.feed { max-height:262px; overflow-y:auto; padding-right:4px; }
.ev { display:flex; gap:10px; padding:7px 0; border-bottom:1px dashed #E3E9F0; font-size:.84rem; color:#0F1B2D; }
.ev .w { font-family:'Montserrat'; font-weight:800; color:#17999B; min-width:58px; font-size:.76rem; padding-top:2px; }
.ev.bad .w { color:#C8413B; }
.ev.new { animation:flash 1.2s ease-out; }
@keyframes flash { from { background:#E8F6F6; } to { background:transparent; } }

.verdict { border-radius:16px; padding:16px 20px; color:#fff; margin-top:4px; display:flex; gap:18px; align-items:center; }
.verdict .big { font-family:'Montserrat'; font-weight:800; font-size:1.35rem; line-height:1.2; }
.verdict .sm { font-size:.88rem; opacity:.92; margin-top:3px; }
.verdict .badge { font-family:'Montserrat'; font-weight:800; font-size:.75rem; letter-spacing:.1em; background:rgba(255,255,255,.18);
  border:1px solid rgba(255,255,255,.4); border-radius:999px; padding:6px 12px; white-space:nowrap; }
.checks { display:grid; grid-template-columns:repeat(5,1fr); gap:10px; margin-top:10px; }
.ck { background:#fff; border:1px solid #E3E9F0; border-radius:14px; padding:10px 12px; }
.ck .t { font-size:.76rem; color:#5B6B7F; font-weight:600; }
.ck .s { font-family:'Montserrat'; font-weight:800; font-size:.95rem; margin-top:2px; }
.ck .s:before { content:''; display:inline-block; width:9px; height:9px; border-radius:50%; background:var(--c); margin-right:6px; }

.gauge-wrap { text-align:center; }
.stamp { display:inline-block; transform:rotate(-4deg); border:3px solid var(--c); color:var(--c); font-family:'Montserrat';
  font-weight:800; letter-spacing:.1em; padding:6px 14px; border-radius:10px; font-size:1.1rem; background:#fff; }
.facts { display:grid; grid-template-columns:repeat(3,1fr); gap:8px; margin:8px 0; }
.fact { background:#F6F9FC; border-radius:12px; padding:9px 10px; text-align:center; }
.fact b { display:block; font-family:'Montserrat'; font-weight:800; color:#12263F; font-size:1.12rem; white-space:nowrap; }
.fact span { font-size:.74rem; color:#5B6B7F; }
.pot { display:flex; height:34px; border-radius:10px; overflow:hidden; margin:8px 0 6px; border:1px solid #E3E9F0; }
.pot div { display:flex; align-items:center; justify-content:center; color:#fff; font-weight:700; font-size:.78rem;
  font-family:'Montserrat'; white-space:nowrap; overflow:hidden; }

.phone { width:300px; margin:0 auto; background:#0F1B2D; border-radius:36px; padding:12px; box-shadow:0 18px 40px rgba(18,38,63,.28); }
.screen { background:#F7F9FC; border-radius:26px; min-height:520px; overflow:hidden; position:relative; }
.notch { width:96px; height:20px; background:#0F1B2D; border-radius:0 0 14px 14px; margin:0 auto; }
.sbar { display:flex; justify-content:space-between; padding:4px 18px 0; font-size:.7rem; color:#5B6B7F; font-weight:700; }
.apphd { padding:10px 18px 12px; display:flex; justify-content:space-between; align-items:center; }
.apphd .nm { font-family:'Montserrat'; font-weight:800; font-size:1.25rem; color:#12263F; }
.apphd .bell { width:26px; height:26px; border-radius:50%; background:#E8F6F6; display:flex; align-items:center; justify-content:center; font-size:.8rem; }
.pcard { background:#fff; margin:0 14px 10px; border-radius:16px; padding:12px 14px; border:1px solid #E3E9F0; box-shadow:0 3px 10px rgba(18,38,63,.05); }
.pcard .k { font-size:.72rem; color:#5B6B7F; font-weight:700; letter-spacing:.05em; text-transform:uppercase; }
.pcard .h { font-family:'Montserrat'; font-weight:800; color:#12263F; font-size:.98rem; margin:2px 0 6px; }
.prow { display:flex; justify-content:space-between; font-size:.84rem; padding:4px 0; border-bottom:1px solid #F1F4F8; color:#0F1B2D; }
.prow:last-child { border-bottom:0; }
.prow b.bad { color:#C8413B; } .prow b.ok { color:#1E9E62; }
.pbtn { margin-top:10px; background:#17999B; color:#fff; text-align:center; border-radius:999px; padding:8px; font-weight:700; font-size:.86rem; font-family:'Montserrat'; }
.pbtn.o { background:#fff; color:#12263F; border:1.5px solid #CBD6E2; margin-top:6px; }
.portal { margin:0 12px; background:#fff; border-radius:12px; border:1px solid #E3E9F0; overflow:hidden; }
.portal .url { background:#EEF2F7; padding:6px 10px; font-size:.7rem; color:#5B6B7F; }
.portal .tiles { display:grid; grid-template-columns:1fr 1fr; gap:6px; padding:8px; }
.portal .tile { background:#F6F9FC; border-radius:8px; padding:7px; font-size:.74rem; color:#12263F; font-weight:700; }
.portal .tile span { display:block; color:#5B6B7F; font-weight:400; }
.ditto-tile { margin:4px 8px 10px; border:2px solid #17999B; border-radius:10px; padding:9px 10px; }
.ditto-tile .h { font-family:'Montserrat'; font-weight:800; color:#12263F; font-size:.88rem; }
.ditto-tile .s { font-size:.74rem; color:#5B6B7F; }
.toast { margin:10px 14px; background:#12263F; color:#fff; border-radius:14px; padding:12px 14px; font-size:.84rem; }
.toast b { font-family:'Montserrat'; }
.adv { border-left:0; }
.gaprow { display:flex; gap:12px; padding:10px 0; border-bottom:1px dashed #E3E9F0; align-items:flex-start; }
.gaprow .ic { width:34px; height:34px; border-radius:10px; display:flex; align-items:center; justify-content:center;
  font-family:'Montserrat'; font-weight:800; color:#fff; flex-shrink:0; font-size:.9rem; }
.gaprow .tt { font-weight:700; color:#12263F; font-size:.92rem; }
.gaprow .dd { font-size:.82rem; color:#5B6B7F; }
.rules { display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:10px; }
.rule { background:#F6F9FC; border-radius:10px; padding:8px 10px; font-size:.8rem; color:#12263F; font-weight:600; }
.rule:before { content:'●'; color:#1E9E62; margin-right:6px; font-size:.7rem; }
button[data-variant="segmented_control"] { padding:9px 16px !important; background:#fff !important; }
button[data-variant="segmented_control"] p, button[data-variant="segmented_control"] span { color:#12263F !important; font-weight:600; }
button[data-variant="segmented_control"][aria-checked="true"] { background:#12263F !important; border-color:#12263F !important; }
button[data-variant="segmented_control"][aria-checked="true"] p, button[data-variant="segmented_control"][aria-checked="true"] span { color:#fff !important; font-weight:700 !important; }
.st-key-play button { padding:.75rem 1rem; font-size:1rem; }
.money { margin-top:4px; }
.mrow { display:grid; grid-template-columns:150px 1fr 92px; gap:10px; align-items:center; margin:7px 0; font-size:.84rem; color:#12263F; font-weight:600; }
.mbar { height:22px; border-radius:7px; }
.mrow b { font-family:'Montserrat'; font-weight:800; text-align:right; }
.cacs { display:flex; gap:8px; flex-wrap:wrap; margin-top:10px; }
.cac { border-radius:999px; padding:5px 11px; font-size:.78rem; font-weight:700; color:#fff; }
.rtab { width:100%; border-collapse:collapse; font-size:.82rem; margin-top:8px; }
.rtab td { padding:6px 6px; border-bottom:1px solid #EEF2F7; color:#12263F; }
.rtab td.r { font-weight:700; }
.foot { text-align:center; color:#5B6B7F; font-size:.78rem; margin-top:16px; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------- helpers
def inr(x):
    x = float(x)
    if abs(x) >= 1e7:
        return f"₹{x/1e7:.2f} crore"
    if abs(x) >= 1e5:
        return f"₹{x/1e5:.1f} lakh"
    s = f"{abs(x):,.0f}"
    if abs(x) >= 1e5:
        return s
    n = str(int(round(abs(x))))
    if len(n) > 3:
        head, tail = n[:-3], n[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        n = ",".join(parts) + "," + tail
    return ("-₹" if x < 0 else "₹") + n


def num(x):
    n = str(int(round(x)))
    if len(n) <= 3:
        return n
    head, tail = n[:-3], n[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail


def html(s):
    st.markdown("".join(line.strip() for line in s.split("\n")), unsafe_allow_html=True)


def label(p):
    m = p // 2 + 1
    w = 2 * p + 1
    return f"Month {m} · weeks {w}-{w+1}"


def shift(arr, k):
    if k >= 0:
        return [0] * k + arr[:len(arr) - k]
    return arr[-k:] + [arr[-1]] * (-k)


# ---------------------------------------------------------------- engine
EX_FRAC = [0, 0, 0, .5, .75, .9167] + [1] * 10
EMP = [0] * 5 + [50, 110, 160, 200, 240, 270, 300] + [300] * 4
FIN = [0] * 6 + [50, 100, 160, 210, 260, 300] + [300] * 4
P2 = [0] * 12 + [60, 160, 250, 320]
FORCE = [0] * 5 + [33, 80, 127, 173, 210, 243, 300] + [300] * 4
ADS_TEST = [0, 0, 0, 0, 150, 150, 150, 150] + [0] * 8
BATCHES = [(0, 18), (2, 12), (4, 8), (6, 8), (9, 14)]


def simulate(sc, k):
    """sc: plan | force | ads | custom. k: dict of inputs."""
    conv = {c: CH[c]["conv"] for c in CH}
    conv["ex"], conv["ads"] = k["c_ex"], k["c_ads"]
    for c in ("emp", "fin", "p3", "p2"):
        conv[c] = k["c_par"]
    sal = k["sal"]
    adv = sal / 90
    book = 12500 * k["share"]                       # reviews booked a month at full speed
    pscale = k["pcap"] / 300
    d = round((k["launch"] - 10) / 2)
    dem = {c: [0.0] * P for c in CH}
    dem["ex"] = [book * f / 2 for f in EX_FRAC]
    emp, fin, p2, p3 = EMP, FIN, P2, [0] * P
    ads = ADS_TEST[:]
    auto = k.get("auto", False)
    if sc == "force":
        emp = fin = p3 = FORCE
        p2, ads, auto = [0] * P, [0] * P, True
    if sc == "ads":
        ads, auto = [0, 0, 0, 0, 150, 150] + [1000] * 10, True
    if sc == "custom":
        emp, fin, p2 = shift(EMP, d), shift(FIN, d), shift(P2, d)
    for c, arr in (("emp", emp), ("fin", fin), ("p3", p3), ("p2", p2)):
        dem[c] = [r * pscale / 2 / 0.25 for r in arr]
    dem["ads"] = ads
    need = [math.ceil(sum(dem[c][p] for c in CH) / 45 - 1e-9) for p in range(P)]
    batches = BATCHES
    if auto:
        batches, h = [], 0
        for p in range(P):
            req = need[min(p + 3, P - 1)]
            if req > h:
                batches.append((p, req - h))
                h = req
    live = [sum(n for j, n in batches if p >= j + 3) for p in range(P)]
    train = [sum(n for j, n in batches if j <= p < j + 3) for p in range(P)]
    onp = [sum(n for j, n in batches if p >= j) for p in range(P)]
    served = {c: [0.0] * P for c in CH}
    rr = {c: [0.0] * P for c in CH}
    spend, gap = [], []
    for p in range(P):
        cap = live[p] * 45
        for c in ORDER:
            s = min(dem[c][p], cap)
            cap -= s
            served[c][p] = s
            rr[c][p] = s * 2 * conv[c]
        gap.append(max(0, need[p] - live[p]))
        spend.append(onp[p] * sal / 2 + sum(served[c][p] * CH[c]["lead"] for c in CH))
    ads_lasting = sc == "ads"
    total = [sum(rr[c][p] for c in CH if c != "ads" or ads_lasting) for p in range(P)]
    cac = {c: (CH[c]["lead"] + adv) / conv[c] for c in CH}
    m6 = {c: rr[c][11] for c in CH if c != "ads" or ads_lasting}
    rev6 = sum(v * 4000 * CH[c]["keep"] for c, v in m6.items())
    cost6 = sum(v * cac[c] for c, v in m6.items())
    hires = sum(n for j, n in batches if j < 12)
    train_cost = hires * sal * 1.5
    spent6 = sum(spend[:12])
    partners_live = sum(1 for c in ("emp", "fin", "p3") if rr[c][8] > 0)
    untested_apps = sum(1 for c in ("fin", "p3") if rr[c][7] > 0)
    ads_cons = sum(served["ads"][:12])
    return dict(sc=sc, dem=dem, served=served, rr=rr, total=total, need=need, live=live, train=train, onp=onp,
                gap=gap, spend=spend, cum=[sum(spend[:i + 1]) for i in range(P)], cac=cac, rev6=rev6,
                cost6=cost6, hires=hires, batches=batches, train_cost=train_cost, spent6=spent6, conv=conv,
                partners_live=partners_live, untested_apps=untested_apps, ads_cons=ads_cons, adv=adv, sal=sal)


def value5(c, conv=None, keep=None):
    k = CH[c]["keep"] if keep is None else keep
    r = CH[c]["ret"]
    return 4000 * k + 1500 * k * sum(r ** i for i in range(1, 5))


def events(R):
    sc, ev = R["sc"], []
    for j, n in R["batches"]:
        ev.append((j, f"Hire {n} advisors. Training runs 6 weeks on full pay.", False))
        if j + 3 < P:
            ev.append((j + 3, f"{n} new advisors start taking calls.", False))
    first = {c: next((p for p in range(P) if R["rr"][c][p] > 0), None) for c in CH}
    if sc == "force":
        ev += [(0, "Three partner contracts signed at once. No scorecard check on either fintech.", True),
               (first["emp"] or 5, "Employer, fintech 1 and fintech 2 all go live together.", True),
               (8, "Week 17 gate arrives after both fintechs are already at scale.", True)]
    else:
        ev += [(0, "Employer contract signed with our no-spam rules.", False),
               (1, "Both fintechs scored. We sign the one that accepts every rule.", False),
               (1, "Week 4 baselines recorded: opt-outs, complaints, free-look cancels.", False)]
        if first["emp"] is not None:
            ev.append((first["emp"], "Employer desk goes live in the HR portal.", False))
        if first["fin"] is not None:
            ev.append((first["fin"], "Fintech button goes live inside the app.", False))
        ev.append((8, "Week 17 fintech gate: buy rate and complaints checked.", False))
        if first["p2"] is not None:
            ev.append((first["p2"], "Partner 2 goes live after the fintech passed its gate.", False))
    if first["ex"] is not None:
        ev.append((first["ex"], "Cover check goes live inside renewal reminders.", False))
    if sc == "ads":
        ev.append((6, "Ads scaled to fill the gap before the test result is in.", True))
    elif first["ads"] is not None:
        ev += [(4, "Need-led ads test starts: 600 calls in 8 weeks.", False),
               (7, "Ads test ends. Scale above 26%, stop under 20%.", False)]
    ev.append((11, "Month 6 closes.", False))
    return sorted(ev, key=lambda e: e[0])


# ---------------------------------------------------------------- render pieces
def kpi_html(R, p):
    t = R["total"][p]
    pct = min(100, t / 1500 * 100)
    cum = R["cum"][min(p, 11)] if p <= 11 else R["cum"][11]
    sp = min(100, cum / BUDGET * 100)
    spc = RED if R["spent6"] > BUDGET else TEAL
    live, tr = R["live"][p], R["train"][p]
    g = R["gap"][p]
    cap = live * 45
    use = (sum(R["served"][c][p] for c in CH) / cap * 100) if cap else 0
    tcol = GREEN if t >= 1500 else TEAL
    return f"""
<div class='kpis'>
<div class='kpi' style='--c:{tcol}'><div class='when'>{label(p)}</div>
<div class='v'>+{num(t)} <small>policies a month</small></div>
<div class='meter'><span style='width:{pct:.0f}%;background:linear-gradient(90deg,{TEAL},#5FD0C8)'></span><i style='left:99%'></i></div>
<div class='l'>CEO target +1,500 by month 6</div></div>
<div class='kpi' style='--c:{spc}'><div class='v'>{inr(cum)}</div>
<div class='meter'><span style='width:{sp:.0f}%;background:{spc}'></span></div>
<div class='l'>spent of ₹2 crore</div></div>
<div class='kpi' style='--c:{BLUE}'><div class='v'>{live} <small>on calls · {tr} training</small></div>
<div class='l'>new advisors ({R['hires']} hired in months 1-6)</div></div>
<div class='kpi' style='--c:{RED if g else GREEN}'><div class='v'>{('-' + str(g) + ' <small>advisors short</small>') if g else (f'{use:.0f}% <small>of hours booked</small>' if cap else '<small>no calls yet</small>')}</div>
<div class='l'>{'calls waiting with no advisor free' if g else 'advisor capacity is the real limit'}</div></div>
</div>"""


def floor_html(R, p):
    seats = max(60, R["hires"] + 4, R["need"][p])
    live, tr, g = R["live"][p], R["train"][p], R["gap"][p]
    served = R["served"]
    tot = sum(served[c][p] for c in CH)
    cols = []
    if live:
        for c in ORDER:
            n = round(served[c][p] / 45) if tot else 0
            cols += [CH[c]["color"]] * n
        busy = len(cols)
        cols = cols[:live] + ["#9FB3C8"] * max(0, live - busy)
    cells = [f"<div class='seat' style='--c:{c}'></div>" for c in cols]
    cells += ["<div class='seat tr'></div>"] * tr
    cells += ["<div class='seat gap'></div>"] * g
    cells += ["<div class='seat off'></div>"] * max(0, seats - len(cells))
    lg = "".join(f"<span><b style='background:{CH[c]['color']}'></b>{CH[c]['short']}</span>"
                 for c in ORDER if sum(R["served"][c]) > 0)
    return f"""<div class='sec'>The advisor floor</div>
<div class='secsub'>Each figure is one new advisor. Colour shows whose calls they take.</div>
<div class='floor'>{''.join(cells)}</div>
<div class='legend'>{lg}<span><b style='background:#9FB3C8'></b>Free hours</span>
<span><b style='background:repeating-linear-gradient(45deg,#F4C766 0 3px,#FBE7B8 3px 6px)'></b>In training</span>
<span><b style='background:{RED}'></b>Missing</span></div>"""


def lanes_html(R, p):
    rows = [("Hiring", None)] + [(CH[c]["short"], c) for c in ORDER if sum(R["dem"][c]) > 0]
    out = ["<div class='lanes'><div></div>"]
    for m in range(1, 9):
        out.append(f"<div class='mh' style='grid-column:span 2'>M{m}</div>")
    for name, c in rows:
        out.append(f"<div class='lh'>{name}</div>")
        for q in range(P):
            cls = "c" + (" now" if q == p else "") + (" fut" if q > p else "")
            if c is None:
                n_tr = R["train"][q]
                col = "#F4C766" if n_tr else ("#E3E9F0" if R["live"][q] == 0 else "#CFE0EE")
                out.append(f"<div class='{cls}' style='background:{col}'></div>")
            else:
                v = R["served"][c][q]
                mx = max(max(R["served"][c]), 1)
                if v > 0:
                    a = 0.35 + 0.65 * v / mx
                    out.append(f"<div class='{cls}' style='background:{CH[c]['color']};opacity:{a if q <= p else .3:.2f}'></div>")
                else:
                    out.append(f"<div class='{cls}'></div>")
    out.append("</div>")
    return "<div class='sec'>Who is selling, fortnight by fortnight</div><div class='secsub'>Darker means more calls. Yellow is training time.</div>" + "".join(out)


def feed_html(R, p):
    ev = [e for e in events(R) if e[0] <= p]
    rows = []
    for j, (q, txt, bad) in enumerate(reversed(ev)):
        w = 2 * q + 1
        rows.append(f"<div class='ev{' bad' if bad else ''}{' new' if q == p else ''}'><div class='w'>WEEK {w}</div><div>{txt}</div></div>")
    return "<div class='sec'>What just happened</div><div class='feed'>" + "".join(rows) + "</div>"


def chart(R, p):
    fig = go.Figure()
    ms = list(range(1, 9))
    for c in ORDER:
        if c == "ads" and R["sc"] != "ads":
            continue
        ys = [R["rr"][c][2 * m - 1] for m in ms]
        if sum(ys) == 0:
            continue
        fig.add_bar(x=[f"M{m}" for m in ms], y=[y if 2 * m - 1 <= p else 0 for m, y in zip(ms, ys)],
                    name=CH[c]["short"], marker_color=CH[c]["color"], marker_line_width=0,
                    hovertemplate="%{y:,.0f}<extra>" + CH[c]["short"] + "</extra>")
    tots = [R["total"][2 * m - 1] for m in ms]
    fig.add_scatter(x=[f"M{m}" for m in ms], y=[t + 70 if 2 * m - 1 <= p else None for m, t in zip(ms, tots)],
                    mode="text", text=[f"{t:,.0f}" if t > 0 else "" for t in tots], textfont=dict(family="Montserrat", size=13, color=NAVY),
                    showlegend=False, hoverinfo="skip")
    fig.add_hline(y=1500, line_dash="dash", line_color=RED, line_width=2)
    fig.add_annotation(x=0.02, xref="paper", y=1500, text="<b>CEO target 1,500</b>", showarrow=False, yshift=11,
                       font=dict(color=RED, size=12), xanchor="left")
    fig.add_vrect(x0=5.5, x1=7.5, fillcolor="#EEF2F7", opacity=.6, line_width=0, layer="below")
    ytop = max(1900, max(tots) * 1.16)
    fig.add_annotation(x=6.5, y=ytop * 0.955, text="after the 6 months", showarrow=False, font=dict(size=11, color=MUTED))
    fig.update_layout(barmode="stack", height=400, margin=dict(l=10, r=10, t=34, b=10), plot_bgcolor="#fff",
                      paper_bgcolor="#fff", font=dict(family="Open Sans", color=INK),
                      legend=dict(orientation="h", y=1.1, x=1, xanchor="right", font=dict(size=11)),
                      yaxis=dict(range=[0, ytop], gridcolor="#EEF2F7", zeroline=False, tickformat=","),
                      xaxis=dict(showgrid=False))
    return fig


def money_html(R):
    m6 = {c: R["rr"][c][11] for c in CH if (c != "ads" or R["sc"] == "ads") and R["rr"][c][11] > 0}
    rev, cost = R["rev6"], R["cost6"]
    mx = max(rev, cost, 1)
    chips = "".join(f"<span class='cac' style='background:{CH[c]['color']}'>{CH[c]['short']} {inr(R['cac'][c])}</span>" for c in m6)
    ok = rev >= cost
    return f"""<div class='sec'>Does month 6 pay for itself?</div>
<div class='secsub'>Policies sold in month 6: their first-year revenue against what it cost to win them</div>
<div class='money'><div class='mrow'><span>Year-1 revenue</span><div class='mbar' style='width:{rev / mx * 100:.0f}%;background:linear-gradient(90deg,{TEAL},#5FD0C8)'></div><b>{inr(rev)}</b></div>
<div class='mrow'><span>Cost to win them</span><div class='mbar' style='width:{cost / mx * 100:.0f}%;background:{CORAL if not ok else '#9FB3C8'}'></div><b>{inr(cost)}</b></div></div>
<div class='cacs'>{chips}</div>
<div class='secsub' style='margin-top:8px'>Cost per policy = (lead + advisor time) ÷ buy rate. {'Revenue covers cost, so the channels can keep running after the budget.' if ok else 'Cost is higher than revenue, so each month of growth digs a deeper hole.'}</div>"""


def checks(R):
    rows = [
        ("+1,500 by month 6", R["total"][11] >= 1499 or (R["total"][15] >= 1499 and "late"), f"{R['total'][11]:,.0f}" + (" now · 1,500 by M8" if R["total"][11] < 1499 <= R["total"][15] else "")),
        ("Within ₹2 crore", R["spent6"] <= BUDGET, inr(R["spent6"])),
        ("Advisors never short", max(R["gap"][:12]) == 0, "always covered" if max(R["gap"][:12]) == 0 else f"short by {max(R['gap'][:12])}"),
        ("App partners tested first", R["untested_apps"] <= 1, "one at a time" if R["untested_apps"] <= 1 else f"{R['untested_apps']} untested apps"),
        ("No loss-making ads", R["ads_cons"] <= 650, ("₹8 lakh test only" if R["ads_cons"] > 0 else "no ads at scale") if R["ads_cons"] <= 650 else f"{num(R['ads_cons'])} ad calls"),
    ]
    return "<div class='checks'>" + "".join(
        f"<div class='ck'><div class='t'>{t}</div><div class='s' style='--c:{(AMBER if ok == 'late' else GREEN) if ok else RED};color:{(AMBER if ok == 'late' else GREEN) if ok else RED}'>{v}</div></div>"
        for t, ok, v in rows) + "</div>"


def verdict(R):
    sc = R["sc"]
    m6, m8 = R["total"][11], R["total"][15]
    if sc == "force":
        col, badge = "linear-gradient(120deg,#8A2D28,#C8413B)", "RISKY"
        big = f"+1,500 by month 6 for about {inr(R['spent6'])}. The money works. The timing does not."
        sm = "Three partners go live together before any gate result, and two of them are fintech apps with the highest spam risk."
    elif sc == "ads":
        col, badge = "linear-gradient(120deg,#8A2D28,#C8413B)", "OVER BUDGET"
        loss = R["cac"]["ads"] - value5("ads")
        big = f"+1,500 by month 6, but the bill is {inr(R['spent6'])}."
        sm = f"Each ad policy costs {inr(R['cac']['ads'])} and earns about {inr(value5('ads'))} in 5 years, a loss of about {inr(loss)} on every sale."
    else:
        ok = R["spent6"] <= BUDGET and max(R["gap"][:12]) == 0
        col = "linear-gradient(120deg,#0E6E71,#17999B)" if ok else "linear-gradient(120deg,#8A5A10,#E2A33B)"
        badge = "OUR PLAN" if sc == "plan" else ("HOLDS" if ok else "STRAINED")
        big = f"+{m6:,.0f} by month 6 and +{m8:,.0f} by month 8, for {inr(R['spent6'])}."
        sm = (f"New policies in month 6 earn {inr(R['rev6'])} of year-1 revenue against {inr(R['cost6'])} to win them, "
              f"so growth keeps paying for itself after the budget.")
        if max(R["gap"][:12]) > 0:
            sm = f"Calls go unanswered in some weeks, up to {max(R['gap'][:12])} advisors short. Hire earlier or slow the partners."
    return f"<div class='verdict' style='background:{col}'><div class='badge'>{badge}</div><div><div class='big'>{big}</div><div class='sm'>{sm}</div></div></div>"


# ---------------------------------------------------------------- page
html("""
<div class='topbar'><div class='brand'><div class='logo'>d</div><div><h1>Ditto Growth Desk</h1>
<small>₹2 crore · 6 months · every new policy goes through an advisor call</small></div></div>
<div class='chips'><span class='chip'>Target +1,500 a month</span><span class='chip'>No spam, ever</span>
<span class='chip live'><span class='dot'></span>Team ARTHA plan</span></div></div>
""")

tab1, tab2, tab3 = st.tabs(["Run the 6 months", "Gate room", "Customer view"])

# ================================================================ TAB 1
with tab1:
    c1, c2 = st.columns([3.1, 1])
    with c1:
        sc_name = st.segmented_control(
            "Scenario", ["Our plan", "Force +1,500: three partners at once", "Force +1,500: fill with ads", "Stress test"],
            default="Our plan", key="scn", label_visibility="collapsed")
    sc_name = sc_name or "Our plan"
    sc = {"Our plan": "plan", "Force +1,500: three partners at once": "force",
          "Force +1,500: fill with ads": "ads", "Stress test": "custom"}[sc_name]
    k = dict(c_ex=.35, c_par=.25, c_ads=.15, sal=54000, share=600 / 12500 / .35, pcap=300, launch=10, auto=False)
    if sc == "custom":
        with st.container(border=True):
            s1, s2, s3, s4 = st.columns(4)
            k["c_ex"] = s1.slider("Existing buy rate", 20, 50, 35, format="%d%%") / 100
            k["c_par"] = s2.slider("Partner buy rate", 12, 35, 25, format="%d%%") / 100
            k["share"] = s3.slider("Existing-customer reviews a month", 714, 3014, 1714, step=100) / 12500
            k["sal"] = s4.slider("Advisor cost a month (₹)", 40000, 75000, 54000, step=1000)
            s5, s6, s7, s8 = st.columns(4)
            k["launch"] = s5.slider("Weeks to launch a partner", 6, 16, 10)
            k["pcap"] = s6.slider("Partner policies a month at full speed", 150, 500, 300, step=25)
            k["c_ads"] = s7.slider("Ads buy rate in the test", 8, 35, 15, format="%d%%") / 100
            with s8:
                st.write("")
                k["auto"] = st.toggle("Hire to match demand", value=False)
    R = simulate(sc, k)
    with c2:
        play = st.button("▶  Play the 6 months", key="play")

    top = st.empty()
    a, b = st.columns([1.05, 1])
    with a:
        with st.container(border=True):
            ph_floor = st.empty()
        with st.container(border=True):
            ph_lanes = st.empty()
        with st.container(border=True):
            html(money_html(R))
    with b:
        with st.container(border=True):
            st.markdown("<div class='sec'>Extra policies a month, end of each month</div>", unsafe_allow_html=True)
            ph_chart = st.empty()
        with st.container(border=True):
            ph_feed = st.empty()
    ph_ver = st.empty()

    def draw(p, key):
        with top:
            html(kpi_html(R, p))
        with ph_floor:
            html(floor_html(R, p))
        with ph_lanes:
            html(lanes_html(R, p))
        ph_chart.plotly_chart(chart(R, p), use_container_width=True, config={"displayModeBar": False}, key=key)
        with ph_feed:
            html(feed_html(R, p))

    if play:
        for p in range(P):
            draw(p, f"ch_{sc}_{p}_play")
            time.sleep(0.55)
    else:
        draw(P - 1, f"ch_{sc}_static")
    with ph_ver.container():
        html(verdict(R) + checks(R))

# ================================================================ TAB 2
def gauge(val, lo, hi, title):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=val, number=dict(suffix="%", font=dict(family="Montserrat", size=40, color=NAVY)),
        title=dict(text=title, font=dict(size=13, color=MUTED)),
        gauge=dict(axis=dict(range=[0, 40], tickwidth=1, tickcolor=MUTED, ticksuffix="%"),
                   bar=dict(color=NAVY, thickness=0.28), bgcolor="#fff", borderwidth=0,
                   steps=[dict(range=[0, lo], color="#F6C9C5"), dict(range=[lo, hi], color="#F8E2B4"),
                          dict(range=[hi, 40], color="#BFE6D3")],
                   threshold=dict(line=dict(color=NAVY, width=3), thickness=.85, value=val))))
    fig.update_layout(height=230, margin=dict(l=25, r=25, t=40, b=5), paper_bgcolor="#fff")
    return fig


def payback_curve(conv, lead, keep, ret, label_, color):
    cac = (lead + 600) / conv
    ys, cum = [], -cac
    for mth in range(0, 61):
        if mth > 0:
            yr = (mth - 1) // 12
            cum += (4000 * keep / 12) if yr == 0 else (1500 * keep * ret ** yr / 12)
        ys.append(cum)
    pb = next((m for m, y in enumerate(ys) if y >= -1), None)
    return go.Scatter(x=list(range(61)), y=ys, mode="lines", name=label_, line=dict(color=color, width=3)), pb, cac


with tab2:
    st.markdown("<div class='sec' style='font-size:1.15rem'>The CEO types in real results. The rules decide.</div>"
                "<div class='secsub'>The ₹42 lakh held back moves only when a channel passes its check.</div>",
                unsafe_allow_html=True)
    g1, g2 = st.columns(2)
    with g1:
        with st.container(border=True):
            st.markdown("<div class='sec'>Ads test · after 600 calls</div><div class='secsub'>Need-led copy and a 3-question check before booking</div>", unsafe_allow_html=True)
            i1, i2 = st.columns(2)
            a_calls = i1.number_input("Calls done", 50, 2000, 600, step=50)
            a_buy = i2.number_input("People who bought", 0, 2000, 141, step=1)
            ar = a_buy / a_calls * 100 if a_calls else 0
            st.plotly_chart(gauge(ar, 20, 26, "buy rate"), use_container_width=True, config={"displayModeBar": False})
            cac_a = 1300 / max(ar / 100, 1e-6)
            v5a = value5("ads")
            if ar >= 26:
                stc, stt, rel_a = GREEN, "SCALE UP", 20e5
            elif ar >= 20:
                stc, stt, rel_a = AMBER, "STAY SMALL · NEW COPY", 0
            else:
                stc, stt, rel_a = RED, "STOP ADS", 0
            html(f"""<div class='facts'><div class='fact'><b>{inr(cac_a)}</b><span>cost per policy</span></div>
<div class='fact'><b>{v5a / cac_a:.2f}x</b><span>5-year value ÷ cost</span></div>
<div class='fact'><b>₹{a_calls * 1300 / 1e5:.1f} lakh</b><span>spent on the test</span></div></div>
<div style='text-align:center;margin-top:6px'><span class='stamp' style='--c:{stc}'>{stt}</span></div>""")
    with g2:
        with st.container(border=True):
            st.markdown("<div class='sec'>Fintech gate · week 17</div><div class='secsub'>About 4 weeks live, roughly 300 calls</div>", unsafe_allow_html=True)
            j1, j2 = st.columns(2)
            f_calls = j1.number_input("Calls done ", 50, 2000, 300, step=10)
            f_buy = j2.number_input("People who bought ", 0, 2000, 72, step=1)
            fr = f_buy / f_calls * 100 if f_calls else 0
            breach = st.multiselect("Rule breaks found", ["Push or SMS sent without Ditto's sign-off", "Price-led copy used",
                                                         "User data shared before booking", "Upheld spam complaint"],
                                    placeholder="None so far")
            st.plotly_chart(gauge(fr, 18, 22, "buy rate"), use_container_width=True, config={"displayModeBar": False})
            if breach:
                ftc, ftt, rel_f = RED, "PAUSE LISTING", 0
            elif fr >= 22:
                ftc, ftt, rel_f = GREEN, "MORE SLOTS · SIGN PARTNER 2", 22e5
            elif fr >= 18:
                ftc, ftt, rel_f = AMBER, "FIX PLACEMENT · RECHECK", 0
            else:
                ftc, ftt, rel_f = RED, "PAUSE LISTING", 0
            cac_f = 900 / max(fr / 100, 1e-6)
            html(f"""<div class='facts'><div class='fact'><b>{inr(cac_f)}</b><span>cost per policy</span></div>
<div class='fact'><b>{value5('fin') / cac_f:.2f}x</b><span>5-year value ÷ cost</span></div>
<div class='fact'><b>{len(breach)}</b><span>rule breaks</span></div></div>
<div style='text-align:center;margin-top:6px'><span class='stamp' style='--c:{ftc}'>{ftt}</span></div>""")
    h1, h2 = st.columns([1, 1.25])
    with h1:
        with st.container(border=True):
            held = 42e5 - rel_a - rel_f
            st.markdown("<div class='sec'>The ₹42 lakh held back</div>", unsafe_allow_html=True)
            segs = []
            if rel_a:
                segs.append((rel_a, CORAL, "Ads scale-up ₹20 lakh"))
            if rel_f:
                segs.append((rel_f, VIOLET, "Partner 2 hires ₹22 lakh"))
            if held:
                segs.append((held, "#9FB3C8", f"Still held {inr(held)}"))
            html("<div class='pot'>" + "".join(f"<div style='width:{v / 42e5 * 100:.1f}%;background:{c}'>{t}</div>" for v, c, t in segs) + "</div>")
            msg = ("Nothing moves yet. Money unspent is fine: it was never promised to a channel."
                   if not (rel_a or rel_f) else
                   "Released money buys advisor hours first, because every channel sells through a call.")
            st.markdown(f"<div class='secsub' style='margin-top:6px'>{msg}</div>", unsafe_allow_html=True)
            html(f"""<div class='facts'><div class='fact'><b>₹1.58 crore</b><span>committed on day 1</span></div>
<div class='fact'><b>{inr(rel_a + rel_f) if (rel_a or rel_f) else '₹0'}</b><span>released now</span></div>
<div class='fact'><b>{inr(held)}</b><span>still held</span></div></div>
<table class='rtab'><tr><td>Ads at 26% or more</td><td class='r' style='color:{GREEN}'>Scale, up to ₹20 lakh</td></tr>
<tr><td>Ads at 20% to 26%</td><td class='r' style='color:{AMBER}'>Stay small, change copy once</td></tr>
<tr><td>Ads under 20%</td><td class='r' style='color:{RED}'>Stop ads</td></tr>
<tr><td>Fintech at 22%+, no breach</td><td class='r' style='color:{GREEN}'>More slots, sign partner 2</td></tr>
<tr><td>Fintech at 18% to 22%</td><td class='r' style='color:{AMBER}'>Fix placement, recheck</td></tr>
<tr><td>Fintech under 18% or any breach</td><td class='r' style='color:{RED}'>Pause the listing</td></tr></table>""")
    with h2:
        with st.container(border=True):
            st.markdown("<div class='sec'>When does one policy pay back?</div><div class='secsub'>Profit per policy over 5 years, after the cost to win it</div>", unsafe_allow_html=True)
            fig = go.Figure()
            tr1, pb1, _ = payback_curve(.35, 100, 1, .9, "Existing customer", TEAL)
            tr2, pb2, _ = payback_curve(max(fr / 100, .01), 300, .85, .75, f"Fintech at {fr:.0f}%", SKY)
            tr3, pb3, _ = payback_curve(max(ar / 100, .01), 700, 1, .7, f"Ads at {ar:.0f}%", CORAL)
            for t_ in (tr1, tr2, tr3):
                fig.add_trace(t_)
            fig.add_hline(y=0, line_color=NAVY, line_width=1)
            for pb, col in ((pb1, TEAL), (pb2, SKY), (pb3, CORAL)):
                if pb is not None:
                    fig.add_vline(x=pb, line_dash="dot", line_color=col)
            fig.update_layout(height=270, margin=dict(l=10, r=10, t=6, b=10), plot_bgcolor="#fff", paper_bgcolor="#fff",
                              legend=dict(orientation="h", y=1.12, x=0, font=dict(size=11)),
                              xaxis=dict(title="months after the sale", gridcolor="#F1F4F8", dtick=12),
                              yaxis=dict(title="₹ per policy", gridcolor="#F1F4F8", tickformat=","),
                              font=dict(family="Open Sans", color=INK))
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            pbt = lambda x: f"{x} months" if x is not None else "not in 5 years"
            st.markdown(f"<div class='secsub'>Pays back in: existing {pbt(pb1)} · fintech {pbt(pb2)} · ads {pbt(pb3)}</div>", unsafe_allow_html=True)

# ================================================================ TAB 3
PEOPLE = {
    "Meera, 34 · Ditto customer, renewing": dict(src="Ditto renewal reminder", cover=5, fam=3, parents=False, term=False, group=False, deps=2),
    "Arjun, 29 · staff at the partner employer": dict(src="Employer HR portal", cover=0, fam=2, parents=True, term=False, group=True, deps=1),
    "Kabir, 41 · fintech app user": dict(src="Fintech app", cover=15, fam=4, parents=True, term=True, group=False, deps=3),
}

with tab3:
    if "cv_state" not in st.session_state:
        st.session_state.cv_state = "card"
    l, m, r = st.columns([1, 1.05, 1.25])
    with l:
        with st.container(border=True):
            st.markdown("<div class='sec'>Pick a customer</div>", unsafe_allow_html=True)
            who = st.selectbox("Customer", list(PEOPLE), label_visibility="collapsed")
            d = PEOPLE[who]
            if st.session_state.get("cv_who") != who:
                st.session_state.cv_who = who
                st.session_state.cv_state = "card"
            src = d["src"]
            cover = st.slider("Own health cover (₹ lakh)", 0, 50, d["cover"])
            fam = st.slider("People on the plan", 1, 6, d["fam"])
            parents = st.toggle("Parents already insured", value=d["parents"])
            term = st.toggle("Has a term plan", value=d["term"])
            group = st.toggle("Relies on employer group cover", value=d["group"])
            deps = st.slider("People who depend on their income", 0, 5, d["deps"])
            html("<div class='secsub' style='margin-top:8px'>Every call starts with the customer pressing a button.</div>")

    gaps = []
    if group and cover == 0:
        gaps.append(("Personal base policy", "Group cover ends the day the job ends, and it is often small.", BLUE))
    if fam >= 2 and 0 < cover < 10:
        gaps.append((f"Top-up above ₹{cover} lakh", f"₹{cover} lakh for {fam} people can run out in one hospital stay.", TEAL))
    elif fam >= 2 and cover == 0 and not group:
        gaps.append(("Family health policy", "No health cover at all for the family.", TEAL))
    if not parents:
        gaps.append(("Parents' own policy", "Parents are not insured. Their cover needs to be separate.", VIOLET))
    if deps > 0 and not term:
        gaps.append(("Term plan", f"{deps} {'person depends' if deps == 1 else 'people depend'} on this income and there is no life cover.", NAVY))

    with m:
        state = st.session_state.cv_state
        if src == "Ditto renewal reminder":
            body = f"""<div class='apphd'><div class='nm'>ditto</div><div class='bell'>🔔</div></div>
<div class='pcard'><div class='k'>Your health policy</div><div class='h'>Renews in 45 days</div>
<div class='prow'><span>Cover</span><b>₹{cover} lakh</b></div>
<div class='prow'><span>Family on plan</span><b>{fam} people</b></div>
<div class='prow'><span>Parents</span><b class='{"ok" if parents else "bad"}'>{"Covered" if parents else "None"}</b></div>
<div class='prow'><span>Life cover</span><b class='{"ok" if term else "bad"}'>{"Term plan" if term else "None"}</b></div>
<div style='font-size:.82rem;margin-top:8px;color:#12263F'>Is this still enough? A free 30-minute review with an advisor.</div>
<div class='pbtn'>Book a review</div><div class='pbtn o'>Not now</div></div>"""
        elif src == "Employer HR portal":
            body = """<div class='apphd'><div class='nm' style='font-size:1rem'>My Benefits</div><div class='bell'>👤</div></div>
<div class='portal'><div class='url'>hr.employer.in/benefits</div><div class='tiles'>
<div class='tile'>Health plan<span>You + spouse</span></div><div class='tile'>Dependants<span>Add or edit</span></div>
<div class='tile'>Payroll<span>Payslips</span></div><div class='tile'>Leave<span>12 days left</span></div></div>
<div class='ditto-tile'><div class='h'>Talk to an insurance advisor</div><div class='s'>Free, by Ditto. No calls unless you book.</div>
<div class='pbtn'>Book a slot</div></div></div>"""
        else:
            body = """<div class='apphd'><div class='nm' style='font-size:1rem'>Your money</div><div class='bell'>💳</div></div>
<div class='pcard'><div class='k'>Balance</div><div class='h'>₹48,210</div></div>
<div class='pcard'><div class='k'>Explore</div><div class='h' style='font-size:.9rem'>Insurance advice, by Ditto</div>
<div style='font-size:.8rem;color:#5B6B7F'>One fixed entry point. No push alerts about it.</div>
<div class='pbtn'>Book a free call</div></div>"""
        if state == "later":
            body += "<div class='toast'><b>Done.</b> No more reminders about this until your next renewal. No calls, no emails.</div>"
        elif state == "booked":
            body += "<div class='toast'><b>Booked for Saturday, 11:00 AM.</b> An advisor will call at that time only.</div>"
        html(f"<div class='phone'><div class='screen'><div class='notch'></div><div class='sbar'><span>9:41</span><span>●●● 5G</span></div>{body}</div></div>")
        _, b1, b2, _ = st.columns([.25, 1, 1, .25])
        with b1:
            if st.button("Book a review", key="bk"):
                st.session_state.cv_state = "booked"
                st.rerun()
        with b2:
            if st.button("Not now", key="nn"):
                st.session_state.cv_state = "later"
                st.rerun()

    with r:
        with st.container(border=True):
            partner = src != "Ditto renewal reminder"
            if st.session_state.cv_state == "later":
                st.markdown("<div class='sec'>Nothing happens</div><div class='secsub'>The customer said not now. Ditto asks again only at the next renewal.</div>", unsafe_allow_html=True)
                html(f"""<div class='facts'><div class='fact'><b>0</b><span>follow-up calls</span></div>
<div class='fact'><b>0</b><span>emails</span></div><div class='fact'><b>Logged</b><span>as an opt-out</span></div></div>
<div class='secsub'>Opt-outs are one of our seven month-6 metrics. If they rise for a group, the card is removed for that group.</div>""")
            elif st.session_state.cv_state != "booked":
                st.markdown("<div class='sec'>The advisor's screen</div><div class='secsub'>Appears only after the customer books. Press Book a review.</div>", unsafe_allow_html=True)
                html(f"""<div class='facts'><div class='fact'><b>{'Partner' if partner else 'Ditto'}</b><span>where the booking came from</span></div>
<div class='fact'><b>{'Senior' if partner else 'New'}</b><span>advisor who takes it</span></div>
<div class='fact'><b>{len(gaps)}</b><span>gaps found</span></div></div>""")
            else:
                st.markdown("<div class='sec'>The advisor's screen</div>", unsafe_allow_html=True)
                html(f"<div class='secsub'>Call taken by a {'senior advisor, 6+ months, since this customer may not know Ditto' if partner else 'newly trained advisor, since this customer already trusts Ditto'}.</div>")
                if gaps:
                    rows = "".join(f"<div class='gaprow'><div class='ic' style='background:{c}'>{i + 1}</div><div><div class='tt'>{t}</div><div class='dd'>{dd}</div></div></div>"
                                   for i, (t, dd, c) in enumerate(gaps))
                    html(rows)
                    keep = 0.85 if partner else 1.0
                    rev = len(gaps) * 4000 * keep
                    html(f"""<div class='facts' style='margin-top:10px'><div class='fact'><b>{len(gaps)}</b><span>policies if they agree</span></div>
<div class='fact'><b>{inr(rev)}</b><span>Ditto's year-1 revenue</span></div>
<div class='fact'><b>{'15%' if partner else '0%'}</b><span>shared with partner</span></div></div>""")
                else:
                    html(f"""<div class='gaprow'><div class='ic' style='background:{GREEN}'>✓</div><div><div class='tt'>Your cover is fine.</div>
<div class='dd'>No sale. This counts as a good call, because advisors are scored on reviews done and ratings.</div></div></div>""")
                html("""<div class='rules'><div class='rule'>Customer booked it</div><div class='rule'>No sales target</div>
<div class='rule'>Buys only if it fits</div><div class='rule'>30-day free-look tracked</div></div><div style='height:8px'></div>""")

html("<div class='foot'>Built by Team ARTHA · Sri Venkateswara College · Case figures from the QUANTICO brief</div>")

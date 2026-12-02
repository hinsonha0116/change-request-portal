"""Builds the pictures and the PDFs for User-Guide-Submitter.md and User-Guide-Change-Manager.md.

The pictures are HTML mock-ups of the Power Apps screens, laid out from the build
guide (positions, colours, labels) and the pending updates in DetailScreen-Fixes.md
(change-type help, "Other" program, software/hardware fields, ECAB). Microsoft Edge
renders each one to a PNG.

    python docs/user-guides/build.py              # all pictures
    python docs/user-guides/build.py cm-01-board  # just the pictures named
    python docs/user-guides/build.py --pdf        # pictures, then both PDFs (needs: pip install markdown)

Pictures for the Change Manager's guide start with "cm-". The submitter's guide uses the rest,
and the CM guide reuses some of them.
"""
import html
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
MOCK = HERE / "mockups"
IMG = HERE / "img"
EDGE_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

NAVY = "#1E3A6B"
TAG = "#C026D3"
STAGES = [  # name, short, colour, routes
    ("Requested", "Requested", "#6B7280", "SNE"),
    ("Technical Review Board", "TRB", "#0D9488", "N"),
    ("Emergency CAB", "ECAB", "#DC2626", "E"),
    ("Change Advisory Board", "CAB", "#2563EB", "N"),
    ("Change Authority", "Authority", "#7C3AED", "N"),
    ("Implementation", "Implementation", "#D97706", "SNE"),
    ("PIR", "PIR", "#0891B2", "NE"),
    ("Close", "Close", "#16A34A", "SNE"),
]
PRIORITY = {"Critical": "#DC2626", "High": "#EA580C", "Moderate": "#CA8A04", "Low": "#6B7280"}

CSS = """
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Segoe UI', Arial, sans-serif; font-size: 13px; color: #1F2937; background: #fff; overflow: hidden; }
.screen { position: relative; width: 1366px; height: 768px; overflow: hidden; background: #fff; }
.banner { position: absolute; left: 0; top: 0; right: 0; height: 60px; background: NAVY; }
.banner .title { position: absolute; left: 140px; top: 10px; height: 40px; line-height: 40px; color: #fff; font-size: 22px; font-weight: 700; white-space: nowrap; }
.btn { position: absolute; height: 36px; line-height: 34px; text-align: center; border-radius: 4px; font-size: 14px; white-space: nowrap; border: 1px solid NAVY; }
.btn.white { background: #fff; color: NAVY; }
.btn.navy { background: NAVY; color: #fff; border-color: #fff; }
.btn.solid { background: NAVY; color: #fff; }
.btn.bold { font-weight: 700; }
.badge { position: absolute; width: 28px; height: 28px; border-radius: 50%; background: TAG; color: #fff; font-weight: 700;
         font-size: 15px; line-height: 28px; text-align: center; box-shadow: 0 1px 3px rgba(0,0,0,.35); z-index: 50; border: 2px solid #fff; }
.ib { display: inline-block; width: 22px; height: 22px; border-radius: 50%; background: TAG; color: #fff; font-weight: 700;
      font-size: 12.5px; line-height: 22px; text-align: center; margin-left: 8px; vertical-align: 1px; }
.hl { outline: 3px solid TAG; outline-offset: 3px; }
.rel { position: relative; }

/* form */
.form { position: absolute; left: 20px; top: 76px; width: 1326px; }
.grid { display: grid; grid-template-columns: repeat(3, 1fr); column-gap: 28px; row-gap: 6px; }
.card { position: relative; padding: 4px 0 6px; }
.card.full { grid-column: 1 / span 3; }
.lbl { font-size: 13px; font-weight: 600; height: 20px; line-height: 20px; color: #1F2937; white-space: nowrap; }
.lbl .star { color: #C00000; margin-right: 4px; }
.ctl { position: relative; height: 32px; border: 1px solid #A6A6A6; border-radius: 3px; background: #fff; padding: 0 10px; line-height: 30px; font-size: 13px; white-space: nowrap; overflow: hidden; }
.ctl.hint { color: #8A8A8A; }
.ctl.multi { white-space: normal; line-height: 18px; padding-top: 6px; }
.ctl.disabled { background: #F3F4F6; color: #9CA3AF; border-color: #D1D5DB; }
.ctl.view { border-color: transparent; background: transparent; padding-left: 0; color: #374151; }
.dd .chev { position: absolute; right: 0; top: 0; width: 30px; height: 30px; background: #3860B2; color: #fff; text-align: center; font-size: 12px; line-height: 30px; }
.date { display: flex; gap: 6px; }
.date .ctl { flex: none; }
.cal { position: absolute; right: 8px; top: 0; color: #3860B2; font-size: 14px; }
.chip { display: inline-block; background: #E5E7EB; border-radius: 12px; padding: 0 10px; height: 22px; line-height: 22px; margin-top: 4px; font-size: 12.5px; }
.help { font-size: 11.5px; color: #6B7280; margin-top: 3px; height: 16px; }
.toggle { display: flex; align-items: center; gap: 10px; height: 32px; }
.toggle .pill { width: 46px; height: 22px; border-radius: 11px; position: relative; }
.toggle .pill i { position: absolute; top: 3px; width: 16px; height: 16px; border-radius: 50%; background: #fff; }
.attach { height: 110px; border: 1px solid #A6A6A6; border-radius: 3px; padding: 6px 10px; }
.attach .file { display: flex; justify-content: space-between; height: 28px; line-height: 28px; border-bottom: 1px solid #F0F0F0; }
.attach .add { color: #3860B2; margin-top: 6px; }
.tip { position: absolute; z-index: 40; background: #fff; border: 1px solid #9CA3AF; box-shadow: 0 2px 8px rgba(0,0,0,.25);
       padding: 6px 9px; font-size: 12px; line-height: 17px; color: #111827; width: 470px; }

/* notify */
.notify { position: absolute; left: 0; top: 0; right: 0; height: 44px; z-index: 30; color: #fff; font-size: 14px; line-height: 44px; padding-left: 52px; }
.notify.err { background: #A80000; }
.notify.ok { background: #107C10; }
.notify.warn { background: #FFF4CE; color: #1F2937; }
.notify.warn .ic { border-color: #1F2937; }
.btog { position: absolute; top: 15px; height: 40px; display: flex; align-items: center; gap: 10px; font-size: 13px; }
.btog .pill { width: 44px; height: 22px; border-radius: 11px; background: #C8C8C8; position: relative; }
.btog .pill i { position: absolute; top: 3px; left: 3px; width: 16px; height: 16px; border-radius: 50%; background: #fff; }
.notify .ic { position: absolute; left: 18px; top: 12px; width: 20px; height: 20px; border: 2px solid #fff; border-radius: 50%; line-height: 16px; text-align: center; font-size: 12px; font-weight: 700; }
.notify .x { position: absolute; right: 22px; top: 0; font-size: 18px; }

/* board */
.bhead { position: absolute; left: 0; top: 0; right: 0; height: 80px; }
.app-title { position: absolute; left: 20px; top: 15px; height: 40px; line-height: 40px; font-size: 20px; font-weight: 700; }
.search { position: absolute; top: 15px; height: 40px; border: 1px solid #A6A6A6; border-radius: 3px; padding: 0 10px; line-height: 38px; color: #8A8A8A; }
.bdd { position: absolute; top: 15px; height: 40px; border: 1px solid #A6A6A6; border-radius: 3px; padding: 0 10px; line-height: 38px; font-size: 12px; }
.bdd .chev { position: absolute; right: 0; top: 0; width: 30px; height: 38px; background: #3860B2; color: #fff; text-align: center; line-height: 38px; font-size: 11px; }
.cols { position: absolute; left: 0; top: 80px; right: 0; bottom: 0; display: flex; gap: 9px; padding: 4px; }
.col { flex: 1; background: rgba(0,0,0,.05); position: relative; min-width: 0; }
.col .h { height: 44px; line-height: 44px; color: #fff; font-weight: 600; font-size: 12px; padding-left: 10px; white-space: nowrap; overflow: hidden; }
.bcard { position: relative; background: #fff; border: 1px solid rgba(0,0,0,.15); margin: 8px 4px 0; height: 116px; padding: 4px 6px 0 12px; }
.bcard .stripe { position: absolute; left: 0; top: 0; bottom: 0; width: 5px; }
.bcard .id { font-size: 11px; font-weight: 600; color: rgba(0,0,0,.55); height: 18px; white-space: nowrap; overflow: hidden; }
.bcard .t { font-size: 13px; font-weight: 600; height: 36px; line-height: 17px; overflow: hidden; }
.bcard .m { font-size: 11px; height: 18px; white-space: nowrap; overflow: hidden; }
.bcard .o { font-size: 11px; height: 18px; color: rgba(0,0,0,.55); white-space: nowrap; overflow: hidden; }

/* detail */
.prog { position: absolute; left: 20px; top: 66px; width: 1326px; height: 70px; display: flex; }
.step { flex: 1; text-align: center; }
.step .c { width: 28px; height: 28px; border-radius: 50%; margin: 4px auto 0; color: #fff; font-weight: 700; font-size: 12px; line-height: 28px; }
.step .n { font-size: 12px; margin-top: 6px; }
.dform { position: absolute; left: 20px; top: 146px; width: 880px; height: 532px; overflow: hidden; }
.dform .grid { column-gap: 20px; row-gap: 2px; }
.dform .lbl { font-size: 12px; }
.dform .ctl { height: 30px; line-height: 28px; font-size: 12.5px; }
.dform .ctl.view { height: 24px; line-height: 22px; }
.dform .dd .chev { height: 28px; line-height: 28px; }
.sect { grid-column: 1 / span 3; font-weight: 700; color: NAVY; border-bottom: 1px solid #D1D5DB; margin-top: 8px; padding-bottom: 2px; font-size: 12.5px; }
.tabs { position: absolute; left: 920px; top: 146px; width: 426px; height: 30px; display: flex; }
.tab { width: 71px; text-align: center; line-height: 28px; font-size: 12px; border-bottom: 2px solid #E5E7EB; color: #4B5563; }
.tab.on { border-bottom-color: NAVY; color: NAVY; background: #E6EEF9; }
.tab.b { font-weight: 700; }
.note { position: absolute; left: 920px; top: 180px; width: 426px; height: 190px; border: 1px solid #A6A6A6; border-radius: 3px; padding: 8px 10px; font-size: 12.5px; line-height: 18px; }
.note.ro { background: #F9FAFB; border-color: #E5E7EB; }
.hist-h { position: absolute; left: 920px; top: 382px; font-weight: 700; font-size: 13px; }
.hist { position: absolute; left: 920px; top: 406px; width: 426px; height: 272px; overflow: hidden; }
.hrow { border-bottom: 1px solid #E5E7EB; padding: 5px 2px; font-size: 12px; line-height: 16px; }
.hrow b { color: #111827; }
.hrow .w { color: #6B7280; font-size: 11px; }
.abar { position: absolute; left: 0; bottom: 0; width: 1366px; height: 80px; background: rgba(0,0,0,.05); }
.abtn { position: absolute; top: 22px; height: 40px; line-height: 38px; text-align: center; border-radius: 4px; font-size: 13px; border: 1px solid NAVY; background: #fff; color: NAVY; }
.cmt { position: absolute; top: 22px; height: 40px; border: 1px solid #A6A6A6; border-radius: 3px; background: #fff; padding: 0 10px; line-height: 38px; color: #8A8A8A; }

/* schedule */
.wk { position: absolute; left: 20px; top: 72px; width: 924px; display: flex; }
.wk div { flex: 1; text-align: center; font-size: 12px; font-weight: 600; color: #4B5563; height: 28px; line-height: 28px; }
.month { position: absolute; left: 20px; top: 100px; width: 924px; height: 652px; display: grid; grid-template-columns: repeat(7, 1fr); grid-auto-rows: 1fr; }
.day { border: 1px solid rgba(0,0,0,.12); margin: -1px 0 0 -1px; position: relative; padding: 24px 4px 0; overflow: hidden; }
.day.out { background: #F5F5F5; }
.day.sel { background: #E6EEF9; }
.day .dn { position: absolute; left: 4px; top: 3px; width: 26px; height: 20px; line-height: 20px; text-align: center; font-size: 12px; border-radius: 3px; }
.day.out .dn { color: #9CA3AF; }
.day .dn.today { background: NAVY; color: #fff; }
.cchip { height: 18px; line-height: 16px; font-size: 10.5px; color: #fff; padding: 0 4px; margin-bottom: 3px; white-space: nowrap; overflow: hidden; border: 2px solid transparent; }
.cchip.clash { border-color: #FF0000; }
.dp-title { position: absolute; left: 964px; top: 72px; font-size: 15px; font-weight: 700; }
.dp { position: absolute; left: 964px; top: 104px; width: 382px; }
.drow { border: 1px solid #E5E7EB; border-left: 5px solid; padding: 6px 8px; margin-bottom: 6px; font-size: 12px; line-height: 17px; }
.drow .warn { color: #B91C1C; font-weight: 600; }
.legend { position: absolute; left: 964px; top: 716px; width: 382px; font-size: 11px; color: rgba(0,0,0,.55); }

/* email */
.mail { position: absolute; inset: 0; background: #F3F4F6; }
.mail .win { position: absolute; left: 40px; top: 24px; right: 40px; bottom: 24px; background: #fff; border: 1px solid #D1D5DB; box-shadow: 0 2px 10px rgba(0,0,0,.12); padding: 26px 34px; }
.mail .subj { font-size: 21px; font-weight: 600; margin-bottom: 14px; }
.mail .from { display: flex; gap: 12px; align-items: center; border-bottom: 1px solid #E5E7EB; padding-bottom: 14px; margin-bottom: 18px; }
.mail .av { width: 40px; height: 40px; border-radius: 50%; background: NAVY; color: #fff; text-align: center; line-height: 40px; font-weight: 700; }
.mail table td { padding: 6px; font-size: 14px; vertical-align: top; }
.mail a { color: #0F6CBD; }
""".replace("NAVY", NAVY).replace("TAG", TAG)


def esc(s):
    return html.escape(str(s))


def badge(n, left, top):
    return f'<span class="badge" style="left:{left}px;top:{top}px">{n}</span>' if n else ""


def page(body, width=1366, height=768):
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}"
            f"html,body{{width:{width}px;height:{height}px}}</style></head><body>{body}</body></html>")


# ---------------------------------------------------------------- form controls
def lbl(text, required=False, n=None):
    star = '<span class="star">*</span>' if required else ""
    ib = f'<span class="ib">{n}</span>' if n else ""
    return f'<div class="lbl">{star}{esc(text)}{ib}</div>'


def ti(value="", hint="", cls="", height=None):
    style = f' style="height:{height}px"' if height else ""
    if value:
        return f'<div class="ctl {cls}"{style}>{value}</div>'
    return f'<div class="ctl hint {cls}"{style}>{esc(hint)}</div>'


def dd(value=""):
    return f'<div class="ctl dd">{esc(value)}<span class="chev">&#9660;</span></div>'


def picker(name):
    return f'<div class="ctl"><span class="chip">{esc(name)} &nbsp;&#10005;</span><span class="cal">&#128269;</span></div>'


def date(d="", hh="00", mm="00"):
    dv = f'<div class="ctl" style="width:200px">{esc(d)}<span class="cal">&#128197;</span></div>' if d else \
        '<div class="ctl hint" style="width:200px">&nbsp;<span class="cal">&#128197;</span></div>'
    return (f'<div class="date">{dv}<div class="ctl dd" style="width:74px">{hh}<span class="chev">&#9660;</span></div>'
            f'<div class="ctl dd" style="width:74px">{mm}<span class="chev">&#9660;</span></div></div>')


def toggle(on):
    bg = "#3860B2" if on else "#C8C8C8"
    pos = "left:27px" if on else "left:3px"
    return f'<div class="toggle"><div class="pill" style="background:{bg}"><i style="{pos}"></i></div>{"Yes" if on else "No"}</div>'


def card(label, control, required=False, full=False, n=None, extra="", hl=False):
    cls = "card full" if full else "card"
    inner = f'<div class="{"hl" if hl else ""}">{lbl(label, required, n)}{control}</div>'
    return f'<div class="{cls}">{inner}{extra}</div>'


def attach(files):
    rows = "".join(f'<div class="file"><span>&#128206; {esc(f)}</span><span>&#10005;</span></div>' for f in files)
    return f'<div class="attach">{rows}<div class="add">&#128206; Attach file</div></div>'


# ---------------------------------------------------------------- the New Request screen
def new_banner(n_back=None, n_tpl=None, n_submit=None, hl_tpl=False, hl_submit=False):
    return (f'<div class="banner">'
            f'<div class="btn white" style="left:16px;top:12px;width:110px">&#8592; Board</div>{badge(n_back, 112, 2)}'
            f'<div class="title">New change request</div>'
            f'<div class="btn navy {"hl" if hl_tpl else ""}" style="left:946px;top:12px;width:250px">Download Rollback Plan template</div>{badge(n_tpl, 1182, 0)}'
            f'<div class="btn white bold {"hl" if hl_submit else ""}" style="left:1206px;top:12px;width:140px">Submit request</div>{badge(n_submit, 1332, 0)}'
            f'</div>')


def new_form_cards(category="Software", calls=None, program="VDI", outage=True, filled=True):
    c = calls or {}
    f = filled
    cards = [
        card("A6 program", dd(program if f else ""), True, n=c.get("program")),
        card("Requested by", picker("Keegan Bowman"), True, n=c.get("requested")),
        card("DSN", ti("314-480-1234" if f else "", ""), True, n=c.get("dsn")),
        card("Requester email", ti("keegan.bowman.ctr@us.af.mil", cls="view"), n=c.get("email")),
        card("Title", ti("Upgrade VDI client to Horizon 2406" if f else ""), True, n=c.get("title")),
        card("Category", dd(category if f else ""), True, n=c.get("category")),
        card("Change type \u24d8", dd("Normal" if f else ""), True, n=c.get("type"),
             extra='<div class="help">Reviewed by TRB, CAB and Change Authority.</div>' if f else '<div class="help"></div>'),
        card("Priority", dd("3 - Moderate" if f else ""), True, n=c.get("priority")),
        card("Risk", dd("3 - Moderate" if f else ""), True),
        card("Impact", dd("2 - High" if f else ""), True),
        card("Planned start", date("Tue 15 Dec 2026", "18", "00") if f else date(), n=c.get("dates")),
        card("Planned end", date("Tue 15 Dec 2026", "22", "00") if f else date()),
        card("Outage expected?", toggle(outage and f), n=c.get("outage")),
        card("Outage duration", ti("2 hours", cls="") if (outage and f) else ti("", "e.g. 30 minutes", cls="disabled"), outage and f),
        card("Location", ti("Ramstein AB, Bldg 2105" if f else "", "Base and building, e.g. Ramstein AB, Bldg 400"), True, n=c.get("location")),
    ]
    if category == "Software":
        cards += [
            card("Software name", ti("VMware Horizon Client" if f else "", "e.g. Adobe Acrobat Pro"), True, n=c.get("details")),
            card("Current version", ti("2312" if f else "", "e.g. 23.1"), True),
            card("New version (if applicable)", ti("2406" if f else "", "e.g. 24.2")),
        ]
    elif category == "Hardware":
        cards += [
            card("Make", ti("Dell", "e.g. Dell"), True, n=c.get("details")),
            card("Model", ti("PowerEdge R750", "e.g. OptiPlex 7090"), True),
            card("Serial number(s)", ti("7FKX2M3<br>9QLD4N1", cls="multi", height=60), True),
            card("New serial number(s) (if replaced)", ti("", "One per line", cls="multi", height=60)),
        ]
    cards += [
        card("Affected systems", ti("VDI connection servers, 1,200 VDI desktops" if f else "", "e.g. VDI servers, Exchange"),
             category == "Network", full=True, n=c.get("affected")),
        card("Description", ti("Upgrade the Horizon Client on all VDI zero/thin clients from 2312 to 2406 to fix the "
                               "display-freeze issue and stay on a supported version. Pushed by SCCM in two waves." if f else "",
                               cls="multi", height=90), True, full=True, n=c.get("description")),
        card("Impact details", ti("Ramstein and Spangdahlem VDI users. Sessions drop during the push; users log back in." if f else "",
                                  "Who and what is affected, and how", cls="multi", height=90), full=True),
        card("Justification", ti("Version 2312 reaches end of support in January. Fixes vendor bug and closes IAVA 2026-A-0412." if f else "",
                                 "Why this change is needed", cls="multi", height=90), full=True),
        card("Rollback Plan (required) and other attachments",
             attach(["CR VDI client - Rollback Plan.pdf", "Horizon 2406 test results.xlsx"] if f else []),
             full=True, n=c.get("attach")),
    ]
    return "".join(cards)


def new_screen(scroll=0, notify="", tip=False, **kw):
    calls = kw.pop("calls", {})
    banner = new_banner(calls.get("back"), calls.get("tpl"), calls.get("submit"),
                        kw.pop("hl_tpl", False), kw.pop("hl_submit", False))
    tiphtml = ('<div class="tip" style="left:20px;top:300px">'
               '<b>Standard:</b> a routine, low-risk change that\'s pre-approved. It goes straight to Implementation.<br>'
               '<b>Normal:</b> most changes. Reviewed by the TRB, the CAB and the Change Authority before it\'s made.<br>'
               '<b>Emergency:</b> an urgent fix that can\'t wait for the normal schedule. Reviewed by the Emergency CAB (ECAB).</div>'
               ) if tip else ""
    return page(f'<div class="screen"><div class="form" style="top:{76 - scroll}px"><div class="grid">'
                f'{new_form_cards(calls=calls, **kw)}</div>{tiphtml}</div>{banner}{notify}</div>')


def notify(kind, text):
    ic = "&#10003;" if kind == "ok" else "!"
    return f'<div class="notify {kind}"><span class="ic">{ic}</span>{esc(text)}<span class="x">&#10005;</span></div>'


def strip(body, height, top_pad=12):
    """A cut-out of part of a screen."""
    return page(f'<div class="screen" style="height:{height}px"><div class="form" style="top:{top_pad}px">{body}</div></div>',
                1366, height)


# ---------------------------------------------------------------- the board
def bcard(cr, title, prio, cat, ctype, risk, impact, owner, prog, when, hl=False, complete=False):
    idtxt = esc(cr) + ('<span style="color:#16A34A">&nbsp; &#10004; Complete</span>' if complete else "")
    return (f'<div class="bcard {"hl" if hl else ""}"><div class="stripe" style="background:{PRIORITY[prio]}"></div>'
            f'<div class="id">{idtxt}</div><div class="t">{esc(title)}</div>'
            f'<div class="m">{prio} · {cat} · {ctype}</div><div class="m">Risk {risk} · Impact {impact}</div>'
            f'<div class="o">{esc(owner)} · {prog} · {when}</div></div>')


def board(cards_by_stage, calls=None, note="", hl_new=False, show_ecab=False, search_text="", toggle=False, col_badges=None):
    c = calls or {}
    stages = [s for s in STAGES if s[1] != "ECAB" or show_ecab]
    cols = ""
    for i, (name, short, colour, _) in enumerate(stages, 1):
        cards = cards_by_stage.get(short, [])
        label = {"Technical Review Board": "TRB", "Change Advisory Board": "CAB", "Emergency CAB": "ECAB"}.get(name, name)
        n = (col_badges or {}).get(short)
        cb = f'<span class="badge" style="right:6px;top:8px">{n}</span>' if n else ""
        cols += (f'<div class="col"><div class="h" style="background:{colour}">{i}. {label} ({len(cards)})</div>'
                 f'{"".join(cards)}{cb}</div>')
    search = (f'<span style="color:#1F2937">{esc(search_text)}</span>' if search_text else "Search title or CR…")
    head = (f'<div class="bhead"><div class="app-title">Change Request Portal</div>'
            f'<div class="search" style="left:310px;width:190px">{search}</div>{badge(c.get("search"), 486, 2)}'
            f'<div class="bdd" style="left:510px;width:130px">All categories<span class="chev">&#9660;</span></div>'
            f'<div class="bdd" style="left:650px;width:140px">All types<span class="chev">&#9660;</span></div>{badge(c.get("filters"), 776, 2)}'
            + (f'<div class="btog" style="left:800px;width:150px"><div class="pill"><i></i></div>All requests</div>{badge(c.get("toggle"), 920, 2)}' if toggle else "")
            + f'<div style="position:absolute;left:960px;top:20px;width:30px;height:30px;font-size:24px;line-height:30px;color:#374151;text-align:center">&#10227;</div>{badge(c.get("refresh"), 976, 2)}'
            f'<div class="btn white" style="left:1000px;top:15px;width:120px;height:40px;line-height:38px">Schedule</div>{badge(c.get("schedule"), 1106, 2)}'
            f'<div class="btn solid bold {"hl" if hl_new else ""}" style="left:1130px;top:13px;width:216px;height:44px;line-height:42px">+ Request a New Change</div>{badge(c.get("new"), 1332, 0)}'
            f'</div>')
    return page(f'<div class="screen">{head}<div class="cols">{cols}</div>{note}</div>')


# ---------------------------------------------------------------- the request (detail) screen
def progress(route, current, n=None):
    steps = [s for s in STAGES if route in s[3]]
    cur = [s[0] for s in steps].index(current)
    out = ""
    for i, (name, short, colour, _) in enumerate(steps):
        fill = "#16A34A" if i < cur else colour if i == cur else "rgba(0,0,0,.12)"
        fg = "#fff" if i <= cur else "rgba(0,0,0,.55)"
        nm = "Post Implementation Review" if name == "PIR" else name
        out += (f'<div class="step"><div class="c" style="background:{fill};color:{fg}">{i + 1}</div>'
                f'<div class="n" style="font-weight:{700 if i == cur else 400}">{nm}</div></div>')
    return f'<div class="prog">{out}{badge(n, -14, 0)}</div>'


def vrow(label, value):
    return f'<div class="card">{lbl(label)}<div class="ctl view">{value}</div></div>'


def detail(cr, title, route, stage, form_html, tabs, active_tab, editable_tab, note_text, history,
           buttons, calls=None, comment_hint="Comment for the history log", notify_html="", scroll=0, archive=False):
    c = calls or {}
    tabhtml = "".join(
        f'<div class="tab {"on" if t == active_tab else ""} {"b" if t == editable_tab else ""}">{t}</div>' for t in tabs)
    hist = "".join(f'<div class="hrow"><b>{esc(h[0])}</b><br>{h[1]}<br><span class="w">{esc(h[2])}</span></div>' for h in history)
    btns = ""
    for b in buttons:
        btns += f'<div class="abtn {b.get("cls", "")}" style="left:{b["x"]}px;width:{b["w"]}px;{b.get("style", "")}">{b["text"]}</div>'
        btns += badge(b.get("n"), b["x"] + b["w"] - 6, 6)
    body = (f'<div class="screen">'
            f'<div class="banner"><div class="btn white" style="left:16px;top:12px;width:110px">&#8592; Board</div>'
            f'<div class="title" style="max-width:{880 if archive else 1050}px;overflow:hidden">{esc(cr)} — {esc(title)}</div>'
            + (f'<div class="btn white {"hl" if c.get("hl_archive") else ""}" style="left:1046px;top:12px;width:150px">&#128193; Open archive</div>{badge(c.get("archive"), 1182, 0)}' if archive else "")
            + f'<div class="btn white {"hl" if c.get("hl_save") else ""}" style="left:1206px;top:12px;width:140px">Save changes</div>{badge(c.get("save"), 1332, 0)}</div>'
            f'{progress(route, stage, c.get("progress"))}'
            f'<div class="dform"><div class="grid" style="margin-top:-{scroll}px">{form_html}</div></div>{badge(c.get("form"), 872, 140)}'
            f'<div class="tabs">{tabhtml}</div>{badge(c.get("notes"), 1330, 146)}'
            f'<div class="note {"" if active_tab == editable_tab else "ro"}">{note_text}</div>'
            f'<div class="hist-h">History</div>{badge(c.get("history"), 990, 378)}<div class="hist">{hist}</div>'
            f'<div class="abar">{btns}<div class="cmt {"hl" if c.get("hl_comment") else ""}" style="left:494px;width:515px">{comment_hint}</div>'
            f'{badge(c.get("comment"), 480, 8)}</div>{notify_html}</div>')
    return page(body)


def details_requested():
    """Request fields while in Requested: editable for the requester."""
    return "".join([
        card("A6 program", dd("VDI"), True),
        card("Requested by", ti("Keegan Bowman", cls="view")),
        card("DSN", ti("314-480-1234"), True),
        card("Title", ti("Upgrade VDI client to Horizon 2406"), True),
        card("Category", dd("Software"), True),
        card("Change type", dd("Normal"), True),
        card("Priority", dd("3 - Moderate"), True),
        card("Risk", dd("3 - Moderate"), True),
        card("Impact", dd("2 - High"), True),
        card("Planned start", ti("15 Dec 2026 18:00")),
        card("Planned end", ti("15 Dec 2026 22:00")),
        card("Outage expected?", toggle(True)),
        card("Outage duration", ti("2 hours"), True),
        card("Location", ti("Ramstein AB, Bldg 2105"), True),
        card("Software name", ti("VMware Horizon Client"), True),
        card("Current version", ti("2312"), True),
        card("New version (if applicable)", ti("2406")),
        card("Affected systems", ti("VDI connection servers, 1,200 VDI desktops")),
        card("Attachments", '<div class="ctl" style="height:58px;line-height:22px;padding-top:4px">&#128206; CR VDI client - Rollback Plan.pdf<br>&#128206; Horizon 2406 test results.xlsx</div>', full=True),
    ])


def details_readonly(extra=""):
    rows = [
        ("A6 program", "VDI"), ("Requested by", "Keegan Bowman"), ("DSN", "314-480-1234"),
        ("Category", "Software"), ("Change type", "Normal"), ("Priority", "3 - Moderate"),
        ("Risk", "3 - Moderate"), ("Impact", "2 - High"), ("Outage expected?", "Yes · 2 hours"),
        ("Planned start", "15 Dec 2026 18:00"), ("Planned end", "15 Dec 2026 22:00"), ("Location", "Ramstein AB, Bldg 2105"),
        ("Software name", "VMware Horizon Client"), ("Current version", "2312"), ("New version", "2406"),
    ]
    out = "".join(vrow(a, b) for a, b in rows)
    out += '<div class="card full">' + lbl("Affected systems") + '<div class="ctl view">VDI connection servers, 1,200 VDI desktops</div></div>'
    out += extra
    return out


# ---------------------------------------------------------------- schedule
def schedule(n=None):
    # December 2026 starts on a Tuesday. Monday-first grid from 30 Nov.
    import datetime as dt
    start = dt.date(2026, 11, 30)
    chips = {
        dt.date(2026, 12, 3): [("CR-2026-009 SNCS", "#D97706", False)],
        dt.date(2026, 12, 8): [("CR-2026-011 VDI", "#7C3AED", False)],
        dt.date(2026, 12, 9): [("CR-2026-011 VDI", "#7C3AED", False)],
        dt.date(2026, 12, 15): [("CR-2026-012 VDI", "#2563EB", True), ("CR-2026-015 VDI", "#6B7280", True)],
        dt.date(2026, 12, 17): [("CR-2026-013 ACBN", "#0D9488", False)],
        dt.date(2026, 12, 22): [("CR-2026-014 UPNCS", "#2563EB", False)],
    }
    cells = ""
    for i in range(35):
        d = start + dt.timedelta(days=i)
        cls = "day" + (" out" if d.month != 12 else "") + (" sel" if d == dt.date(2026, 12, 15) else "")
        today = " today" if d == dt.date(2026, 12, 1) else ""
        ch = "".join(f'<div class="cchip {"clash" if cl else ""}" style="background:{col}">{t}</div>' for t, col, cl in chips.get(d, []))
        cells += f'<div class="{cls}"><div class="dn{today}">{d.day}</div>{ch}</div>'
    wk = "".join(f"<div>{w}</div>" for w in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    dp = (
        '<div class="drow" style="border-left-color:#2563EB"><b>CR-2026-012</b> · 17:00–21:00<br>VDI connection server patching<br>'
        'VDI · Ramstein AB, Bldg 2105 · Change Advisory Board<br><span class="warn">&#9888; Outage 1 hour · &#9888; Possible clash</span></div>'
        '<div class="drow" style="border-left-color:#6B7280"><b>CR-2026-015</b> · 18:00–22:00<br>Upgrade VDI client to Horizon 2406<br>'
        'VDI · Ramstein AB, Bldg 2105 · Requested<br><span class="warn">&#9888; Outage 2 hours · &#9888; Possible clash</span></div>')
    body = (f'<div class="screen"><div class="banner"><div class="btn white" style="left:16px;top:12px;width:110px">&#8592; Board</div>'
            f'<div class="title">Forward schedule of change</div>'
            f'<div class="btn white" style="left:760px;top:12px;width:44px;font-size:20px">&#8249;</div>'
            f'<div style="position:absolute;left:810px;top:10px;width:220px;height:40px;line-height:40px;text-align:center;color:#fff;font-size:18px;font-weight:700">December 2026</div>'
            f'<div class="btn white" style="left:1036px;top:12px;width:44px;font-size:20px">&#8250;</div>{badge(n and n[0], 1066, 0)}'
            f'<div class="btn white" style="left:1206px;top:12px;width:140px">Today</div></div>'
            f'<div class="wk">{wk}</div><div class="month">{cells}</div>'
            f'{badge(n and n[1], 300, 398)}'
            f'<div class="dp-title">Tuesday 15 December 2026</div>{badge(n and n[2], 1310, 70)}<div class="dp">{dp}</div>'
            f'<div class="legend">Chip colour = stage · red outline = possible clash (same location or A6 program, overlapping times)</div></div>')
    return page(body)


# ---------------------------------------------------------------- email
def email():
    body = ('<div class="screen"><div class="mail"><div class="win">'
            '<div class="subj">CR-2026-015 needs changes before TRB review: Upgrade VDI client to Horizon 2406</div>'
            '<div class="from"><div class="av">CM</div><div><b>Change Management</b><br><span style="color:#6B7280;font-size:12.5px">'
            'To: Keegan Bowman</span></div></div>'
            '<p style="font-size:14px"><b>CR-2026-015 — Upgrade VDI client to Horizon 2406</b> moved from <b>Technical Review Board</b> to <b>Requested</b>.</p>'
            '<table><tr><td><b>By</b></td><td>Dana Whitfield</td></tr>'
            '<tr><td><b>Comment</b></td><td>NEEDS CHANGES: Rollback Plan step 3 doesn\'t say how to restore the 2312 package. '
            'Add the SCCM package ID and who runs the rollback.</td></tr>'
            '<tr><td><b>Requested by</b></td><td>Keegan Bowman</td></tr>'
            '<tr><td><b>Category / type</b></td><td>Software / Normal</td></tr>'
            '<tr><td><b>Priority</b></td><td>3 - Moderate</td></tr>'
            '<tr><td><b>Location</b></td><td>Ramstein AB, Bldg 2105</td></tr></table>'
            '<p style="font-size:14px"><a href="#">Open CR-2026-015 in the Change Request Portal</a></p>'
            '</div></div></div>')
    return page(body, 1366, 560).replace('class="screen"', 'class="screen" style="height:560px"')


# ---------------------------------------------------------------- the pictures
def pictures():
    mine = {
        "Requested": [],
        "CAB": [bcard("CR-2026-012", "VDI connection server patching", "High", "Software", "Normal", "Moderate", "High",
                      "Keegan Bowman", "VDI", "24 Nov 2026")],
        "Close": [bcard("CR-2026-004", "Replace VDI gateway certificates", "Moderate", "Hardware", "Standard", "Moderate",
                        "Moderate", "Keegan Bowman", "VDI", "02 Nov 2026")],
    }
    new_card = bcard("CR-2026-015", "Upgrade VDI client to Horizon 2406", "Moderate", "Software", "Normal", "Moderate", "High",
                     "Keegan Bowman", "VDI", "01 Dec 2026", hl=True)
    yield "01-board", board(mine, calls={"search": 1, "filters": 2, "refresh": 3, "schedule": 4, "new": 5}), (1366, 768)

    yield "02-new-top", new_screen( calls={"tpl": 1, "program": 2, "requested": 3, "dsn": 4, "title": 5,
                                                     "category": 6, "type": 7, "priority": 8, "dates": 9, "outage": 10,
                                                     "location": 11, "details": 12}), (1366, 768)
    yield "03-new-bottom", new_screen(scroll=330, calls={"affected": 13, "description": 14, "attach": 15, "submit": 16},
                                      hl_submit=True), (1366, 768)

    hw = ('<div class="grid">' +
          card("Category", dd("Hardware"), True, n=1) + card("Change type \u24d8", dd("Normal"), True,
                                                              extra='<div class="help">Reviewed by TRB, CAB and Change Authority.</div>') +
          card("Priority", dd("2 - High"), True) +
          card("Make", ti("Dell"), True, n=2) + card("Model", ti("PowerEdge R750"), True) +
          card("Serial number(s)", ti("7FKX2M3<br>9QLD4N1", cls="multi", height=60), True) +
          card("New serial number(s) (if replaced)", ti("", "One per line", cls="multi", height=60), n=3) + "</div>")
    yield "04-hardware", strip(hw, 300, 14), (1366, 300)

    other = ('<div class="grid">' +
             card("A6 program", dd("Other") + '<div style="height:4px"></div>' + ti("SIPR Enclave B"), True, n=1) +
             card("Requested by", picker("Rhys Okafor"), True, n=2) + card("DSN", ti("314-480-5521"), True) + "</div>")
    yield "05-other-program", strip(other, 132, 14), (1366, 132)

    tipcrop = ('<div class="grid" style="width:900px;grid-template-columns:1fr 1fr">' +
               card("Change type ⓘ", dd("Normal"), True,
                    extra='<div class="help">Reviewed by TRB, CAB and Change Authority.</div>') + '</div>'
               '<div class="tip" style="left:120px;top:44px;width:560px">'
               '<b>Standard:</b> a routine, low-risk change that’s pre-approved. It goes straight to Implementation.<br>'
               '<b>Normal:</b> most changes. Reviewed by the TRB, the CAB and the Change Authority before it’s made.<br>'
               '<b>Emergency:</b> an urgent fix that can’t wait for the normal schedule. Reviewed by the Emergency CAB (ECAB).</div>')
    yield "05b-change-type-help", page(f'<div class="screen" style="width:720px;height:150px"><div class="form" style="top:12px;width:680px">{tipcrop}</div></div>', 720, 150), (720, 150)

    yield "06-error", new_screen(notify=notify("err", "Attach the completed Rollback Plan PDF.")), (1366, 768)

    mine2 = dict(mine)
    mine2["Requested"] = [new_card]
    yield "07-submitted", board(mine2, note=notify("ok", "Change request CR-2026-015 submitted")), (1366, 768)

    hist_req = [("Created", "Submitted in the app by Keegan Bowman", "Keegan Bowman · 01 Dec 2026 09:14")]
    yield "08-detail-requested", detail(
        "CR-2026-015", "Upgrade VDI client to Horizon 2406", "N", "Requested", details_requested(),
        ["Description"], "Description", "Description",
        "Upgrade the Horizon Client on all VDI zero/thin clients from 2312 to 2406 to fix the display-freeze issue "
        "and stay on a supported version. Pushed by SCCM in two waves:<br>1. Bldg 2105 pilot (40 clients)<br>2. Everyone else",
        hist_req,
        [{"x": 378, "w": 110, "text": "Add comment"}],
        calls={"save": 1, "progress": 2, "form": 3, "notes": 4, "history": 5, "comment": 6}), (1366, 768)

    hist_nc = [
        ("Technical Review Board → Requested", "NEEDS CHANGES: Rollback Plan step 3 doesn't say how to restore the 2312 package. "
         "Add the SCCM package ID and who runs the rollback.", "Dana Whitfield · 03 Dec 2026 14:02"),
        ("Requested → Technical Review Board", "Complete. Dates checked on the schedule.", "Maria Lindqvist · 02 Dec 2026 08:40"),
        ("Created", "Submitted in the app by Keegan Bowman", "Keegan Bowman · 01 Dec 2026 09:14"),
    ]
    yield "09-needs-changes", detail(
        "CR-2026-015", "Upgrade VDI client to Horizon 2406", "N", "Requested", details_requested(),
        ["Description", "TRB"], "TRB", "Description",
        "Plan and testing look good.<br><br><b>NEEDS CHANGES:</b> Rollback Plan step 3 doesn't say how to restore the 2312 "
        "package. Add the SCCM package ID and who runs the rollback.",
        hist_nc,
        [{"x": 378, "w": 110, "text": "Add comment"}],
        calls={"notes": 1, "history": 2, "form": 3, "save": 4, "comment": 5, "hl_comment": True},
        comment_hint='<span style="color:#1F2937">Rollback Plan updated: SCCM package ID and rollback owner added (v2 attached).</span>'), (1366, 768)

    hist_cab = [
        ("Technical Review Board → Change Advisory Board", "TRB approved.", "Maria Lindqvist · 08 Dec 2026 10:05"),
        ("Requested → Technical Review Board", "Rollback Plan v2 attached.", "Maria Lindqvist · 04 Dec 2026 08:31"),
        ("Comment (Requested)", "Rollback Plan updated: SCCM package ID and rollback owner added (v2 attached).",
         "Keegan Bowman · 03 Dec 2026 16:20"),
        ("Technical Review Board → Requested", "NEEDS CHANGES: Rollback Plan step 3 doesn't say how to restore…",
         "Dana Whitfield · 03 Dec 2026 14:02"),
        ("Created", "Submitted in the app by Keegan Bowman", "Keegan Bowman · 01 Dec 2026 09:14"),
    ]
    trb = ('<div class="sect">Technical Review Board</div>' + vrow("TRB decision", "Approved") +
           vrow("Rollback plan reviewed", "Yes") + vrow("Tested", "Yes") +
           '<div class="sect">Change Advisory Board</div>' + vrow("CAB decision", "Pending"))
    yield "10-detail-cab", detail(
        "CR-2026-015", "Upgrade VDI client to Horizon 2406", "N", "Change Advisory Board", details_readonly(trb),
        ["Description", "TRB", "CAB"], "CAB", "",
        "On the agenda for the CAB on Thursday 10 December.", hist_cab,
        [{"x": 378, "w": 110, "text": "Add comment"}],
        calls={"progress": 1, "form": 2, "history": 3}), (1366, 768)

    routes = ""
    for r, name in [("N", "Normal"), ("E", "Emergency"), ("S", "Standard")]:
        steps = [x for x in STAGES if r in x[3]]
        cells = "".join(
            f'<div class="step"><div class="c" style="background:{col}">{i + 1}</div>'
            f'<div class="n">{"Post Implementation Review" if nm == "PIR" else nm}</div></div>'
            + ('<div style="width:30px;text-align:center;color:#9CA3AF;font-size:20px;padding-top:4px">&#8594;</div>' if i < len(steps) - 1 else "")
            for i, (nm, _, col, _) in enumerate(steps))
        routes += (f'<div style="display:flex;align-items:flex-start;height:84px;border-bottom:1px solid #E5E7EB;padding-top:10px">'
                   f'<div style="width:130px;padding:8px 0 0 20px;font-weight:700;font-size:15px">{name}</div>'
                   f'<div style="flex:1;display:flex;padding-right:20px">{cells}</div></div>')
    yield "11-routes", page(f'<div class="screen" style="height:270px;padding-top:6px">{routes}</div>', 1366, 270), (1366, 270)

    yield "12-schedule", schedule(n=(1, 2, 3)), (1366, 768)
    yield "13-email", email(), (1366, 560)

    impl_form = (details_readonly() +
                 '<div class="sect">Implementation</div>' +
                 card("Assignee(s)", picker("Keegan Bowman"), n=1) +
                 card("Actual start", ti("15 Dec 2026 18:05")) + card("Actual end", ti("15 Dec 2026 21:10")))
    hist_impl = [
        ("Change Authority → Implementation", "Approved at the Change Authority 11 Dec.", "Maria Lindqvist · 11 Dec 2026 15:30"),
        ("Change Advisory Board → Change Authority", "CAB approved.", "Maria Lindqvist · 10 Dec 2026 11:12"),
        ("Technical Review Board → Change Advisory Board", "TRB approved.", "Maria Lindqvist · 08 Dec 2026 10:05"),
    ]
    yield "14-implementation", detail(
        "CR-2026-015", "Upgrade VDI client to Horizon 2406", "N", "Implementation", impl_form,
        ["Description", "TRB", "CAB", "Authority", "Implement"], "Implement", "Implement",
        "Wave 1 (Bldg 2105, 40 clients) 18:05–18:50, wave 2 19:00–21:10. 3 clients needed a reboot to pick up the "
        "new version. No other issues. All 1,200 clients report 2406.", hist_impl,
        [{"x": 136, "w": 110, "text": "&#10004; Completed", "style": "background:#16A34A;color:#fff;border-color:#16A34A", "cls": "hl", "n": 3},
         {"x": 378, "w": 110, "text": "Add comment"}],
        calls={"notes": 2}), (1366, 768)

    yield from cm_pictures()


# ---------------------------------------------------------------- Change Manager's guide
SB = {"x": 20, "w": 110, "text": "&#8592; Send back"}
REJ = {"x": 136, "w": 110, "text": "Reject", "style": "background:#B22222;color:#fff;border-color:#B22222"}
NC = {"x": 252, "w": 120, "text": "Needs changes", "style": "color:#B45309;border-color:#B45309"}
AC = {"x": 378, "w": 110, "text": "Add comment"}


def move(text, n=None, hl=False):
    return {"x": 1015, "w": 331, "text": text, "style": "background:#1E3A6B;color:#fff", "n": n, "cls": "hl" if hl else ""}


def with_n(btn, n, hl=False):
    return dict(btn, n=n, cls="hl" if hl else btn.get("cls", ""))


def sect(text):
    return f'<div class="sect">{esc(text)}</div>'


def wide(label, control, n=None, required=False):
    """A card two columns wide, like the approver cards next to their decision."""
    return f'<div class="card" style="grid-column: span 2">{lbl(label, required, n)}{control}</div>'


def wide_ro(label, value):
    return f'<div class="card" style="grid-column: span 2">{lbl(label)}<div class="ctl view">{value}</div></div>'


def trb_ro():
    return (sect("Technical Review Board") + vrow("TRB decision", "Approved") + vrow("Rollback plan reviewed", "Yes") +
            vrow("Tested", "Yes") + vrow("Security / STIG reviewed", "Yes"))


def cab_ro():
    return sect("Change Advisory Board") + vrow("CAB decision", "Approved") + wide_ro("CAB approver", "Col. Erin Strand")


def auth_ro():
    return (sect("Change Authority") + vrow("Authority decision", "Approved") +
            wide_ro("Authority approver", "Mr. Thomas Albrecht"))


def details_readonly_hw():
    rows = [
        ("A6 program", "SNCS"), ("Requested by", "Rhys Okafor"), ("DSN", "314-480-5521"),
        ("Category", "Hardware"), ("Change type", "Emergency"), ("Priority", "1 - Critical"),
        ("Risk", "2 - High"), ("Impact", "1 - Critical"), ("Outage expected?", "Yes · 1 hour"),
        ("Planned start", "02 Dec 2026 20:00"), ("Planned end", "02 Dec 2026 21:00"), ("Location", "Ramstein AB, Bldg 2401"),
        ("Make", "Cisco"), ("Model", "Catalyst 9500-48Y4C"), ("Serial number(s)", "FCW2412L0AB"),
    ]
    out = "".join(vrow(a, b) for a, b in rows)
    out += wide_ro("New serial number(s)", "FCW2533G1XZ") + vrow("Affected systems", "SNCS core, enclave B users")
    return out


CR_N = ("CR-2026-015", "Upgrade VDI client to Horizon 2406")
CR_E = ("CR-2026-016", "Replace failed SNCS core switch")
H_CREATED = ("Created", "Submitted in the app by Keegan Bowman", "Keegan Bowman · 01 Dec 2026 09:14")
H_TO_TRB = ("Requested → Technical Review Board", "Complete. Dates checked on the schedule.", "Maria Lindqvist · 02 Dec 2026 08:40")
H_TO_CAB = ("Technical Review Board → Change Advisory Board", "TRB approved.", "Maria Lindqvist · 08 Dec 2026 10:05")
H_TO_AUTH = ("Change Advisory Board → Change Authority", "CAB approved 10 Dec.", "Maria Lindqvist · 10 Dec 2026 11:12")
H_TO_IMPL = ("Change Authority → Implementation", "Approved at the Change Authority 11 Dec.", "Maria Lindqvist · 11 Dec 2026 15:30")
TABS_N = ["Description", "TRB", "CAB", "Authority", "Implement", "PIR"]


def tasker_email():
    rows = [("CR number", "CR-2026-015"), ("A6 program", "VDI"), ("Category / type", "Software / Normal"),
            ("Software", "VMware Horizon Client"), ("Current version", "2312"), ("New version", "2406"),
            ("Affected systems", "VDI connection servers, 1,200 VDI desktops"), ("Location", "Ramstein AB, Bldg 2105"),
            ("Implemented by", "Keegan Bowman"), ("Implemented", "15 Dec 2026 18:05 → 15 Dec 2026 21:10")]
    tr = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td></tr>" for a, b in rows)
    body = ('<div class="screen" style="height:720px"><div class="mail"><div class="win" style="padding:20px 34px">'
            '<div class="subj">CMDB update required: CR-2026-015 – Upgrade VDI client to Horizon 2406</div>'
            '<div class="from"><div class="av">CM</div><div><b>Change Management</b><br><span style="color:#6B7280;font-size:12.5px">'
            'To: SW managers &nbsp;·&nbsp; Cc: CM team</span></div></div>'
            '<p style="font-size:14px;margin:0 0 8px">Change <b>CR-2026-015 – Upgrade VDI client to Horizon 2406</b> has been implemented. '
            'Please update the CMDB to reflect it <b>within 5 working days</b>.</p>'
            f'<table>{tr}</table>'
            '<p style="font-size:14px;margin:8px 0"><a href="#"><b>✔ I’ve updated the CMDB – mark it done</b></a>'
            ' &nbsp;&nbsp;·&nbsp;&nbsp; <a href="#">Open CR-2026-015 in the Change Request Portal</a></p>'
            '</div></div></div>')
    return page(body, 1366, 720)


def cm_pictures():
    # The board, as the CM team sees it: everyone's requests, with the ECAB column showing.
    cards = {
        "Requested": [bcard("CR-2026-017", "Add Teams Rooms panel, Bldg 1201", "Low", "Hardware", "Normal", "Moderate", "Moderate",
                            "Ana Ruiz", "Collaboration Services", "01 Dec 2026")],
        "TRB": [bcard("CR-2026-015", "Upgrade VDI client to Horizon 2406", "Moderate", "Software", "Normal", "Moderate", "High",
                      "Keegan Bowman", "VDI", "01 Dec 2026")],
        "ECAB": [bcard("CR-2026-016", "Replace failed SNCS core switch", "Critical", "Hardware", "Emergency", "High", "Critical",
                       "Rhys Okafor", "SNCS", "02 Dec 2026", hl=True)],
        "CAB": [bcard("CR-2026-012", "VDI connection server patching", "High", "Software", "Normal", "Moderate", "High",
                      "Keegan Bowman", "VDI", "24 Nov 2026")],
        "Authority": [bcard("CR-2026-011", "Exchange CU15 upgrade", "Moderate", "Software", "Normal", "High", "High",
                            "Lena Marsh", "UPNCS", "20 Nov 2026")],
        "Implementation": [bcard("CR-2026-009", "SIPR printer firmware update", "Low", "Hardware", "Standard", "Moderate",
                                 "Moderate", "Sam Petrov", "SNCS", "16 Nov 2026", hl=True, complete=True)],
        "PIR": [bcard("CR-2026-007", "Firewall rule set cleanup", "High", "Network", "Normal", "High", "High",
                      "Dee Carter", "ACBN", "09 Nov 2026")],
        "Close": [bcard("CR-2026-004", "Replace VDI gateway certificates", "Moderate", "Hardware", "Standard", "Moderate",
                        "Moderate", "Keegan Bowman", "VDI", "02 Nov 2026")],
    }
    yield "cm-01-board", board(cards, show_ecab=True, toggle=True, col_badges={"ECAB": 7, "Implementation": 8},
                               calls={"search": 1, "filters": 2, "toggle": 3, "refresh": 4, "schedule": 5, "new": 6}), (1366, 768)

    # Requested: the CM team can edit everything and moves it on.
    hist = [("✎ Changes (Requested)", "Priority: 3 - Moderate → 2 - High", "Maria Lindqvist · 02 Dec 2026 08:36"), H_CREATED]
    yield "cm-02-requested", detail(
        *CR_N, "N", "Requested", details_requested().replace(dd("3 - Moderate"), dd("2 - High"), 1), ["Description"], "Description", "Description",
        "Upgrade the Horizon Client on all VDI zero/thin clients from 2312 to 2406 to fix the display-freeze issue "
        "and stay on a supported version. Pushed by SCCM in two waves:<br>1. Bldg 2105 pilot (40 clients)<br>2. Everyone else",
        hist, [AC, move("Move to Technical Review Board &#8594;", 5, hl=True)],
        calls={"form": 1, "save": 2, "notes": 3, "history": 4}), (1366, 768)

    # TRB: decision and checklist, with every TRB and CM button showing.
    trb_edit = (sect("Technical Review Board") + card("TRB decision", dd("Approved"), n=1) +
                card("Rollback plan reviewed", toggle(True)) + card("Tested", toggle(True)) +
                card("Security / STIG reviewed", toggle(True)))
    yield "cm-03-trb", detail(
        *CR_N, "N", "Technical Review Board", details_readonly(trb_edit), ["Description", "TRB"], "TRB", "TRB",
        "Plan, testing and Rollback Plan v2 reviewed. SCCM package ID for 2312 confirmed for rollback. "
        "STIG: no change to the VDI client baseline settings.",
        [H_TO_TRB, H_CREATED],
        [with_n(SB, 5), with_n(REJ, 3), with_n(NC, 4), AC, move("Move to Change Advisory Board &#8594;", 6)],
        calls={"notes": 2}, scroll=220), (1366, 768)

    # CAB: CAB member's decision, CM records the approver and moves it on.
    cab_edit = sect("Change Advisory Board") + vrow("CAB decision", "Approved") + wide("CAB approver", picker("Col. Erin Strand"), n=2)
    cab_form = details_readonly(trb_ro() + cab_edit).replace('<div class="lbl">CAB decision</div>',
                                                             '<div class="lbl">CAB decision<span class="ib">1</span></div>')
    yield "cm-04-cab", detail(
        *CR_N, "N", "Change Advisory Board", cab_form, ["Description", "TRB", "CAB"], "CAB", "",
        "Approved at the CAB 10 Dec. Deconflicted with CR-2026-012: that one now runs 14 Dec.",
        [H_TO_CAB, H_TO_TRB, H_CREATED], [SB, AC, move("Move to Change Authority &#8594;", 3, hl=True)],
        scroll=270), (1366, 768)

    cab_empty = sect("Change Advisory Board") + vrow("CAB decision", "Approved") + wide("CAB approver", ti("", "Find people"))
    yield "cm-05-gate", detail(
        *CR_N, "N", "Change Advisory Board", details_readonly(trb_ro() + cab_empty), ["Description", "TRB", "CAB"], "CAB", "",
        "Approved at the CAB 10 Dec.", [H_TO_CAB, H_TO_TRB, H_CREATED], [SB, AC, move("Move to Change Authority &#8594;")],
        scroll=300, notify_html=notify("err", "Pick the CAB approver before this change can move on.")), (1366, 768)

    # Send back with a comment.
    yield "cm-06-sendback", detail(
        *CR_N, "N", "Change Advisory Board", details_readonly(trb_ro() + cab_empty), ["Description", "TRB", "CAB"], "CAB", "",
        "Deferred: the CAB wants the pilot results before approving.", [H_TO_CAB, H_TO_TRB, H_CREATED],
        [with_n(SB, 2, hl=True), AC, move("Move to Change Authority &#8594;")], scroll=300,
        calls={"comment": 1, "hl_comment": True},
        comment_hint='<span style="color:#1F2937">Pilot results needed. Re-test with the TRB after the Bldg 2105 pilot.</span>'), (1366, 768)

    # Emergency at the ECAB.
    ecab = sect("Emergency CAB") + card("ECAB decision", dd("Approved"), n=2) + wide("ECAB approver", picker("Col. Erin Strand"), n=3)
    yield "cm-07-ecab", detail(
        *CR_E, "E", "Emergency CAB", details_readonly_hw() + ecab, ["Description", "ECAB"], "ECAB", "ECAB",
        "ECAB by phone 02 Dec 18:40. Core switch 1 failed at 17:55; enclave B running on switch 2 with no redundancy. "
        "Approved to swap with the spare tonight.",
        [("Requested → Emergency CAB", "Emergency criteria met: loss of core redundancy.", "Maria Lindqvist · 02 Dec 2026 18:22"),
         ("Created", "Submitted in the app by Rhys Okafor", "Rhys Okafor · 02 Dec 2026 18:10")],
        [SB, REJ, AC, move("Move to Implementation &#8594;", 4)], calls={"progress": 1}, scroll=168), (1366, 768)

    # Implementation: Completed clicked, CMDB updated, CM moves it to PIR.
    impl = (sect("Implementation") + card("Assignee(s)", ti("Keegan Bowman", cls="view")) +
            card("Actual start", ti("15 Dec 2026 18:05", cls="view")) + card("Actual end", ti("15 Dec 2026 21:10", cls="view")) +
            card("CMDB updated", toggle(True), n=2))
    hist_impl = [
        ("✎ Changes (Implementation)", "CMDB updated: No → Yes (confirmed from the CMDB tasker email)", "Priya Nandakumar · 16 Dec 2026 09:12"),
        ("✔ Implementation complete", "All 1,200 clients on 2406.", "Keegan Bowman · 15 Dec 2026 21:20"),
        H_TO_IMPL, H_TO_AUTH,
    ]
    yield "cm-08-implementation", detail(
        *CR_N, "N", "Implementation", details_readonly(trb_ro() + cab_ro() + auth_ro() + impl), TABS_N[:5], "Implement", "Implement",
        "Wave 1 (Bldg 2105, 40 clients) 18:05–18:50, wave 2 19:00–21:10. 3 clients needed a reboot to pick up the "
        "new version. No other issues. All 1,200 clients report 2406.", hist_impl,
        [SB, AC, move("Move to PIR &#8594;", 4, hl=True)], calls={"history": 1, "notes": 3}, scroll=560), (1366, 768)

    yield "cm-09-tasker-email", tasker_email(), (1366, 720)

    # PIR: outcome and notes, then Close.
    pir = (sect("Implementation") + vrow("Assignee(s)", "Keegan Bowman") + vrow("Actual start", "15 Dec 2026 18:05") +
           vrow("Actual end", "15 Dec 2026 21:10") + sect("Post Implementation Review") +
           card("PIR outcome", dd("Successful"), n=1) + card("CMDB updated", ti("Yes", cls="view")))
    yield "cm-10-pir", detail(
        *CR_N, "N", "PIR", details_readonly(trb_ro() + cab_ro() + auth_ro() + pir), TABS_N, "PIR", "PIR",
        "Confirmed with Keegan Bowman and the VDI help desk 17 Dec: no display freezes reported since the upgrade. "
        "Lesson: reboot after the push. Added to the SCCM deployment notes.",
        [("Implementation → PIR", "CMDB updated, notes checked.", "Maria Lindqvist · 16 Dec 2026 10:02")] + hist_impl[:2],
        [SB, AC, move("Move to Close &#8594;", 3, hl=True)], calls={"notes": 2}, scroll=600), (1366, 768)

    # Closed, with the archive link.
    closed = pir.replace(card("PIR outcome", dd("Successful"), n=1), vrow("PIR outcome", "Successful")) + sect("Close") + vrow("Closed date", "17 Dec 2026")
    yield "cm-11-closed", detail(
        *CR_N, "N", "Close", details_readonly(trb_ro() + cab_ro() + auth_ro() + closed), TABS_N, "PIR", "",
        "Confirmed with Keegan Bowman and the VDI help desk 17 Dec: no display freezes reported since the upgrade. "
        "Lesson: reboot after the push. Added to the SCCM deployment notes.",
        [("PIR → Close", "Successful.", "Maria Lindqvist · 17 Dec 2026 14:45"),
         ("Implementation → PIR", "CMDB updated, notes checked.", "Maria Lindqvist · 16 Dec 2026 10:02")] + hist_impl[:2],
        [AC], calls={"archive": 1, "hl_archive": True, "history": 2}, scroll=600, archive=True), (1366, 768)


def find_edge():
    for p in EDGE_PATHS:
        if os.path.exists(p):
            return p
    sys.exit("Microsoft Edge not found.")


def run_edge(edge, args, out, timeout=180):
    """Runs headless Edge and waits for `out` to be written.

    Newer Edge launchers return straight away and finish in the background, so the
    exit code says nothing. Edge writes to a temporary file, which is moved into
    place once it exists and has stopped growing.
    """
    import time
    out = Path(out)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work:
        part = Path(work) / ("out" + out.suffix)
        flag = "--screenshot" if out.suffix == ".png" else "--print-to-pdf"
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-first-run",
                        f"--user-data-dir={Path(work) / 'profile'}", *args[:-1], f"{flag}={part}", args[-1]],
                       capture_output=True, timeout=timeout)
        deadline, last = time.time() + timeout, -1
        while time.time() < deadline:
            if part.exists():
                size = part.stat().st_size
                if size > 0 and size == last:
                    break
                last = size
            time.sleep(0.5)
        else:
            sys.exit(f"Edge didn't write {out.name}. Close any Edge windows that may be stuck and try again.")
        time.sleep(0.5)
        os.replace(part, out)


def shoot(edge, src, out, size):
    run_edge(edge, ["--hide-scrollbars", "--force-device-scale-factor=2", f"--window-size={size[0]},{size[1]}",
                    src.as_uri()], out, timeout=120)


def build_pictures(only=None):
    MOCK.mkdir(exist_ok=True)
    IMG.mkdir(exist_ok=True)
    edge = find_edge()
    for name, doc, size in pictures():
        if only and name not in only:
            continue
        src = MOCK / f"{name}.html"
        src.write_text(doc, encoding="utf-8")
        shoot(edge, src, IMG / f"{name}.png", size)
        print("Wrote", f"img/{name}.png")


def build_pdf(name):
    import markdown  # pip install markdown
    md = (ROOT / f"{name}.md").read_text(encoding="utf-8").replace("- [ ] ", "- ☐ ")
    body = markdown.markdown(md, extensions=["tables", "sane_lists", "attr_list", "fenced_code"])
    style = """
    @page { size: Letter; margin: 0.6in 0.6in 0.7in; }
    body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1F2937; }
    h1 { color: #1E3A6B; font-size: 22pt; margin: 0 0 6pt; }
    h2 { color: #1E3A6B; font-size: 15pt; border-bottom: 2px solid #1E3A6B; padding-bottom: 3pt; margin-top: 22pt; break-after: avoid; }
    h3 { color: #1E3A6B; font-size: 12pt; margin-top: 16pt; break-after: avoid; }
    h2.newpage { break-before: page; }
    table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 9.5pt; break-inside: avoid; }
    th { background: #1E3A6B; color: #fff; text-align: left; }
    th, td { border: 1px solid #CBD5E1; padding: 4pt 6pt; vertical-align: top; }
    tr:nth-child(even) td { background: #F8FAFC; }
    img { width: 100%; border: 1px solid #CBD5E1; margin: 4pt 0 2pt; break-inside: avoid; }
    p:has(> img) { break-inside: avoid; margin-bottom: 0; }
    blockquote { margin: 8pt 0; padding: 6pt 10pt; background: #FEF3C7; border-left: 4px solid #D97706; break-inside: avoid; }
    blockquote p { margin: 0; }
    code { font-family: Consolas, monospace; background: #F1F5F9; padding: 0 2pt; }
    pre { background: #F1F5F9; padding: 6pt 8pt; font-size: 8.5pt; line-height: 1.35; break-inside: avoid; white-space: pre; }
    pre code { padding: 0; background: none; }
    em.cap { color: #6B7280; }
    a { color: #1E3A6B; }
    li { margin: 2pt 0; }
    """
    out_html = HERE / f"{name}.print.html"
    out_html.write_text(f"<!doctype html><html><head><meta charset='utf-8'><style>{style}</style></head>"
                        f"<body>{body}</body></html>", encoding="utf-8")
    pdf = ROOT / f"{name}.pdf"
    edge = find_edge()
    # Images are referenced relative to the repo root, so render from there.
    tmp = ROOT / f"_{name}_print.html"
    tmp.write_text(out_html.read_text(encoding="utf-8"), encoding="utf-8")
    try:
        run_edge(edge, ["--no-pdf-header-footer", tmp.as_uri()], pdf)
    finally:
        tmp.unlink(missing_ok=True)
        out_html.unlink(missing_ok=True)
    print("Wrote", pdf.name)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    build_pictures(set(args) or None)
    if "--pdf" in sys.argv:
        build_pdf("User-Guide-Submitter")
        build_pdf("User-Guide-Change-Manager")

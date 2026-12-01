"""Writes the three A2 posters (Focal design) as HTML (426 x 600 mm: A2 plus 3 mm bleed).

    python3 build.py
Then export with   ~/.local/share/poster-venv/bin/python export.py

Facts come from documentation/ and SOURCES.md. Signals and the app screen are illustrations.
"""
import base64
import re
from pathlib import Path

import figures as F
from themes import T

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
WM = 'Power<i>Lenz</i>'
PL = f'<b class="pl">{WM}</b>'
# Shown in the team block on every sheet. Empty values print as blank lines to write on.
TEAM = {"number": "51", "mentor": "Dr. Himansu Sekhar Nanda", "course": "DS3001",
        "members": [("Rahul Nagar", "24BSM048"), ("Aaditya Pyarla", "24BCS003"), ("Abhinay Singh", "24BCS008"),
                    ("Raja Kumar", "24BSM050"), ("Sravan Kumar", "24BEC122"), ("Pradeep Kumar", "24BME046")]}
SHEET = {"n": 0}
# Sections are numbered straight across the three sheets, each read left to right, top to bottom.
ORDER = ("grow", "aware", "fb", "obj", "gap", "users", "lit", "study",            # sheet 1
         "arch", "prin", "dsp", "parts", "ml", "where", "packet", "test",         # sheet 2
         "exp", "blue", "board", "bom", "new", "safe", "phone", "plan")           # sheet 3
NUM = {area: i for i, area in enumerate(ORDER, 1)}


def image(rel, cls="", alt=""):
    data = (ROOT / rel).read_bytes()
    return f'<img class="{cls}" alt="{alt}" src="data:image/png;base64,{base64.b64encode(data).decode()}">'


def logo(variant):
    """The Sixteen Amps symbol with the PowerLenz name (navy symbol on light grounds, white on dark ones)."""
    data = (ROOT.parent / f"brand/kit/01-logo/svg/sixteen-amps-symbol-{"white" if variant == "on-navy" else "navy"}.svg").read_bytes()
    return f'<img class="sa" alt="" src="data:image/svg+xml;base64,{base64.b64encode(data).decode()}"><span>{WM}</span>'


def blank(label, value, cls=""):
    return f'<span class="{cls}">{value}</span>' if value else f'<span class="blank {cls}" aria-label="{label}"></span>'


def kicker(text, area):
    number = f"<b>{NUM[area]}</b>" if area in NUM else ""
    return f'<p class="kicker">{number}{text}</p>'


def tile(area, title, body, kick="", cls=""):
    k = kicker(kick, area) if kick else ""
    h = f"<h2>{title}</h2>" if title else ""
    return f'<section class="tile t-{area} {cls}" style="grid-area:{area}">{k}{h}{body}</section>'


def team(label):
    people = "".join(f'<li><b>{i}</b>{blank("name", n, "nm")}{blank("roll number", r, "rl")}</li>' for i, (n, r) in enumerate(TEAM["members"], 1))
    return f"""<section class="tile team" style="grid-area:team">
<div class="tb-head"><span>DFP group</span>{f'<strong>{TEAM["number"]}</strong>' if TEAM["number"] else '<span class="blank box" aria-label="team number"></span>'}</div>
<ol>{people}</ol>
<div class="tb-row"><span>Mentor</span>{blank("mentor", TEAM["mentor"])}</div>
<div class="tb-foot"><span>{TEAM["course"]}</span><span>Sheet <b>{SHEET["n"]}</b>/3</span></div></section>"""


def strip(question, answer, label):
    return f"""<header class="mast strip"><div class="mast-top"><span class="wm wm-strip">{logo("on-navy")}</span><p class="chapter"><b>{SHEET["n"]}</b>/3 · {label}</p></div>
<h1>{question}</h1><p class="answer">{answer}</p></header>"""


# ============================================================ poster 1
def poster_idea():
    SHEET.update(n=1)
    head = f"""<header class="mast hero-mast">
 <div class="mast-top"><span class="wm wm-hero">{logo("on-navy")}</span><p class="chapter"><b>1</b>/3 · The idea</p></div>
 <div class="mast-copy">
  <h1>One clamp on one wire.<br><em>Every appliance, in view.</em></h1>
  <div class="lead"><p>{PL} reads a building’s whole electricity supply at one point, notices the moment something switches, and aims to tell you <b>what it was</b>.</p>
  <p>Electricity now runs how we cook, cool, work and travel. Better energy decisions need clear data, for homes, businesses, utilities and policymakers.</p>
  <p class="storyline">From every socket to every decision.</p></div>
 </div>
</header>"""
    clamp = tile("clamp", "", f'<figure class="clampfig">{image("assets/renders/clamp.png", alt="Split-core current clamp around a live wire")}</figure><div class="clampcap">{kicker("The sensor", "clamp")}<h3>A clip-on current clamp</h3><p>Closes around the live wire. No cutting, no contact.</p></div>', cls="stage")
    sig = tile("sig", "", F.signal(212, 134), cls="sigtile")
    steps = "".join(tile(f"s{i}", "", f'<div class="step">{F.icon(k, T["INK"])}<div><h3><span>{"ABCD"[i - 1]}</span>{name}</h3><p>{text}</p></div></div>', cls="steptile")
                    for i, (k, name, text) in enumerate((
                        ("sense", "Sense", "A clamp reads current; a small transformer reads voltage."),
                        ("sample", "Sample", "Both measured at the same instant, 8,000 times a second."),
                        ("spot", "Spot", "Power is worked out every cycle; each switch is caught."),
                        ("explain", "Explain", "A model names the appliance and shows it on your phone.")), 1))
    objectives = "".join(f'<li><span>{i:02d}</span><div><h3>{a}</h3><p>Proof: {b}</p></div></li>' for i, (a, b) in enumerate((
        ("Measure power faithfully", "agreement with a reference meter."),
        ("Catch every switching moment", "events found in logged data."),
        ("Name the appliance", "accuracy at sites the model has never seen."),
        ("Keep raw signals local", "only events and summaries leave the box.")), 1))
    prior = "".join(f'<li><b>{y}</b><div><h3>{w}</h3><p>{g}</p></div></li>' for y, w, g in (
        ("1992", "Hart: load monitoring", "Appliances told apart from one measuring point."),
        ("2011", "REDD dataset", "Public whole-home data, USA."),
        ("2013", "iAWE, Delhi", "One Indian home, 73 days."),
        ("2015", "Neural NILM", "Deep networks on the same problem.")))
    gap = '<tr class="hd"><th></th><td>What you install</td><td>Where it stops</td></tr>' + "".join(f'<tr class="{c}"><th>{a}</th><td>{i}</td><td>{b}</td></tr>' for c, a, i, b in (
        ("", "Smart plugs", "One plug per appliance", "Sees only its own load; fixed loads like geysers are left out."),
        ("", "Circuit monitors", "A clamp on every circuit", "Many clamps and panel work; still no appliance names."),
        ("", "Sense", "Two clamps in the panel", "Built for North American split-phase, 60 Hz."),
        ("ours", PL, "One clamp, one voltage tap", "Aim: names appliances on 230 V, 50 Hz, learning each building.")))
    aware = """<div class="hbars"><div><strong>65%</strong><i style="width:65%"></i><p>know about energy-saving appliances</p></div>
<div><strong>2%</strong><i style="width:2%"></i><p>always weigh efficiency when buying</p></div></div>"""
    return f"""<div class="sheet p1">{head}
<main class="bento">
{clamp}{sig}{steps}
{tile("grow", "Indian homes now use <em>60%&nbsp;more</em> electricity than in 2016–17", F.growth(150, 44) + '', "Why it matters")}
{tile("aware", "Most people know. Few act.", aware, "Behaviour")}
{tile("fb", "", kicker("The bill", "fb") + '<strong class="big">5–15%</strong><p>less electricity used when people see their own use directly, across feedback studies. Results vary.</p><p class="punch">A bill gives one number. It can’t say <b>which appliance</b>.</p>', cls="feat")}
{tile("obj", "What will we prove?", f'<ol class="obj">{objectives}</ol>', "Objectives and outcomes")}
{tile("lit", "Hasn’t this been done?", f'<ol class="prior">{prior}</ol>', "Literature")}
{tile("gap", "Where existing products stop", f'<table class="gap">{gap}</table>', "Market gap")}
{tile("users", "Who needs this clarity?", '<ul class="users">' + "".join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in (
    ("Households", "What is driving my bill?"), ("Utilities", "How and when does demand build up?"),
    ("Policymakers", "Where would efficiency matter most?"), ("Businesses", "Which loads are wasting energy?"))) + '</ul><p class="first">One measurement, many users.</p>', "Users")}
{tile("study", "What could you do?", '<ul class="uses">' + "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in (
    ("Left on?", "Spot a geyser or pump still running."), ("Night load", "See what draws power after hours."),
    ("Wear signs", "Notice a fridge cycling more than usual."), ("Worth it?", "Compare use before and after a new fan."))) + '</ul>', "Use cases", "tint")}
{team("The idea")}
</main></div>"""


# ============================================================ poster 2
def phone():
    dark, acc = T["FEAT"], T["ACC"]
    devices = (("Water heater", "On · 2 h 10 min", "1,050 W", 84, T["S1"]), ("Refrigerator", "Cooling", "120 W", 10, T["S2"]),
               ("Ceiling fan", "On", "60 W", 5, T["S3"]), ("Not identified", "Tap to name", "18 W", 1, T["S4"]))
    stack = "".join(f'<i style="flex:{p};background:{c}"></i>' for _, _, _, p, c in devices)
    rows = "".join(f'<li><u style="background:{c}"></u><div><b>{n}</b><small>{s}</small></div><span>{w}<small>{p}%</small></span></li>' for n, s, w, p, c in devices)
    week = "".join(f'<div class="{"today" if d == "Sun" else ""}"><span>{v}</span><i style="height:{v * 10:.0f}%"></i><small>{d[0]}</small></div>'
                   for d, v in (("Mon", 5.8), ("Tue", 6.9), ("Wed", 5.2), ("Thu", 7.4), ("Fri", 6.1), ("Sat", 8.0), ("Sun", 6.4)))
    tabs = "".join(f'<span class="{"on" if k == "home" else ""}">{F.tab_icon(k, dark if k == "home" else "#8A8F99")}{n}</span>'
                   for k, n in (("home", "Home"), ("usage", "Usage"), ("devices", "Devices"), ("alerts", "Alerts")))
    return f"""<div class="phone"><div class="screen">
<div class="sb"><b>7:02</b><span class="island"></span><span class="bat"><i></i></span></div>
<div class="ah"><span class="wm">{logo("navy")}</span><span class="bell">{F.tab_icon("bell", dark)}<i></i></span></div>
<div class="live"><div><p class="lbl"><i></i>Live now</p><strong>1,248<small> W</small></strong><p class="hint">Above your usual evening use</p></div>{F.gauge(0.62, 30, dark, acc)}</div>
<div class="kpis"><div><small>Today</small><b>6.4<em> kWh</em></b></div><div><small>So far</small><b>₹48.60</b></div><div><small>Month, est.</small><b>₹1,420</b></div></div>
<div class="card"><div class="ch"><b>Last 24 hours</b><span>kW</span></div>{F.day_curve(80, 18, dark, acc)}<div class="ticks"><span>12 am</span><span>6 am</span><span>12 pm</span><span>6 pm</span></div></div>
<div class="card"><div class="ch"><b>Where it’s going</b><span>now</span></div><div class="stack">{stack}</div><ul>{rows}</ul></div>
<div class="alert"><b>Water heater on for over 2 hours</b><p>It is usually off after 40 minutes.</p><div class="btns"><span>Remind me</span><span class="pri">Got it</span></div></div>
<nav class="tabs">{tabs}</nav></div></div>"""


def poster_how():
    SHEET.update(n=2)
    maths = "".join(f'<div><code>{a}</code><span>{b}</span></div>' for a, b in (
        ("P = mean(v · i)", "real power"), ("S = V<sub>rms</sub> · I<sub>rms</sub>", "apparent power"),
        ("Q, signed", "reactive power"), ("FFT", "harmonics")))
    parts = "".join(f'<tr><th>{a}</th><td><b>{b}</b>{c}</td></tr>' for a, b, c in (
        ("Converter", "ADS131M04", "Samples voltage and current at the same instant."),
        ("Current", "SCT-013-000 + 13 Ω", "Clips on; the split 13 Ω burden reads to about 131 A."),
        ("Voltage", "ZMPT107-1", "Isolated. Its phase shift is calibrated out: a 4° skew would under-read motor loads by up to <b class=\"inl n\">12%</b>."),
        ("Processor", "ESP32-S3, 8 MB PSRAM", "Signal maths, Wi-Fi, memory for each event’s waveform."),
        ("Power", "HLK-5M05 + LP5907", "Isolated 5 V, then a quiet 3.3 V rail.")))
    where = "".join(f'<div class="where {c}"><div class="wh">{F.icon(k, T["FEAT_FG"] if c else T["INK"])}<h3>{a}</h3><span class="pill">{b}</span></div><p>{d}</p></div>' for k, a, b, d, c in (
        ("cloud", "Cloud", "Start here", "Retrain as data grows; one update reaches all.", "pick"),
        ("phone", "Phone", "Option", "Private and close to the user; limited by the phone.", ""),
        ("chip", "Edge chip", "Later", "Offline, but a frozen model repeats mistakes until reflashed.", "")))
    learn = "".join(f'<li><span>{i}</span>{a}</li>' for i, a in enumerate(("Detect the step", "Describe it", "Classify", "You name it"), 1))
    options = "".join(f'<tr><th>{a}</th><td>{b}</td><td>{c}</td></tr>' for a, b, c in (
        ("Classical ML", "Random Forest, LightGBM, SVM, k-NN on event features", "Little data; explainable; small"),
        ("Deep learning", "1D-CNN on start-up transients; seq2point, BiLSTM, transformers", "Strong on benchmarks; data-hungry"),
        ("Model-based", "FHMM, combinatorial optimisation", "No training; weak beyond ~10 devices")))
    data = "".join(f'<li class="{c}"><span class="st">{s}</span><h4>{a}</h4><p>{b}</p></li>' for c, s, a, b in (
        ("have", "Available", "iAWE public set", "Delhi, 2013. One home, 73 days. The only public Indian data we found."),
        ("next", "Next", "Lab library", "Indian appliances recorded on our own bench."),
        ("", "Later", "Pilot sites", "20–50 consenting sites, three months or more.")))
    return f"""<div class="sheet p2">
{strip("How can one sensor know <em>so many</em> appliances?", "Every appliance disturbs the supply in its own way. " + PL + " is designed to read those disturbances.", "How it works")}
<main class="bento">
{tile("arch", "", f'<div class="archhead"><div>{kicker("Architecture", "arch")}<h2>From live wire to your phone</h2></div><div class="clockchain"><span class="lbl">How 8,000 samples a second arise</span><span>8.192 MHz clock</span><i>÷ 2</i><span>4.096 MHz modulator</span><i>÷ 512</i><span>8 kS/s per channel</span></div></div>' + F.chain(378, 138))}
{tile("prin", "Each load leaves a fingerprint", F.signatures(114, 90), "The principle")}
{tile("dsp", "50 readings a second", '<p>Every 20 ms cycle: voltage, current, power, power factor, frequency.</p>' + F.cycle(146, 30) + f'<div class="maths">{maths}</div>', "Signal processing")}
{tile("parts", "Why these parts?", f'<table class="parts">{parts}</table>', "Design decisions")}
{tile("where", "Where does the model run?", '<p class="intro">Event detection stays in the box (raw data: about <b class="n">2.7 GB</b> a day). Events travel over MQTT with TLS.</p><div class="wheres">' + where + '</div><p class="why">Data is scarce, so the model will change often. It stays where retraining is easy until proven accurate and precise.</p>', "Computing location")}
{tile("packet", "What one event carries", '<ol class="pk">' + "".join(f"<li>{x}</li>" for x in (
    "Time stamp", "Size of the step in P and Q", "Steady values before and after", "1–2 s start-up shape", "Harmonics before and after", "A few raw cycles")) + '</ol>', "Event packet")}
{tile("test", "How will we test it?", '<ul class="dots">' + "".join(f"<li>{x}</li>" for x in (
    "Gain and phase against a reference meter",
    "Accuracy on heater, fan, fridge, induction",
    "Missed and false switching events",
    "Model scored on unseen sites only")) + '</ul>', "Verification")}
{tile("ml", "How will it learn appliances?", f'<div class="mlgrid"><div><ol class="learn">{learn}</ol><table class="opts"><tr><th></th><td class="hd">Examples</td><td class="hd">Trade-off</td></tr>{options}</table><div class="eval"><b>Judged by</b><span>Precision and recall per appliance</span><span>Energy attributed per appliance</span><span>Sites never seen in training</span></div><p class="decide"><b>Not chosen yet.</b> Bench tests on our own recordings will decide.</p></div><div class="data"><h3 class="sub">Training data</h3><ol>{data}</ol></div></div>', "Event detection and machine learning")}
{team("How it works")}
</main></div>"""


# ============================================================ poster 3
def poster_build():
    SHEET.update(n=3)
    drawing = (f'<figure class="cadfig">{image("assets/renders/cartridge.png", "opened", "Cartridge slid out of the sleeve")}'
               '</figure>')
    groups = (
        ("Bench prototype", (("ESP32-S3 DevKit", "1", "₹1,100"), ("ADS131M04 ADC", "1", "₹769"),
                             ("SCT-013-000 clamp", "2", "₹900"), ("ZMPT107-1 trafo", "1", "₹84"),
                             ("HLK-5M05 supply", "1", "₹250"), ("LP5907 regulator", "1", "₹80"),
                             ("Fuse, holder, MOV", "1 set", "₹150"), ("Resistors, capacitors", "15 + 8", "₹350"),
                             ("Protection diodes", "8", "₹150"), ("Enclosure", "1", "₹500")), "₹4,333"),
        ("Custom boards", (("Custom PCB, two-layer", "2", "₹4,000"), ("Custom processing board", "1", "₹1,000")), "₹5,000"),
        ("Miscellaneous", (("GST, shipping, wire, etc.", "", "₹1,500"),), "₹1,500"))
    bom = "".join(f'<tr class="grp"><td>{g}</td><td></td><td class="n">{sub}</td></tr>' + "".join(f'<tr><td>{a}</td><td class="n">{q}</td><td class="n">{p}</td></tr>' for a, q, p in rows)
                  for g, rows, sub in groups) + '<tr class="sum"><td>Project total</td><td></td><td class="n">₹10,833</td></tr>' 
    plan = "".join(f'<li class="{c}"><span></span><h3>{a}</h3><p>{b}</p></li>' for c, a, b in (
        ("done", "Design", "Research, schematic, draft board."),
        ("next", "Bring-up <em>now</em>", "Build the front end and calibrate it."),
        ("", "Firmware", "Sampling, signal processing, event detection."),
        ("", "Data", "Record Indian appliances on the bench."),
        ("", "Pilots", "20–50 sites, three months or more."),
        ("", "Product", "Reviewed board and tested enclosure.")))
    new = "".join(f"<li>{x}</li>" for x in (
        "<b>Raw, simultaneous samples</b>, not a metering chip’s totals.",
        "<b>Events found in the box</b>; little data leaves.",
        "<b>Learns each building</b>, with an honest “unknown”.",
        "<b>Built for Indian supply</b> and appliances."))
    safe = "".join(f"<li>{x}</li>" for x in ("1 A ceramic fuse and surge varistor at the input", "Voltage and current sensed through transformers",
                                             "Isolated 5 V supply module", "Milled slots between mains and low-voltage sides",
                                             "Never power from USB and the 5 V module together", "Closed enclosure; mains wiring by a qualified person"))
    calls = ''
    hero = tile("hero", "", f'<figure class="herofig">{image("assets/renders/hero.png", alt="PowerLenz with clamp, antenna and power cord")}</figure><div class="herocap">{kicker("Product concept", "hero")}<h2>{PL}</h2></div>', cls="stage")
    exp = tile("exp", "", f'{kicker("Inside", "exp")}<h2>Three layers</h2><figure class="explode">{image("assets/renders/exploded.png", alt="Exploded view")}{calls}</figure>', cls="stage")
    return f"""<div class="sheet p3">
{strip("So what are you <em>actually</em> building?", "A slim enclosure with a circuit board of our own design, a clip-on clamp, and a phone app.", "What we are building")}
<main class="bento">
{hero}{exp}
{tile("blue", "Slide-out cartridge", drawing, "Enclosure design")}
{tile("board", "The board inside", f'<div class="boardrow"><figure class="boardfig">{image("assets/renders/board.png", alt="Circuit board render")}</figure><div class="boardside"><dl class="specs">' + "".join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a, b in (
    ("Supply", "230 V, 50 Hz, 1-phase"), ("Sampling", "8 kS/s, V and I together"), ("Current", "to about 131 A"), ("Readings", "50 a second"), ("Link", "Wi-Fi, MQTT, TLS"))) + '</dl><p class="warn"><b>Draft layout:</b> mains spacing not yet reviewed. Not for manufacture.</p></div></div>', "PCB design and targets")}
{tile("bom", "What does it cost?", f'<table class="bom"><tr><th>Part</th><th>Qty</th><th>Price</th></tr>{bom}</table>', "Bill of materials")}
{tile("safe", "Is it safe? Part of the box is at live 230 V.", f'<ul class="dots">{safe}</ul><p class="open"><b>Still open:</b> expert creepage review, certification. Not a billing meter.</p>', "Safety")}
{tile("new", "What is new?", f'<ul class="dots">{new}</ul>', "Novelty", "feat")}
{tile("phone", "Everything on your phone", phone(), "The app", "phonetile")}
{tile("plan", "Where are we, and what next?", f'<ol class="plan">{plan}</ol>', "Manufacturing and build plan")}
{team("What we are building")}
</main></div>"""


TEAM_H = "72mm"            # the team tile is small and the same size on every sheet


def _row(*spans):
    return '"' + " ".join(" ".join([a] * n) for a, n in spans) + '"'


def G(rows, sizes):
    return (" ".join(_row(*r) for r in rows), sizes)


GRIDS = {
    "p1": G([[("sig", 6), ("s1", 3), ("s2", 3)], [("sig", 6), ("s3", 3), ("s4", 3)], [("grow", 5), ("aware", 4), ("fb", 3)],
             [("obj", 4), ("gap", 5), ("users", 3)], [("lit", 5), ("study", 4), ("team", 3)]], f"1fr 1fr 86mm 121mm {TEAM_H}"),
    "p2": G([[("prin", 3), ("dsp", 4), ("parts", 5)], [("ml", 8), ("where", 4)], [("packet", 5), ("test", 4), ("team", 3)]],
            f"120mm 1fr {TEAM_H}"),
    "p3": G([[("exp", 3), ("blue", 4), ("board", 5)], [("bom", 4), ("new", 4), ("phone", 4)], [("bom", 4), ("safe", 4), ("phone", 4)],
             [("plan", 9), ("team", 3)]], f"110mm 78mm 1fr {TEAM_H}"),
}


def css():
    I, M, H, L, A = T["INK"], T["MUTE"], T["HEAD"], T["LINE"], T["ACC"]
    C, TI, FE, FF, FA = T["CARD"], T["TINT"], T["FEAT"], T["FEAT_FG"], T["FEAT_ACC"]
    R, B = T["RADIUS"], T["BORDER"]
    drafting = T["MAST"] == T["PAGE"]
    grids = "".join(f".{k} .bento{{grid-template-areas:{a};grid-template-rows:{r}}}" for k, (a, r) in GRIDS.items())
    stage_ink = I
    return f"""
@page{{size:426mm 600mm;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
html,body{{background:{T["PAGE"]}}}
body{{color:{I};font:400 15pt/1.4 'IBM Plex Sans',Arial,sans-serif;font-kerning:normal;text-rendering:geometricPrecision}}
.sheet{{width:426mm;height:600mm;padding:0 18mm 18mm;display:flex;flex-direction:column;overflow:hidden;background:{T["PAGE"]}}}
h1,h2,h3,h4{{font-family:'Bricolage Grotesque',Arial,sans-serif;font-weight:700;line-height:1.1;letter-spacing:-.015em;color:{H};text-wrap:balance}}
h2{{font-size:24pt;margin-bottom:2.4mm}}h2 em{{font-style:normal;background:linear-gradient(transparent 62%,{A}66 62%)}}h3{{font-size:16.5pt}}
p{{text-wrap:pretty}}.n,td.n{{font-family:'Roboto',Arial,sans-serif;font-variant-numeric:tabular-nums}}
.wm,.pl{{font-family:'Bricolage Grotesque',Arial,sans-serif;font-weight:700;letter-spacing:-.02em;white-space:nowrap;font-style:normal}}.wm i,.pl i{{font-style:normal}}
.pl i{{color:{T["LENZ_PAGE"]}}}.feat .pl i,.gap .ours .pl i{{color:{T["LENZ_FEAT"]}}}
.small{{font-size:12.5pt;line-height:1.35;color:{M}}}
.kicker{{display:flex;align-items:center;gap:2.2mm;font:700 11.5pt/1.2 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.08em;color:{M};margin-bottom:1.6mm}}
.kicker b{{font:700 11.5pt 'Roboto';letter-spacing:0;color:{I};padding-right:2.2mm;border-right:.4mm solid {A}}}
svg.fig{{display:block;width:100%;height:auto}}img{{display:block;max-width:100%}}table{{border-collapse:collapse;width:100%}}ol,ul{{list-style:none}}
.blank{{display:block;height:5.2mm;border-bottom:.35mm dashed currentColor;opacity:.55;min-width:20mm}}
/* masthead */
.mast{{margin:0 -18mm 5mm;padding:12mm 18mm 7mm;background:{T["MAST"]};color:{T["MAST_FG"]}{";border-bottom:1.4mm solid " + I if drafting else ""}}}
.mast h1{{color:{T["MAST_FG"]}}}.mast-top{{display:flex;justify-content:space-between;align-items:baseline}}
.mast .wm{{color:{T["MAST_FG"]}}}.mast .wm i,.mast h1 em,.mast .pl i{{color:{T["LENZ_MAST"]}}}.mast .pl{{color:{T["MAST_FG"]}}}
.wm-hero{{font-size:74pt;line-height:1}}.wm-strip{{font-size:40pt;line-height:1}}
.chapter{{font:600 14pt 'IBM Plex Sans';letter-spacing:.06em;text-transform:uppercase;color:{T["MAST_FG"]}}}.chapter b{{font:700 30pt 'Roboto';margin-right:1mm;color:{T["LENZ_MAST"]}}}
.hero-mast{{padding-top:11mm;padding-bottom:8mm}}.hero-mast .mast-copy{{display:grid;grid-template-columns:200fr 185fr;gap:12mm;margin-top:7mm;align-items:center}}
.hero-mast h1{{font-size:52pt;line-height:1.04}}.mast h1 em{{font-style:normal}}
.lead p{{font-size:15.5pt;line-height:1.42}}.lead p+p{{margin-top:2.4mm}}
.storyline{{margin-top:3.5mm!important;padding-top:3mm;border-top:.4mm solid {T["MAST_FG"]}38;font:600 16.5pt 'IBM Plex Sans';color:{T["LENZ_MAST"]}}}
.strip{{padding:9mm 18mm 6mm}}.strip h1{{font-size:38pt;margin-top:5mm}}.strip .answer{{font-size:16pt;margin-top:1.6mm}}
/* bento */
.bento{{flex:1;display:grid;grid-template-columns:repeat(12,1fr);gap:5mm;min-height:0}}
{grids}
.tile{{background:{C};border-radius:{R};border:{B};padding:{'5mm 5.5mm' if T['BORDER'] != 'none' else '5.5mm 6mm'};min-width:0;min-height:0;overflow:hidden;display:flex;flex-direction:column}}
.tile>svg.fig{{margin-top:auto;margin-bottom:auto;flex:0 1 auto;min-height:0}}
.tint{{background:{TI}}}.feat{{background:{FE};color:{FF};border-color:{FE}}}.feat h2,.feat h3{{color:{FF}}}.feat .kicker,.feat .kicker b{{color:{FF}}}.feat .kicker b{{border-color:{FA}}}
.stage{{background:radial-gradient(ellipse at 55% 45%,#FFFFFF 30%,{T["STAGE"]} 100%)}}.stage h2,.stage h3{{color:{stage_ink}}}
/* poster 1 */
.t-clamp{{position:relative;padding:0}}.rendernote{{position:absolute;left:6mm;bottom:4.5mm}}
.clampfig{{position:absolute;inset:4mm 4mm 9mm 2mm}}.clampfig img{{width:100%;height:100%;object-fit:contain;object-position:left center}}
.clampcap{{position:absolute;right:6mm;top:6mm;width:60mm}}.clampcap h3{{font-size:21pt;margin-bottom:1.6mm}}.clampcap p{{font-size:14.5pt;line-height:1.35}}
.steptile{{padding:4.5mm 5mm;justify-content:center;border-top:1.6mm solid {A}}}.step{{display:flex;gap:4mm;align-items:flex-start}}.step svg{{width:13mm;height:13mm;flex:none}}
.step h3{{font-size:20pt}}.step h3 span{{font:700 13pt 'Roboto';color:{M};margin-right:2.4mm;vertical-align:.6mm}}.step p{{font-size:14pt;line-height:1.32;margin-top:1mm}}
.t-grow h2{{font-size:23pt}}.t-grow svg.fig{{margin:auto 0 2mm}}
.hbars{{display:flex;flex-direction:column;gap:3.4mm;margin:auto 0 2.4mm}}.hbars div{{display:grid;grid-template-columns:28mm 1fr;align-items:center;column-gap:3mm}}
.hbars strong{{font:700 34pt/1 'IBM Plex Sans';color:{I}}}.hbars i{{display:block;height:7mm;background:{T["S1"]};border-radius:1.2mm;min-width:1.4mm}}.hbars div+div i{{background:{A}}}.hbars p{{grid-column:2;font-size:14pt;line-height:1.25;margin-top:1mm}}
.big{{display:block;font:700 50pt/1 'IBM Plex Sans';letter-spacing:-.02em;margin:1mm 0 2.4mm}}.feat .big{{color:{FA}}}
.t-fb p{{font-size:14.5pt;line-height:1.36}}.punch{{margin-top:auto;padding-top:3mm;border-top:.4mm solid {FF}40;font:600 15.5pt/1.3 'IBM Plex Sans'!important}}.feat .punch b{{color:{FA}}}
.obj{{display:grid;grid-template-columns:1fr 1fr;gap:4mm 6mm;flex:1;align-content:space-evenly}}.obj li{{display:flex;gap:3mm}}
.obj li>span{{font:700 21pt/1 'Roboto';color:{M};width:10mm;flex:none}}.obj h3{{font-size:16pt}}.obj p{{font-size:13.5pt;color:{M};margin-top:.4mm}}
.prior{{display:grid;grid-template-columns:1fr 1fr;gap:4mm 6mm;flex:1;align-content:space-evenly}}.prior li{{display:flex;gap:3.5mm}}.prior b{{font:700 14pt 'Roboto';width:12mm;flex:none;padding-top:.6mm}}.prior h3{{font-size:15.5pt}}.prior p{{font-size:13.5pt;line-height:1.3;color:{M}}}
.gap th,.gap td{{text-align:left;vertical-align:top;padding:1.3mm 3mm;border-top:.3mm solid {L};font-size:13.5pt;line-height:1.3}}.gap tr:first-child th,.gap tr:first-child td{{border:0}}.gap th{{width:38mm;font-weight:700}}.gap td:nth-child(2){{width:50mm}}.gap .hd td{{font:600 11.5pt 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.04em;color:{M};padding-top:0}}.gap .hd th,.gap .hd td{{border:0}}.gap .hd+tr th,.gap .hd+tr td{{border-top:.3mm solid {L}}}
.gap .ours th,.gap .ours td{{background:{FE};color:{FF};border:0;padding-top:2.2mm;padding-bottom:2.2mm}}.gap .ours th{{border-radius:2.5mm 0 0 2.5mm;font-size:15.5pt}}.gap .ours td{{border-radius:0}}.gap .ours td:last-child{{border-radius:0 2.5mm 2.5mm 0}}.gap .ours .pl{{color:{FF}}}
.ask li{{font-size:14.5pt;line-height:1.3;padding:1.1mm 0 1.1mm 6mm;position:relative}}.ask li::before{{content:"?";position:absolute;left:0;font:700 14pt 'Bricolage Grotesque';color:{M}}}
.status{{margin-top:auto;display:inline-block;align-self:flex-start;font:600 12.5pt 'IBM Plex Sans';border:.4mm solid {I};border-radius:5mm;padding:.8mm 3.5mm}}
/* team title block, same small size on every sheet */
.team{{background:{FE};color:{FF};padding:3.4mm 4.5mm;border-color:{FE};font-size:11.5pt}}.team .blank{{opacity:.5;height:3.8mm}}
.tb-head{{display:flex;justify-content:space-between;align-items:center;padding-bottom:1.4mm;border-bottom:.35mm solid {FF}40}}
.tb-head>span:first-child,.tb-row>span:first-child{{font:700 11.5pt 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.08em;color:{FA}}}
.tb-head strong{{font:700 20pt/1 'Roboto'}}.tb-head .box{{width:20mm;height:7mm;border:.35mm dashed currentColor;border-radius:1.4mm}}
.team ol{{display:flex;flex-direction:column;justify-content:space-around;flex:1;margin:.6mm 0}}.team li{{display:grid;grid-template-columns:4mm 1fr auto;gap:2.4mm;align-items:baseline;white-space:nowrap}}.team .rl:not(.blank){{font-family:'Roboto'}}.team li>b{{font:700 11.5pt 'Roboto';color:{FA}}}
.tb-row{{display:flex;gap:3mm;align-items:flex-end;padding:1.2mm 0 1mm;border-top:.35mm solid {FF}40}}.tb-row .blank{{flex:1}}
.tb-foot{{display:flex;justify-content:space-between;align-items:baseline;font-size:11.5pt;padding-top:1mm;border-top:.35mm solid {FF}40}}.tb-foot b{{font:700 13pt 'Roboto';color:{FA}}}
/* fill tiles: lists and tables share out the height */
.gap,.parts,.opts{{flex:1}}.specs{{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:2.4mm 6mm;align-content:space-evenly}}.specs dt{{font:600 11.5pt 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.05em;color:{FA}}}.specs dd{{font:500 14pt 'Roboto';margin-top:.4mm}}.ask,.users,.pk,.t-test .dots,.t-new .dots{{flex:1;display:flex;flex-direction:column;justify-content:space-evenly}}.t-safe .dots{{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:0 5mm;align-content:space-evenly}}
.users li{{display:flex;flex-direction:column;padding:1.4mm 0 1.4mm 4mm;border-left:1mm solid {A}}}.users b{{font:700 15pt 'Bricolage Grotesque';color:{H}}}.users span{{font-size:13.5pt;line-height:1.3;color:{M}}}
.first{{margin-top:2mm;font:600 13.5pt 'IBM Plex Sans'}}
.pk{{counter-reset:pk}}.t-packet .pk{{display:grid;grid-template-columns:1fr 1fr;gap:0 6mm;align-content:space-evenly}}.pk li{{counter-increment:pk;display:flex;gap:2.4mm;align-items:baseline;font-size:14pt;line-height:1.25}}.pk li::before{{content:counter(pk,decimal-leading-zero);font:700 12pt 'Roboto';color:{M};width:7mm;flex:none}}.t-packet .small{{margin-top:2mm}}
.eval{{display:flex;flex-wrap:wrap;gap:2mm;align-items:center;margin-top:3mm}}.eval b{{font:700 11.5pt 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.06em;color:{M};margin-right:1mm}}.eval span{{font-size:13pt;border:.35mm solid {L};border-radius:5mm;padding:.8mm 3.4mm;background:{TI}}}
.x-specs th,.x-specs td{{text-align:left;border-top:.3mm solid {FF}30;padding:1.4mm 0;font-size:13.5pt;line-height:1.25;vertical-align:middle}}.specs tr:first-child th,.specs tr:first-child td{{border:0}}.specs th{{font:600 11.5pt 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.04em;color:{FA};width:28mm}}.specs td{{font-family:'Roboto';font-weight:500}}
.uses{{flex:1;display:grid;grid-template-columns:1fr 1fr;gap:1.4mm 5mm;align-content:space-evenly}}.uses li{{display:flex;flex-direction:column;border-left:1mm solid {I};padding-left:3mm}}.uses b{{font:700 15pt 'Bricolage Grotesque'}}.uses span{{font-size:12.5pt;line-height:1.2}}.aimnote{{font-size:11.5pt;margin-top:0}}
/* poster 2 */
.t-arch{{padding:5mm 6mm 4mm}}.archhead{{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:2mm}}.archhead h2{{margin:0}}
.clockchain{{display:flex;align-items:center;gap:1.6mm;flex-wrap:wrap;justify-content:flex-end;max-width:205mm}}.clockchain .lbl{{width:100%;text-align:right;font:700 11.5pt 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.06em;color:{M};background:none;padding:0;margin-bottom:.6mm}}
.clockchain span{{font:600 12.5pt 'Roboto';background:{TI};border-radius:4mm;padding:.8mm 3mm}}.clockchain i{{font:700 12.5pt 'Roboto';font-style:normal;color:{M}}}
.t-arch svg.fig{{flex:1;min-height:0;width:100%;height:auto}}
.t-dsp>p{{font-size:14.5pt;line-height:1.36}}.t-dsp svg.fig{{margin:2mm 0;flex:none}}
.maths{{display:grid;grid-template-columns:1fr 1fr;gap:2.2mm;margin-top:auto}}.maths div{{background:{TI};border-radius:2.4mm;padding:1.6mm 3.4mm}}.maths code{{font:600 14pt 'IBM Plex Sans';color:{I};display:block}}.maths sub{{font-size:.7em}}.maths span{{font-size:12.5pt;color:{M}}}
.parts th,.parts td{{text-align:left;vertical-align:middle;border-top:.3mm solid {L};padding:1.15mm 2mm 1.15mm 0;font-size:13.5pt;line-height:1.3}}.parts tr:first-child th,.parts tr:first-child td{{border:0}}
.parts th{{width:25mm;font:600 11.5pt 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.04em;color:{M};padding-top:2.4mm}}.parts td b{{display:block;font-size:14.5pt;color:{I}}}.parts td b.inl{{display:inline;font-size:inherit}}
.intro{{font-size:14.5pt;line-height:1.36}}.wheres{{display:flex;flex-direction:column;gap:2mm;margin:2mm 0}}
.where{{background:{TI};border-radius:3mm;padding:2.2mm 3.6mm}}.wh{{display:flex;align-items:center;gap:2.6mm;margin-bottom:1mm}}.where svg{{width:8mm;height:8mm;flex:none}}.where h3{{font-size:17pt;flex:1}}.where p{{font-size:13pt;line-height:1.3}}
.where .pill{{font:700 11.5pt 'IBM Plex Sans';padding:.5mm 3mm;border-radius:4mm;border:.4mm solid currentColor}}
.where.pick{{background:{FE};color:{FF}}}.where.pick h3{{color:{FF}}}.where.pick .pill{{background:{FA};color:{FE};border-color:{FA}}}
.why{{margin-top:auto;font:600 14.5pt/1.36 'IBM Plex Sans'}}
.mlgrid{{display:grid;grid-template-columns:1fr 74mm;gap:6mm;flex:1;min-height:0}}.mlgrid>div:first-child{{display:flex;flex-direction:column}}
.learn{{display:flex;gap:2.6mm;margin-bottom:2mm}}.learn li{{flex:1;display:flex;align-items:center;gap:2.2mm;background:{TI};border-radius:10mm;padding:1.4mm 2.6mm;font:600 13.5pt 'IBM Plex Sans';white-space:nowrap}}
.learn span{{display:inline-flex;width:7mm;height:7mm;border-radius:50%;background:{FE};color:{FF};align-items:center;justify-content:center;font:700 11.5pt 'Roboto';flex:none}}
.opts th,.opts td{{text-align:left;vertical-align:top;border-top:.3mm solid {L};padding:1.7mm 3mm 1.7mm 0;font-size:13.5pt;line-height:1.28}}.opts tr:first-child td{{border:0;font:600 11.5pt 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.04em;color:{M};padding-bottom:0}}.opts tr:first-child th{{border:0}}
.opts th{{width:34mm;font-size:15pt;font-family:'Bricolage Grotesque'}}.opts td:last-child{{width:58mm;color:{M}}}
.decide{{margin-top:auto;font-size:14pt;line-height:1.34;border-left:1.4mm solid {A};padding:.6mm 0 .6mm 3.4mm}}
.data{{border-left:.4mm solid {L};padding-left:6mm;display:flex;flex-direction:column}}.sub{{font-size:17pt;margin-bottom:2.4mm}}
.data ol{{display:flex;flex-direction:column;justify-content:space-between;flex:1;position:relative}}.data ol::before{{content:"";position:absolute;left:2.4mm;top:3mm;bottom:5mm;border-left:.5mm dashed {M}}}
.data li{{position:relative;padding-left:9mm}}.data li::before{{content:"";position:absolute;left:0;top:.6mm;width:5.2mm;height:5.2mm;border-radius:50%;background:{C};border:.8mm solid {M}}}
.data li.have::before{{background:{I};border-color:{I}}}.data li.next::before{{background:{A};border-color:{A}}}
.data .st{{font:700 11.5pt 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.08em;color:{M}}}.data h4{{font-size:15pt;display:inline;margin-left:2mm}}.data p{{font-size:13pt;line-height:1.3;color:{M};margin-top:.3mm}}
.cadfig{{flex:1;min-height:0;display:flex;flex-direction:column;gap:1.5mm}}.cadfig img.opened{{flex:1;min-height:0;width:100%;object-fit:contain;background:#F1EEE7;border-radius:2.4mm}}.cadfig figcaption{{font-size:12pt;opacity:.75;text-align:center}}
.t-bom table.bom{{flex:1;margin-bottom:1mm}}
.mast-top .wm,.fx-top .wm,.ah .wm{{display:flex;align-items:center;gap:.28em}}.wm img.sa{{display:block;height:.95em;width:auto}}
/* phone */
.phonetile{{padding-bottom:5mm}}
.phone{{zoom:.9;flex:1;min-height:0;align-self:center;width:100%;max-width:104mm;margin-top:.6mm;border:2.6mm solid #0C0E12;border-radius:12mm;background:#0C0E12;box-shadow:0 2mm 6mm #0000001f;overflow:hidden}}
.screen{{height:100%;background:#F5F5F3;border-radius:9.6mm;overflow:hidden;display:flex;flex-direction:column;color:#16181D;font-family:'IBM Plex Sans';font-size:10.5pt}}
.sb{{display:flex;justify-content:space-between;align-items:center;padding:2mm 6mm 0;font:600 10pt 'Roboto'}}.island{{width:22mm;height:5.4mm;background:#0C0E12;border-radius:3mm}}
.bat{{width:6.4mm;height:3.2mm;border:.35mm solid #16181D;border-radius:.8mm;padding:.35mm}}.bat i{{display:block;width:70%;height:100%;background:#16181D;border-radius:.3mm}}
.ah{{display:flex;justify-content:space-between;align-items:center;padding:2.4mm 5mm .6mm}}.ah .wm{{font-size:17pt;color:{FE}}}.ah .wm i{{color:{T["LENZ_PAGE"]}}}
.bell{{position:relative;width:8.6mm;height:8.6mm;background:#fff;border-radius:50%;display:flex;align-items:center;justify-content:center}}.bell svg{{width:5mm}}.bell i{{position:absolute;top:1.7mm;right:2mm;width:1.8mm;height:1.8mm;border-radius:50%;background:{A}}}
.live{{margin:1.6mm 4mm 0;background:#fff;border-radius:4.4mm;padding:2.6mm 4mm;display:flex;justify-content:space-between;align-items:center}}.live .lbl{{font:600 10pt 'IBM Plex Sans';color:#5A5F69;display:flex;align-items:center;gap:1.4mm}}.live .lbl i{{width:2mm;height:2mm;border-radius:50%;background:{A};box-shadow:0 0 0 .8mm {A}40}}
.live strong{{display:block;font:700 27pt/1.05 'IBM Plex Sans';color:{FE};letter-spacing:-.01em;margin-top:.6mm}}.live strong small{{font-size:14pt;font-weight:600}}.live .hint{{font-size:9pt;color:#5A5F69;margin-top:.3mm;line-height:1.2}}.gauge{{width:24mm!important;flex:none}}
.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:2mm;margin:2mm 4mm 0}}.kpis div{{background:#fff;border-radius:3.4mm;padding:2.2mm 2.8mm}}.kpis small{{display:block;font-size:9pt;color:#5A5F69}}.kpis b{{font:700 13pt 'Roboto';color:{FE}}}.kpis em{{font-style:normal;font-size:9.5pt;font-weight:500}}
.card{{margin:2mm 4mm 0;background:#fff;border-radius:4mm;padding:2.8mm 3.6mm}}.ch{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:1.4mm}}.ch b{{font:700 11.5pt 'Bricolage Grotesque'}}.ch span{{font-size:9pt;color:#5A5F69}}
.ticks{{display:flex;justify-content:space-between;font:500 8.5pt 'Roboto';color:#5A5F69;margin-top:.6mm}}
.stack{{display:flex;height:3.4mm;border-radius:1.7mm;overflow:hidden;gap:.5mm;margin-bottom:1.4mm}}.stack i{{display:block;min-width:1.4mm}}
.card ul li{{display:flex;align-items:center;gap:2.4mm;padding:1mm 0;border-top:.25mm solid #16181D14}}.card ul li:first-child{{border:0}}.card u{{width:2.6mm;height:2.6mm;border-radius:.8mm;flex:none}}
.card li div{{flex:1;line-height:1.15}}.card li b{{font:600 10.5pt 'IBM Plex Sans'}}.card li small{{display:block;font-size:8.5pt;color:#5A5F69}}.card li>span{{font:700 10.5pt 'Roboto';text-align:right}}.card li>span small{{display:block;font-weight:500;font-size:8.5pt;color:#5A5F69}}
.alert{{margin:2mm 4mm 0;background:{FE};color:{FF};border-radius:4mm;padding:2.4mm 3.6mm}}.alert b{{font:700 11pt 'IBM Plex Sans'}}.alert p{{font-size:9.5pt;opacity:.85;margin-top:.4mm}}
.btns{{display:flex;gap:2mm;margin-top:1.6mm}}.btns span{{flex:1;text-align:center;font:600 9.5pt 'IBM Plex Sans';padding:1.4mm;border-radius:2.6mm;border:.3mm solid {FF}60}}.btns .pri{{background:{FA};color:{FE};border-color:{FA}}}
.wk{{display:flex;gap:1.8mm;align-items:flex-end;height:13mm}}.wk div{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;gap:.5mm}}.wk i{{width:100%;background:{T['S3']};border-radius:.8mm .8mm 0 0;opacity:.55}}.wk span,.wk small{{font:500 8pt 'Roboto';color:#5A5F69}}.wk .today i{{background:{A};opacity:1}}.wk .today span,.wk .today small{{color:#16181D;font-weight:700}}
.tabs{{margin-top:auto;display:flex;justify-content:space-around;background:#fff;padding:1.8mm 2mm 3mm;border-top:.25mm solid #16181D14}}.tabs span{{display:flex;flex-direction:column;align-items:center;gap:.6mm;font:500 8.5pt 'IBM Plex Sans';color:#8A8F99}}.tabs span.on{{color:{FE};font-weight:700}}.tabs svg{{width:5.6mm;height:5.6mm}}
/* poster 3 */
.t-hero{{position:relative;padding:0}}.herofig{{position:absolute;inset:4mm 4mm 4mm 30mm}}.herofig img{{width:100%;height:100%;object-fit:contain}}
.herocap{{position:absolute;left:7mm;top:6mm;width:100mm}}.herocap h2{{font-size:30pt}}
.explode{{position:relative;flex:1}}.explode img{{position:absolute;inset:0 36mm 0 0;width:calc(100% - 36mm);height:100%;object-fit:contain}}
.t-exp .explode img{{inset:0 0 6mm 0;width:100%;height:calc(100% - 6mm)}}.explcap{{position:absolute;left:0;right:0;bottom:0;text-align:center;font-size:12.5pt;color:{M}}}
.calls li{{position:absolute;right:0;width:34mm;font-size:13pt;line-height:1.25;color:{M};border-top:.5mm solid {A};padding-top:1.2mm}}.calls b{{display:block;font:700 15pt 'Bricolage Grotesque';color:{H}}}
.grid{{background:linear-gradient({I}10 .25mm,transparent .25mm) 0 0/100% 6mm,linear-gradient(90deg,{I}10 .25mm,transparent .25mm) 0 0/6mm 100%,{C}}}
.boardrow{{flex:1;min-height:0;display:grid;grid-template-columns:1fr 66mm;gap:5mm;align-items:stretch}}.boardfig{{min-height:0;display:flex;flex-direction:column}}.boardfig img{{flex:1;min-height:0;width:100%;object-fit:contain}}.boardfig figcaption{{font-size:12.5pt;color:{M};line-height:1.32}}.boardside{{display:flex;flex-direction:column;gap:2.4mm}}.boardside .warn{{font-size:12.5pt;padding:1.8mm 3mm}}.boardside .specs{{background:{FE};color:{FF};border-radius:3mm;padding:2.8mm 4mm;grid-template-columns:1fr;gap:1mm}}.boardside .specs dd{{font-size:13pt;margin-top:0}}.boardside .warn{{margin:0}}
.warn{{margin-top:3mm;font-size:13pt;line-height:1.32;background:{TI};border-radius:2.4mm;padding:2mm 3.4mm}}
.bom th,.bom td{{text-align:left;padding:1.1mm 1.6mm 1.1mm 0;border-top:.3mm solid {L};font-size:13.5pt;line-height:1.25}}.bom th{{font:600 11.5pt 'IBM Plex Sans';text-transform:uppercase;color:{M};border:0}}.bom td.n{{white-space:nowrap;text-align:right}}.bom td.n:last-child{{font-weight:700}}
.bom .est{{font:600 11.5pt 'IBM Plex Sans';color:{M};border:.3mm solid {L};border-radius:2mm;padding:0 1.2mm;margin-left:1mm}}.bom td:first-child{{white-space:nowrap}}.bom .grp td{{font:700 11.5pt 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.05em;color:{I};padding-top:2.6mm;border:0}}.bom .grp td.n{{font:700 12.5pt 'Roboto';letter-spacing:0;text-transform:none}}.bom .grp+tr td{{border-top:.3mm solid {I}40}}.bom .sum td{{background:{FE};color:{FF};border:0;padding:2mm 2.4mm;font-weight:700;font-size:14pt}}.bom .sum td:first-child{{border-radius:2.4mm 0 0 2.4mm}}.bom .sum td:last-child{{border-radius:0 2.4mm 2.4mm 0}}.bom .small{{margin-top:2mm}}
.t-safe>p{{font-size:14.5pt}}.dots li{{position:relative;padding:1.2mm 0 1.2mm 6mm;font-size:14pt;line-height:1.3}}.dots li::before{{content:"";position:absolute;left:0;top:3.5mm;width:2.8mm;height:2.8mm;border-radius:50%;background:{A}}}
.open{{margin-top:auto;background:{TI};border-radius:2.4mm;padding:2.4mm 3.4mm;font-size:13.5pt;line-height:1.32}}.feat .dots li{{font-size:14.5pt}}
.plan{{display:grid;grid-template-columns:repeat(6,1fr);gap:4mm;flex:1;align-content:center}}.plan li::before{{content:"";position:absolute;left:7mm;right:-3.4mm;top:3.2mm;border-top:.6mm solid {L}}}.plan li:last-child::before{{display:none}}.plan .done::before{{border-color:{I}}}
.plan li{{position:relative;display:flex;flex-direction:column;gap:1.6mm}}.plan span{{width:6.4mm;height:6.4mm;border-radius:50%;border:.9mm solid {L};background:{C};margin-bottom:1.6mm;position:relative}}
.plan .done span{{background:{I};border-color:{I}}}.plan .next span{{background:{A};border-color:{A}}}.plan h3{{font-size:17.5pt}}.plan h3 em{{font:700 11.5pt 'IBM Plex Sans';font-style:normal;text-transform:uppercase;letter-spacing:.06em;background:{A};color:{'#FFFFFF' if A == '#1E8C83' else '#14213D'};padding:.4mm 2mm;border-radius:3mm;vertical-align:1.2mm;margin-left:1mm}}.plan p{{font-size:14.5pt;line-height:1.32;color:{M}}}
"""


BRASS_TILE = """{sel}{{background:#C9A66B!important;color:#14213D;border-color:#C9A66B}}
{each_h}{{color:#14213D!important}}{each_k}{{color:#14213D!important;border-color:#14213D!important}}
{each_dot}{{background:#14213D!important}}{each_q}{{color:#14213D!important}}{each_st}{{border-color:#14213D!important}}"""


def brass_tiles(*areas):
    sels = [f".t-{a}" for a in areas]
    j = lambda suf: ",".join(f"{x} {suf}" for x in sels)
    return BRASS_TILE.format(sel=",".join(sels), each_h=j("h2") + "," + j("h3") + "," + j("p") + "," + j("li") + "," + j("b"), each_k=j(".kicker") + "," + j(".kicker b"),
                             each_dot=j(".dots li::before"), each_q=j(".ask li::before"), each_st=j(".status"))


def focal_css():
    return f"""
.fx-stage{{position:relative;margin:0 -18mm 5mm;padding:11mm 18mm 8mm;color:#F4F2EC;overflow:hidden;
 background:radial-gradient(circle at 74% 44%,#454B56 0%,#1C1F25 34%,#0E1014 66%)}}
.fx-top{{display:flex;justify-content:space-between;align-items:baseline;position:relative;z-index:2}}.fx-wm{{font-size:46pt;color:#F4F2EC}}.fx-wm i{{color:#C9A66B}}
.fx-stage .chapter{{color:#F4F2EC}}.fx-stage .chapter b{{color:#C9A66B}}.fx-stage h1{{color:#F4F2EC}}.fx-stage h1 em{{color:#C9A66B;font-style:normal}}.fx-stage .pl{{color:#F4F2EC}}.fx-stage .pl i{{color:#C9A66B}}
.fx-1{{height:166mm}}.fx-copy{{position:relative;z-index:2;width:200mm;margin-top:9mm}}.fx-1 h1{{font-size:48pt;line-height:1.03}}
.fx-copy p{{font-size:15.5pt;line-height:1.4;margin-top:3mm}}.fx-mission{{color:#C9CCD3}}.fx-story{{font:600 16.5pt 'IBM Plex Sans'!important;color:#C9A66B}}
.fx-clamp{{position:absolute;right:-16mm;top:2mm;width:240mm;height:158mm;z-index:1}}.fx-clamp img{{width:100%;height:100%;object-fit:contain;object-position:right center}}
.fx-clamp figcaption{{position:absolute;right:34mm;top:30mm;width:34mm;text-align:right;line-height:1.35;font:500 12pt 'IBM Plex Sans';color:#8D929C}}.fx-hero figcaption{{position:absolute;right:30mm;bottom:2mm;font:500 12pt 'IBM Plex Sans';color:#8D929C}}
.fx-wave{{position:absolute;left:18mm;right:0;bottom:7mm;height:30mm;z-index:1}}.fx-wave span{{font:700 11.5pt 'IBM Plex Sans';text-transform:uppercase;letter-spacing:.08em;color:#C9A66B}}
.stagewave{{display:block;width:100%;height:22mm;margin-top:1.4mm}}
.fx-2 h1{{font-size:40pt;margin-top:6mm}}.fx-answer{{font-size:16pt;margin-top:1.6mm;color:#C9CCD3}}
.fx-plate{{background:#fff;color:#14213D;border-radius:3mm;padding:4mm 5mm 3mm;margin-top:6mm;box-shadow:0 3mm 10mm #00000066}}.fx-plate h2{{margin:0;color:#14213D}}.fx-plate svg.fig{{width:100%;height:auto;margin-top:2mm}}
.fx-3{{height:172mm}}.fx-3 h1{{font-size:46pt;line-height:1.04}}.fx-3 .fx-copy{{width:158mm}}
.fx-facts{{margin-top:6mm;display:flex;flex-direction:column;gap:4mm}}.fx-facts li{{font-size:13.5pt;color:#C9CCD3;border-left:1.2mm solid #C9A66B;padding-left:3.5mm}}.fx-facts b{{display:block;font:700 22pt 'Roboto';color:#F4F2EC}}
.fx-hero{{position:absolute;right:16mm;top:30mm;width:226mm;height:128mm;z-index:1}}.fx-hero img{{width:100%;height:100%;object-fit:contain;object-position:center}}
.t-board .boardrow{{grid-template-columns:1fr 58mm}}
{brass_tiles("study", "test", "new")}.phone{{zoom:.85}}.prior p{{font-size:13pt}}.prior{{gap:2.6mm 6mm}}.users li{{padding-top:1mm;padding-bottom:1mm}}.t-where .why,.t-where .intro{{font-size:13.5pt}}.t-where .where p{{font-size:12.5pt}}.t-new .dots li{{font-size:13.5pt}}"""


# ============================================================ the focal stages
SHEET_TEXT = {
    "1-the-idea": ("1", "The idea", "One clamp on one wire.<br><em>Every appliance, in view.</em>",
                   f"{PL} reads a building’s whole electricity supply at one point, notices the moment something switches, and aims to tell you <b>what it was</b>."),
    "2-how-it-works": ("2", "How it works", "How can one sensor know <em>so many</em> appliances?",
                       f"Every appliance disturbs the supply in its own way. {PL} is designed to read those disturbances."),
    "3-what-we-build": ("3", "What we are building", "So what are you <em>actually</em> building?",
                        "A slim enclosure with a circuit board of our own design, a clip-on clamp, and a phone app."),
}
MISSION = "Electricity now runs how we cook, cool, work and travel. Better energy decisions need clear data, for homes, businesses, utilities and policymakers."


def _drop(html, *areas):
    for a in areas:
        html = re.sub(rf'<section class="tile t-{a}[ "][^>]*>.*?</section>', "", html, count=1, flags=re.S)
    return html


def _combined_wave(w=400.0, h=34.0):
    total = F._signals()[0]
    n = len(total)
    pts = " ".join(f"{w * i / (n - 1):.1f},{h - 2 - (h - 6) * v / 1420:.1f}" for i, v in enumerate(total))
    return (f'<svg class="stagewave" viewBox="0 0 {w} {h}" preserveAspectRatio="none"><polyline points="{pts}" fill="none" stroke="#C9A66B" '
            f'stroke-width="3.2" vector-effect="non-scaling-stroke" stroke-linejoin="round"/></svg>')


def relayout(html, name):
    """Replaces each sheet's masthead with its focal stage."""
    num, label, title, lead = SHEET_TEXT[name]
    head = re.search(r'<header class="mast.*?</header>', html, re.S).group(0)
    if num == "1":
        new = f"""<header class="fx-stage fx-1"><div class="fx-top"><span class="wm fx-wm">{logo("on-navy")}</span><p class="chapter"><b>1</b>/3 · {label}</p></div>
<div class="fx-copy"><h1>{title}</h1><p>{lead}</p><p class="fx-mission">{MISSION}</p><p class="fx-story">From every socket to every decision.</p></div>
<figure class="fx-clamp">{image("assets/renders/clamp.png", alt="Split-core current clamp around a live wire")}</figure>
<div class="fx-wave"><span>What the clamp sees: one combined signal for the whole building</span>{_combined_wave()}</div></header>"""
        return _drop(html.replace(head, new), "clamp")
    if num == "2":
        new = f"""<header class="fx-stage fx-2"><div class="fx-top"><span class="wm fx-wm">{logo("on-navy")}</span><p class="chapter"><b>2</b>/3 · {label}</p></div>
<h1>{title}</h1><p class="fx-answer">{lead}</p>
<div class="fx-plate"><div class="archhead"><div>{kicker("Architecture", "arch")}<h2>From live wire to your phone</h2></div><div class="clockchain"><span class="lbl">How 8,000 samples a second arise</span><span>8.192 MHz clock</span><i>÷ 2</i><span>4.096 MHz modulator</span><i>÷ 512</i><span>8 kS/s per channel</span></div></div>{F.chain(378, 138)}</div></header>"""
        return _drop(html.replace(head, new), "arch")
    new = f"""<header class="fx-stage fx-3"><div class="fx-top"><span class="wm fx-wm">{logo("on-navy")}</span><p class="chapter"><b>3</b>/3 · {label}</p></div>
<div class="fx-copy"><h1>{title}</h1><p>{lead}</p><ul class="fx-facts"><li><b>154 × 86 mm</b>our board</li><li><b>221 × 122 × 38 mm</b>enclosure</li><li><b>1 clamp</b>clips on, no rewiring of the circuit</li></ul></div>
<figure class="fx-hero">{image("assets/renders/hero.png", alt="PowerLenz with clamp, antenna and power cord")}</figure></header>"""
    return _drop(html.replace(head, new), "hero")


def main():
    fonts = (ASSETS / "fonts.css").read_text()
    for name, fn in (("1-the-idea", poster_idea), ("2-how-it-works", poster_how), ("3-what-we-build", poster_build)):
        out = ROOT / "html" / f"powerlenz-poster-{name}.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>PowerLenz poster {name}</title>'
                       f'<style>{fonts}</style><style>{css()}{focal_css()}</style></head><body>{relayout(fn(), name)}</body></html>')
        print(out.name, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()

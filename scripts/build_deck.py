"""Build the pitch deck: python scripts/build_deck.py -> docs/pitch_deck.pptx

All text lives in docs/deck_data.json. This file is only layout, so the content
can be ported to another format (Slides, HTML) without touching the words.
Slide 8 money figures are computed from deck_data.json "economics".
"""
import json
import pathlib

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "docs" / "deck_data.json").read_text(encoding="utf-8"))
P, M, ST = D["placeholders"], D["meta"], D["stack"]

# Palette: deep indigo dominant, sky-blue support, one coral accent for risk/cost.
INDIGO = RGBColor(0x14, 0x1B, 0x5C)
SKY = RGBColor(0x2D, 0x6C, 0xDF)
GOOD = RGBColor(0x0E, 0x8F, 0x7E)
BAD = RGBColor(0xD9, 0x4F, 0x3D)
INK = RGBColor(0x1E, 0x24, 0x33)
MUTED = RGBColor(0x5B, 0x64, 0x78)
TINT = RGBColor(0xEE, 0xF2, 0xFB)
TINT_BAD = RGBColor(0xFC, 0xEF, 0xEC)
TINT_GOOD = RGBColor(0xE8, 0xF6, 0xF3)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE = RGBColor(0xC9, 0xD2, 0xF0)
FONT = "Calibri"
TONE = {None: (SKY, TINT), "good": (GOOD, TINT_GOOD), "bad": (BAD, TINT_BAD)}

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


# ---------- primitives ----------
def box(s, x, y, w, h, fill=None, shape=MSO_SHAPE.RECTANGLE, line=None):
    b = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        b.fill.background()
    else:
        b.fill.solid()
        b.fill.fore_color.rgb = fill
    if line is None:
        b.line.fill.background()
    else:
        b.line.color.rgb = line
        b.line.width = Pt(1)
    b.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        b.adjustments[0] = 0.08
    return b


def text(s, x, y, w, h, lines, size=15, color=INK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, gap=6, bullets=False):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    lines = lines if isinstance(lines, list) else [lines]
    for i, ln in enumerate(lines):
        t, o = ln if isinstance(ln, tuple) else (ln, {})
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if i:
            p.space_before = Pt(o.get("gap", gap))
        r = p.add_run()
        r.text = ("•  " + t) if bullets and not o.get("nobullet") else t
        f = r.font
        f.name, f.size = FONT, Pt(o.get("size", size))
        f.bold = o.get("bold", bold)
        f.italic = o.get("italic", False)
        f.color.rgb = o.get("color", color)
    return tb


def dot(s, x, y, label, color, d=0.5, size=16):
    c = box(s, x, y, d, d, fill=color, shape=MSO_SHAPE.OVAL)
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT, Pt(size), True, WHITE


def card(s, x, y, w, h, title, body, tone=None, icon=None, body_size=14):
    accent, tint = TONE[tone]
    box(s, x, y, w, h, fill=tint, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    tx = x + 0.3
    if icon:
        dot(s, x + 0.3, y + 0.28, icon, accent, d=0.46, size=15)
        tx = x + 0.95
    text(s, tx, y + 0.3, x + w - tx - 0.25, 0.5, title, size=17, color=INDIGO, bold=True,
         anchor=MSO_ANCHOR.MIDDLE if icon else MSO_ANCHOR.TOP)
    text(s, x + 0.3, y + 0.95, w - 0.55, h - 1.1, body, size=body_size, gap=8, bullets=True)


def stat(s, x, y, w, big, label, tone=None):
    accent = TONE[tone][0] if tone else INDIGO
    text(s, x, y, w, 0.75, big, size=38, color=accent, bold=True)
    text(s, x, y + 0.8, w, 0.75, label, size=12, color=MUTED)


def frame(n, sd):
    s = prs.slides.add_slide(BLANK)
    text(s, 0.6, 0.4, 10, 0.35, sd["kicker"].upper(), size=12, color=SKY, bold=True)
    text(s, 0.6, 0.75, 12.1, 0.95, sd["title"], size=30, color=INDIGO, bold=True)
    text(s, 0.6, 7.0, 9, 0.3, M["footer"], size=10, color=MUTED)
    text(s, 11.9, 7.0, 0.8, 0.3, str(n), size=10, color=MUTED, align=PP_ALIGN.RIGHT)
    return s


def money(v):
    """Indian short form: ₹1.02 Cr, ₹41.9 lakh, ₹21."""
    if v >= 1e7:
        return f"₹{v / 1e7:.2f} Cr"
    if v >= 1e5:
        return f"₹{v / 1e5:.1f} lakh"
    return f"₹{v:,.0f}"


# ---------- economics ----------
E = {k: v["value"] for k, v in D["economics"].items() if not k.startswith("_")}
calls = E["cancellations_per_month"] * E["pax_per_cancelled_flight"] / E["pax_per_booking"]
ai_call = E["ai_minutes_per_call"] * E["ai_cost_per_min"]
blended = ai_call + E["transfer_rate"] * E["human_cost_per_call"]
human_month = calls * E["human_cost_per_call"]
ai_month = calls * blended
saving = human_month - ai_month
payback_weeks = E["setup_cost"] / saving * 4.33
peak_calls = E["peak_pax"] / E["pax_per_booking"]
peak_hours = peak_calls * E["human_minutes_per_call"] / 60
ECON = {
    "calls": f"~{calls / 1e5:.2f} lakh",
    "saving_month": money(saving),
    "saving_year": money(saving * 12),
    "payback": f"~{payback_weeks:.0f} weeks",
}
print(f"econ: calls={calls:,.0f} ai_call={ai_call} blended={blended} human={human_month:,.0f} "
      f"ai={ai_month:,.0f} saving={saving:,.0f} payback_wk={payback_weeks:.1f} peak_agent_hours={peak_hours:,.0f}")


# ---------- slide renderers ----------
def r_title(n, sd):
    s = prs.slides.add_slide(BLANK)
    box(s, 0, 0, 13.333, 7.5, fill=INDIGO)
    text(s, 0.9, 1.5, 11, 0.4, sd["kicker"].upper(), size=14, color=PALE, bold=True)
    text(s, 0.9, 2.0, 11.6, 2.2, sd["title"], size=38, color=WHITE, bold=True)
    text(s, 0.9, 4.35, 11.5, 0.5, sd["subtitle"], size=18, color=PALE)
    text(s, 0.9, 5.6, 11, 0.9, [M["author"], M["section"]], size=15, color=PALE)
    # motif: three sound-wave dots
    for i, c in enumerate([SKY, GOOD, BAD]):
        box(s, 11.3 + i * 0.45, 5.75, 0.28, 0.28, fill=c, shape=MSO_SHAPE.OVAL)


def r_stats_cards(n, sd):
    s = frame(n, sd)
    for i, st in enumerate(sd["stats"]):
        stat(s, 0.6 + i * 3.08, 1.85, 2.85, st["big"], st["label"], st.get("tone"))
    w = 5.95
    for i, c in enumerate(sd["cards"]):
        card(s, 0.6 + i * (w + 0.2), 3.85, w, 2.85, c["title"], c["body"], c.get("tone"))


def r_cards3(n, sd):
    s = frame(n, sd)
    w = 3.9
    for i, c in enumerate(sd["cards"]):
        card(s, 0.6 + i * (w + 0.2), 1.95, w, 3.75, c["title"], c["body"], c.get("tone"),
             icon=c.get("icon"), body_size=15)
    if sd.get("footnote"):
        box(s, 0.6, 5.95, 12.1, 0.75, fill=TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        text(s, 0.9, 5.95, 11.5, 0.75, sd["footnote"], size=14, color=INDIGO, anchor=MSO_ANCHOR.MIDDLE)


def r_demo(n, sd):
    s = frame(n, sd)
    card(s, 0.6, 1.95, 6.2, 4.75, "Try it", [], None)
    rows = [("Web call link", P["call_link"]), ("Bolna agent ID", P["agent_id"])]
    y = 2.85
    for k, v in rows:
        text(s, 0.9, y, 5.6, 0.3, k, size=13, color=MUTED, bold=True)
        text(s, 0.9, y + 0.3, 5.6, 0.4, v, size=17, color=INDIGO, bold=True)
        y += 0.9
    text(s, 0.9, y, 5.6, 0.3, "Test as", size=13, color=MUTED, bold=True)
    text(s, 0.9, y + 0.35, 5.6, 1.4, sd["try_as"], size=14, gap=4, bullets=True)
    card(s, 7.0, 1.95, 5.7, 4.75, "60-second recording", [], "good")
    vid = ROOT / "docs" / "demo_call.mp4"
    if vid.exists():
        # Recorded live call, embedded so it plays inside the deck (click to play).
        s.shapes.add_movie(str(vid), Inches(7.3), Inches(2.6), Inches(5.1), Inches(2.87),
                           poster_frame_image=str(ROOT / "docs" / "demo_call_poster.png"),
                           mime_type="video/mp4")
    else:
        box(s, 7.3, 2.85, 5.1, 2.1, fill=WHITE, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        dot(s, 9.55, 3.4, "▶", GOOD, d=0.7, size=20)
        text(s, 7.5, 4.25, 4.7, 0.5, P["recording"], size=13, color=MUTED, align=PP_ALIGN.CENTER)
    text(s, 7.3, 5.55, 5.1, 1.1, sd["recording_caption"], size=13)


def r_flow(n, sd):
    s = frame(n, sd)
    k = len(sd["steps"])
    w, g = 1.85, 0.2
    for i, st in enumerate(sd["steps"]):
        x = 0.6 + i * (w + g)
        fill = GOOD if i == sd.get("highlight") else INDIGO
        b = box(s, x, 1.95, w, 1.15, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        text(s, x + 0.12, 1.95, w - 0.24, 1.15, st, size=14, color=WHITE, bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        if i < k - 1:
            a = box(s, x + w + 0.02, 2.44, g - 0.04, 0.17, fill=MUTED, shape=MSO_SHAPE.RIGHT_ARROW)
    w3 = 3.9
    for i, c in enumerate(sd["cards"]):
        card(s, 0.6 + i * (w3 + 0.2), 3.5, w3, 3.2, c["title"], c["body"], c.get("tone"))


def r_pipeline(n, sd):
    s = frame(n, sd)
    pipe = [("Caller", "phone / web call"), ("STT", ST["stt"]), ("LLM", ST["llm"]),
            ("TTS", ST["tts"]), ("Caller", "hears Kural · " + ST["languages"])]
    w, g = 2.2, 0.3
    for i, (a, b) in enumerate(pipe):
        x = 0.6 + i * (w + g)
        core = a in ("STT", "LLM", "TTS")
        box(s, x, 1.95, w, 1.2, fill=INDIGO if core else TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        col = WHITE if core else INDIGO
        text(s, x + 0.1, 2.08, w - 0.2, 0.4, a, size=17, color=col, bold=True, align=PP_ALIGN.CENTER)
        text(s, x + 0.1, 2.5, w - 0.2, 0.55, b, size=12, color=col, align=PP_ALIGN.CENTER)
        if i < len(pipe) - 1:
            box(s, x + w + 0.05, 2.46, g - 0.1, 0.18, fill=MUTED, shape=MSO_SHAPE.RIGHT_ARROW)
    text(s, 0.6, 3.25, 12, 0.3, f"Bolna: {ST['bolna_rate']} · tool calls go to the Mesa sandbox /v1/airline API",
         size=12, color=MUTED)
    card(s, 0.6, 3.7, 7.7, 3.0, "Tools (custom functions, each with a filler line)", sd["tools"], body_size=14)
    card(s, 8.5, 3.7, 4.2, 3.0, "No invented answers", sd["guardrails"], "good", body_size=14)


def r_proof(n, sd):
    s = frame(n, sd)
    pr = P["pass_rate"] if P["tests_run"].startswith("FILL") else f"{P['pass_rate']}/{P['tests_run']}"
    stat(s, 0.6, 1.85, 2.85, pr, "live voice calls passed (tests/test_log.md)", "good")
    stat(s, 3.68, 1.85, 2.85, P["median_latency"], "median voice turn latency (76 turns)")
    stat(s, 6.76, 1.85, 2.85, P["worst_latency"], "worst voice turn latency", "bad")
    stat(s, 9.84, 1.85, 2.85, sd["eval_count"], "scenarios in the eval set")
    body = sd["covers"] + [(P["proof_note"], {"color": MUTED, "nobullet": True, "gap": 12, "size": 12})]
    card(s, 0.6, 3.85, 12.1, 2.85, "What the eval set covers", body)


def r_business(n, sd):
    sd = dict(sd, title=sd["title"].format(**ECON))
    s = frame(n, sd)
    rows = [("Per month (normal)", "Human desk", "Kural"),
            ("Calls (1 per booking)", ECON["calls"], ECON["calls"]),
            ("Cost per call", money(E["human_cost_per_call"]),
             f"{money(ai_call)} ({E['ai_minutes_per_call']} min × ₹{E['ai_cost_per_min']})"),
            (f"Blended, {E['transfer_rate']:.0%} sent to a human", money(E["human_cost_per_call"]), money(blended)),
            ("Monthly cost", money(human_month), money(ai_month)),
            ("Time to call one flight (~170)", "2–3 hours", "< 10 minutes")]
    tbl = s.shapes.add_table(len(rows), 3, Inches(0.6), Inches(1.95), Inches(7.7), Inches(3.3)).table
    tbl.columns[0].width, tbl.columns[1].width, tbl.columns[2].width = Inches(3.1), Inches(2.0), Inches(2.6)
    for r, row in enumerate(rows):
        for c, v in enumerate(row):
            cell = tbl.cell(r, c)
            cell.text = v
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            f = cell.text_frame.paragraphs[0].runs[0].font
            f.name, f.size, f.bold = FONT, Pt(14), r == 0 or c == 0 or (r == 4)
            cell.fill.solid()
            cell.fill.fore_color.rgb = INDIGO if r == 0 else (TINT if r % 2 else WHITE)
            f.color.rgb = WHITE if r == 0 else (GOOD if (c == 2 and r == 4) else INK)
    text(s, 0.6, 5.4, 7.7, 1.3,
         [f"Peak month (Dec 2025): {E['peak_pax'] / 1e5:.1f} lakh passengers ≈ {peak_hours:,.0f} agent-hours of calling. "
          "A human desk can't staff that in days; Kural scales by adding parallel calls.",
          ("Unit costs are estimates (see appendix); validate in the pilot.", {"color": MUTED, "size": 12})],
         size=14, gap=6)
    x = 8.5
    box(s, x, 1.95, 4.2, 4.75, fill=TINT_GOOD, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
    stat(s, x + 0.3, 2.15, 3.7, ECON["saving_month"], "saved per month (normal month)", "good")
    stat(s, x + 0.3, 3.35, 3.7, ECON["saving_year"], "saved per year", "good")
    stat(s, x + 0.3, 4.55, 3.7, ECON["payback"], f"payback on {money(E['setup_cost'])} setup (estimate)", "good")
    text(s, x + 0.3, 6.05, 3.7, 0.55, sd["buyer"], size=12, color=INK)


def r_pilot(n, sd):
    s = frame(n, sd)
    w = 2.9
    for i, wk in enumerate(sd["weeks"]):
        x = 0.6 + i * (w + 0.167)
        box(s, x, 1.95, w, 1.95, fill=TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
        dot(s, x + 0.25, 2.15, str(i + 1), SKY, d=0.42, size=14)
        text(s, x + 0.8, 2.15, w - 1.0, 0.42, wk["w"], size=16, color=INDIGO, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        text(s, x + 0.25, 2.75, w - 0.45, 1.1, wk["d"], size=13)
    card(s, 0.6, 4.15, 6.0, 2.55, "Go / no-go", sd["go"], "good")
    card(s, 6.8, 4.15, 5.9, 2.55, "The ask", sd["ask"])


def r_sources(n, sd):
    s = frame(n, sd)
    text(s, 0.6, 1.9, 12.1, 2.9, sd["sources"], size=13, gap=7, bullets=True)
    card(s, 0.6, 4.85, 12.1, 1.85, "Assumptions (labelled estimate in the deck)", sd["assumptions"], body_size=13)


RENDER = {"title": r_title, "stats_cards": r_stats_cards, "cards3": r_cards3, "demo": r_demo,
          "flow": r_flow, "pipeline": r_pipeline, "proof": r_proof, "business": r_business,
          "pilot": r_pilot, "sources": r_sources}

for i, sd in enumerate(D["slides"], 1):
    RENDER[sd["type"]](i, sd)

out = ROOT / "docs" / "pitch_deck.pptx"
prs.save(out)
print("saved", out, "slides:", len(prs.slides))

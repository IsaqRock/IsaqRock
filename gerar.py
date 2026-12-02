import re, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "fontes")
OUT = os.path.join(HERE, "upload-github")
os.makedirs(OUT, exist_ok=True)

G = "#00ff41"
counter = [0]


def load(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read()


def prefixed(svg_text):
    """Return (w, h, inner) with ids, classes and keyframes prefixed so many
    sections can live in one svg without colliding."""
    counter[0] += 1
    k = f"z{counter[0]}"
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg_text)
    w, h = float(m.group(1)), float(m.group(2))
    inner = re.sub(r"^.*?<svg[^>]*>", "", svg_text, count=1, flags=re.S)
    inner = re.sub(r"</svg>\s*$", "", inner)
    inner = re.sub(r"<title[^>]*>.*?</title>", "", inner, flags=re.S)

    # ids
    ids = sorted(set(re.findall(r'\bid="([^"]+)"', inner)), key=len, reverse=True)
    for i in ids:
        inner = inner.replace(f'id="{i}"', f'id="{k}-{i}"')
        inner = inner.replace(f"url(#{i})", f"url(#{k}-{i})")
        inner = inner.replace(f'href="#{i}"', f'href="#{k}-{i}"')

    # css
    def fix_style(mm):
        css = mm.group(2)
        kf = set(re.findall(r"@keyframes\s+([\w-]+)", css))
        css = re.sub(r"\.([A-Za-z_][\w-]*)", rf".{k}-\1", css)
        for name in kf:
            css = css.replace(f"@keyframes {name}", f"@keyframes {k}-{name}")
            css = re.sub(rf"animation:{name}\b", f"animation:{k}-{name}", css)
        return mm.group(1) + css + mm.group(3)

    inner = re.sub(r"(<style>)(.*?)(</style>)", fix_style, inner, flags=re.S)

    def fix_class(mm):
        return 'class="' + " ".join(f"{k}-{c}" for c in mm.group(1).split()) + '"'

    inner = re.sub(r'class="([^"]+)"', fix_class, inner)
    return w, h, inner


def section(name, y, width=None, scale=None, cx=430):
    """Place a source svg. Returns (svg_markup, height_used)."""
    w, h, inner = prefixed(load(name))
    if scale is None:
        scale = width / w
    sw, sh = w * scale, h * scale
    x = cx - sw / 2
    return (
        f'<svg x="{x:.2f}" y="{y:.2f}" width="{sw:.2f}" height="{sh:.2f}" '
        f'viewBox="0 0 {w:g} {h:g}">{inner}</svg>',
        sh,
    )


def rails(H, tag, top_cap=False, bottom_cap=False, dur_scale=1.0):
    """Frame rails: two vertical lines + code columns, optional rounded caps."""
    # 3 column patterns, reused with <use>
    cols = {
        "A": "0 1 { ; < 1 0 / > = 1 0 + } 1 0 * : 0 1 # 0 1 1 0 ( ) 1",
        "B": "/ > = 1 0 + } 0 1 { ; < 1 0 1 0 * : 0 1 # 1 1 0 ( )",
        "C": "1 0 * : 0 1 # 0 1 { ; < 1 0 / > = 1 0 + } 0 1 1 0",
    }
    defs = [
        f'<linearGradient id="{tag}-tail" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{G}" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="{G}" stop-opacity="0.9"/></linearGradient>',
        f'<filter id="{tag}-glow" x="-30%" y="-5%" width="160%" height="110%">'
        f'<feGaussianBlur stdDeviation="2.5" result="b"/>'
        f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
    ]
    for key, chars in cols.items():
        tsp = "".join(
            f'<tspan x="0" dy="{0 if i == 0 else 13}"{" fill=\"#d6ffe0\"" if i == len(chars.split()) - 1 else ""}>'
            f'{c.replace("<", "&lt;").replace(">", "&gt;")}</tspan>'
            for i, c in enumerate(chars.split())
        )
        n = len(chars.split())
        defs.append(
            f'<g id="{tag}-c{key}"><text class="{tag}m" font-size="11" fill="url(#{tag}-tail)">{tsp}</text></g>'
        )
    css = (
        f".{tag}m{{font-family:ui-monospace,SFMono-Regular,Consolas,'Courier New',monospace}}"
        f".{tag}f{{animation:{tag}fall linear infinite}}"
        f"@keyframes {tag}fall{{from{{transform:translateY(-200px)}}to{{transform:translateY({H + 20}px)}}}}"
        f".{tag}flow{{stroke-dasharray:3 12;animation:{tag}fl 2s linear infinite}}"
        f"@keyframes {tag}fl{{to{{stroke-dashoffset:-30}}}}"
        f".{tag}run{{stroke-dasharray:90 910;animation:{tag}rn 9s linear infinite}}"
        f"@keyframes {tag}rn{{to{{stroke-dashoffset:-1000}}}}"
        f".{tag}tk{{animation:{tag}tb 3s ease-in-out infinite}}"
        f"@keyframes {tag}tb{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}"
    )

    LX, RX = 22, 838
    t0 = 8 if top_cap else 0
    b0 = H - 8 if bottom_cap else H
    # path for the frame outline
    d = ""
    if top_cap and bottom_cap:
        d = f"M{LX},{H-28} V28 Q{LX},{t0} {LX+20},{t0} H{RX-20} Q{RX},{t0} {RX},28 V{H-28} Q{RX},{b0} {RX-20},{b0} H{LX+20} Q{LX},{b0} {LX},{H-28}"
    elif top_cap:
        d = f"M{LX},{H} V28 Q{LX},{t0} {LX+20},{t0} H{RX-20} Q{RX},{t0} {RX},28 V{H}"
    elif bottom_cap:
        d = f"M{LX},0 V{H-28} Q{LX},{b0} {LX+20},{b0} H{RX-20} Q{RX},{b0} {RX},{H-28} V0"
    body = []
    if d:
        body.append(f'<path d="{d}" fill="none" stroke="{G}" stroke-opacity="0.3" stroke-width="1.5"/>')
        body.append(
            f'<path class="{tag}run" d="{d}" fill="none" stroke="{G}" stroke-width="2.5" stroke-linecap="round" '
            f'pathLength="1000" filter="url(#{tag}-glow)"/>'
        )
        # flowing dashes on the vertical segments only
    y_a = 28 if top_cap else 0
    y_b = H - 28 if bottom_cap else H
    for x in (LX, RX):
        if not d:
            body.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}" stroke="{G}" stroke-opacity="0.3" stroke-width="1.5"/>')
        body.append(
            f'<line class="{tag}flow" x1="{x}" y1="{y_a}" x2="{x}" y2="{y_b}" stroke="{G}" stroke-opacity="0.8" stroke-width="1.5" stroke-linecap="round"/>'
        )
    # diamonds every 120px
    yy = 60 if top_cap else 40
    i = 0
    while yy < y_b - 10:
        for x in (LX, RX):
            body.append(
                f'<rect class="{tag}tk" style="animation-delay:{(i % 5) * 0.6:.1f}s" x="{x-3.5}" y="{yy-3.5}" width="7" height="7" fill="{G}" transform="rotate(45 {x} {yy})"/>'
            )
        yy += 120
        i += 1
    # falling digits (left x=4, right x=842)
    cols_left = [("A", 5, 9, 1), ("B", 5, 13, 6)]
    uses = []
    plan = [("A", 3, 11, -1.0), ("C", 3, 14, -6.0), ("B", 840, 12, -3.0), ("A", 840, 16, -9.0)]
    for key, x, dur, delay in plan:
        d_ = dur * dur_scale * max(1.0, H / 260)
        uses.append(
            f'<use href="#{tag}-c{key}" x="{x}" class="{tag}f" style="animation-duration:{d_:.1f}s;animation-delay:{delay * max(1.0, H / 260):.1f}s"/>'
        )
    body.append('<g opacity="0.65">' + "".join(uses) + "</g>")
    return "<defs>" + "".join(defs) + "</defs><style>" + css + "</style>" + "".join(body)


def wrap(H, content, rails_markup):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {H:g}" width="860" height="{H:g}" '
        f'role="img" aria-label="Perfil de Isaque Pereira Rocha">'
        f"{rails_markup}{content}</svg>\n"
    )


def build_stack(items, top_cap, bottom_cap, tag, start_y):
    """items: list of ('sec', name, kwargs, gap_after) or ('gap', px)."""
    y = start_y
    out = []
    for it in items:
        if it[0] == "gap":
            y += it[1]
            continue
        _, name, kw, gap = it
        markup, h = section(name, y, **kw)
        out.append(markup)
        y += h + gap
    return "".join(out), y


# ---------- frame-top: cap + header ----------
items, = ([("sec", "header.svg", dict(width=780), 0)],)
content, y = build_stack(items, True, False, "tp", 22)
H_top = round(y + 12)
with open(os.path.join(OUT, "frame-top.svg"), "w", encoding="utf-8") as f:
    f.write(wrap(H_top, content, rails(H_top, "tp", top_cap=True)))

# ---------- link rows ----------
for fname, src, tag in (("frame-linkedin.svg", "btn-linkedin.svg", "ln"), ("frame-email.svg", "btn-email.svg", "em")):
    H = 66
    content, _ = build_stack([("sec", src, dict(scale=1.25), 0)], False, False, tag, (H - 44 * 1.25) / 2)
    with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
        f.write(wrap(H, content, rails(H, tag)))

# ---------- main body ----------
items = [
    ("gap", 4),
    ("sec", "divider.svg", dict(width=780), 6),
    ("sec", "t-stack.svg", dict(scale=1.0), 4),
    ("sec", "stack.svg", dict(width=780), 8),
    ("sec", "divider.svg", dict(width=780), 6),
    ("sec", "t-sobre.svg", dict(scale=1.0), 4),
    ("sec", "sobre.svg", dict(width=780), 8),
    ("sec", "divider.svg", dict(width=780), 6),
    ("sec", "t-futuro.svg", dict(scale=1.0), 4),
    ("sec", "agora.svg", dict(width=780), 8),
    ("sec", "divider.svg", dict(width=780), 6),
    ("sec", "footer.svg", dict(scale=1.0), 0),
]
content, y = build_stack(items, False, True, "mn", 0)
H_main = round(y + 36)
with open(os.path.join(OUT, "frame-main.svg"), "w", encoding="utf-8") as f:
    f.write(wrap(H_main, content, rails(H_main, "mn", bottom_cap=True)))

print("heights:", H_top, 66, 66, H_main)

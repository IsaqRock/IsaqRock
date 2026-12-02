import sys, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fontes")
G = "#00ff41"

langs = [
    ("HTML", "#E34F26", "estrutura de sites e sistemas"),
    ("CSS", "#33A9DC", "estilo, layout e responsividade"),
    ("JavaScript", "#F7DF1E", "lógica, interações e APIs"),
    ("Python", "#FFD43B", "scripts e automações"),
    ("SQL", "#F29111", "banco e gerenciamento de dados"),
]
tools = [
    ("Git / GitHub", "versionamento"),
    ("Vercel", "deploy de sites"),
    ("Firebase / Supabase", "banco e autenticação"),
    ("Node.js", "JavaScript no servidor"),
    ("VS Code", "editor de código"),
    ("OBS Studio", "transmissões ao vivo"),
    ("APIs REST", "integração de sistemas"),
    ("Flatpak / Linux", "ambiente e apps"),
]

n_rows = len(langs) + len(tools)
DUR = 16


def fade(i):
    s = 0.04 + 0.045 * i
    return (
        f'<animate attributeName="opacity" values="0;0;1;1;0" '
        f'keyTimes="0;{s:.3f};{s + 0.03:.3f};0.93;1" dur="{DUR}s" repeatCount="indefinite"/>'
    )


rows = []
i = 0
y = 94
for name, col, desc in langs:
    rows.append(
        f'<g opacity="0">{fade(i)}'
        f'<rect x="40" y="{y - 9}" width="9" height="9" rx="2" fill="{col}"/>'
        f'<text class="m" x="60" y="{y}" font-size="13" font-weight="700" fill="#d6ffe0">{name}</text>'
        f'<text class="m" x="150" y="{y}" font-size="12" fill="#7fdc96">{desc}</text></g>'
    )
    y += 28
    i += 1

y = 92
for name, desc in tools:
    rows.append(
        f'<g opacity="0">{fade(i)}'
        f'<text class="m" x="456" y="{y}" font-size="13" fill="{G}">&gt;</text>'
        f'<text class="m" x="472" y="{y}" font-size="13" font-weight="700" fill="#d6ffe0">{name}</text>'
        f'<text class="m" x="636" y="{y}" font-size="11.5" fill="#7fdc96">{desc}</text></g>'
    )
    y += 22
    i += 1

cols = {
    "A": "0 1 { ; < 1 0 / > = 1 0 + } 1 0",
    "B": "/ > = 1 0 + } 0 1 { ; < 1 0",
    "C": "1 0 * : 0 1 # 0 1 { ; < 1 0",
}
defs_cols = ""
for k, chars in cols.items():
    ch = chars.split()
    tsp = "".join(
        f'<tspan x="0" dy="{0 if j == 0 else 16}"'
        + (' fill="#d6ffe0"' if j == len(ch) - 1 else "")
        + f'>{c.replace("<", "&lt;").replace(">", "&gt;")}</tspan>'
        for j, c in enumerate(ch)
    )
    defs_cols += f'<g id="s-{k}"><text class="m" font-size="14" fill="url(#s-tail)">{tsp}</text></g>'

H = 270
rain = "".join(
    f'<use href="#s-{k}" x="{x}" class="c" style="animation-duration:{d}s;animation-delay:-{dl}s"/>'
    for k, x, d, dl in [
        ("A", 400, 8, 1), ("B", 415, 10, 4), ("C", 835, 7, 2), ("A", 815, 9, 6),
        ("B", 20, 9, 3), ("C", 800, 11, 5),
    ]
)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 {H}" width="860" height="{H}" role="img" aria-labelledby="st-t">
  <title id="st-t">Stack: linguagens (HTML, CSS, JavaScript, Python, SQL) e ferramentas (Git e GitHub, Vercel, Firebase e Supabase, Node.js, VS Code, OBS Studio, APIs REST, Flatpak e Linux)</title>
  <style>
    .m{{font-family:ui-monospace,SFMono-Regular,Consolas,'Courier New',monospace}}
    .c{{animation:fallS linear infinite}}
    @keyframes fallS{{from{{transform:translateY(-150px)}}to{{transform:translateY({H}px)}}}}
    .run{{stroke-dasharray:110 890;animation:runS 8s linear infinite}}
    @keyframes runS{{to{{stroke-dashoffset:-1000}}}}
    .cur{{animation:curS 1s steps(1) infinite}}
    @keyframes curS{{50%{{opacity:0}}}}
  </style>
  <defs>
    <clipPath id="s-clip"><rect x="1" y="1" width="858" height="{H - 2}" rx="16"/></clipPath>
    <linearGradient id="s-tail" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{G}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{G}" stop-opacity="0.9"/>
    </linearGradient>
    <filter id="s-glow" x="-10%" y="-10%" width="120%" height="120%">
      <feGaussianBlur stdDeviation="3" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    {defs_cols}
  </defs>

  <rect x="1" y="1" width="858" height="{H - 2}" rx="16" fill="#0b110d"/>
  <g clip-path="url(#s-clip)" opacity="0.28">{rain}</g>
  <rect x="1" y="1" width="858" height="{H - 2}" rx="16" fill="none" stroke="{G}" stroke-opacity="0.22"/>
  <rect class="run" x="1" y="1" width="858" height="{H - 2}" rx="16" fill="none" stroke="{G}" stroke-width="2.5" stroke-linecap="round" pathLength="1000" filter="url(#s-glow)"/>

  <circle cx="30" cy="22" r="5" fill="{G}" fill-opacity="0.9"/>
  <circle cx="50" cy="22" r="5" fill="{G}" fill-opacity="0.5"/>
  <circle cx="70" cy="22" r="5" fill="{G}" fill-opacity="0.25"/>
  <text class="m" x="96" y="26" font-size="12" fill="#5fa874">stack.sh</text>
  <line x1="1" y1="40" x2="859" y2="40" stroke="{G}" stroke-opacity="0.18"/>

  <line x1="430" y1="56" x2="430" y2="{H - 24}" stroke="{G}" stroke-opacity="0.2" stroke-dasharray="3 6"/>
  <text class="m" x="40" y="66" font-size="13" font-weight="700" fill="{G}">&gt; linguagens</text>
  <text class="m" x="456" y="66" font-size="13" font-weight="700" fill="{G}">&gt; ferramentas</text>

  {"".join(rows)}

  <text class="m" x="40" y="{H - 28}" font-size="14" fill="{G}">&gt;</text>
  <rect class="cur" x="56" y="{H - 40}" width="9" height="15" fill="{G}"/>
</svg>
'''
with open(os.path.join(OUT, "stack.svg"), "w", encoding="utf-8") as f:
    f.write(svg)

t = open(os.path.join(OUT, "t-tecnologias.svg"), encoding="utf-8").read()
t = t.replace("<title id=\"tt\">Tecnologias</title>", "<title id=\"tt\">Stack</title>")
t = t.replace('x="90" y="29" font-size="20" font-weight="700" fill="#00ff41" textLength="180"', 'x="126" y="29" font-size="20" font-weight="700" fill="#00ff41" textLength="108"')
t = t.replace("[ TECNOLOGIAS ]", "[ STACK ]")
t = t.replace('<rect class="b" x="276"', '<rect class="b" x="240"')
open(os.path.join(OUT, "t-stack.svg"), "w", encoding="utf-8").write(t)
print("ok", H)

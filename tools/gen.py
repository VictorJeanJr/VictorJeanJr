"""Gera o terminal do perfil (tema escuro e claro): uma sessão inteira numa janela só, parada (sem animação).

O GitHub mostra SVG como imagem: só vale o que está dentro do arquivo (nada de fonte, imagem ou JavaScript de fora).
Logos das tecnologias: Simple Icons (CC0, tools/logos.json). Ícones dos produtos KiLabs e do Codex: desenhados aqui.
Para mudar textos: edite as listas abaixo e rode `python3 tools/gen.py`.
"""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
OUT.mkdir(exist_ok=True)
LOGOS = json.loads((ROOT / "tools" / "logos.json").read_text())  # slug -> {"hex", "path"}
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono','Liberation Mono',monospace"
CH = 8.45  # largura de um caractere a 14 px
W = 880
X = 24  # margem esquerda do texto

THEMES = {
    "dark": dict(bg="#0d1117", border="#30363d", text="#c9d1d9", dim="#8b949e", prompt="#3fb950", path="#58a6ff",
                 accent="#d2a8ff", warn="#e3b341", water="#39c5cf", title="#8b949e", chip="#161b22", rule="#21262d"),
    "light": dict(bg="#ffffff", border="#d0d7de", text="#1f2328", dim="#59636e", prompt="#1a7f37", path="#0969da",
                  accent="#8250df", warn="#9a6700", water="#1b7c83", title="#59636e", chip="#f6f8fa", rule="#eaeef2"),
}


def t(x, y, s, fill, weight="normal", size=14, anchor="start"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" xml:space="preserve">{escape(s)}</text>')


def prompt(y, c, cmd, comment=""):
    user, path = "victor@developer", ":~$ "
    x2 = X + (len(user) + len(path)) * CH
    out = t(X, y, user, c["prompt"], "bold") + t(X + len(user) * CH, y, path, c["path"]) + t(x2, y, cmd, c["text"])
    if comment:
        out += t(x2 + (len(cmd) + 2) * CH, y, "# " + comment, c["dim"])
    return out


def luminance(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrast(a, b):
    la, lb = sorted((luminance(a.lstrip("#")), luminance(b.lstrip("#"))), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def logo(slug, x, y, size, c):
    """Logo na cor da marca; se ela sumir no fundo (Next.js e Java são pretos), usa a cor do texto."""
    s = size / 24
    if slug == "prompt":  # Codex: a OpenAI pediu a remoção do logo no Simple Icons; ícone próprio de prompt.
        return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})" fill="none" stroke="{c["text"]}" stroke-width="2.6" '
                f'stroke-linecap="round" stroke-linejoin="round"><rect x="1.5" y="3" width="21" height="18" rx="3"/>'
                f'<path d="M6.5 9l3.5 3-3.5 3M12.5 15.5h5"/></g>')
    color = "#" + LOGOS[slug]["hex"]
    if contrast(color, c["chip"]) < 2.2:
        color = c["text"]
    return f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})"><path fill="{color}" d="{LOGOS[slug]["path"]}"/></g>'


def icon(kind, x, y, col, scale=1.0):
    """Ícones dos produtos, desenhados à mão (traço de 1,8 px numa grade de 28)."""
    shapes = {
        "fiscal": '<path d="M6 3h16v22l-2.7-1.8-2.6 1.8-2.7-1.8-2.7 1.8-2.6-1.8L6 25z"/><path d="M10 9h8M10 13h8M10 17h5"/>',
        "cart": '<path d="M3 5h3l2.6 12.2a2 2 0 0 0 2 1.6h9.6a2 2 0 0 0 2-1.5L24 10H7.4"/><circle cx="11" cy="23" r="1.6"/><circle cx="20" cy="23" r="1.6"/>',
        "market": '<path d="M4 11v13h20V11"/><path d="M3 11l2.5-7h17L25 11c0 1.7-1.6 3-3.5 3S18 12.7 18 11c0 1.7-1.6 3-3.5 3h-1C11.6 14 10 12.7 10 11c0 1.7-1.6 3-3.5 3S3 12.7 3 11z"/><path d="M12 24v-6h4v6"/>',
        "business": '<rect x="3" y="8" width="22" height="16" rx="2.5"/><path d="M10 8V5.5A1.5 1.5 0 0 1 11.5 4h5A1.5 1.5 0 0 1 18 5.5V8"/><path d="M9 20v-3M14 20v-6M19 20v-4"/>',
        "next": '<rect x="4" y="4" width="20" height="20" rx="4" stroke-dasharray="3 3"/><path d="M14 9v10M9 14h10"/>',
        "ai": '<circle cx="14" cy="14" r="3"/><circle cx="6" cy="7" r="2"/><circle cx="22" cy="7" r="2"/><circle cx="6" cy="21" r="2"/><circle cx="22" cy="21" r="2"/><path d="M7.6 8.4l4 3.6M20.4 8.4l-4 3.6M7.6 19.6l4-3.6M20.4 19.6l-4-3.6"/>',
    }
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({scale})" fill="none" stroke="{col}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{shapes[kind]}</g>')


# ------------------------------------------------------------------ conteúdo

DROP = [
    "        .        ", "       ':'       ", "      :::::      ", "     :::::::     ", "   .:::::::::.   ",
    "  :::::::::::::  ", " ::::'  :::::::: ", " ::::   :::::::: ", "  ::::.  :::::'  ", "   ':::::::::'   ",
    "     '':::''     ",
]

ICONS = [("cart", "water"), ("fiscal", "prompt"), ("business", "accent"), ("market", "warn")]
LOGO_ROWS = [
    [("kotlin", "Kotlin"), ("openjdk", "Java"), ("typescript", "TypeScript"), ("python", "Python"), ("rust", "Rust"), ("gnubash", "Bash")],
    [("springboot", "Spring Boot"), ("ktor", "Ktor"), ("gradle", "Gradle")],
    [("nextdotjs", "Next.js"), ("react", "React"), ("jetpackcompose", "Compose Multiplatform"), ("tauri", "Tauri")],
    [("postgresql", "PostgreSQL"), ("redis", "Redis"), ("sqlite", "SQLite")],
    [("docker", "Docker"), ("linux", "Linux"), ("cloudflare", "Cloudflare")],
    [("claude", "Claude"), ("prompt", "Codex")],
]
EMAIL, SITE = "contato@kicart.io", "labs.kicart.io"

TEXT = {
    "pt": dict(
        fetch=[("Nome", "Victor Jean"), ("Função", "desenvolvedor de software"), ("Empresa", "KiLabs · criador"),
               ("Local", "Brasil"), ("Linguagens", "Kotlin · Java · TypeScript · Rust"), ("Sistema", "CachyOS (Arch)"),
               ("Shell", "fish/zsh"), ("IA", "Claude · Codex · IA própria (em andamento)")],
        about_cmd="cat sobre.txt",
        about=["sistemas para quem vende: fiscal (NF-e, NFC-e, NFS-e), checkout, PDV e gestão.",
               "do banco de dados e da API ao painel web e ao app desktop, tudo feito por mim."],
        tree_cmd="tree -L 2 ~/projects/kilabs", tree_note="projetos lançados · repositórios privados", tree_root="~/projects/kilabs",
        projects=[("KiCart", "carrinho e checkout para produtos digitais", "painel do vendedor · área do cliente · entrega automática"),
                  ("KiFiscal", "emissor de NF-e, NFC-e e NFS-e", "por API para sistemas e pelo navegador para quem emite na mão"),
                  ("KiBusiness", "ERP e ponto de venda para pequenos negócios", "app desktop com servidor próprio"),
                  ("KiMarket", "ponto de venda para mercadinhos", "leitor de código de barras e balança")],
        tree_total="{n} projetos",
        status_cmd="projects status --in-progress",
        doing=[("ai", "own-ai", "inteligência artificial própria", 6, "em desenvolvimento"),
               ("next", "kilabs-next", "futuros projetos da KiLabs", 2, "em planejamento")],
        stack_keys=["linguagens", "back-end", "web/desktop", "dados", "infra", "ia"],
        contact_cmd="contato", contact=[("e-mail", EMAIL), ("site", SITE)],
    ),
    "en": dict(
        fetch=[("Name", "Victor Jean"), ("Role", "software developer"), ("Company", "KiLabs · founder"),
               ("Location", "Brazil"), ("Languages", "Kotlin · Java · TypeScript · Rust"), ("OS", "CachyOS (Arch)"),
               ("Shell", "fish/zsh"), ("AI", "Claude · Codex · own AI (in progress)")],
        about_cmd="cat about.txt",
        about=["software for sellers: Brazilian invoicing (NF-e, NFC-e, NFS-e), checkout, POS and management.",
               "from the database and the API to the web panel and the desktop app, all built by me."],
        tree_cmd="tree -L 2 ~/projects/kilabs", tree_note="launched projects · private repositories", tree_root="~/projects/kilabs",
        projects=[("KiCart", "cart and checkout for digital products", "seller dashboard · customer area · automatic delivery"),
                  ("KiFiscal", "Brazilian e-invoicing: NF-e, NFC-e and NFS-e", "via API for software, in the browser for manual issuing"),
                  ("KiBusiness", "ERP and point of sale for small businesses", "desktop app with its own server"),
                  ("KiMarket", "point of sale for small grocery stores", "barcode scanner and scale support")],
        tree_total="{n} projects",
        status_cmd="projects status --in-progress",
        doing=[("ai", "own-ai", "my own artificial intelligence", 6, "in development"),
               ("next", "kilabs-next", "upcoming KiLabs projects", 2, "in planning")],
        stack_keys=["languages", "back-end", "web/desktop", "data", "infra", "ai"],
        contact_cmd="contact", contact=[("email", EMAIL), ("website", SITE)],
    ),
}


# ------------------------------------------------------------------ sessão

def session(c, L):
    b = []
    y = 68

    # fetch
    b.append(prompt(y, c, "fetch"))
    y += 30
    b += [t(X + 4, y + i * 19, row, c["water"], "bold") for i, row in enumerate(DROP)]
    xk = 250
    b.append(t(xk, y, "victor", c["water"], "bold") + t(xk + 6 * CH, y, "@", c["text"]) + t(xk + 7 * CH, y, "developer", c["water"], "bold"))
    b.append(t(xk, y + 20, "-" * 16, c["dim"]))
    for i, (k, v) in enumerate(L["fetch"]):
        yy = y + 44 + i * 22
        b.append(t(xk, yy, k, c["warn"], "bold") + t(xk + 11 * CH, yy, v, c["text"]))
    yb = y + 44 + len(L["fetch"]) * 22 - 6
    cols = ["#f85149", "#e3b341", "#3fb950", "#39c5cf", "#58a6ff", "#d2a8ff", "#8b949e", c["text"]]
    b += [f'<rect x="{xk + i * 26}" y="{yb}" width="24" height="14" rx="2" fill="{col}"/>' for i, col in enumerate(cols)]
    y = max(y + len(DROP) * 19, yb + 14) + 34

    # sobre
    b.append(prompt(y, c, L["about_cmd"]))
    for i, line in enumerate(L["about"]):
        b.append(t(X, y + 22 * (i + 1), line, c["text"]))
    y += 22 * len(L["about"]) + 44

    # projetos: tree com ícones na linha (como o eza --icons)
    LH = 22
    b.append(prompt(y, c, L["tree_cmd"], L["tree_note"]))
    y += LH
    b.append(t(X, y, L["tree_root"], c["path"], "bold"))
    name_x = X + 4 * CH + 20  # depois do "├── " e do ícone
    desc_x = X + 20 * CH + 20
    for i, ((kind, col), (name, what, more)) in enumerate(zip(ICONS, L["projects"])):
        last = i == len(L["projects"]) - 1
        a = c[col]
        y += LH
        b.append(t(X, y, "└── " if last else "├── ", c["dim"]))
        b.append(icon(kind, X + 4 * CH, y - 12.5, a, 0.55))
        b.append(t(name_x, y, name.lower() + "/", a, "bold") + t(desc_x, y, what, c["text"]))
        pipe = "    " if last else "│   "
        y += LH
        b.append(t(X, y, pipe + "└── ", c["dim"]) + t(X + 8 * CH, y, more, c["dim"]))
    y += LH
    b.append(t(X, y, L["tree_total"].format(n=len(L["projects"])), c["dim"]))
    y += 40

    # em andamento: status com barra de progresso
    b.append(prompt(y, c, L["status_cmd"]))
    for kind, name, desc, done, state in L["doing"]:
        a = c["warn"] if kind == "ai" else c["accent"]
        y += LH
        b.append(icon(kind, X, y - 12.5, a, 0.55))
        b.append(t(X + 20, y, name, a, "bold") + t(desc_x, y, desc, c["text"]))
        y += LH
        bar = "█" * done + "░" * (20 - done)
        b.append(t(desc_x, y, "[" + bar + "]", a) + t(desc_x + 23 * CH, y, state, c["dim"]))
        y += 8
    y += 36

    # stack: colunas de texto, logo pequeno ao lado de cada nome
    b.append(prompt(y, c, "ls --icons ~/.stack/*"))
    y += 8
    for key, items in zip(L["stack_keys"], LOGO_ROWS):
        y += LH + 4
        b.append(t(X, y, key + "/", c["path"], "bold"))
        cx = X + 14 * CH
        for slug, label in items:
            b.append(logo(slug, cx, y - 12, 14, c))
            b.append(t(cx + 20, y, label.lower().replace(" ", "-"), c["text"]))
            cx += 20 + (len(label) + 3) * CH
    y += 44

    # contato
    b.append(prompt(y, c, L["contact_cmd"]))
    for k, v in L["contact"]:
        y += LH
        b.append(t(X, y, k, c["warn"], "bold") + t(X + 11 * CH, y, v, c["path"]))
    y += 44

    # fim
    b.append(prompt(y, c, ""))
    b.append(f'<rect x="{X + 20 * CH + 2:.1f}" y="{y - 13}" width="8" height="16" fill="{c["text"]}" opacity="0.8"/>')
    h = y + 26
    dots = "".join(f'<circle cx="{20 + i * 18}" cy="18" r="5.5" fill="{col}"/>' for i, col in enumerate(["#ff5f57", "#febc2e", "#28c840"]))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img">'
            f'<rect x="0.5" y="0.5" width="{W - 1}" height="{h - 1}" rx="10" fill="{c["bg"]}" stroke="{c["border"]}"/>'
            f'<path d="M0.5 36 H{W - 0.5}" stroke="{c["border"]}"/>{dots}'
            f'{t(W / 2, 23, "victor@developer: ~", c["title"], size=12, anchor="middle")}{"".join(b)}</svg>')


for old in OUT.rglob("*.svg"):
    old.unlink()
for d in sorted(OUT.glob("*/"), reverse=True):
    d.rmdir()
for lang, L in TEXT.items():
    for name, c in THEMES.items():
        (OUT / f"terminal-{lang}-{name}.svg").write_text(session(c, L))
print("ok:", sorted(p.name for p in OUT.iterdir()))

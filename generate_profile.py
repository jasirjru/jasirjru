"""Build the GitHub profile cards for github.com/jasirjru in Jruva's design.

Colours come from Jruva's design tokens (jruva-public/frontend/src/app/globals.css): a light theme
(cream and terracotta) and a dark theme (chocolate and copper). The README shows the light cards to
GitHub light-mode visitors and the dark cards to dark-mode visitors, as Jruva itself does.
Fonts are Jruva's: Newsreader for headings and figures, Plus Jakarta Sans for text, JetBrains Mono for
labels. GitHub shows cards as images, which cannot fetch web fonts, so each card embeds small subsets
(assets/fonts/*.woff2, Google Fonts, SIL Open Font License).

Standard library only; no API calls. Run: python generate_profile.py  (writes assets/cards/{light,dark}/)
"""
from __future__ import annotations

import base64
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets" / "cards"
FONTS = ROOT / "assets" / "fonts"
WIDTH = 1200

PALETTES = {
    "light": {
        "bg": "#faf5f0", "card": "#ffffff", "card_2": "#faf5f0", "panel": "#efebe4",
        "line": "rgba(168,156,148,0.35)", "ink": "#1a1412", "ink_2": "#3d332e", "muted": "#786c64",
        "accent_2": "#8e4e3b", "accent": "#b46c55", "on_accent": "#faf5f0", "glow": "#b46c55", "text_glow": False,
    },
    "dark": {
        "bg": "#1a1715", "card": "#2a2420", "card_2": "#1a1715", "panel": "#2e2824",
        "line": "rgba(212,126,102,0.22)", "ink": "#faf5f0", "ink_2": "#cfc8c0", "muted": "#a89c94",
        "accent_2": "#e0b8a6", "accent": "#d47e66", "on_accent": "#1a1412", "glow": "#d47e66", "text_glow": True,
    },
}
C: dict = {}  # the active palette, set by use()

# role -> (css family, file); weights are fixed per role so each card embeds at most four small files
FACES = {
    "serif": ("Newsreader", "newsreader-500.woff2", 500),
    "sans": ("Plus Jakarta Sans", "jakarta-400.woff2", 400),
    "sans-bold": ("Plus Jakarta Sans", "jakarta-600.woff2", 600),
    "mono": ("JetBrains Mono", "jetbrains-500.woff2", 500),
}
FALLBACK = {"serif": "Georgia,'Times New Roman',serif", "sans": "'Segoe UI',Helvetica,Arial,sans-serif",
            "sans-bold": "'Segoe UI',Helvetica,Arial,sans-serif", "mono": "Consolas,ui-monospace,monospace"}
_used: set[str] = set()


def use(palette: str) -> None:
    C.clear()
    C.update(PALETTES[palette], name=palette)


def text(x: float, y: float, value: str, *, size: int, color: str, font: str = "sans",
         anchor: str = "start", spacing: float = 0, extra: str = "") -> str:
    _used.add(font)
    family, _, weight = FACES[font]
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="\'{family}\',{FALLBACK[font]}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{spacing}"{extra}>{value}</text>')


def font_css() -> str:
    """@font-face rules for the fonts this card used, then reset for the next card."""
    rules = []
    for role in sorted(_used):
        family, file, weight = FACES[role]
        data = base64.b64encode((FONTS / file).read_bytes()).decode("ascii")
        rules.append(f"@font-face{{font-family:'{family}';font-weight:{weight};src:url(data:font/woff2;base64,{data}) format('woff2')}}")
    _used.clear()
    return "<style>" + "".join(rules) + "</style>"


def shell(height: int, body: list[str], label: str) -> str:
    """A rounded card in the active palette with a soft glow around its border."""
    inset, w, h = 12, WIDTH - 24, height - 24
    soft = C["text_glow"]
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" role="img" aria-label="{escape(label)}">',
        "<defs>" + font_css() + '<linearGradient id="g" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{C["card"]}"/><stop offset="1" stop-color="{C["card_2"]}"/></linearGradient>'
        '<filter id="halo" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="7"/></filter>'
        '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.5" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
        f'<rect x="{inset}" y="{inset}" width="{w}" height="{h}" rx="24" fill="none" stroke="{C["glow"]}" stroke-opacity="{0.45 if soft else 0.3}" stroke-width="3" filter="url(#halo)"/>',
        f'<rect x="{inset}" y="{inset}" width="{w}" height="{h}" rx="24" fill="url(#g)" stroke="{C["glow"]}" stroke-opacity="{0.55 if soft else 0.4}" stroke-width="1.5"/>',
        *body,
        "</svg>",
    ])


def kicker(x: float, y: float, value: str) -> str:
    return text(x, y, escape(value), size=14, color=C["accent"], font="mono", spacing=1.2)


def chip(x: float, y: float, label: str) -> tuple[str, float]:
    width = 26 + len(label) * 8.6
    rect = f'<rect x="{x}" y="{y}" width="{width:.0f}" height="38" rx="19" fill="none" stroke="{C["accent"]}" stroke-opacity="0.6"/>'
    return rect + text(x + width / 2, y + 25, escape(label), size=15, color=C["accent"], font="sans-bold", anchor="middle"), width


# ---------- header ----------
def header_svg() -> str:
    height = 440
    cx, cy, r = 955, 220, 150
    portrait = base64.b64encode((ROOT / "assets" / f"portrait-card-{C['name']}.jpg").read_bytes()).decode("ascii")
    body = [
        f'<g fill="none" stroke="{C["accent"]}" stroke-opacity="0.3">'
        f'<circle cx="{cx}" cy="{cy}" r="196"/><circle cx="{cx}" cy="{cy}" r="176" stroke-dasharray="2 7"/></g>',
        f'<circle cx="{cx + 196}" cy="{cy}" r="7" fill="{C["accent"]}" filter="url(#glow)"/>',
        f'<circle cx="{cx - 139}" cy="{cy - 139}" r="5" fill="{C["panel"]}" stroke="{C["accent"]}"/>',
        f'<clipPath id="p"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>',
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{C["panel"]}"/>',
        f'<image href="data:image/jpeg;base64,{portrait}" x="{cx - 170}" y="{cy - 140}" width="340" height="312" clip-path="url(#p)"/>',
        f'<circle cx="{cx}" cy="{cy}" r="{r + 3}" fill="none" stroke="{C["accent"]}" stroke-width="2" filter="url(#glow)"/>',
        kicker(64, 92, "APPLIED AI ENGINEER  ·  KERALA, INDIA"),
        text(60, 168, "Jasir Abdul Hameed", size=66, color=C["ink"], font="serif", spacing=-1.5),
        text(64, 220, "I build AI systems, then measure", size=24, color=C["accent_2"], font="sans-bold"),
        text(64, 252, "whether they actually work.", size=24, color=C["accent_2"], font="sans-bold"),
    ]
    x = 64
    for label in ("LLM agents", "Search & ranking", "Model evaluation"):
        part, w = chip(x, 290, label)
        body.append(part)
        x += w + 12
    body += [
        f'<circle cx="72" cy="375" r="6" fill="{C["accent"]}" filter="url(#glow)"/>',
        text(88, 381, "Open to AI / ML and Python roles  ·  B.Tech CSE, 2026  ·  available now", size=16, color=C["ink_2"]),
    ]
    return shell(height, body, "Jasir Abdul Hameed, applied AI engineer in Kerala, India. I build AI systems, then measure whether they actually work. Open to AI, ML and Python roles.")


# ---------- buttons ----------
BUTTONS = (("portfolio", "Portfolio", True), ("resume", "Resume", True), ("linkedin", "LinkedIn", False),
           ("huggingface", "Hugging Face", False), ("email", "Email", False))


def button_svg(label: str, primary: bool) -> str:
    width = int(46 + len(label) * 9.8)
    fill = C["accent"] if primary else C["card"]
    color = C["on_accent"] if primary else C["ink"]
    label_svg = text(width / 2, 30, escape(label), size=16, color=color, font="sans-bold", anchor="middle")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 48" width="{width}" height="48" role="img" aria-label="{escape(label)}">'
            f'<defs>{font_css()}</defs>'
            f'<rect x="1" y="1" width="{width - 2}" height="46" rx="23" fill="{fill}" stroke="{C["accent"]}" stroke-opacity="{1 if primary else 0.5}"/>'
            + label_svg + "</svg>")


# ---------- projects ----------
PROJECTS = (
    {
        "slug": "bugtrace", "kicker": "01  ·  AI AGENT  ·  KUBERNETES", "name": "BugTrace", "cta": "Live demo →",
        "lines": ("A local AI agent that investigates a broken system step by step",
                  "and names the root cause, with every step shown."),
        "stack": "Gemma 4 E4B  ·  llama.cpp  ·  Python  ·  FastAPI  ·  Cloud-OpsBench",
        "metrics": (("47", "%", ("exact root cause on 150", "unseen incidents (was 41%)")),
                    ("66", "%", ("right when it says", "it is sure (69 of 104)")),
                    ("3.6", " GB", ("of GPU memory: runs", "free on one laptop"))),
    },
    {
        "slug": "shoprank", "kicker": "02  ·  SEARCH RANKING", "name": "ShopRank", "cta": "Live demo →",
        "lines": ("Re-orders product search so the right product comes first,",
                  "on Amazon's official Shopping Queries test (8,956 searches)."),
        "stack": "PyTorch  ·  DeBERTa-v3  ·  MiniLM  ·  ONNX Runtime  ·  FastAPI",
        "metrics": (("0.867", "", ("nDCG on the official test,", "vs 0.820 for keyword search")),
                    ("74.7", "%", ("exact match at #1,", "vs 62.7% for keyword search")),
                    ("70", " ms", ("per search on a laptop CPU,", "with a 32 MB INT8 model"))),
    },
    {
        "slug": "jruva", "kicker": "03  ·  RAG ASSISTANT  ·  LIVE", "name": "Jruva", "cta": "jruva.in →",
        "lines": ("A document Q&A assistant in public beta that answers from your files",
                  "and keeps answering when an LLM provider fails."),
        "stack": "FastAPI  ·  Next.js  ·  Qdrant  ·  BM25 + RRF  ·  Gemini / Groq / OpenRouter",
        "metrics": (("3", " LLMs", ("providers with circuit-", "breaker failover")),
                    ("0.90", "", ("MRR for hybrid retrieval", "on a 90-query benchmark")),
                    ("Live", "", ("public beta at jruva.in,", "on a 512 MB server"))),
    },
)


def project_svg(p: dict) -> str:
    height = 350
    cta_w = 30 + len(p["cta"]) * 9.2
    glow = ' filter="url(#glow)"' if C["text_glow"] else ""
    body = [
        kicker(48, 64, p["kicker"]),
        text(46, 122, escape(p["name"]), size=48, color=C["ink"], font="serif", spacing=-0.8),
        f'<rect x="{WIDTH - 48 - cta_w:.0f}" y="38" width="{cta_w:.0f}" height="40" rx="20" fill="{C["accent"]}" filter="url(#glow)"/>',
        text(WIDTH - 48 - cta_w / 2, 64, escape(p["cta"]), size=15, color=C["on_accent"], font="sans-bold", anchor="middle"),
        text(48, 162, escape(p["lines"][0]), size=19, color=C["ink_2"]),
        text(48, 190, escape(p["lines"][1]), size=19, color=C["ink_2"]),
        text(48, 224, escape(p["stack"]), size=13, color=C["muted"], font="mono"),
        f'<line x1="48" y1="246" x2="{WIDTH - 48}" y2="246" stroke="{C["line"]}"/>',
    ]
    col = (WIDTH - 96) / 3
    for i, (num, unit, label) in enumerate(p["metrics"]):
        x = 48 + i * col + (24 if i else 0)
        if i:
            body.append(f'<line x1="{48 + i * col}" y1="266" x2="{48 + i * col}" y2="326" stroke="{C["line"]}"/>')
        figure = f'{escape(num)}<tspan font-size="22" fill="{C["accent_2"]}" letter-spacing="0">{escape(unit)}</tspan>'
        body.append(text(x, 302, figure, size=46, color=C["accent"], font="serif", spacing=-0.5, extra=glow))
        body.append(text(x + 150, 289, escape(label[0]), size=14, color=C["muted"]))
        body.append(text(x + 150, 310, escape(label[1]), size=14, color=C["muted"]))
    alt = f"{p['name']}: {' '.join(p['lines'])} " + "; ".join(f"{n}{u} {' '.join(l)}" for n, u, l in p["metrics"])
    return shell(height, body, alt)


# ---------- how I work ----------
PRINCIPLES = (("Evidence first", ("Every result links to the data,", "scripts and tests behind it.")),
              ("Failures shown", ("Misses sit next to the wins,", "with what I would fix next.")),
              ("Tested once", ("Test sets are kept aside", "and scored a single time.")))


def principles_svg() -> str:
    height = 214
    body = [kicker(48, 62, "HOW I WORK")]
    col = (WIDTH - 96) / 3
    for i, (title, lines) in enumerate(PRINCIPLES):
        x = 48 + i * col + (24 if i else 0)
        if i:
            body.append(f'<line x1="{48 + i * col}" y1="92" x2="{48 + i * col}" y2="180" stroke="{C["line"]}"/>')
        body += [text(x, 114, f"0{i + 1}", size=14, color=C["accent"], font="mono"),
                 text(x + 34, 116, escape(title), size=26, color=C["ink"], font="serif"),
                 text(x, 152, escape(lines[0]), size=16, color=C["ink_2"]),
                 text(x, 176, escape(lines[1]), size=16, color=C["ink_2"])]
    return shell(height, body, "How I work: " + "; ".join(f"{t}: {' '.join(l)}" for t, l in PRINCIPLES))


# ---------- tools ----------
TOOLS = (("AI / ML", "PyTorch  ·  Hugging Face  ·  ONNX Runtime  ·  llama.cpp  ·  scikit-learn"),
         ("LLM apps", "RAG  ·  agents  ·  evaluation  ·  QLoRA fine-tuning"),
         ("Build", "Python  ·  FastAPI  ·  Pydantic  ·  Next.js  ·  GitHub Actions  ·  pytest"),
         ("Data", "Qdrant  ·  PostgreSQL  ·  BM25"))


def tools_svg() -> str:
    height = 92 + len(TOOLS) * 42
    body = [kicker(48, 62, "TOOLS I USE")]
    for i, (key, value) in enumerate(TOOLS):
        y = 104 + i * 42
        body += [text(48, y, escape(key), size=17, color=C["accent_2"], font="sans-bold"),
                 text(220, y, escape(value), size=16, color=C["ink_2"])]
        if i < len(TOOLS) - 1:
            body.append(f'<line x1="48" y1="{y + 17}" x2="{WIDTH - 48}" y2="{y + 17}" stroke="{C["line"]}"/>')
    return shell(height, body, "Tools I use: " + "; ".join(f"{k}: {v.replace('  ·  ', ', ')}" for k, v in TOOLS))


def write(folder: Path, name: str, content: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(content + "\n", encoding="utf-8")


def main() -> None:
    for palette in PALETTES:
        use(palette)
        folder = OUT / palette
        write(folder, "header.svg", header_svg())
        for slug, label, primary in BUTTONS:
            write(folder, f"btn_{slug}.svg", button_svg(label, primary))
        for p in PROJECTS:
            write(folder, f"project_{p['slug']}.svg", project_svg(p))
        write(folder, "principles.svg", principles_svg())
        write(folder, "tools.svg", tools_svg())
        print(f"{palette}: {len(list(folder.glob('*.svg')))} cards in {folder}")


if __name__ == "__main__":
    main()

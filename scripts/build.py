#!/usr/bin/env python3
"""プロフィール README 用の SVG（ライト / ダーク）を生成する。

使い方: python3 scripts/build.py   → assets/ に SVG を書き出す
内容を変えるときは、下の PROFILE / STACK / PROJECTS を編集して再実行する。
"""
import random
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
W = 1200

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Hiragino Sans', 'Noto Sans JP', 'Yu Gothic', sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "light": dict(bg1="#F5F8FE", bg2="#E7EEFA", card="#FFFFFF", ink="#0E1A2B", sub="#55627A",
                  faint="#8A97AE", line="#D6E0F0", accent="#2F6BEF", accent2="#7FA6F7",
                  chip="#EEF3FC", chipline="#D3DFF3", star="#9DB6E8"),
    "dark": dict(bg1="#0A0F1E", bg2="#121B34", card="#0F1628", ink="#E9EEFB", sub="#9AA8C6",
                 faint="#66748F", line="#25304C", accent="#7EA8FF", accent2="#3E63B8",
                 chip="#162039", chipline="#2A3757", star="#C9D6F5"),
}

PROFILE = {
    "handle": "~/sora0613",
    "name": "Sora",
    "role": "Backend Engineer  ·  PHP / Laravel",
    "side": "Go  /  React  /  Flutter  /  SwiftUI   — in personal projects",
    "about_en": [
        "I'm a backend engineer building web applications with PHP and Laravel.",
        "In personal projects, I've also worked with Go, React, Flutter, and SwiftUI.",
        "I enjoy learning new technologies and turning ideas into working products.",
    ],
    "about_ja": [
        "バックエンドエンジニアとして、PHP / Laravel で Web アプリケーションを開発しています。",
        "個人開発では Go、React、Flutter、SwiftUI も使ってきました。",
        "新しい技術を学び、アイデアを形にすることが好きです。",
    ],
}

STACK = [
    ("Backend", ["PHP", "Laravel", "Go", "Python"]),
    ("Frontend", ["TypeScript", "JavaScript", "React", "HTML", "CSS"]),
    ("Mobile", ["Flutter", "SwiftUI"]),
    ("Data / Infra", ["MySQL", "Nginx", "Docker", "Firebase"]),
    ("Tools", ["Git", "GitHub", "PhpStorm"]),
]

LANG_COLOR = {"PHP": "#7A86B8", "TypeScript": "#3178C6", "Go": "#00ADD8", "Python": "#3572A5",
              "JavaScript": "#E0C341", "HTML": "#E34C26", "CSS": "#663399"}

# (repo名, 言語, 説明, 公開URLがあれば表示用ラベル)
PROJECTS = [
    ("RecruitCompanyCompare", "TypeScript", "上場企業の公開データをもとに、指定した条件を満たすかを確認できる就活向けPWA。", "Live"),
    ("InventoryController", "PHP", "家の食材の在庫を一括で管理。買い物リストや在庫一覧を人と共有できます。", None),
    ("QBox", "PHP", "SNSで匿名の質問を送れる Web アプリ。", None),
    ("Laravel-Share-Playlists", "PHP", "プラットフォームを問わないプレイリストを作成・共有できます。", None),
    ("go_article_api", "Go", "記事の投稿・取得ができる API の実装。", None),
    ("ReactWeatherNews", "TypeScript", "React で作った天気予報サイト。", "Live"),
]


def text_width(s: str, size: float) -> float:
    return sum(size * (1.0 if ord(c) > 0x2E80 else 0.56) for c in s)


def wrap(s: str, size: float, max_w: float) -> list[str]:
    lines, cur = [], ""
    for c in s:
        if text_width(cur + c, size) > max_w:
            lines.append(cur)
            cur = c
        else:
            cur += c
    if cur:
        lines.append(cur)
    return lines


def svg(h: int, body: str, t: dict, w: int = W, title: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f'<title>{escape(title)}</title>'
            f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{t["bg1"]}"/><stop offset="1" stop-color="{t["bg2"]}"/></linearGradient></defs>'
            f'{body}</svg>\n')


def frame(w: int, h: int, t: dict) -> str:
    return f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="url(#bg)" stroke="{t["line"]}"/>'


def label(x: int, y: int, num: str, name: str, t: dict) -> str:
    return (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="15" letter-spacing="2" fill="{t["accent"]}">{num}</text>'
            f'<line x1="{x+34}" y1="{y-5}" x2="{x+62}" y2="{y-5}" stroke="{t["accent"]}" stroke-width="1.5"/>'
            f'<text x="{x+74}" y="{y}" font-family="{MONO}" font-size="15" letter-spacing="2" fill="{t["sub"]}">{escape(name.upper())}</text>')


def hero(t: dict, mode: str) -> str:
    h = 340
    rng = random.Random(613)
    deco = []
    cx, cy = 1040, 420  # 地平線の中心（右下の外）
    for i, r in enumerate([150, 220, 290, 360, 430]):
        deco.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["line"]}" stroke-width="1"'
                    f'{" stroke-dasharray=\"2 7\"" if i % 2 else ""}/>')
    deco.append(f'<circle cx="{cx}" cy="{cy}" r="150" fill="{t["accent2"]}" opacity="{0.35 if mode == "dark" else 0.22}"/>')
    # 軌道上の小さな点
    deco.append(f'<circle cx="{cx-209}" cy="{cy-208}" r="5" fill="{t["accent"]}"/>')
    deco.append(f'<circle cx="{cx+120}" cy="{cy-339}" r="3.5" fill="{t["accent"]}" opacity="0.7"/>')
    for _ in range(46 if mode == "dark" else 22):
        x, y = rng.uniform(620, 1180), rng.uniform(20, 300)
        r = rng.choice([0.8, 1.0, 1.2, 1.6])
        deco.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{t["star"]}" opacity="{rng.uniform(0.35, 0.95):.2f}"/>')
    body = (frame(W, h, t) + f'<clipPath id="c"><rect x="1" y="1" width="{W-2}" height="{h-2}" rx="17"/></clipPath>'
            f'<g clip-path="url(#c)">{"".join(deco)}</g>'
            f'<text x="64" y="86" font-family="{MONO}" font-size="16" letter-spacing="1" fill="{t["accent"]}">{PROFILE["handle"]}</text>'
            f'<text x="60" y="182" font-family="{SANS}" font-size="92" font-weight="700" letter-spacing="-2" fill="{t["ink"]}">{PROFILE["name"]}</text>'
            f'<rect x="64" y="208" width="44" height="3" rx="1.5" fill="{t["accent"]}"/>'
            f'<text x="64" y="252" font-family="{SANS}" font-size="26" font-weight="500" fill="{t["ink"]}">{escape(PROFILE["role"])}</text>'
            f'<text x="64" y="288" font-family="{MONO}" font-size="15" fill="{t["sub"]}">{escape(PROFILE["side"])}</text>')
    return svg(h, body, t, title=f'{PROFILE["name"]} — {PROFILE["role"]}')


def about(t: dict) -> str:
    h = 300
    parts = [frame(W, h, t), label(56, 62, "01", "About", t)]
    y = 112
    for s in PROFILE["about_en"]:
        parts.append(f'<text x="56" y="{y}" font-family="{SANS}" font-size="20" fill="{t["ink"]}">{escape(s)}</text>')
        y += 32
    y += 14
    parts.append(f'<line x1="56" y1="{y-22}" x2="1144" y2="{y-22}" stroke="{t["line"]}"/>')
    for s in PROFILE["about_ja"]:
        parts.append(f'<text x="56" y="{y+6}" font-family="{SANS}" font-size="16" fill="{t["sub"]}">{escape(s)}</text>')
        y += 27
    return svg(h, "".join(parts), t, title="About: " + " ".join(PROFILE["about_en"]))


def stack(t: dict) -> str:
    row_h = 52
    h = 100 + row_h * len(STACK) + 10
    parts = [frame(W, h, t), label(56, 62, "02", "Stack", t)]
    y = 100
    for cat, items in STACK:
        parts.append(f'<text x="56" y="{y+26}" font-family="{MONO}" font-size="15" fill="{t["sub"]}">{escape(cat)}</text>')
        x = 250
        for it in items:
            w = text_width(it, 16) + 34
            parts.append(f'<rect x="{x}" y="{y+4}" width="{w:.0f}" height="34" rx="17" fill="{t["chip"]}" stroke="{t["chipline"]}"/>'
                         f'<text x="{x + w/2:.0f}" y="{y+27}" text-anchor="middle" font-family="{SANS}" font-size="16" font-weight="500" fill="{t["ink"]}">{escape(it)}</text>')
            x += w + 10
        if cat != STACK[-1][0]:
            parts.append(f'<line x1="250" y1="{y+row_h-2}" x2="1144" y2="{y+row_h-2}" stroke="{t["line"]}" stroke-dasharray="2 6"/>')
        y += row_h
    alt = "Stack — " + " / ".join(f"{c}: {', '.join(i)}" for c, i in STACK)
    return svg(h, "".join(parts), t, title=alt)


def section(t: dict, num: str, name: str) -> str:
    h = 76
    body = (label(8, 48, num, name, t) + f'<line x1="200" y1="43" x2="{W-8}" y2="43" stroke="{t["line"]}"/>')
    return svg(h, body, t, title=name)


def tile(t: dict, name: str, lang: str, desc: str, live: str | None) -> str:
    # 外枠に余白（G）を持たせ、50% 幅で横に2枚並べたときに隙間ができるようにする
    G = 8
    w, h = 600, 236
    x0, y0, x1, y1 = G, G, w - G, h - G
    parts = [f'<rect x="{x0+0.5}" y="{y0+0.5}" width="{x1-x0-1}" height="{y1-y0-1}" rx="16" fill="url(#bg)" stroke="{t["line"]}"/>',
             f'<text x="{x0+32}" y="{y0+56}" font-family="{SANS}" font-size="27" font-weight="700" fill="{t["ink"]}">{escape(name)}</text>',
             f'<text x="{x1-32}" y="{y0+54}" text-anchor="end" font-family="{MONO}" font-size="20" fill="{t["faint"]}">↗</text>']
    y = y0 + 98
    for line in wrap(desc, 17, x1 - x0 - 64)[:3]:
        parts.append(f'<text x="{x0+32}" y="{y}" font-family="{SANS}" font-size="17" fill="{t["sub"]}">{escape(line)}</text>')
        y += 28
    parts.append(f'<circle cx="{x0+38}" cy="{y1-34}" r="6" fill="{LANG_COLOR.get(lang, t["accent"])}"/>'
                 f'<text x="{x0+52}" y="{y1-28}" font-family="{MONO}" font-size="15" fill="{t["sub"]}">{escape(lang)}</text>')
    if live:
        parts.append(f'<rect x="{x1-102}" y="{y1-52}" width="70" height="28" rx="14" fill="none" stroke="{t["accent"]}"/>'
                     f'<text x="{x1-67}" y="{y1-32}" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{t["accent"]}">{live}</text>')
    return svg(h, "".join(parts), t, w=w, title=f"{name} — {desc} ({lang})")


def footer(t: dict) -> str:
    h = 120
    body = (frame(W, h, t) +
            f'<text x="56" y="70" font-family="{SANS}" font-size="30" font-weight="700" fill="{t["ink"]}">Sora</text>'
            f'<text x="148" y="70" font-family="{MONO}" font-size="16" fill="{t["sub"]}">s0r4.jp</text>'
            f'<text x="{W-56}" y="70" text-anchor="end" font-family="{MONO}" font-size="15" fill="{t["faint"]}">thanks for stopping by</text>')
    return svg(h, body, t, title="Sora — s0r4.jp")


def link_pill(t: dict, text: str) -> str:
    w = int(text_width(text, 15) + 48)
    h = 40
    body = (f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="20" fill="{t["card"]}" stroke="{t["line"]}"/>'
            f'<circle cx="22" cy="20" r="4" fill="{t["accent"]}"/>'
            f'<text x="34" y="25" font-family="{MONO}" font-size="15" fill="{t["ink"]}">{escape(text)}</text>')
    return svg(h, body, t, w=w, title=text)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    for mode, t in THEMES.items():
        files = {
            "hero": hero(t, mode), "about": about(t), "stack": stack(t), "footer": footer(t),
            "section-projects": section(t, "03", "Projects"),
            "section-activity": section(t, "04", "Activity"),
            "link-portfolio": link_pill(t, "Portfolio  s0r4.jp"),
            "link-mail": link_pill(t, "Email"),
        }
        for p in PROJECTS:
            files[f"tile-{p[0].lower()}"] = tile(t, *p)
        for name, content in files.items():
            (OUT / f"{name}-{mode}.svg").write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()

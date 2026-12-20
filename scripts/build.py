#!/usr/bin/env python3
"""プロフィール README 用の SVG（ライト / ダーク）を生成する。

使い方: python3 scripts/build.py   → assets/ に SVG を書き出す
内容を変えるときは、下の PROFILE / STACK / PROJECTS を編集して再実行する。

Activity カードは GitHub API から集計する。環境変数 GITHUB_TOKEN が無いときは作らない
（既存の activity-*.svg をそのまま残す）。GitHub Actions で1時間ごとに更新する。
"""
import json
import os
import random
import urllib.request
from datetime import date, timedelta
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

LOGIN = "Sora0613"
# Activity のヒートマップの濃淡（0件 → 多い）
HEAT = {
    "light": ["#E3EAF6", "#B9CDF5", "#84A8F1", "#4E80EA", "#2858C9"],
    "dark": ["#161F37", "#22396C", "#30529C", "#4B76D4", "#7EA8FF"],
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

# (表示名, 説明, 下部に出すラベル, Live表示)
PROJECTS = [
    ("nigiwai（賑わい）",
     "マイクラ（Minecraft）のサーバーリスト。Java 版・統合版のサーバーを、曜日と時間ごとの人数、5 問の相性診断、遊び方の地図から探せます。",
     "nigiwai.info", "Live"),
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


def tile(t: dict, name: str, desc: str, foot: str, live: str | None) -> str:
    h = 230
    parts = [frame(W, h, t),
             f'<text x="56" y="76" font-family="{SANS}" font-size="34" font-weight="700" fill="{t["ink"]}">{escape(name)}</text>',
             f'<text x="{W-56}" y="72" text-anchor="end" font-family="{MONO}" font-size="22" fill="{t["faint"]}">↗</text>']
    y = 124
    for line in wrap(desc, 19, W - 112)[:3]:
        parts.append(f'<text x="56" y="{y}" font-family="{SANS}" font-size="19" fill="{t["sub"]}">{escape(line)}</text>')
        y += 32
    parts.append(f'<circle cx="62" cy="{h-40}" r="5" fill="{t["accent"]}"/>'
                 f'<text x="76" y="{h-34}" font-family="{MONO}" font-size="16" fill="{t["sub"]}">{escape(foot)}</text>')
    if live:
        parts.append(f'<rect x="{W-128}" y="{h-58}" width="72" height="30" rx="15" fill="none" stroke="{t["accent"]}"/>'
                     f'<text x="{W-92}" y="{h-37}" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{t["accent"]}">{live}</text>')
    return svg(h, "".join(parts), t, title=f"{name} — {desc}")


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


QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
      totalPullRequestContributions
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes { stargazerCount languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } } }
    }
  }
}
"""


def fetch_activity(token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    if "errors" in res:
        raise RuntimeError(res["errors"])
    u = res["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    langs: dict[str, list] = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, [0, e["node"]["color"] or "#8A97AE"])[0] += e["size"]
    return {
        "total": cal["totalContributions"],
        "days": days,
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "prs": u["contributionsCollection"]["totalPullRequestContributions"],
        "langs": sorted(((n, v[0], v[1]) for n, v in langs.items()), key=lambda x: -x[1]),
    }


def streaks(days: list[tuple[str, int]], today: date) -> tuple[int, int]:
    """(現在の連続日数, 最長の連続日数)。今日がまだ0件なら昨日から数える。"""
    counts = {d: c for d, c in days}
    longest = run = 0
    for _, c in days:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    cur, d = 0, today
    if counts.get(d.isoformat(), 0) == 0:
        d -= timedelta(days=1)
    while counts.get(d.isoformat(), 0) > 0:
        cur += 1
        d -= timedelta(days=1)
    return cur, longest


def level(c: int, mx: int) -> int:
    """0件は0、それ以外は上位5%の値を基準に1〜4の4段階。"""
    if c <= 0:
        return 0
    r = c / max(mx, 1)
    return 1 if r <= 0.25 else 2 if r <= 0.5 else 3 if r <= 0.75 else 4


def activity(t: dict, mode: str, a: dict, today: date) -> str:
    h = 550
    parts = [frame(W, h, t), label(56, 62, "04", "Activity", t)]
    cur, longest = streaks(a["days"], today)
    metrics = [(f'{a["total"]:,}', "contributions / last year"), (f"{cur}", "current streak (days)"),
               (f"{longest}", "longest streak (days)"), (f'{a["repos"]}', "public repositories"),
               (f'{a["stars"]}', "stars")]
    colw = (W - 112) / len(metrics)
    for i, (v, k) in enumerate(metrics):
        x = 56 + i * colw
        parts.append(f'<text x="{x:.0f}" y="132" font-family="{SANS}" font-size="38" font-weight="700" fill="{t["ink"]}">{v}</text>'
                     f'<text x="{x:.0f}" y="160" font-family="{MONO}" font-size="13" fill="{t["sub"]}">{escape(k)}</text>')
    # ヒートマップ（週ごとに縦7マス）
    days = a["days"]
    first = date.fromisoformat(days[0][0])
    pad = (first.weekday() + 1) % 7  # 日曜始まり
    mx = sorted(c for _, c in days)[int(len(days) * 0.95)] or 1
    cell, gap = 17, 3.6
    weeks = (pad + len(days) + 6) // 7
    x0 = 56 + ((W - 112) - (weeks * (cell + gap) - gap)) / 2
    y0 = 228
    for i, (d, c) in enumerate(days):
        k = i + pad
        x, y = x0 + (k // 7) * (cell + gap), y0 + (k % 7) * (cell + gap)
        parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="4" fill="{HEAT[mode][level(c, mx)]}"/>')
    # 月ラベル
    last_m = None
    for i, (d, _) in enumerate(days):
        dd = date.fromisoformat(d)
        if dd.day <= 7 and dd.month != last_m and (i + pad) % 7 == 0:
            last_m = dd.month
            x = x0 + ((i + pad) // 7) * (cell + gap)
            parts.append(f'<text x="{x:.1f}" y="{y0-12}" font-family="{MONO}" font-size="12" fill="{t["faint"]}">{dd.strftime("%b")}</text>')
    # 言語の比率バー
    langs = a["langs"][:6]
    total = sum(b for _, b, _ in a["langs"]) or 1
    by = 424
    parts.append(f'<text x="56" y="{by-14}" font-family="{MONO}" font-size="13" fill="{t["sub"]}">languages by code size (public repos)</text>')
    parts.append(f'<clipPath id="lb"><rect x="56" y="{by}" width="{W-112}" height="12" rx="6"/></clipPath><g clip-path="url(#lb)">')
    x = 56.0
    for n, b, col in langs:
        w = (W - 112) * b / total
        parts.append(f'<rect x="{x:.1f}" y="{by}" width="{w:.1f}" height="12" fill="{col}"/>')
        x += w
    parts.append(f'<rect x="{x:.1f}" y="{by}" width="{max(0, W-56-x):.1f}" height="12" fill="{t["line"]}"/></g>')
    lx, ly = 56.0, by + 50
    for n, b, col in langs:
        txt = f"{n} {100*b/total:.1f}%"
        wv = text_width(txt, 15) + 44
        if lx + wv > W - 56:
            lx, ly = 56.0, ly + 30
        parts.append(f'<circle cx="{lx+6:.1f}" cy="{ly-5}" r="6" fill="{col}"/>'
                     f'<text x="{lx+20:.1f}" y="{ly}" font-family="{SANS}" font-size="15" fill="{t["ink"]}">{escape(n)}'
                     f'<tspan fill="{t["sub"]}" font-family="{MONO}" font-size="13"> {100*b/total:.1f}%</tspan></text>')
        lx += wv
    parts.append(f'<text x="{W-56}" y="{h-28}" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t["faint"]}">updated {today.isoformat()}</text>')
    alt = (f'Activity — {a["total"]:,} contributions in the last year, current streak {cur} days, '
           f'{a["repos"]} public repositories, {a["stars"]} stars. Languages: '
           + ", ".join(f"{n} {100*b/total:.1f}%" for n, b, _ in langs))
    return svg(h, "".join(parts), t, title=alt)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    token = os.environ.get("GITHUB_TOKEN")
    act = fetch_activity(token) if token else None
    today = date.today()
    for mode, t in THEMES.items():
        files = {
            "hero": hero(t, mode), "about": about(t), "stack": stack(t), "footer": footer(t),
            "section-projects": section(t, "03", "Projects"),
            "link-portfolio": link_pill(t, "Portfolio  s0r4.jp"),
            "link-mail": link_pill(t, "Email"),
        }
        files["tile-nigiwai"] = tile(t, *PROJECTS[0])
        if act:
            files["activity"] = activity(t, mode, act, today)
        for name, content in files.items():
            (OUT / f"{name}-{mode}.svg").write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()

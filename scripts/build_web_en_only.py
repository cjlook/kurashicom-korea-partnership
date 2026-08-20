#!/usr/bin/env python3
"""Regenerate English web slides (Kurashicom brand, no Brandlogy)."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(Path(__file__).parent))

from generate_brandlogy_slides import (  # noqa: E402
    CONTENT,
    CHAPTERS,
    SUB_EN,
    esc,
    ul,
    parse_step,
    LABELS,
)

KRC_LOGO = "../assets/kurashicom/logo_typo.svg"
KRC_HERO = "../assets/kurashicom/TOP_PC-scaled.jpg"


def format_url_host(url: str) -> str:
    return url.replace("https://", "").replace("http://", "").rstrip("/")


def build_html_web_en(chapter, title, subtitle, page, body, body_class=""):
    extra = f" {body_class}" if body_class else ""
    if subtitle and str(subtitle).strip():
        subtitle_html = f'<div class="zone-subtitle"><p>{esc(subtitle)}</p></div>'
    else:
        subtitle_html = ""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<link rel="stylesheet" href="../brandlogy-slide.css">
<link rel="stylesheet" href="../web-slide-en.css">
<link rel="stylesheet" href="../kurashicom-theme-en.css">
</head>
<body class="slide kurashicom-deck{extra}">
<div class="zone-header">
  <div class="chapter"><p>{esc(chapter)}</p></div>
  <div class="krc-logo"><img src="{KRC_LOGO}" alt="Kurashicom" /></div>
</div>
<div class="zone-headline"><p>{esc(title)}</p></div>
{subtitle_html}
<div class="zone-body">{body}</div>
<div class="zone-footer">
  <div class="page"><p>{page}</p></div>
</div>
</body></html>"""


def render_cover_web(slide: dict) -> str:
    sub = slide.get("subtitle", "")
    tagline = slide.get("tagline", "")
    tagline_html = f'<div class="krc-tagline"><p>{esc(tagline)}</p></div>' if tagline else ""
    return (
        f'<div class="cover-hero cover-krc">'
        f'<div class="big"><p>{esc(slide["title"])}</p></div>'
        f'<div class="lead"><p>{esc(sub)}</p></div>'
        f"{tagline_html}</div>"
    )


def render_entity_web(slide: dict) -> str:
    parent = slide.get("parent", {})
    units = slide["units"]
    hide_parent = slide.get("hide_parent", False)
    connect = "".join("<span></span>" for _ in units)

    cards = ""
    for u in units:
        url = ""
        if u.get("url"):
            host = format_url_host(u["url"])
            url = f'<div class="unit-url"><p><a href="{esc(u["url"])}">{esc(host)}</a></p></div>'
        unit_lines = "".join(
            f'<div class="unit-line"><p>{esc(ln)}</p></div>' for ln in u.get("lines", [])
        )
        since_html = f'<div class="unit-since"><p>Since {esc(u["since"])}</p></div>'
        cards += (
            f'<div class="entity-unit">'
            f'<div class="un"><p>{esc(u["name"])}</p></div>'
            f'<div class="utag"><p>{esc(u["tag"])}</p></div>'
            f'<div class="unit-body">{unit_lines}{url}{since_html}</div></div>'
        )

    diagram_cls = "entity-diagram entity-companies" + (" entity-no-parent" if hide_parent else "")
    parent_html = ""
    if not hide_parent and parent.get("title"):
        parent_html = (
            f'<div class="entity-parent">'
            f'<div class="pt"><p>{esc(parent["title"])}</p></div>'
            f'<div class="pl"><p>{esc(parent.get("lead", ""))}</p></div></div>'
        )
    connect_html = f'<div class="entity-connect">{connect}</div>' if not hide_parent else ""

    sow = slide.get("sowhat", "")
    sow_html = f'<div class="sowhat"><p>{esc(sow)}</p></div>' if sow else ""

    return (
        f'<div class="{diagram_cls}">'
        f"{parent_html}{connect_html}"
        f'<div class="entity-units entity-units-{len(units)}">{cards}</div>'
        f"{sow_html}</div>"
    )


def render_trust_cards(slide: dict) -> str:
    cards = ""
    for c in slide["cards"]:
        cards += (
            f'<div class="trust-card">'
            f'<div class="tc-head"><p>{esc(c["heading"])}</p></div>'
            f'<div class="tc-body"><p>{esc(c["text"])}</p></div></div>'
        )
    sow = slide.get("sowhat", "")
    return f'<div class="trust-grid">{cards}</div><div class="sowhat"><p>{esc(sow)}</p></div>'


def render_collaboration_combined(slide: dict) -> str:
    candidates = "".join(
        f'<div class="candidate-card"><p>{esc(item)}</p></div>'
        for item in slide["candidates"]
    )
    stages = ""
    for i, item in enumerate(slide["phases"], 1):
        label, desc = parse_step(item)
        stages += (
            f'<div class="stage">'
            f'<div class="n"><p>{i}</p></div>'
            f'<div class="t"><p>{esc(label)}</p></div>'
            f'<div class="d"><p>{esc(desc)}</p></div></div>'
        )
    sow = slide.get("sowhat", "")
    return (
        f'<div class="collab-combined">'
        f'<div class="collab-left">'
        f'<div class="collab-label"><p>Candidates</p></div>'
        f'<div class="candidates-grid collab-grid">{candidates}</div></div>'
        f'<div class="collab-right">'
        f'<div class="collab-label"><p>{esc(slide.get("phases_label", "Phased model"))}</p></div>'
        f'<div class="flow flow-compact">{stages}</div></div>'
        f'<div class="sowhat collab-sow"><p>{esc(sow)}</p></div>'
        f"</div>"
    )


def render_bullets_web(slide: dict) -> str:
    lb = LABELS["en"]
    sow = slide.get("sowhat", lb["sow_bullets"])
    return (
        f'<div class="card" style="flex:1;"><h3><p>{lb["key_points"]}</p></h3>{ul(slide["items"])}</div>'
        f'<div class="sowhat"><p>{esc(sow)}</p></div>'
    )


def render_steps_web(slide: dict) -> str:
    stages = ""
    for i, item in enumerate(slide["items"], 1):
        label, desc = parse_step(item)
        stages += (
            f'<div class="stage"><div class="n"><p>{i}</p></div>'
            f'<div class="t"><p>{esc(label)}</p></div>'
            f'<div class="d"><p>{esc(desc)}</p></div></div>'
        )
    sow = slide.get("sowhat", LABELS["en"]["sow_steps"])
    return f'<div class="flow">{stages}</div><div class="sowhat"><p>{esc(sow)}</p></div>'


def render_operations_combined(slide: dict) -> str:
    operations = ""
    for i, item in enumerate(slide["operations"], 1):
        label, desc = parse_step(item)
        operations += (
            f'<div class="operation-mini">'
            f'<div class="mini-number"><p>{i}</p></div>'
            f'<div class="mini-title"><p>{esc(label)}</p></div>'
            f'<div class="mini-desc"><p>{esc(desc)}</p></div></div>'
        )

    phases = ""
    for i, item in enumerate(slide["phases"], 1):
        label, desc = parse_step(item)
        phases += (
            f'<div class="phase-mini">'
            f'<div class="phase-number"><p>{i}</p></div>'
            f'<div class="phase-title"><p>{esc(label)}</p></div>'
            f'<div class="phase-desc"><p>{esc(desc)}</p></div></div>'
        )

    sow = slide.get("sowhat", "")
    sow_html = f'<div class="sowhat operations-sow"><p>{esc(sow)}</p></div>' if sow else ""

    return (
        f'<div class="operations-combined">'
        f'<section class="combined-section operations-section">'
        f'<div class="combined-label"><p>Operating capabilities</p></div>'
        f'<div class="operations-mini-grid">{operations}</div></section>'
        f'<section class="combined-section phases-section">'
        f'<div class="combined-label"><p>{esc(slide.get("phases_label", "Example phased model"))}</p></div>'
        f'<div class="phase-mini-grid">{phases}</div></section>'
        f'{sow_html}'
        f'</div>'
    )


def render_awareness_proposal(slide: dict) -> str:
    stamp_html = (
        f'<div class="example-stamp">'
        f'<div class="stamp-main"><p>{esc(slide.get("stamp", "Example"))}</p></div>'
        f'<div class="stamp-sub"><p>{esc(slide.get("stamp_sub", "Post-entry case"))}</p></div>'
        f'</div>'
    )
    fit_cards = ""
    for i, item in enumerate(slide["fit"], 1):
        fit_cards += (
            f'<article class="awareness-fit-card">'
            f'<div class="awareness-fit-number"><p>0{i}</p></div>'
            f'<div class="awareness-fit-heading"><p>{esc(item["heading"])}</p></div>'
            f'<div class="awareness-fit-text"><p>{esc(item["text"])}</p></div>'
            f'</article>'
        )

    activation_steps = ""
    for i, item in enumerate(slide["activation"], 1):
        activation_steps += (
            f'<article class="activation-step">'
            f'<div class="activation-number"><p>{i}</p></div>'
            f'<div class="activation-copy">'
            f'<div class="activation-heading"><p>{esc(item["heading"])}</p></div>'
            f'<div class="activation-text"><p>{esc(item["text"])}</p></div>'
            f'</div></article>'
        )

    source_links = " · ".join(
        f'<a href="{esc(item["url"])}">{esc(item["label"])}</a>'
        for item in slide.get("sources", [])
    )
    sources_html = (
        f'<div class="awareness-sources"><p>Reference: {source_links}</p></div>'
        if source_links
        else ""
    )

    return (
        f'<div class="awareness-proposal">'
        f'{stamp_html}'
        f'<section class="awareness-fit-grid">{fit_cards}</section>'
        f'<section class="awareness-activation">'
        f'<div class="activation-intro">'
        f'<div class="activation-label"><p>Sample activation</p></div>'
        f'<div class="activation-title"><p>{esc(slide["activation_title"])}</p></div>'
        f'<div class="activation-note"><p>{esc(slide["activation_note"])}</p></div>'
        f'</div>'
        f'<div class="activation-steps">{activation_steps}</div>'
        f'</section>'
        f'<div class="sowhat awareness-sow"><p>{esc(slide["sowhat"])}</p></div>'
        f'{sources_html}'
        f'</div>'
    )


def render_quote_web(slide: dict) -> str:
    attribution = slide.get("attribution", "")
    attribution_html = f'<div class="a"><p>- {esc(attribution)}</p></div>' if attribution else ""
    return (
        f'<div class="quote-box">'
        f'<div class="q"><p>{esc(slide["quote"])}</p></div>'
        f'{attribution_html}</div>'
    )


def enhance_body(slide: dict, body: str) -> str:
    if slide["type"] == "quote" and slide.get("badge") != "CLOSING":
        body = body.replace('class="quote-box"', 'class="quote-box quote-krc"', 1)
        body = (
            f'<div class="quote-with-visual">{body}'
            f'<div class="quote-visual"><img src="{KRC_HERO}" alt="Kurashicom lifestyle" /></div></div>'
        )
    return body


def render_web_en(slide, page):
    badge = slide.get("badge", "")
    chapter_label = CHAPTERS.get(badge, badge).split("·", 1)[-1].strip()
    ch = slide.get("chapter", f"{page:02d} · {chapter_label}")
    title = slide["title"]
    t = slide["type"]
    sub = slide.get("subtitle", SUB_EN.get(t, ""))
    extra = ""

    if t == "quote":
        sub = ""
        if slide.get("badge") != "CLOSING":
            extra = "no-subtitle"
    elif t == "bullets":
        sub = slide.get("subtitle", sub)
        if not str(sub).strip():
            extra = "no-subtitle"
    elif t == "steps":
        sub = slide.get("subtitle", sub)
    elif t == "trust_cards":
        sub = slide.get("subtitle", sub)
    elif t == "collaboration_combined":
        sub = slide.get("subtitle", sub)
        extra = "collab-slide"
    elif t == "operations_combined":
        sub = slide.get("subtitle", sub)
        extra = "operations-combined-slide"
    elif t == "awareness_proposal":
        sub = slide.get("subtitle", sub)
        extra = "awareness-slide"

    if t == "cover":
        body = render_cover_web(slide)
    elif t == "entity":
        body = render_entity_web(slide)
        extra = (extra + " entity-slide").strip()
    elif t == "trust_cards":
        body = render_trust_cards(slide)
    elif t == "collaboration_combined":
        body = render_collaboration_combined(slide)
    elif t == "operations_combined":
        body = render_operations_combined(slide)
    elif t == "awareness_proposal":
        body = render_awareness_proposal(slide)
    elif t == "bullets":
        body = render_bullets_web(slide)
    elif t == "steps":
        body = render_steps_web(slide)
    elif t == "quote":
        body = render_quote_web(slide)
        if slide.get("badge") == "CLOSING":
            extra = "closing"
    else:
        body = f'<div class="card"><p>Unknown slide type: {esc(t)}</p></div>'

    body = enhance_body(slide, body)
    return build_html_web_en(ch, title, sub, page, body, extra)


def main():
    slides = json.loads((CONTENT / "decks-en.json").read_text(encoding="utf-8"))
    out = ROOT / "web" / "slides-en"
    out.mkdir(parents=True, exist_ok=True)
    for i, slide in enumerate(slides, 1):
        (out / f"slide-{i:02d}.html").write_text(render_web_en(slide, i), encoding="utf-8")
    for stale in out.glob("slide-*.html"):
        n = int(stale.stem.split("-")[1])
        if n > len(slides):
            stale.unlink()
    print(f"Wrote {len(slides)} -> web/slides-en/")


if __name__ == "__main__":
    main()

"""HTML page generators for the streamlined, self-consistent RoboVIF research website.

Generates 26 static HTML pages:
- index.html
- families/index.html
- families/<slug>/index.html (x22)
- benchmark/index.html
- guide/index.html
"""
from __future__ import annotations

from html import escape

from data import (
    ARXIV_ABS_URL,
    ARXIV_ID,
    ARXIV_PDF_URL,
    ASTRA_DIAGNOSTICS,
    BIBTEX_CITATION,
    FAMILIES,
    FAMILIES_BY_SLUG,
    FAMILY_GROUPS,
    GITHUB_REPO_URL,
    GOAL_IMAGE_RESULTS,
    HF_FULL_COLLECTION_URL,
    HF_ORG_URL,
    INSTRUCTION_DIAGNOSTICS,
    INSTRUCTION_FORMATS_DOC_URL,
    MAIN_RESULTS,
    MAIN_RESULTS_MEAN,
    MAIN_TABLE_ORDER,
    MULTIMODAL_CIRCLING,
    PAPER_AFFILIATION,
    PAPER_TITLE,
    SITE_URL,
    TECH_LANG_RESULTS,
    UC_RESULTS,
    UC_RESULTS_MEAN,
)

ASSET_VER = "v2-20261223b"
MEDIA_VER = "20261222r2"
_VERSIONED_MEDIA_PREFIXES = ("touch_object-", "train_cargo-")

_TAG_SPECS: dict[str, tuple[str, str, str, str]] = {
    "Result": ("Result", "result", "result", "Result mission: judged only by the final state"),
    "Result Mission": ("Result", "result", "result", "Result mission: judged only by the final state"),
    "Process": ("Process", "process", "process", "Process mission: order, approach direction, or intermediate actions also matter"),
    "Process Mission": ("Process", "process", "process", "Process mission: order, approach direction, or intermediate actions also matter"),
}

_ICON_EXPAND = (
    '<svg viewBox="0 0 16 16" width="12" height="12" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
    '<polyline points="10 2 14 2 14 6"/>'
    '<polyline points="6 14 2 14 2 10"/>'
    '<line x1="14" y1="2" x2="9.5" y2="6.5"/>'
    '<line x1="2" y1="14" x2="6.5" y2="9.5"/>'
    "</svg>"
)

_ICON_PAPER = (
    '<svg class="cta-ico cta-ico-arxiv" viewBox="440 220 94 116" width="16" height="19" aria-hidden="true">'
    '<path class="ax-red" d="M486.149,277.877l-32.741,38.852c-1.286,1.372-2.084,3.777-1.365,5.5'
    "a4.705,4.705,0,0,0,4.4,2.914,4.191,4.191,0,0,0,3.16-1.563l40.191-42.714a4.417,4.417,0,0,0,.042-6.042Z\"/>"
    '<path class="ax-gray" d="M486.149,277.877l31.187-38.268c1.492-1.989,2.2-3.03,1.492-4.723'
    "a5.142,5.142,0,0,0-4.481-3.161h0a4.024,4.024,0,0,0-3.008,1.108L472.711,274.6a4.769,4.769,0,0,0,.015,6.53"
    'L520.512,332.2a3.913,3.913,0,0,0,3.137,1.192,4.394,4.394,0,0,0,4.027-2.818c.719-1.727-.076-3.438-1.4-5.23l-40.124-47.464"/>'
    '<path class="ax-red" d="M499.833,274.828,453.169,224.4s-1.713-2.08-3.524-2.124a4.607,4.607,0,0,0-4.338,2.788'
    'c-.705,1.692-.2,2.88,1.349,5.1l40.093,48.422"/>'
    "</svg>"
)

_ICON_GITHUB = (
    '<svg class="cta-ico" viewBox="0 0 24 24" width="16" height="16" fill="currentColor" aria-hidden="true">'
    '<path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56 '
    "0-.28-.01-1.02-.02-2-3.2.7-3.88-1.54-3.88-1.54-.52-1.33-1.28-1.69-1.28-1.69-1.05-.72.08-.7.08-.7 "
    "1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.69 "
    "0-1.26.45-2.29 1.19-3.1-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11.1 11.1 0 0 1 5.79 0c2.21-1.49 "
    "3.18-1.18 3.18-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.84 1.19 3.1 0 4.42-2.69 5.39-5.26 5.68.41.36.78 "
    '1.06.78 2.14 0 1.55-.01 2.8-.01 3.18 0 .31.21.68.8.56A11.51 11.51 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5z"/>'
    "</svg>"
)

_ICON_HF = (
    '<svg class="cta-ico cta-ico-hf" viewBox="0 0 95 88" width="20" height="19" fill="none" aria-hidden="true">'
    '<path fill="#FFD21E" d="M47.21 76.5a34.75 34.75 0 1 0 0-69.5 34.75 34.75 0 0 0 0 69.5Z"/>'
    '<path fill="#FF9D0B" d="M81.96 41.75a34.75 34.75 0 1 0-69.5 0 34.75 34.75 0 0 0 69.5 0Zm-73.5 0a38.75 38.75 0 1 1 77.5 0 38.75 38.75 0 0 1-77.5 0Z"/>'
    '<path fill="#3A3B45" d="M58.5 32.3c1.28.44 1.78 3.06 3.07 2.38a5 5 0 1 0-6.76-2.07c.61 1.15 2.55-.72 3.7-.32ZM34.95 32.3c-1.28.44-1.79 3.06-3.07 2.38a5 5 0 1 1 6.76-2.07c-.61 1.15-2.56-.72-3.7-.32Z"/>'
    '<path fill="#FF323D" d="M46.96 56.29c9.83 0 13-8.76 13-13.26 0-2.34-1.57-1.6-4.09-.36-2.33 1.15-5.46 2.74-8.9 2.74-7.19 0-13-6.88-13-2.38s3.16 13.26 13 13.26Z"/>'
    '<path fill="#3A3B45" fill-rule="evenodd" d="M39.43 54a8.7 8.7 0 0 1 5.3-4.49c.4-.12.81.57 1.24 1.28.4.68.82 1.37 1.24 1.37.45 0 .9-.68 1.33-1.35.45-.7.89-1.38 1.32-1.25a8.61 8.61 0 0 1 5 4.17c3.73-2.94 5.1-7.74 5.1-10.7 0-2.34-1.57-1.6-4.09-.36l-.14.07c-2.31 1.15-5.39 2.67-8.77 2.67s-6.45-1.52-8.77-2.67c-2.6-1.29-4.23-2.1-4.23.29 0 3.05 1.46 8.06 5.47 10.97Z" clip-rule="evenodd"/>'
    '<path fill="#FF9D0B" d="M70.71 37a3.25 3.25 0 1 0 0-6.5 3.25 3.25 0 0 0 0 6.5ZM24.21 37a3.25 3.25 0 1 0 0-6.5 3.25 3.25 0 0 0 0 6.5ZM17.52 48c-1.62 0-3.06.66-4.07 1.87a5.97 5.97 0 0 0-1.33 3.76 7.1 7.1 0 0 0-1.94-.3c-1.55 0-2.95.59-3.94 1.66a5.8 5.8 0 0 0-.8 7 5.3 5.3 0 0 0-1.79 2.82c-.24.9-.48 2.8.8 4.74a5.22 5.22 0 0 0-.37 5.02c1.02 2.32 3.57 4.14 8.52 6.1 3.07 1.22 5.89 2 5.91 2.01a44.33 44.33 0 0 0 10.93 1.6c5.86 0 10.05-1.8 12.46-5.34 3.88-5.69 3.33-10.9-1.7-15.92-2.77-2.78-4.62-6.87-5-7.77-.78-2.66-2.84-5.62-6.25-5.62a5.7 5.7 0 0 0-4.6 2.46c-1-1.26-1.98-2.25-2.86-2.82A7.4 7.4 0 0 0 17.52 48Zm0 4c.51 0 1.14.22 1.82.65 2.14 1.36 6.25 8.43 7.76 11.18.5.92 1.37 1.31 2.14 1.31 1.55 0 2.75-1.53.15-3.48-3.92-2.93-2.55-7.72-.68-8.01.08-.02.17-.02.24-.02 1.7 0 2.45 2.93 2.45 2.93s2.2 5.52 5.98 9.3c3.77 3.77 3.97 6.8 1.22 10.83-1.88 2.75-5.47 3.58-9.16 3.58-3.81 0-7.73-.9-9.92-1.46-.11-.03-13.45-3.8-11.76-7 .28-.54.75-.76 1.34-.76 2.38 0 6.7 3.54 8.57 3.54.41 0 .7-.17.83-.6.79-2.85-12.06-4.05-10.98-8.17.2-.73.71-1.02 1.44-1.02 3.14 0 10.2 5.53 11.68 5.53.11 0 .2-.03.24-.1.74-1.2.33-2.04-4.9-5.2-5.21-3.16-8.88-5.06-6.8-7.33.24-.26.58-.38 1-.38 3.17 0 10.66 6.82 10.66 6.82s2.02 2.1 3.25 2.1c.28 0 .52-.1.68-.38.86-1.46-8.06-8.22-8.56-11.01-.34-1.9.24-2.85 1.31-2.85Z"/>'
    '<path fill="#FFD21E" d="M38.6 76.69c2.75-4.04 2.55-7.07-1.22-10.84-3.78-3.77-5.98-9.3-5.98-9.3s-.82-3.2-2.69-2.9c-1.87.3-3.24 5.08.68 8.01 3.91 2.93-.78 4.92-2.29 2.17-1.5-2.75-5.62-9.82-7.76-11.18-2.13-1.35-3.63-.6-3.13 2.2.5 2.79 9.43 9.55 8.56 11-.87 1.47-3.93-1.71-3.93-1.71s-9.57-8.71-11.66-6.44c-2.08 2.27 1.59 4.17 6.8 7.33 5.23 3.16 5.64 4 4.9 5.2-.75 1.2-12.28-8.53-13.36-4.4-1.08 4.11 11.77 5.3 10.98 8.15-.8 2.85-9.06-5.38-10.74-2.18-1.7 3.21 11.65 6.98 11.76 7.01 4.3 1.12 15.25 3.49 19.08-2.12Z"/>'
    '<path fill="#FF9D0B" d="M77.4 48c1.62 0 3.07.66 4.07 1.87a5.97 5.97 0 0 1 1.33 3.76 7.1 7.1 0 0 1 1.95-.3c1.55 0 2.95.59 3.94 1.66a5.8 5.8 0 0 1 .8 7 5.3 5.3 0 0 1 1.78 2.82c.24.9.48 2.8-.8 4.74a5.22 5.22 0 0 1 .37 5.02c-1.02 2.32-3.57 4.14-8.51 6.1-3.08 1.22-5.9 2-5.92 2.01a44.33 44.33 0 0 1-10.93 1.6c-5.86 0-10.05-1.8-12.46-5.34-3.88-5.69-3.33-10.9 1.7-15.92 2.78-2.78 4.63-6.87 5.01-7.77.78-2.66 2.83-5.62 6.24-5.62a5.7 5.7 0 0 1 4.6 2.46c1-1.26 1.98-2.25 2.87-2.82A7.4 7.4 0 0 1 77.4 48Zm0 4c-.51 0-1.13.22-1.82.65-2.13 1.36-6.25 8.43-7.76 11.18a2.43 2.43 0 0 1-2.14 1.31c-1.54 0-2.75-1.53-.14-3.48 3.91-2.93 2.54-7.72.67-8.01a1.54 1.54 0 0 0-.24-.02c-1.7 0-2.45 2.93-2.45 2.93s-2.2 5.52-5.97 9.3c-3.78 3.77-3.98 6.8-1.22 10.83 1.87 2.75 5.47 3.58 9.15 3.58 3.82 0 7.73-.9 9.93-1.46.1-.03 13.45-3.8 11.76-7-.29-.54-.75-.76-1.34-.76-2.38 0-6.71 3.54-8.57 3.54-.42 0-.71-.17-.83-.6-.8-2.85 12.05-4.05 10.97-8.17-.19-.73-.7-1.02-1.44-1.02-3.14 0-10.2 5.53-11.68 5.53-.1 0-.19-.03-.23-.1-.74-1.2-.34-2.04 4.88-5.2 5.23-3.16 8.9-5.06 6.8-7.33-.23-.26-.57-.38-.98-.38-3.18 0-10.67 6.82-10.67 6.82s-2.02 2.1-3.24 2.1a.74.74 0 0 1-.68-.38c-.87-1.46 8.05-8.22 8.55-11.01.34-1.9-.24-2.85-1.31-2.85Z"/>'
    '<path fill="#FFD21E" d="M56.33 76.69c-2.75-4.04-2.56-7.07 1.22-10.84 3.77-3.77 5.97-9.3 5.97-9.3s.82-3.2 2.7-2.9c1.86.3 3.23 5.08-.68 8.01-3.92 2.93.78 4.92 2.28 2.17 1.51-2.75 5.63-9.82 7.76-11.18 2.13-1.35 3.64-.6 3.13 2.2-.5 2.79-9.42 9.55-8.55 11 .86 1.47 3.92-1.71 3.92-1.71s9.58-8.71 11.66-6.44c2.08 2.27-1.58 4.17-6.8 7.33-5.23 3.16-5.63 4-4.9 5.2.75 1.2 12.28-8.53 13.36-4.4 1.08 4.11-11.76 5.3-10.97 8.15.8 2.85 9.05-5.38 10.74-2.18 1.69 3.21-11.65 6.98-11.76 7.01-4.31 1.12-15.26 3.49-19.08-2.12Z"/>'
    "</svg>"
)


def _p(rel_root: str, target: str) -> str:
    """Resolve a path relative to page root ('.', '..', '../..')."""
    if target == "":
        return "./" if rel_root == "." else rel_root + "/"
    return f"{rel_root}/{target}" if rel_root != "." else target


def _media(rel_root: str, filename: str) -> str:
    """Resolve a media/ asset path, adding ?v= cache-busting for replaced clips."""
    url = _p(rel_root, f"media/{filename}")
    if filename.startswith(_VERSIONED_MEDIA_PREFIXES):
        return f"{url}?v={MEDIA_VER}"
    return url


def _fmt_sec(steps: int) -> str:
    """Format 20 Hz step budget in seconds to 1 decimal, stripping trailing .0."""
    val = f"{steps / 20:.1f}"
    return val[:-2] if val.endswith(".0") else val


def _tag_link(rel_root: str, label: str, *, same_page_families: bool = False) -> str:
    """Render a clickable, standardized task-type badge (Result or Process)."""
    display_label, css_cls, flt, tip = _TAG_SPECS[label]
    if same_page_families:
        href = f"?filter={flt}"
        extra = f' data-filter-link="{flt}"'
    else:
        href = _p(rel_root, f"families/?filter={flt}")
        extra = ""
    return f'<a class="tag {css_cls}" href="{href}" title="{escape(tip)}"{extra}>{escape(display_label)}</a>'


def _fmt_sp(pair: tuple[float, float] | None) -> str:
    if pair is None:
        return '<span class="muted">—</span>'
    s, p = pair
    return f'<span class="sr">{s:.1f}</span><span class="pg">({p:.1f})</span>'


def _code_block(code: str, copy_label: str = "Copy") -> str:
    return (
        '<div class="code-wrap">'
        f'<button class="copy-btn" type="button" aria-label="{escape(copy_label)}">{escape(copy_label)}</button>'
        f'<pre tabindex="0"><code>{escape(code.strip())}</code></pre>'
        "</div>"
    )


def _shell(
    *,
    title: str,
    description: str,
    rel_root: str,
    canonical_path: str,
    active: str,
    body: str,
) -> str:
    nav_items = [
        ("home", "Overview", _p(rel_root, "")),
        ("families", "Families (22)", _p(rel_root, "families/")),
        ("benchmark", "Benchmark", _p(rel_root, "benchmark/")),
        ("guide", "Quickstart &amp; Data", _p(rel_root, "guide/")),
    ]
    nav_html = "".join(
        f'<a href="{href}"' + (' aria-current="page"' if key == active else "") + f">{label}</a>"
        for key, label, href in nav_items
    )
    canonical_url = f"{SITE_URL}/{canonical_path}"
    og_image_url = f"{SITE_URL}/og-card.png?v={ASSET_VER}"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#fbf9f7">
<meta name="description" content="{escape(description)}">
<meta name="referrer" content="no-referrer">
<title>{escape(title)}</title>
<link rel="canonical" href="{canonical_url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="RoboVIF">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<meta property="og:url" content="{canonical_url}">
<meta property="og:image" content="{og_image_url}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="RoboVIF: Do Robots Follow What They Are Shown? — 22 Manipulation Families">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title)}">
<meta name="twitter:description" content="{escape(description)}">
<meta name="twitter:image" content="{og_image_url}">
<link rel="icon" href="{_p(rel_root, 'favicon.ico')}?v={ASSET_VER}" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="{_p(rel_root, 'mark.svg')}?v={ASSET_VER}">
<link rel="apple-touch-icon" sizes="180x180" href="{_p(rel_root, 'apple-touch-icon.png')}?v={ASSET_VER}">
<link rel="stylesheet" href="{_p(rel_root, 'style.css')}?v={ASSET_VER}">
<script src="{_p(rel_root, 'site.js')}?v={ASSET_VER}" defer></script>
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>
<header class="wrap">
  <a class="logo" href="{_p(rel_root, '')}"><img src="{_p(rel_root, 'mark.svg')}?v={ASSET_VER}" width="34" height="34" alt="">RoboVIF</a>
  <nav aria-label="Primary">{nav_html}</nav>
</header>
<main id="main">
{body}
</main>
<footer class="wrap">
  <a class="logo" href="{_p(rel_root, '')}"><img src="{_p(rel_root, 'mark.svg')}?v={ASSET_VER}" width="34" height="34" alt="">RoboVIF</a>
  <div class="foot-links">
    <a href="{_p(rel_root, 'families/')}">22 Families</a>
    <a href="{_p(rel_root, 'benchmark/#taxonomy')}">Design &amp; Protocol</a>
    <a href="{_p(rel_root, 'benchmark/#results')}">Results</a>
    <a href="{_p(rel_root, 'guide/')}">Quickstart &amp; Data</a>
    <a href="{_p(rel_root, '#citation')}">Citation</a>
    <a href="{ARXIV_ABS_URL}" target="_blank" rel="noopener">arXiv ↗</a>
    <a href="{GITHUB_REPO_URL}">GitHub ↗</a>
    <a href="{HF_ORG_URL}">Hugging Face ↗</a>
    <a href="#top">Top ↑</a>
  </div>
</footer>
</body>
</html>
"""


def render_homepage() -> str:
    r = "."

    def _group_cards(mission_class: str) -> str:
        cards = []
        for g in FAMILY_GROUPS:
            if g["mission_class"] != mission_class:
                continue
            fam_links = " · ".join(
                f'<a href="families/{slug}/">{escape(FAMILIES_BY_SLUG[slug]["short_name"] if len(g["families"]) > 1 else FAMILIES_BY_SLUG[slug]["name"])}</a>'
                for slug in g["families"]
            )
            cards.append(
                f'<div class="home-group">'
                f'<div class="home-group-top"><h3>{escape(g["name"])}</h3>'
                f'{_tag_link(r, g["mission_class"])}</div>'
                f'<p>{escape(g["summary"])}</p>'
                f'<div class="home-group-links">{fam_links}</div>'
                f'</div>'
            )
        return "".join(cards)

    process_group_cards = _group_cards("Process")
    result_group_cards = _group_cards("Result")

    m = MAIN_RESULTS_MEAN
    uc = UC_RESULTS_MEAN
    summary_rows = [
        ("BC-Aux (&lt;0.02B trainable, frozen DINOv2/CLIP)", m["he_bc_v"], m["he_bc_l"], m["hm_bc_v"], m["hm_bc_l"], uc["bc_v"], uc["bc_l"]),
        ("X-VLA (0.9B, fine-tuned)", m["he_xv_v"], m["he_xv_l"], m["hm_xv_v"], m["hm_xv_l"], uc["xv_v"], uc["xv_l"]),
        ("ICRT (DROID init, obs.-only video)", m["he_ic_v"], None, m["hm_ic_v"], None, uc["ic_v"], None),
        ("π<sub>0.5</sub> (3B, fine-tuned)", m["he_pi_v"], m["he_pi_l"], m["hm_pi_v"], m["hm_pi_l"], uc["pi_v"], uc["pi_l"]),
        ("VLM agent (zero-shot Qwen3.8-Flash†)", None, None, m["zs_vlm_v"], m["zs_vlm_l"], None, None),
    ]
    summary_trs = "".join(
        "<tr>"
        f'<td class="sticky-col">{name}</td>'
        f'<td class="num">{_fmt_sp(hev)}</td><td class="num">{_fmt_sp(hel)}</td>'
        f'<td class="num">{_fmt_sp(hmv)}</td><td class="num">{_fmt_sp(hml)}</td>'
        f'<td class="num">{_fmt_sp(ucv)}</td><td class="num">{_fmt_sp(ucl)}</td>'
        "</tr>"
        for name, hev, hel, hmv, hml, ucv, ucl in summary_rows
    )

    home_quickstart_code = (
        "robovif-eval --policy examples.random_policy:RandomPolicy \\\n"
        "  --families touch_in_order/object --splits heldout_scene \\\n"
        "  --cases 1 --rollout-seeds 0 --allow-generated \\\n"
        "  --out results/random_touch_object"
    )

    hero_mosaic_tiles = [
        ("block_bridge", "block-build-bridge", "Block Build Bridge"),
        ("wand_circling", "wandwork-circling", "Wandwork Circling"),
        ("pour_manner", "pour-manner", "Pour Manner"),
        ("train_cargo", "train-cargo", "Train Cargo"),
        ("touch_object", "touch-in-order-object", "Touch in Order (Object)"),
        ("jump_start", "jump-start-advanced", "Jump Start Advanced"),
        ("bookcase_hard", "bookcase-shelves-advanced", "Bookcase Shelves Advanced"),
        ("paper_hard", "paper-cut-advanced", "Paper Cut Advanced"),
        ("organize_copy", "organize-placement", "Organize Placement"),
        ("wand_route", "wandwork-route", "Wandwork Route"),
        ("touch_spatial", "touch-in-order-spatial", "Touch in Order Spatial"),
        ("coloring", "coloring-advanced", "Coloring Advanced"),
        ("box_hard", "box-modules-advanced", "Box Modules Advanced"),
        ("organize_desk", "organize-desk-zones", "Organize Desk Zones"),
        ("lamp_hard", "desk-lamp-advanced", "Desk Lamp Advanced"),
    ]
    hero_mosaic_html = "\n".join(
        f'    <a class="hero-tile" href="families/{slug}/" aria-label="{escape(label)}">'
        f'<video muted playsinline preload="metadata" '
        f'poster="{_media(r, f"{key}-exec-thumb.jpg")}" src="{_media(r, f"{key}-exec.mp4")}" aria-hidden="true"></video>'
        f"</a>"
        for key, slug, label in hero_mosaic_tiles
    )

    body = f"""
<section class="hero wrap" aria-labelledby="title">
  <p class="hero-kicker">RoboVIF: A Robotic Visual Instruction Following Benchmark</p>
  <h1 id="title">Do robots follow <span>what they <em>are shown?</em></span></h1>
  <div class="paper-meta" aria-label="Authors and affiliation">
    <p class="authors">
      <span>Yuyang Liu<sup>*</sup></span>
      <span class="sep" aria-hidden="true">·</span>
      <span>Xueguang Lyu<sup>*</sup></span>
      <span class="sep" aria-hidden="true">·</span>
      <span>Yang Gao<sup>†</sup></span>
    </p>
    <p class="affiliation">{escape(PAPER_AFFILIATION)}</p>
    <p class="author-notes"><sup>*</sup> Equal contribution · <sup>†</sup> Corresponding author</p>
  </div>
  <div class="btn-row">
    <a class="cta" href="families/">Explore 22 tasks →</a>
    <a class="cta secondary" href="{ARXIV_ABS_URL}" target="_blank" rel="noopener" title="Read the paper on arXiv ({ARXIV_ID})">{_ICON_PAPER}<span>Paper</span></a>
    <a class="cta secondary" href="{GITHUB_REPO_URL}" title="Code on GitHub">{_ICON_GITHUB}<span>Code</span></a>
    <a class="cta secondary" href="{HF_ORG_URL}" title="Datasets on Hugging Face">{_ICON_HF}<span>Datasets</span></a>
  </div>
  <div class="hero-sublinks">
    <a href="#results">Key Findings ↓</a>
    <a href="guide/">Quickstart &amp; Data →</a>
    <a href="#citation">BibTeX ↓</a>
  </div>
  <p class="lead">A visual demonstration can communicate both what to achieve and how to do it—including spatial and procedural details that are cumbersome to express in words. RoboVIF tests whether a robot infers the intended task from a video demonstration and fulfills it in a different scene.</p>
  <div class="hero-mosaic" aria-label="Overview of 15 RoboVIF manipulation tasks across all 12 task groups">
{hero_mosaic_html}
  </div>
</section>

<section id="grounding" class="wrap chapter" aria-labelledby="ground-heading">
  <div class="intro">
    <div><p class="eyebrow">01 / Ground, Don't Copy</p><h2 id="ground-heading">Follow the task across a rearranged scene.</h2></div>
    <p>Same mission, different object positions. Each video instruction is recorded in one scene while the robot acts in a rearranged test scene—so replaying demonstrated arm motions fails, and the policy must re-ground the demonstrated targets and relations to its own environment.</p>
  </div>
  <div class="picks" role="group" aria-label="Select new-scene transfer example">
    <button type="button" aria-pressed="true" data-family="touch-in-order-object"
      data-inst-src="{_media(r, 'touch_object-inst.mp4')}" data-inst-poster="{_media(r, 'touch_object-inst-poster.jpg')}"
      data-exec-src="{_media(r, 'touch_object-exec.mp4')}" data-exec-poster="{_media(r, 'touch_object-exec-poster.jpg')}"
      data-speed="2×"
      data-href="families/touch-in-order-object/"
      data-link-label="Inspect Touch in Order (Object) →"
      data-note="Touch in Order (Object): press the same four toys in order (ladybug → penguin → duck → frog) among eight toys, while every toy moves to a new table position.">
      Touch in Order (Object)
    </button>
    <button type="button" aria-pressed="false" data-family="organize-placement"
      data-inst-src="media/organize_copy-inst.mp4" data-inst-poster="media/organize_copy-inst-poster.jpg"
      data-exec-src="media/organize_copy-exec.mp4" data-exec-poster="media/organize_copy-exec-poster.jpg"
      data-speed="2×"
      data-href="families/organize-placement/"
      data-link-label="Inspect Organize Placement →"
      data-note="Organize Placement: same four object-to-container assignments, while both loose objects and containers move to new table positions.">
      Organize Placement
    </button>
    <button type="button" aria-pressed="false" data-family="bookcase-shelves-basic"
      data-inst-src="media/bookcase_basic-inst.mp4" data-inst-poster="media/bookcase_basic-inst-poster.jpg"
      data-exec-src="media/bookcase_basic-exec.mp4" data-exec-poster="media/bookcase_basic-exec-poster.jpg"
      data-speed="2×"
      data-href="families/bookcase-shelves-basic/"
      data-link-label="Inspect Bookcase Shelves Basic →"
      data-note="Bookcase Shelves Basic: same target shelf slots across the two columns, while the cabinet's slot heights shift vertically.">
      Bookcase Shelves Basic
    </button>
  </div>
  <p aria-live="polite" id="ground-note" class="note" style="margin:14px 0 10px;color:var(--ink)">Touch in Order (Object): press the same four toys in order (ladybug → penguin → duck → frog) among eight toys, while every toy moves to a new table position.</p>
  <div class="player" data-pair="grounding" data-label="new-scene transfer" data-autoplay="true">
    <div class="pair">
      <figure>
        <figcaption>Instruction video <small>Source scene · <span class="pair-speed">2×</span></small></figcaption>
        <video preload="none" muted playsinline poster="{_media(r, 'touch_object-inst-poster.jpg')}" src="{_media(r, 'touch_object-inst.mp4')}" aria-label="Instruction video in source scene"></video>
      </figure>
      <figure>
        <figcaption>Robot execution <small>Rearranged test scene · <span class="pair-speed">2×</span></small></figcaption>
        <video preload="none" muted playsinline poster="{_media(r, 'touch_object-exec-poster.jpg')}" src="{_media(r, 'touch_object-exec.mp4')}" aria-label="Robot execution in rearranged test scene"></video>
      </figure>
    </div>
  </div>
  <div class="under">
    <p>Every RoboVIF evaluation pairs an observation-only video demonstration (no demonstrator actions or proprioception) with a rearranged test scene.</p>
    <a id="ground-link" href="families/touch-in-order-object/">Inspect Touch in Order (Object) →</a>
  </div>
</section>

<section id="result-vs-process" class="wrap chapter" aria-labelledby="rvp-heading">
  <div class="intro">
    <div><p class="eyebrow">02 / Result &amp; Process Missions</p><h2 id="rvp-heading">When the final state defines the task—and when motion carries the task.</h2></div>
    <p>In <strong>Result</strong> missions (<a href="families/?filter=result">14 families</a>), the final arrangement uniquely defines what to achieve, yet watching the full video still demonstrates a workable execution strategy (such as build order or joint adjustment). In <strong>Process</strong> missions (<a href="families/?filter=process">8 families</a>), order, approach direction, or intermediate actions matter: different missions can end in the exact same scene, so only the motion in the video specifies the task. Each card plays the full demonstration above its final frame for unobstructed side-by-side comparison; click any final frame to inspect it at full size.</p>
  </div>
  <div class="rvp-grid">
    <article class="rvp-col">
      <div class="rvp-head">
        <h3><a href="families/block-build-bridge/">Block Build Bridge</a></h3>
        {_tag_link(r, "Result")}
      </div>
      <div class="rvp-media">
        <video class="rvp-video" muted loop playsinline preload="none" poster="media/block_bridge-exec-poster.jpg" data-src="media/block_bridge-exec.mp4" aria-label="Full execution video of Block Build Bridge assembling a two-span bridge"></video>
      </div>
      <div class="rvp-final">
        <button type="button" class="rvp-final-thumb" data-full-src="media/block_bridge-exec-end.jpg" data-full-title="Block Build Bridge — Final frame" data-full-caption="The final frame specifies the finished bridge (openings, pier height, and beam colors), while the full video shows a workable sequence for stacking piers before laying beams." aria-label="Inspect Block Build Bridge final frame at full size">
          <img class="rvp-still" src="media/block_bridge-exec-end.jpg" alt="Final frame of Block Build Bridge showing two openings, two-cube piers, and slate blue then rust beams">
          <span class="rvp-zoom-hint" aria-hidden="true">{_ICON_EXPAND}</span>
        </button>
        <div class="rvp-final-body">
          <span class="rvp-final-kicker">Final frame</span>
          <p class="rvp-desc">The final frame specifies the finished bridge (openings, pier height, and beam colors), while the full video shows a workable sequence for stacking piers before laying beams.</p>
        </div>
      </div>
    </article>

    <article class="rvp-col is-process">
      <div class="rvp-head">
        <h3><a href="families/train-cargo/">Train Cargo</a></h3>
        {_tag_link(r, "Process")}
      </div>
      <div class="rvp-media">
        <video class="rvp-video" muted loop playsinline preload="none" poster="{_media(r, 'train_cargo-exec-poster.jpg')}" data-src="{_media(r, 'train_cargo-exec.mp4')}" aria-label="Full execution video of Train Cargo stacking top-labeled crates onto rail cars"></video>
      </div>
      <div class="rvp-final">
        <button type="button" class="rvp-final-thumb" data-full-src="{_media(r, 'train_cargo-exec-end.jpg')}" data-full-title="Train Cargo — Final frame" data-full-caption="Each crate's color label sits only on its top face, so upper crates hide two buried crates underneath—even by elimination, only watching the video reveals which hidden crate sits on which car." aria-label="Inspect Train Cargo final frame at full size">
          <img class="rvp-still" src="{_media(r, 'train_cargo-exec-end.jpg')}" alt="Final frame of Train Cargo showing two 2-crate stacks on Cars 1 and 3 where rust and cream cover two buried lower crates (slate blue and muted plum)">
          <span class="rvp-zoom-hint" aria-hidden="true">{_ICON_EXPAND}</span>
        </button>
        <div class="rvp-final-body">
          <span class="rvp-final-kicker">Final frame</span>
          <p class="rvp-desc">Each crate's color label sits only on its top face, so upper crates hide two buried crates underneath—even by elimination, only watching the video reveals which hidden crate sits on which car.</p>
        </div>
      </div>
    </article>

    <article class="rvp-col is-process">
      <div class="rvp-head">
        <h3><a href="families/wandwork-circling/">Wandwork Circling</a></h3>
        {_tag_link(r, "Process")}
      </div>
      <div class="rvp-media">
        <video class="rvp-video" muted loop playsinline preload="none" poster="media/wand_circling-exec-poster.jpg" data-src="media/wand_circling-exec.mp4" aria-label="Full execution video of Wandwork Circling tracing loops around rune stones"></video>
      </div>
      <div class="rvp-final">
        <button type="button" class="rvp-final-thumb" data-full-src="media/wand_circling-exec-end.jpg" data-full-title="Wandwork Circling — Final frame" data-full-caption="Completed stones stay lit in the final frame, but the fading trail erases visiting order, loop count (1 or 2 turns), and direction (clockwise vs. counterclockwise)." aria-label="Inspect Wandwork Circling final frame at full size">
          <img class="rvp-still" src="media/wand_circling-exec-end.jpg" alt="Final frame of Wandwork Circling showing three lit rune stones and docked wand after the trail has faded">
          <span class="rvp-zoom-hint" aria-hidden="true">{_ICON_EXPAND}</span>
        </button>
        <div class="rvp-final-body">
          <span class="rvp-final-kicker">Final frame</span>
          <p class="rvp-desc">Completed stones stay lit in the final frame, but the fading trail erases visiting order, loop count (1 or 2 turns), and direction (clockwise vs. counterclockwise).</p>
        </div>
      </div>
    </article>
  </div>
  <p class="note" style="margin-top:18px">Even on Result missions, watching the full video outperforms a final goal image when execution strategy matters—for example, Box Modules Basic held-out missions: 30.7 vs. 12.2. <a href="benchmark/#formats">Format comparisons →</a></p>
  <dialog class="rvp-lightbox" id="rvp-lightbox" aria-label="Final frame preview">
    <div class="rvp-lightbox-card">
      <div class="rvp-lightbox-head">
        <h3 class="rvp-lightbox-title" id="rvp-lightbox-title">Final frame</h3>
        <button type="button" class="rvp-lightbox-close" aria-label="Close final frame preview">×</button>
      </div>
      <div class="rvp-lightbox-media">
        <img id="rvp-lightbox-img" width="640" height="512" alt="">
      </div>
      <div class="rvp-lightbox-foot">
        <p class="rvp-lightbox-caption" id="rvp-lightbox-caption"></p>
      </div>
    </div>
  </dialog>
</section>

<section id="missions" class="wrap chapter" aria-labelledby="pour-heading">
  <div class="intro">
    <div><p class="eyebrow">03 / Counterfactual Evaluation</p><h2 id="pour-heading">One execution scene, three conflicting instructions.</h2></div>
    <p>A robot can complete a familiar task without watching the demonstration at all. To test whether it actually follows the video, each test case fixes the robot's initial scene and pairs it with three conflicting demonstrations recorded in different scenes (two in Jump Start Basic). The shared starting scene does not determine what is required—changing the video must change the robot's behavior, and guessing from the scene alone succeeds at most 1/3 of the time.</p>
  </div>
  <div class="cf-board">
    <aside class="cf-shared" aria-label="Shared initial observation">
      <div class="cf-shared-head">
        <span class="cf-shared-kicker">Shared initial observation</span>
        <span class="cf-pill">Same start</span>
      </div>
      <img class="cf-shared-img" src="media/pour_manner-exec-poster.jpg" width="640" height="512" alt="Shared starting tray with four empty cups and teapot identical across all three counterfactual trials">
      <p class="cf-shared-note">All three trials begin from this exact tray and cup layout. Guessing from the scene alone succeeds at most 1/3 of the time.</p>
    </aside>
    <div class="cf-connector" aria-hidden="true">
      <svg viewBox="0 0 26 120" width="26" height="120" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
        <circle cx="3" cy="60" r="2.2" fill="currentColor" stroke="none"/>
        <path d="M5 60 H9"/>
        <path d="M9 60 C13 60 11 26 17 26 H22"/>
        <path d="M9 60 H22"/>
        <path d="M9 60 C13 60 11 94 17 94 H22"/>
        <polyline points="19 22.5 23 26 19 29.5"/>
        <polyline points="19 56.5 23 60 19 63.5"/>
        <polyline points="19 90.5 23 94 19 97.5"/>
      </svg>
    </div>
    <div class="cf-cols">
      <article class="cf-card">
        <div class="cf-mission">
          <span class="cf-eyebrow">Mission 1</span>
          <p class="cf-order"><span class="cf-step"><i class="dot"></i>White</span> <span class="cf-sep" aria-hidden="true">→</span> <span class="cf-step"><i class="dot green"></i>Green</span> <span class="cf-sep" aria-hidden="true">→</span> <span class="cf-step"><i class="dot blue"></i>Blue</span> <span class="cf-sep" aria-hidden="true">→</span> <span class="cf-step"><i class="dot yellow"></i>Yellow</span></p>
          <p class="cf-sub">corner · corner · back · back</p>
        </div>
        <div class="cf-slots">
          <div class="cf-slot">
            <div class="cf-slot-head">
              <span class="cf-slot-lbl">Instruction video</span>
              <span class="cf-slot-meta">Different scene</span>
            </div>
            <video class="cf-video" muted playsinline preload="none" poster="media/pour_manner-inst-poster.jpg" data-src="media/pour_manner-inst.mp4" aria-label="Mission 1 instruction video: pour white corner, green corner, blue back, yellow back"></video>
          </div>
          <div class="cf-slot is-exec">
            <div class="cf-slot-head">
              <span class="cf-slot-lbl"><span class="cf-arrow" aria-hidden="true">↓</span> Carry out</span>
              <span class="cf-slot-meta">From shared start</span>
            </div>
            <video class="cf-video" muted playsinline preload="none" poster="media/pour_manner-exec-poster.jpg" data-src="media/pour_manner-exec.mp4" aria-label="Mission 1 robot execution from the shared starting table"></video>
          </div>
        </div>
      </article>
      <article class="cf-card">
        <div class="cf-mission">
          <span class="cf-eyebrow">Mission 2</span>
          <p class="cf-order"><span class="cf-step"><i class="dot"></i>White</span> <span class="cf-sep" aria-hidden="true">→</span> <span class="cf-step"><i class="dot blue"></i>Blue</span> <span class="cf-sep" aria-hidden="true">→</span> <span class="cf-step"><i class="dot yellow"></i>Yellow</span> <span class="cf-sep" aria-hidden="true">→</span> <span class="cf-step"><i class="dot green"></i>Green</span></p>
          <p class="cf-sub">back · back · corner · back</p>
        </div>
        <div class="cf-slots">
          <div class="cf-slot">
            <div class="cf-slot-head">
              <span class="cf-slot-lbl">Instruction video</span>
              <span class="cf-slot-meta">Different scene</span>
            </div>
            <video class="cf-video" muted playsinline preload="none" poster="media/pour_manner_s1-inst-poster.jpg" data-src="media/pour_manner_s1-inst.mp4" aria-label="Mission 2 instruction video: pour white back, blue back, yellow corner, green back"></video>
          </div>
          <div class="cf-slot is-exec">
            <div class="cf-slot-head">
              <span class="cf-slot-lbl"><span class="cf-arrow" aria-hidden="true">↓</span> Carry out</span>
              <span class="cf-slot-meta">From shared start</span>
            </div>
            <video class="cf-video" muted playsinline preload="none" poster="media/pour_manner_s1-exec-poster.jpg" data-src="media/pour_manner_s1-exec.mp4" aria-label="Mission 2 robot execution from the shared starting table"></video>
          </div>
        </div>
      </article>
      <article class="cf-card">
        <div class="cf-mission">
          <span class="cf-eyebrow">Mission 3</span>
          <p class="cf-order"><span class="cf-step"><i class="dot yellow"></i>Yellow</span> <span class="cf-sep" aria-hidden="true">→</span> <span class="cf-step"><i class="dot blue"></i>Blue</span> <span class="cf-sep" aria-hidden="true">→</span> <span class="cf-step"><i class="dot green"></i>Green</span> <span class="cf-sep" aria-hidden="true">→</span> <span class="cf-step"><i class="dot"></i>White</span></p>
          <p class="cf-sub">back · corner · corner · far</p>
        </div>
        <div class="cf-slots">
          <div class="cf-slot">
            <div class="cf-slot-head">
              <span class="cf-slot-lbl">Instruction video</span>
              <span class="cf-slot-meta">Different scene</span>
            </div>
            <video class="cf-video" muted playsinline preload="none" poster="media/pour_manner_s2-inst-poster.jpg" data-src="media/pour_manner_s2-inst.mp4" aria-label="Mission 3 instruction video: pour yellow back, blue corner, green corner, white far"></video>
          </div>
          <div class="cf-slot is-exec">
            <div class="cf-slot-head">
              <span class="cf-slot-lbl"><span class="cf-arrow" aria-hidden="true">↓</span> Carry out</span>
              <span class="cf-slot-meta">From shared start</span>
            </div>
            <video class="cf-video" muted playsinline preload="none" poster="media/pour_manner_s2-exec-poster.jpg" data-src="media/pour_manner_s2-exec.mp4" aria-label="Mission 3 robot execution from the shared starting table"></video>
          </div>
        </div>
      </article>
    </div>
  </div>
  <div class="under">
    <p>Read the target cup, order, and pouring side from motion. All three demonstrations end with four full cups on the same starting tray.</p>
    <a href="families/pour-manner/">Pour Manner details →</a>
  </div>
</section>

<section id="families" class="wrap chapter" aria-labelledby="fam-heading">
  <div class="intro">
    <div><p class="eyebrow">04 / 22 Manipulation Families</p><h2 id="fam-heading">22 manipulation families, over 10 million missions.</h2></div>
    <p>12 family groups spanning pouring, toy sequencing, clamp connection, crate loading, wand tracing, shelf placement, box restacking, lamp adjustment, paper cutting, object organization, marker coloring, and block assembly—each with automated grading and LeRobot v3.0 training data. <a href="families/">Browse filterable catalog →</a></p>
  </div>
  <div class="home-groups-subhead">
    <p class="eyebrow">Process-mission families (8)</p>
    <p class="note">Order, manner, or path matters beyond the final image.</p>
  </div>
  <div class="home-groups">{process_group_cards}</div>
  <div class="home-groups-subhead">
    <p class="eyebrow">Result-mission families (14)</p>
    <p class="note">The final state specifies the goal; video still guides how to reach it.</p>
  </div>
  <div class="home-groups">{result_group_cards}</div>
</section>

<section id="results" class="wrap chapter" aria-labelledby="results-heading">
  <div class="intro">
    <div><p class="eyebrow">05 / Key Findings</p><h2 id="results-heading">Baseline performance across held-out environments and held-out missions.</h2></div>
    <p>Five representative policy families evaluated across all 22 manipulation families (39,252 training episodes) on held-out environments, held-out missions, and unseen combinations of training components. <a href="benchmark/#results">All 22-family tables →</a></p>
  </div>
  <div class="stat-strip" aria-label="Benchmark scale summary">
    <div><div class="stat-val">22</div><div class="stat-lbl">Manipulation families (<a href="families/?filter=result">14 Result</a> · <a href="families/?filter=process">8 Process</a>)</div></div>
    <div><div class="stat-val">&gt;10M</div><div class="stat-lbl">Distinct missions (17 discrete + 5 continuous families)</div></div>
    <div><div class="stat-val">39,252</div><div class="stat-lbl">Valid LeRobot v3.0 training episodes (63.27 GB; <a href="guide/#datasets">40,501 total on HF</a>)</div></div>
    <div><div class="stat-val">3×</div><div class="stat-lbl">Conflicting instructions per test scene (<a href="benchmark/#taxonomy">2×</a> in Jump Start Basic)</div></div>
  </div>

  <div style="margin-top:28px">
    <p class="note" style="margin-top:0">Macro mean across all 22 families on a 0–100 scale, shown as <span class="sr">Success</span> <span class="pg">(Progress)</span>. <a href="benchmark/#taxonomy">How splits &amp; scoring work →</a></p>
    <div class="table-scroll">
      <table>
        <thead>
          <tr>
            <th class="sticky-col" rowspan="2">Method</th>
            <th colspan="2" class="group-th">Held-out Environment (HE)</th>
            <th colspan="2" class="group-th">Held-out Mission (HM)</th>
            <th colspan="2" class="group-th">Unseen Combination (UC, 9 tasks)</th>
          </tr>
          <tr>
            <th class="num">Video</th><th class="num">Ord. lang.</th>
            <th class="num">Video</th><th class="num">Ord. lang.</th>
            <th class="num">Video</th><th class="num">Ord. lang.</th>
          </tr>
        </thead>
        <tbody>{summary_trs}</tbody>
      </table>
    </div>
    <p class="table-caption">Macro mean averages within each of the 12 family groups first, then across groups (matching paper Table 1). †Zero-shot VLM agent (Qwen3.8-Flash) runs 10 held-out-mission test cases per family. <a href="benchmark/#results">Inspect all 22 rows &amp; format studies →</a></p>
    <ul class="takeaways">
      <li><strong>Held-out missions are much harder than held-out environments:</strong> A compact behavior-cloning policy trained on RoboVIF (BC-Aux) leads overall with video instructions (49.2 on held-out environments), drops to 37.1 on held-out missions, and falls to 18.2 on unseen combinations of familiar components (X-VLA: 1.9).</li>
      <li><strong>Video outperforms goal images and ordinary language when execution strategy or spatial identity matters:</strong> Full video beats final goal images when action order matters (Box Modules Basic held-out missions: 30.7 vs. 12.2) and beats ordinary text on identical spatial targets (X-VLA Touch Spatial held-out environments: 94.6 vs. 5.4), while ordinary language works well when targets have distinct names (Touch Object held-out environments: 100.0 vs. 2.0).</li>
      <li><strong>Technical language narrows the gap to video, and multimodal inputs combine complementary cues:</strong> Specifying exact coordinates lifts Paper Cut Basic held-out missions from 3.6 to 66.7 (video: 71.3), and pairing video with language on Wandwork Circling reaches 64.0 on held-out environments versus 29.0 for language alone and 0.0 for video alone.</li>
      <li><strong>Learning an instruction format differs from zero-shot transfer, and frontier models still struggle with control:</strong> Policies trained on robot video fail to transfer zero-shot to pointer videos (0.0–1.3) even when they can learn pointer instructions from scratch (86.7 / 79.3), while <code>gpt-6-astra</code> reads video targets accurately (80.0–98.9) yet struggles on direct robot execution without a shared controller (0.0–6.7; <a href="benchmark/#formats">Paper Table 4</a>).</li>
    </ul>
  </div>
</section>

<section id="start" class="wrap chapter" aria-labelledby="start-heading">
  <p class="eyebrow">06 / Get Started</p>
  <h2 id="start-heading">Run RoboVIF in one command.</h2>
  <div class="quick">
    <div>
      <p class="lead" style="font-size:17px">Evaluate Python or HTTP policies on any single family or across all 22 families.</p>
      <div class="quick-links">
        <a href="guide/">Quickstart &amp; 22 HF datasets →</a>
        <a href="benchmark/">Design &amp; full results →</a>
        <a href="{GITHUB_REPO_URL}">Full docs on GitHub ↗</a>
      </div>
    </div>
    <div>
      {_code_block(home_quickstart_code, 'Copy command')}
      <p class="note" style="margin-top:10px">Note: CPU OSMesa video-instruction rendering plus rollout takes several minutes per counterfactual sibling; pass <code>--condition text</code> for a faster wiring check or <code>--instruction-cache-dir</code> to cache rendered videos.</p>
    </div>
  </div>
</section>

<section id="citation" class="wrap chapter no-border" aria-labelledby="cite-heading">
  <p class="eyebrow">07 / Citation</p>
  <h2 id="cite-heading">Cite RoboVIF</h2>
  <div class="cite-grid">
    <div>
      <p class="cite-title">{escape(PAPER_TITLE)}</p>
      <p class="cite-authors">Yuyang Liu<sup>*</sup>, Xueguang Lyu<sup>*</sup>, Yang Gao<sup>†</sup> · {escape(PAPER_AFFILIATION)}</p>
      <p class="cite-note">Available on arXiv: <a href="{ARXIV_ABS_URL}" target="_blank" rel="noopener">arXiv:{ARXIV_ID} ↗</a> · <a href="{ARXIV_PDF_URL}" target="_blank" rel="noopener">PDF ↗</a></p>
    </div>
    <div>
      {_code_block(BIBTEX_CITATION, 'Copy BibTeX')}
    </div>
  </div>
</section>
"""
    return _shell(
        title=PAPER_TITLE,
        description="RoboVIF: A Robotic Visual Instruction Following Benchmark across 22 manipulation families with counterfactual video-instruction evaluation.",
        rel_root=r,
        canonical_path="",
        active="home",
        body=body,
    )


def render_families_catalog() -> str:
    r = ".."

    def _mission_blocks(mission_class: str) -> str:
        blocks = []
        for g in FAMILY_GROUPS:
            if g["mission_class"] != mission_class:
                continue
            entries = []
            for slug in g["families"]:
                f = FAMILIES_BY_SLUG[slug]
                tags = [f["mission_class"].lower()]
                entries.append(
                    f'<article class="fam-entry" data-tags="{" ".join(tags)}">'
                    f'<a class="fam-thumb" href="{slug}/" aria-label="{escape(f["name"])} scripted execution preview">'
                    f'<video class="fam-video" muted loop playsinline preload="none" '
                    f'poster="{_media(r, f["media_key"] + "-exec-thumb.jpg")}" '
                    f'data-src="{_media(r, f["media_key"] + "-exec.mp4")}" '
                    f'aria-label="{escape(f["name"])} scripted execution preview"></video>'
                    f'</a>'
                    f'<div class="fam-body">'
                    f'<div class="tags">{_tag_link(r, f["mission_class"], same_page_families=True)}</div>'
                    f'<h4><a href="{slug}/">{escape(f["name"])}</a></h4>'
                    f'<p>{escape(f["summary"])}</p>'
                    f'<div class="fam-meta-inline"><span><code>{escape(f["cli_key"])}</code></span>'
                    f'<span>{f["k"]} instructions/case</span></div>'
                    f'</div>'
                    f'</article>'
                )
            single_cls = " single" if len(entries) == 1 else ""
            blocks.append(
                f'<section class="group-block" id="{g["id"]}">'
                f'<div class="group-head"><div>'
                f'<div class="group-title-row"><h2>{escape(g["name"])}</h2>{_tag_link(r, g["mission_class"], same_page_families=True)}</div>'
                f'</div><p>{escape(g["summary"])}</p></div>'
                f'<div class="group-rows{single_cls}">{"".join(entries)}</div>'
                f'</section>'
            )
        return "".join(blocks)

    process_blocks = _mission_blocks("Process")
    result_blocks = _mission_blocks("Result")

    body = f"""
<section class="page-head wrap">
  <div class="crumb"><a href="../">Home</a> / <span>Families</span></div>
  <p class="eyebrow">Task Catalog</p>
  <h1>22 Manipulation Families</h1>
  <p class="lead">Ordered to match Paper Figure 2 (8 Process-mission families, then 14 Result-mission families). Open any family for paired instruction and execution videos, scene-transfer rules, grading criteria, and baseline results.</p>
  <div class="taxonomy-legend" aria-label="Mission type legend">
    <span class="taxonomy-legend-item">{_tag_link(r, "Process", same_page_families=True)} <span>Order, approach direction, or intermediate actions also matter (8)</span></span>
    <span class="taxonomy-legend-item">{_tag_link(r, "Result", same_page_families=True)} <span>Judged only by final state (14)</span></span>
    <a class="taxonomy-legend-link" href="../benchmark/#taxonomy">Benchmark design &amp; evaluation →</a>
  </div>
  <div class="filter-bar fam-filters" role="group" aria-label="Filter families">
    <button type="button" data-filter="all" aria-pressed="true">All (22)</button>
    <button type="button" data-filter="process" aria-pressed="false">Process (8)</button>
    <button type="button" data-filter="result" aria-pressed="false">Result (14)</button>
    <span class="filter-count" aria-live="polite">Showing 22 of 22 families</span>
  </div>
</section>
<div class="wrap">
  <div class="mission-section" data-mission-section="process">
    <div class="mission-section-head">
      <p class="eyebrow">Process-mission families (8)</p>
      <p class="note">The video specifies order, manner, or path beyond the final image.</p>
    </div>
    {process_blocks}
  </div>
  <div class="mission-section" data-mission-section="result">
    <div class="mission-section-head">
      <p class="eyebrow">Result-mission families (14)</p>
      <p class="note">The final image specifies the result; video still demonstrates how to reach it.</p>
    </div>
    {result_blocks}
  </div>
</div>
"""
    return _shell(
        title="Families (22) · RoboVIF",
        description="Browse all 22 RoboVIF robotic manipulation families with Result and Process filters.",
        rel_root=r,
        canonical_path="families/",
        active="families",
        body=body,
    )


def render_family_page(idx: int) -> str:
    r = "../.."
    f = FAMILIES[idx]
    slug = f["slug"]
    group = next(g for g in FAMILY_GROUPS if g["id"] == f["group_id"])
    prev_f = FAMILIES[(idx - 1) % len(FAMILIES)]
    next_f = FAMILIES[(idx + 1) % len(FAMILIES)]

    variant_html = ""
    if len(group["families"]) > 1:
        pills = "".join(
            f'<a href="../{s}/"' + (' aria-current="page"' if s == slug else "") + f'>{escape(FAMILIES_BY_SLUG[s]["name"])}</a>'
            for s in group["families"]
        )
        variant_html = f'<div class="variant-switch" aria-label="Families in {escape(group["name"])}">{pills}</div>'

    caveat_html = f'<div class="callout"><strong>Note:</strong> {escape(f["caveat"])}</div>' if f["caveat"] else ""

    mr = MAIN_RESULTS[slug]
    ucr = UC_RESULTS.get(slug)
    splits_badge = "HE · UC · HM" if ucr else "HE · HM"
    uc_row_html = ""
    if ucr:
        uc_row_html = (
            '<tr><td class="sticky-col"><strong>Unseen Combination (UC)</strong></td>'
            f'<td class="num">{_fmt_sp(ucr["bc_v"])}</td><td class="num">{_fmt_sp(ucr["bc_l"])}</td>'
            f'<td class="num">{_fmt_sp(ucr["xv_v"])}</td><td class="num">{_fmt_sp(ucr["xv_l"])}</td>'
            f'<td class="num">{_fmt_sp(ucr["pi_v"])}</td><td class="num">{_fmt_sp(ucr["pi_l"])}</td>'
            f'<td class="num">{_fmt_sp(ucr["ic_v"])}</td><td class="num">—</td><td class="num">—</td></tr>'
        )

    hf_url = f"https://huggingface.co/datasets/{f['hf_repo']}"

    body = f"""
<section class="page-head wrap">
  <div class="crumb"><a href="../../">Home</a> / <a href="../">Families</a> / <a href="../#{group['id']}">{escape(group['name'])}</a> / <span>{escape(f['name'])}</span></div>
  <div class="tags" style="margin-bottom:10px">
    {_tag_link(r, f['mission_class'])}
    <a class="taxonomy-ref" href="../../benchmark/#taxonomy">Benchmark design &amp; splits →</a>
  </div>
  <h1>{escape(f['name'])}</h1>
  <p class="lead">{escape(f['summary'])}</p>
  {variant_html}
  <div class="meta-grid">
    <div><div class="meta-k">Family key</div><div class="meta-v"><code>{escape(f['cli_key'])}</code></div></div>
    <div><div class="meta-k"><a href="../../benchmark/#taxonomy">Step limit &amp; instructions</a></div><div class="meta-v">{f['budget']:,} steps ({_fmt_sec(f['budget'])} s) · {f['k']} instructions/case</div></div>
    <div><div class="meta-k">End-effector</div><div class="meta-v" style="font-weight:400">{escape(f['end_effector'])}</div></div>
    <div><div class="meta-k">Training dataset</div><div class="meta-v"><a href="{hf_url}">Hugging Face ↗</a> <span style="font-weight:400;color:var(--muted)">({escape(f['train_eps'])} eps · {escape(f['size_gb'])} GB)</span></div></div>
  </div>
</section>

<section class="wrap chapter" aria-labelledby="media-heading">
  <div class="intro">
    <div><p class="eyebrow">Paired Instruction &amp; Execution</p><h2 id="media-heading">Instruction video vs. test-scene execution.</h2></div>
    <p>{escape(f['example_caption'])} Both clips are scripted oracle simulations.</p>
  </div>
  <div class="player" data-pair="{slug}" data-label="{escape(f['name'])}" data-autoplay="true">
    <div class="pair">
      <figure>
        <figcaption>Instruction video <small>Different scene · {escape(f['speed_label'])}</small></figcaption>
        <video muted playsinline preload="metadata" poster="{_media(r, f['media_key'] + '-inst-poster.jpg')}" src="{_media(r, f['media_key'] + '-inst.mp4')}" aria-label="{escape(f['name'])} instruction video"></video>
      </figure>
      <figure>
        <figcaption>Robot execution <small>Test scene · {escape(f['speed_label'])}</small></figcaption>
        <video muted playsinline preload="metadata" poster="{_media(r, f['media_key'] + '-exec-poster.jpg')}" src="{_media(r, f['media_key'] + '-exec.mp4')}" aria-label="{escape(f['name'])} robot execution in test scene"></video>
      </figure>
    </div>
  </div>
</section>

<section class="wrap chapter" aria-labelledby="spec-heading">
  <p class="eyebrow">Task Specification</p>
  <h2 id="spec-heading">Mission requirements, scene transfer &amp; grading.</h2>
  <div class="spec-grid">
    <div class="spec-block"><h3>What the robot must do</h3><p>{escape(f['robot_must_do'])}</p></div>
    <div class="spec-block"><h3>What changes between instruction and test scenes</h3><p>{escape(f['environment_transfer'])}</p></div>
    <div class="spec-block"><h3>How rollouts are graded (<a href="../../benchmark/#taxonomy">Success &amp; Progress</a>)</h3><p>{escape(f['success_and_progress'])}</p></div>
    <div class="spec-block"><h3>What is held out · {splits_badge}</h3><p>{escape(f['held_out_rule'])} <a href="../../benchmark/#splits">Split rules →</a></p></div>
  </div>
  {caveat_html}
</section>

<section class="wrap chapter no-border" aria-labelledby="scores-heading">
  <p class="eyebrow">Baseline Results</p>
  <h2 id="scores-heading">Baseline policy scores on {escape(f['name'])}.</h2>
  <p class="note" style="margin-top:8px">0–100 scale, shown as <span class="sr">Success</span> <span class="pg">(Progress)</span> across held-out environments (HE), held-out missions (HM), and unseen combinations (UC). See <a href="../../benchmark/#taxonomy">design &amp; scoring</a>, <a href="../../benchmark/#results">all 22-family tables</a>, or <a href="../../guide/#quickstart">Quickstart &amp; Data</a>.</p>
  <div class="table-scroll">
    <table>
      <thead>
        <tr>
          <th class="sticky-col" rowspan="2">Split</th>
          <th colspan="2" class="group-th">BC-Aux</th>
          <th colspan="2" class="group-th">X-VLA</th>
          <th colspan="2" class="group-th">π<sub>0.5</sub></th>
          <th class="group-th">ICRT</th>
          <th colspan="2" class="group-th">VLM agent (zero-shot)</th>
        </tr>
        <tr>
          <th class="num">Video</th><th class="num">Lang.</th>
          <th class="num">Video</th><th class="num">Lang.</th>
          <th class="num">Video</th><th class="num">Lang.</th>
          <th class="num">Video</th>
          <th class="num">Video</th><th class="num">Lang.</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td class="sticky-col"><strong>Held-out Environment (HE)</strong></td>
          <td class="num">{_fmt_sp(mr['he_bc_v'])}</td><td class="num">{_fmt_sp(mr['he_bc_l'])}</td>
          <td class="num">{_fmt_sp(mr['he_xv_v'])}</td><td class="num">{_fmt_sp(mr['he_xv_l'])}</td>
          <td class="num">{_fmt_sp(mr['he_pi_v'])}</td><td class="num">{_fmt_sp(mr['he_pi_l'])}</td>
          <td class="num">{_fmt_sp(mr['he_ic_v'])}</td>
          <td class="num">—</td><td class="num">—</td>
        </tr>
        <tr>
          <td class="sticky-col"><strong>Held-out Mission (HM)</strong></td>
          <td class="num">{_fmt_sp(mr['hm_bc_v'])}</td><td class="num">{_fmt_sp(mr['hm_bc_l'])}</td>
          <td class="num">{_fmt_sp(mr['hm_xv_v'])}</td><td class="num">{_fmt_sp(mr['hm_xv_l'])}</td>
          <td class="num">{_fmt_sp(mr['hm_pi_v'])}</td><td class="num">{_fmt_sp(mr['hm_pi_l'])}</td>
          <td class="num">{_fmt_sp(mr['hm_ic_v'])}</td>
          <td class="num">{_fmt_sp(mr['zs_vlm_v'])}</td><td class="num">{_fmt_sp(mr['zs_vlm_l'])}</td>
        </tr>
        {uc_row_html}
      </tbody>
    </table>
  </div>
  <nav class="prev-next" aria-label="Family pagination">
    <a href="../{prev_f['slug']}/"><small>← Previous family</small><span>{escape(prev_f['name'])}</span></a>
    <a href="../"><small>Catalog</small><span>All 22 families</span></a>
    <a href="../{next_f['slug']}/" style="text-align:right"><small>Next family →</small><span>{escape(next_f['name'])}</span></a>
  </nav>
</section>
"""
    return _shell(
        title=f"{f['name']} · RoboVIF",
        description=f"{f['name']} ({f['mission_class']}): paired scripted recordings, task rules, and RoboVIF paper benchmark results.",
        rel_root=r,
        canonical_path=f"families/{slug}/",
        active="families",
        body=body,
    )


def render_benchmark_page() -> str:
    r = ".."

    def _main_rows(cols: list[str]) -> str:
        trs = []
        for slug in MAIN_TABLE_ORDER:
            f = FAMILIES_BY_SLUG[slug]
            mr = MAIN_RESULTS[slug]
            cells = "".join(f'<td class="num">{_fmt_sp(mr[c])}</td>' for c in cols)
            trs.append(
                f'<tr><td class="sticky-col"><a href="../families/{slug}/">{escape(f["name"])}</a></td>{cells}</tr>'
            )
        mean_cells = "".join(f'<td class="num">{_fmt_sp(MAIN_RESULTS_MEAN[c])}</td>' for c in cols)
        trs.append(f'<tr class="mean-row"><td class="sticky-col">Macro mean*</td>{mean_cells}</tr>')
        return "".join(trs)

    he_cols = ["he_bc_v", "he_bc_l", "he_xv_v", "he_xv_l", "he_pi_v", "he_pi_l", "he_ic_v"]
    hm_cols = ["hm_bc_v", "hm_bc_l", "hm_xv_v", "hm_xv_l", "hm_pi_v", "hm_pi_l", "hm_ic_v"]
    zs_cols = ["zs_vlm_v", "zs_vlm_l"]

    uc_rows = []
    for slug, row in UC_RESULTS.items():
        f = FAMILIES_BY_SLUG[slug]
        uc_rows.append(
            f'<tr><td class="sticky-col"><a href="../families/{slug}/">{escape(f["name"])}</a></td>'
            + "".join(f'<td class="num">{_fmt_sp(row[c])}</td>' for c in ["bc_v", "bc_l", "xv_v", "xv_l", "pi_v", "pi_l", "ic_v"])
            + "</tr>"
        )
    uc_rows.append(
        '<tr class="mean-row"><td class="sticky-col">Macro mean*</td>'
        + "".join(f'<td class="num">{_fmt_sp(UC_RESULTS_MEAN[c])}</td>' for c in ["bc_v", "bc_l", "xv_v", "xv_l", "pi_v", "pi_l", "ic_v"])
        + "</tr>"
    )

    section04_split_labels = {
        "Held-out environment": "Held-out Environment (HE)",
        "Held-out mission": "Held-out Mission (HM)",
        "Unseen combination": "Unseen Combination (UC)",
    }

    goal_trs = "".join(
        f'<tr><td><a href="../families/{row["slug"]}/">{escape(row["family"])}</a></td>'
        f'<td>{escape(section04_split_labels.get(row["split"], row["split"]))}</td>'
        f'<td class="num"><span class="sr">{row["video"]:.1f}</span></td>'
        f'<td class="num"><span class="sr">{row["goal"]:.1f}</span></td></tr>'
        for row in GOAL_IMAGE_RESULTS
    )

    tech_trs = "".join(
        f'<tr><td><a href="../families/{row["slug"]}/">{escape(row["family"])}</a></td>'
        f'<td>{escape(section04_split_labels.get(row["split"], row["split"]))}</td>'
        f'<td class="num"><span class="sr">{row["video"]:.1f}</span></td>'
        f'<td class="num"><span class="sr">{row["ordinary"]:.1f}</span></td>'
        f'<td class="num"><span class="sr">{row["technical"]:.1f}</span></td></tr>'
        for row in TECH_LANG_RESULTS
    )

    astra_trs = "".join(
        f'<tr><td class="sticky-col"><a href="../families/{row["slug"]}/">{escape(row["family"])}</a></td>'
        f'<td class="num"><span class="sr">{row["reading"]:.1f}</span></td>'
        f'<td class="num">{_fmt_sp(row["direct"])}</td>'
        f'<td class="num">{_fmt_sp(row["standalone"])}</td>'
        f'<td class="num">{_fmt_sp(row["shared"])}</td>'
        f'<td class="num"><span class="sr">{row["vlm_l"]:.1f}</span></td>'
        f'<td class="num"><span class="sr">{row["vlm_v"]:.1f}</span></td></tr>'
        for row in ASTRA_DIAGNOSTICS
    )

    diag_trs = []
    last_sec = None
    for row in INSTRUCTION_DIAGNOSTICS:
        if row["section"] != last_sec:
            diag_trs.append(f'<tr><td colspan="5" style="background:var(--paper-alt);font-style:italic;font-weight:600">{escape(row["section"])}</td></tr>')
            last_sec = row["section"]
        diag_trs.append(
            f'<tr><td>{escape(row["policy"])}</td><td>{escape(row["train"])}</td><td>{escape(row["test"])}</td>'
            f'<td class="num"><span class="sr">{row["he"]:.1f}</span></td>'
            f'<td class="num"><span class="sr">{row["hm"]:.1f}</span></td></tr>'
        )

    mm_trs = "".join(
        f'<tr><td>{escape(section04_split_labels.get(row["split"], row["split"]))}</td>'
        f'<td class="num">{_fmt_sp(row["vl"])}</td>'
        f'<td class="num">{_fmt_sp(row["l"])}</td>'
        f'<td class="num">{_fmt_sp(row["v"])}</td></tr>'
        for row in MULTIMODAL_CIRCLING
    )

    body = f"""
<section class="page-head wrap">
  <div class="crumb"><a href="../">Home</a> / <span>Benchmark</span></div>
  <p class="eyebrow">Design, Evaluation &amp; Results</p>
  <h1>Benchmark Design &amp; Results</h1>
  <p class="lead">Formal task structure, counterfactual evaluation protocol, and verified baseline results across all 22 manipulation families (0–100 scale, one decimal).</p>
</section>

<section id="taxonomy" class="wrap chapter" aria-labelledby="tax-h">
  <p class="eyebrow">01 / Benchmark Design &amp; Evaluation</p>
  <h2 id="tax-h">How RoboVIF separates instruction following from scene memorization.</h2>
  <div class="taxonomy-grid">
    <article class="taxonomy-card accent">
      <div class="taxonomy-card-head">
        <h3>Result Missions (14 families)</h3>
        {_tag_link(r, "Result")}
      </div>
      <p>Fulfillment depends only on the settled final state of the scene. Watching the full video still helps whenever the demonstration shows a workable build order or joint-adjustment sequence.</p>
    </article>

    <article class="taxonomy-card accent">
      <div class="taxonomy-card-head">
        <h3>Process Missions (8 families)</h3>
        {_tag_link(r, "Process")}
      </div>
      <p>Fulfillment also constrains visiting order, approach direction, loop count, or intermediate actions—so conflicting instructions can finish in identical final scenes.</p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>22 Manipulation Families</h3>
      </div>
      <p>17 discrete families (&gt;10M distinct missions) plus 5 continuous families (Desk Lamp Basic/Advanced, Paper Cut Basic/Advanced, Touch in Order Spatial), totaling <strong>39,252</strong> training episodes (63.27 GB). <a href="../families/">Browse catalog →</a></p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>Held-out Environments, Missions &amp; Unseen Combinations (HE / HM / UC)</h3>
      </div>
      <p><strong>Held-out Environment (HE)</strong> evaluates training missions in rearranged unseen scenes (22 families). <strong>Held-out Mission (HM)</strong> evaluates missions absent from both training trajectories and training instructions (22 families). <strong>Unseen Combination (UC)</strong> evaluates withheld recombinations of familiar training components (9 participating families). <a href="#splits">Split rules ↓</a></p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>Counterfactual Testing</h3>
      </div>
      <p>Each test case fixes one execution scene and pairs it with mutually exclusive sibling demonstrations filmed in different scenes (3 per case in 21 families; 2 in Jump Start Basic; 4 in the multimodal Wandwork Circling study). Ignoring the video caps accuracy at 1/3 (or 1/2).</p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>Metrics: Success Rate &amp; Progress</h3>
      </div>
      <p>We report <strong>Success rate</strong> (the share of rollouts satisfying the instructed mission) and <strong>Progress</strong> on a 0–100 scale. On discrete missions (including Touch in Order Spatial's ordered presses), progress is <span class="math">100 × c / (n + w)</span> for <span class="math">c</span> completed steps out of <span class="math">n</span> required with <span class="math">w</span> wrong or invalid events (reaching 100.0 only on full success); on continuous goal-pose families (Desk Lamp and Paper Cut), it measures proximity to the goal configuration.</p>
    </article>
  </div>
</section>

<section id="splits" class="wrap chapter" aria-labelledby="splits-h">
  <p class="eyebrow">02 / Evaluation Splits &amp; Rules</p>
  <h2 id="splits-h">Evaluation splits, observation boundaries, and step limits.</h2>
  <div class="table-scroll">
    <table>
      <thead><tr><th>Split</th><th>CLI key</th><th>Missions</th><th>Scenes</th><th>Role</th></tr></thead>
      <tbody>
        <tr><td><strong>Train</strong></td><td><code>train</code></td><td>Training-eligible missions</td><td>~1,800 oracle episodes / family</td><td>Training only</td></tr>
        <tr><td><strong>Validation</strong></td><td><code>validation</code></td><td>Trained missions</td><td>Held-out validation scenes</td><td>Checkpoint selection only</td></tr>
        <tr><td><strong>Held-out Environment (HE)</strong></td><td><code>heldout_scene</code></td><td>Trained missions</td><td>Rearranged unseen scenes</td><td>Reported: 50 cases × 3 demos (2 in Jump Start Basic), 22 families</td></tr>
        <tr><td><strong>Unseen Combination (UC)</strong></td><td><code>unseen_combination</code></td><td>Withheld combinations of familiar parts</td><td>Fresh scenes</td><td>Reported: 9 participating families</td></tr>
        <tr><td><strong>Held-out Mission (HM)</strong></td><td><code>heldout_mission</code></td><td>Family-specific held-out missions</td><td>New scenes</td><td>Reported: 50 cases × 3 demos (2 in Jump Start Basic), 22 families</td></tr>
      </tbody>
    </table>
  </div>
  <ul id="protocol" class="takeaways">
    <li><strong>Observation-only video boundary:</strong> At reset, policies receive only the 224 × 224, 20 fps RGB demonstration clip (no demonstrator actions, proprioception, or text in the video track). At each control step, policies receive the 224 × 224 front camera image and 24-D robot state.</li>
    <li><strong>Shared step limit:</strong> All sibling demonstrations in a family share the same fixed 20 Hz step limit (3× the 95th-percentile oracle length, minimum 300 steps), so episode duration never leaks which mission was instructed.</li>
    <li><strong>Oracle-verified admissibility:</strong> Every published test case is verified by a privileged-state oracle that fulfills each sibling mission without accidentally fulfilling any other sibling in that scene.</li>
  </ul>
</section>

<section id="results" class="wrap chapter" aria-labelledby="res-h">
  <p class="eyebrow">03 / Baseline Results</p>
  <h2 id="res-h">Baseline scores across all 22 manipulation families.</h2>
  <p class="note" style="margin-top:8px">Results on a 0–100 scale as <span class="sr">Success</span> <span class="pg">(Progress)</span> across <strong>Held-out Environment (HE)</strong>, <strong>Held-out Mission (HM)</strong>, and <strong>Unseen Combination (UC)</strong>. Open any family below for paired videos and task rules.</p>

  <div data-tabs style="margin-top:18px">
    <div class="tabs" role="tablist" aria-label="Benchmark table split view">
      <button type="button" role="tab" aria-selected="true" id="tab-he" aria-controls="panel-he">Held-out Environment (HE)</button>
      <button type="button" role="tab" aria-selected="false" id="tab-hm" aria-controls="panel-hm">Held-out Mission (HM)</button>
      <button type="button" role="tab" aria-selected="false" id="tab-zs" aria-controls="panel-zs">Zero-shot VLM Agent (HM)</button>
    </div>

    <div id="panel-he" role="tabpanel" aria-labelledby="tab-he">
      <div class="table-scroll">
        <table>
          <thead>
            <tr>
              <th class="sticky-col" rowspan="2">Family</th>
              <th colspan="2" class="group-th">BC-Aux</th><th colspan="2" class="group-th">X-VLA</th>
              <th colspan="2" class="group-th">π<sub>0.5</sub></th><th class="group-th">ICRT</th>
            </tr>
            <tr>
              <th class="num">Video</th><th class="num">Lang.</th><th class="num">Video</th><th class="num">Lang.</th>
              <th class="num">Video</th><th class="num">Lang.</th><th class="num">Video</th>
            </tr>
          </thead>
          <tbody>{_main_rows(he_cols)}</tbody>
        </table>
      </div>
    </div>

    <div id="panel-hm" role="tabpanel" aria-labelledby="tab-hm" hidden>
      <div class="table-scroll">
        <table>
          <thead>
            <tr>
              <th class="sticky-col" rowspan="2">Family</th>
              <th colspan="2" class="group-th">BC-Aux</th><th colspan="2" class="group-th">X-VLA</th>
              <th colspan="2" class="group-th">π<sub>0.5</sub></th><th class="group-th">ICRT</th>
            </tr>
            <tr>
              <th class="num">Video</th><th class="num">Lang.</th><th class="num">Video</th><th class="num">Lang.</th>
              <th class="num">Video</th><th class="num">Lang.</th><th class="num">Video</th>
            </tr>
          </thead>
          <tbody>{_main_rows(hm_cols)}</tbody>
        </table>
      </div>
    </div>

    <div id="panel-zs" role="tabpanel" aria-labelledby="tab-zs" hidden>
      <div class="table-scroll">
        <table>
          <thead>
            <tr>
              <th class="sticky-col">Family</th>
              <th class="num">VLM Agent · Video (HM, n=10)</th>
              <th class="num">VLM Agent · Ord. Lang. (HM, n=10)</th>
            </tr>
          </thead>
          <tbody>{_main_rows(zs_cols)}</tbody>
        </table>
      </div>
    </div>
  </div>
  <p class="table-caption">*Macro mean averages within each of the 12 family groups first, then across groups (matching paper Table 1 &amp; Table 2). Per-family, per-modality policies are evaluated on up to 50 cases × 3 demos (2 in Jump Start Basic) per split; zero-shot VLM agent (Qwen3.8-Flash) runs 10 held-out-mission test cases per family.</p>

  <h3 style="margin-top:32px">Unseen Combinations (UC · 9 families)</h3>
  <div class="table-scroll">
    <table>
      <thead>
        <tr>
          <th class="sticky-col" rowspan="2">Family</th>
          <th colspan="2" class="group-th">BC-Aux</th><th colspan="2" class="group-th">X-VLA</th>
          <th colspan="2" class="group-th">π<sub>0.5</sub></th><th class="group-th">ICRT</th>
        </tr>
        <tr>
          <th class="num">Video</th><th class="num">Lang.</th><th class="num">Video</th><th class="num">Lang.</th>
          <th class="num">Video</th><th class="num">Lang.</th><th class="num">Video</th>
        </tr>
      </thead>
      <tbody>{''.join(uc_rows)}</tbody>
    </table>
  </div>
</section>

<section id="formats" class="wrap chapter no-border" aria-labelledby="fmt-h">
  <p class="eyebrow">04 / Instruction Format Comparisons</p>
  <h2 id="fmt-h">Controlled comparisons: goal images, technical language, pointers, schematics, and multimodal inputs.</h2>
  <p class="note" style="margin-top:8px">Hugging Face hosts standard video + ordinary language demonstrations; code recipes for generating additional instruction formats (goal images, technical language, schematics, pointers, multimodal) live in <a href="{INSTRUCTION_FORMATS_DOC_URL}">docs/instruction_formats.md ↗</a>.</p>
  <div class="columns">
    <div>
      <h3>Goal images vs. video (BC-Aux)</h3>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Family</th><th>Split</th><th class="num">Video</th><th class="num">Goal image</th></tr></thead>
          <tbody>{goal_trs}</tbody>
        </table>
      </div>
      <p class="table-caption">Success rate on a 0–100 scale (paper Figure 4a).</p>
    </div>
    <div>
      <h3>Technical vs. ordinary language (BC-Aux)</h3>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Family</th><th>Split</th><th class="num">Video</th><th class="num">Ordinary</th><th class="num">Technical</th></tr></thead>
          <tbody>{tech_trs}</tbody>
        </table>
      </div>
      <p class="table-caption">Success rate on a 0–100 scale (paper Figure 4b).</p>
    </div>
  </div>

  <div class="columns" style="margin-top:26px">
    <div>
      <h3>Pointers, no-glow &amp; joint-format training</h3>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Policy</th><th>Train format</th><th>Test format</th><th class="num">HE</th><th class="num">HM</th></tr></thead>
          <tbody>{''.join(diag_trs)}</tbody>
        </table>
      </div>
    </div>
    <div>
      <h3>Multimodal video + language (Wandwork Circling, K=4)</h3>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Split</th><th class="num">Video + Lang.</th><th class="num">Lang. only</th><th class="num">Video only</th></tr></thead>
          <tbody>{mm_trs}</tbody>
        </table>
      </div>
    </div>
  </div>

  <div id="astra" style="margin-top:32px">
    <h3><code>gpt-6-astra</code> target reading, open-loop execution &amp; VLM-agent integration (paper Table 4)</h3>
    <div class="table-scroll">
      <table>
        <thead>
          <tr>
            <th class="sticky-col" rowspan="2">Family</th>
            <th class="num" rowspan="2">Target reading<br>(0–100)</th>
            <th colspan="3" class="group-th">Open-loop execution (video)</th>
            <th colspan="2" class="group-th">VLM agent</th>
          </tr>
          <tr>
            <th class="num">Direct</th>
            <th class="num">Standalone</th>
            <th class="num">Shared</th>
            <th class="num">Lang.</th>
            <th class="num">Video</th>
          </tr>
        </thead>
        <tbody>{astra_trs}</tbody>
      </table>
    </div>
    <p class="table-caption"><code>gpt-6-astra</code> target reading accuracy (Touch in Order, Coloring) or matching score (Desk Lamp) on a 0–100 scale; open-loop execution shown as <span class="sr">Success</span> <span class="pg">(Progress)</span> over 15 HE + 15 HM video instructions per family; VLM agent shows Success over 5 HE + 5 HM cases per family and modality.</p>
  </div>
</section>
"""
    return _shell(
        title="Benchmark Design & Results · RoboVIF",
        description="RoboVIF benchmark design (Result and Process tasks, counterfactual evaluation) and verified paper tables across all 22 manipulation families.",
        rel_root=r,
        canonical_path="benchmark/",
        active="benchmark",
        body=body,
    )


def render_guide_page() -> str:
    r = ".."

    dataset_trs = "".join(
        f'<tr><td class="sticky-col"><a href="../families/{f["slug"]}/">{escape(f["name"])}</a></td>'
        f'<td><a href="https://huggingface.co/datasets/{f["hf_repo"]}"><code>{escape(f["hf_repo"])}</code> ↗</a></td>'
        f'<td>{_tag_link(r, f["mission_class"])}</td>'
        f'<td class="num">{escape(f["train_eps"])}</td>'
        f'<td class="num">{escape(f["size_gb"])}</td></tr>'
        for f in FAMILIES
    )

    install_code = (
        "git clone https://github.com/robovif/robovif.git && cd robovif\n"
        "docker build -f env/Dockerfile -t robovif .\n"
        'docker run --rm -it -v "$PWD/results:/opt/vif/src/results" robovif bash'
    )
    quickstart_code = (
        "# Single-family smoke test\n"
        "robovif-eval --policy examples.random_policy:RandomPolicy \\\n"
        "  --families touch_in_order/object --splits heldout_scene \\\n"
        "  --cases 1 --rollout-seeds 0 --allow-generated \\\n"
        "  --out results/random_touch_object\n\n"
        "# Quick 22-family check (--quick: 10 cases each of heldout_scene & heldout_mission, 1 rollout seed)\n"
        "robovif-eval --policy examples.adapters.custom_policy_adapter:CustomAdapterPolicy \\\n"
        "  --all-families --quick --allow-generated --out results/custom_all"
    )
    loader_install_code = (
        "# Optional CPU-only PyTorch wheel index: --extra-index-url https://download.pytorch.org/whl/cpu\n"
        'pip install "lerobot==0.4.4" huggingface-hub av'
    )
    loader_code = (
        "from huggingface_hub import hf_hub_download\n"
        "from lerobot.datasets.lerobot_dataset import LeRobotDataset\n\n"
        'repo = "robovif/touch_in_order-object"\n'
        '# Pass episodes=[0] for a quick anonymous preview (~25-55 MiB)\n'
        'ds = LeRobotDataset(repo, episodes=[0], video_backend="pyav")\n'
        "sample = ds[0]  # observation.images.front, observation.state (24-D), action (7-D)\n"
        "clip_path = hf_hub_download(\n"
        '    repo, sample["instruction.video_reference"], repo_type="dataset"\n'
        ")  # 224x224 instruction clip\n"
        'print(len(ds), tuple(sample["observation.images.front"].shape), clip_path)'
    )

    body = f"""
<section class="page-head wrap">
  <div class="crumb"><a href="../">Home</a> / <span>Quickstart &amp; Data</span></div>
  <p class="eyebrow">Code &amp; Datasets</p>
  <h1>Quickstart &amp; 22-Family Datasets</h1>
  <p class="lead">Install the simulator, load the 22 Hugging Face datasets in LeRobot v3.0 format, run policy evaluation, or generate additional instruction formats in the <a href="{GITHUB_REPO_URL}">GitHub codebase ↗</a>.</p>
</section>

<section id="quickstart" class="wrap chapter" aria-labelledby="qs-h">
  <p class="eyebrow">01 / Install &amp; Evaluate</p>
  <h2 id="qs-h">Container setup and evaluation CLI.</h2>
  <div class="columns">
    <div id="install">
      <h3>Container setup</h3>
      <p class="note" style="margin-top:6px">Reproducible headless OSMesa rendering (or local Python 3.10 install via <code>uv</code> in the <a href="{GITHUB_REPO_URL}">GitHub README ↗</a>).</p>
      {_code_block(install_code, 'Copy Docker setup')}
    </div>
    <div>
      <h3>Run evaluation</h3>
      <p class="note" style="margin-top:6px">Evaluate Python or HTTP policies on single families or across all 22 families. See <a href="../benchmark/#taxonomy">design &amp; split definitions</a>.</p>
      {_code_block(quickstart_code, 'Copy eval commands')}
      <p class="note" style="margin-top:10px">Note: CPU OSMesa video-instruction rendering plus rollout takes several minutes per counterfactual sibling; pass <code>--condition text</code> for a faster wiring check or <code>--instruction-cache-dir</code> to cache rendered videos.</p>
    </div>
  </div>
</section>

<section id="datasets" class="wrap chapter no-border" aria-labelledby="data-h">
  <p class="eyebrow">02 / Training Datasets (LeRobot v3.0)</p>
  <h2 id="data-h">22 Hugging Face repositories (39,252 valid training episodes; 40,501 total, 63.27 GB).</h2>
  <p class="note" style="margin-top:6px">Hosted under <a href="{HF_ORG_URL}">huggingface.co/robovif ↗</a> in the <a href="{HF_FULL_COLLECTION_URL}">Full Suite (22 families) ↗</a> collection. Each repository provides 1,650–1,800 training episodes (plus offline validation splits in 14 repos)—roughly half with perturbations and oracle recoveries—paired with clean 224 × 224 video instructions and ordinary-language captions.</p>
  <p class="note" style="margin-top:8px">Hugging Face hosts standard video + ordinary language demonstrations; code recipes for generating additional instruction formats (goal images, technical language, schematics, pointers, multimodal) live in <a href="{INSTRUCTION_FORMATS_DOC_URL}">docs/instruction_formats.md ↗</a>.</p>
  {_code_block(loader_install_code, 'Copy install command')}
  {_code_block(loader_code, 'Copy loader snippet')}
  <p class="note" style="margin-top:8px">For full-repository downloads (all episodes), sign in with <code>hf auth login</code> first to avoid anonymous Hugging Face rate limits.</p>

  <div class="table-scroll" style="margin-top:24px">
    <table>
      <thead>
        <tr>
          <th class="sticky-col">Family</th>
          <th>Hugging Face repo</th>
          <th><a href="../benchmark/#taxonomy">Type</a></th>
          <th class="num">Train eps</th>
          <th class="num">Size (GB)</th>
        </tr>
      </thead>
      <tbody>
        {dataset_trs}
        <tr class="mean-row">
          <td class="sticky-col">Total (22 repos)</td><td></td><td>8 Process · 14 Result</td>
          <td class="num">39,252</td><td class="num">63.27</td>
        </tr>
      </tbody>
    </table>
  </div>
  <p class="table-caption">Episode count note: 39,252 valid training episodes across 22 repos (+ 1 excluded in <code>coloring-advanced</code> + 1,248 offline validation episodes = 40,501 total on Hugging Face). Sizes are decimal GB. Code license: MIT; dataset license: CC BY 4.0.</p>
</section>
"""
    return _shell(
        title="Quickstart & Data · RoboVIF",
        description="Minimal RoboVIF quickstart, LeRobot v3.0 loader snippet, and all 22 Hugging Face dataset repositories.",
        rel_root=r,
        canonical_path="guide/",
        active="guide",
        body=body,
    )


def render_all_pages() -> dict[str, str]:
    pages: dict[str, str] = {
        "index.html": render_homepage(),
        "families/index.html": render_families_catalog(),
        "benchmark/index.html": render_benchmark_page(),
        "guide/index.html": render_guide_page(),
    }
    for idx, fam in enumerate(FAMILIES):
        pages[f"families/{fam['slug']}/index.html"] = render_family_page(idx)
    return pages


if __name__ == "__main__":
    from rebuild_html import main as _rebuild_main

    _rebuild_main()

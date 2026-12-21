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

ASSET_VER = "v2-20261222b"

_TAG_SPECS: dict[str, tuple[str, str, str, str]] = {
    "Result": ("Result", "result", "result", "Result task: judged by the final outcome"),
    "Result Mission": ("Result", "result", "result", "Result task: judged by the final outcome"),
    "Process": ("Process", "process", "process", "Process task: order, direction, or trajectory also matters"),
    "Process Mission": ("Process", "process", "process", "Process task: order, direction, or trajectory also matters"),
}

_ICON_PAPER = (
    '<svg class="cta-ico" viewBox="0 0 24 24" width="16" height="16" fill="none" '
    'stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
    '<polyline points="14 2 14 8 20 8"/>'
    '<line x1="8" y1="13" x2="16" y2="13"/>'
    '<line x1="8" y1="17" x2="13" y2="17"/>'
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
    '<svg class="cta-ico" viewBox="0 0 24 24" width="16" height="16" fill="none" '
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="12" cy="11.5" r="8"/>'
    '<path d="M8.7 10.1c.4-.8 1.5-.8 1.9 0"/>'
    '<path d="M13.4 10.1c.4-.8 1.5-.8 1.9 0"/>'
    '<path d="M8.8 13.7a3.8 3.8 0 0 0 6.4 0"/>'
    '<path d="M5.1 16.3c-.8-.6-1.4.4-.6 1.4l1.5 1.6c.7.7 1.8.6 2.3-.2l.7-1.1"/>'
    '<path d="M18.9 16.3c.8-.6 1.4.4.6 1.4l-1.5 1.6c-.7.7-1.8.6-2.3-.2l-.7-1.1"/>'
    "</svg>"
)


def _p(rel_root: str, target: str) -> str:
    """Resolve a path relative to page root ('.', '..', '../..')."""
    if target == "":
        return "./" if rel_root == "." else rel_root + "/"
    return f"{rel_root}/{target}" if rel_root != "." else target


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
    og_image_url = f"{SITE_URL}/og-card.png"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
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
  <a class="github" href="{GITHUB_REPO_URL}">GitHub ↗</a>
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
    group_cards = []
    for g in FAMILY_GROUPS:
        fam_links = " · ".join(
            f'<a href="families/{slug}/">{escape(FAMILIES_BY_SLUG[slug]["short_name"] if len(g["families"]) > 1 else FAMILIES_BY_SLUG[slug]["name"])}</a>'
            for slug in g["families"]
        )
        group_cards.append(
            f'<div class="home-group">'
            f'<div class="home-group-top"><h3>{escape(g["name"])}</h3>'
            f'{_tag_link(r, g["mission_class"])}</div>'
            f'<p>{escape(g["summary"])}</p>'
            f'<div class="home-group-links">{fam_links}</div>'
            f'</div>'
        )

    m = MAIN_RESULTS_MEAN
    uc = UC_RESULTS_MEAN
    summary_rows = [
        ("BC-Aux (&lt;0.02B, trained on RoboVIF)", m["he_bc_v"], m["he_bc_l"], m["hm_bc_v"], m["hm_bc_l"], uc["bc_v"], uc["bc_l"]),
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
  <p class="lead">A natural way to explain a task to a robot is to show it being done—conveying both what to achieve and how to do it. RoboVIF tests whether changing the demonstration changes the robot's behavior as intended, and whether that intent transfers to a new scene.</p>
  <div class="mobile-picks" role="group" aria-label="Select showcase recording">
    <button type="button" aria-pressed="true">Block Build</button>
    <button type="button" aria-pressed="false">Wandwork</button>
    <button type="button" aria-pressed="false">Train Cargo</button>
  </div>
  <div class="reel">
    <figure class="selected">
      <video muted playsinline loop preload="none" poster="media/block_bridge-exec-thumb.jpg" src="media/block_bridge-exec.mp4" aria-label="Scripted execution of Block Build Bridge assembling a two-span bridge"></video>
      <figcaption><b><a href="families/block-build-bridge/">Block Build Bridge</a></b> <small>3×</small></figcaption>
    </figure>
    <figure>
      <video muted playsinline loop preload="none" poster="media/wand_circling-exec-thumb.jpg" src="media/wand_circling-exec.mp4" aria-label="Scripted execution of Wandwork Circling executing signed loops around rune stones"></video>
      <figcaption><b><a href="families/wandwork-circling/">Wandwork Circling</a></b> <small>2.5×</small></figcaption>
    </figure>
    <figure>
      <video muted playsinline loop preload="none" poster="media/train_cargo-exec-thumb.jpg" src="media/train_cargo-exec.mp4" aria-label="Scripted execution of Train Cargo stacking top-labeled crates onto rail cars"></video>
      <figcaption><b><a href="families/train-cargo/">Train Cargo</a></b> <small>1.5×</small></figcaption>
    </figure>
  </div>
  <div class="reel-tools">
    <button id="reel-toggle" class="toggle" type="button">Play clips</button>
    <button id="reel-reset" type="button" aria-label="Replay showcase clips">↺ Replay</button>
    <p>640 × 512 scripted oracle simulations (playback speed shown per clip).</p>
  </div>
  <div class="btn-row">
    <a class="cta" href="families/">Explore 22 tasks →</a>
    <a class="cta coming-soon" href="#citation" title="Preprint coming soon on arXiv">{_ICON_PAPER}<span>Paper</span></a>
    <a class="cta secondary" href="{GITHUB_REPO_URL}" title="Code on GitHub">{_ICON_GITHUB}<span>Code</span></a>
    <a class="cta secondary" href="{HF_ORG_URL}" title="Datasets on Hugging Face">{_ICON_HF}<span>Datasets</span></a>
  </div>
  <div class="hero-sublinks">
    <a href="#families">22 Tasks ↓</a>
    <a href="#results">Key Findings ↓</a>
    <a href="guide/">Quickstart &amp; Data →</a>
    <a href="#citation">BibTeX ↓</a>
  </div>
</section>

<section id="grounding" class="wrap chapter" aria-labelledby="ground-heading">
  <div class="intro">
    <div><p class="eyebrow">01 / Ground, Don't Copy</p><h2 id="ground-heading">Follow the intent in a new scene—not the arm trajectory.</h2></div>
    <p>A demonstration is filmed in one scene, while the robot acts in a rearranged scene where objects and targets have moved. Simply copying the arm trajectory misses completely—the policy must infer what the demonstration intends and re-ground it to its own environment.</p>
  </div>
  <div class="picks" role="group" aria-label="Select new-scene transfer example">
    <button type="button" aria-pressed="true" data-family="touch-in-order-object"
      data-inst-src="media/touch_object-inst.mp4" data-inst-poster="media/touch_object-inst-poster.jpg"
      data-exec-src="media/touch_object-exec.mp4" data-exec-poster="media/touch_object-exec-poster.jpg"
      data-speed="1.5×"
      data-href="families/touch-in-order-object/"
      data-link-label="Inspect Touch in Order (Object) →"
      data-note="Touch in Order (Object): press the same four toys in the demonstrated order after their table positions are shuffled.">
      Touch in Order (Object)
    </button>
    <button type="button" aria-pressed="false" data-family="organize-placement"
      data-inst-src="media/organize_copy-inst.mp4" data-inst-poster="media/organize_copy-inst-poster.jpg"
      data-exec-src="media/organize_copy-exec.mp4" data-exec-poster="media/organize_copy-exec-poster.jpg"
      data-speed="2×"
      data-href="families/organize-placement/"
      data-link-label="Inspect Organize Placement →"
      data-note="Organize Placement: match each object to its instructed container across a rearranged tabletop layout.">
      Organize Placement
    </button>
    <button type="button" aria-pressed="false" data-family="bookcase-shelves-basic"
      data-inst-src="media/bookcase_basic-inst.mp4" data-inst-poster="media/bookcase_basic-inst-poster.jpg"
      data-exec-src="media/bookcase_basic-exec.mp4" data-exec-poster="media/bookcase_basic-exec-poster.jpg"
      data-speed="2×"
      data-href="families/bookcase-shelves-basic/"
      data-link-label="Inspect Bookcase Shelves Basic →"
      data-note="Bookcase Shelves Basic: install loose boards into the same shelf slots even after the cabinet's slot heights shift vertically.">
      Bookcase Shelves Basic
    </button>
  </div>
  <p aria-live="polite" id="ground-note" class="note" style="margin:14px 0 10px;color:var(--ink)">Touch in Order (Object): press the same four toys in the demonstrated order after their table positions are shuffled.</p>
  <div class="player" data-pair="grounding" data-label="new-scene transfer" data-autoplay="false">
    <div class="pair">
      <figure>
        <figcaption>Demonstration video <small>One scene · <span class="pair-speed">1.5×</span></small></figcaption>
        <video preload="none" muted playsinline poster="media/touch_object-inst-poster.jpg" src="media/touch_object-inst.mp4" aria-label="Demonstration video in source scene"></video>
      </figure>
      <figure>
        <figcaption>Robot execution <small>Rearranged test scene · <span class="pair-speed">1.5×</span></small></figcaption>
        <video preload="none" muted playsinline poster="media/touch_object-exec-poster.jpg" src="media/touch_object-exec.mp4" aria-label="Robot execution in rearranged test scene"></video>
      </figure>
    </div>
  </div>
  <div class="under">
    <p>Every RoboVIF evaluation pairs an observation-only demonstration video (no demonstrator actions or joint states) with a newly rearranged test scene.</p>
    <a id="ground-link" href="families/touch-in-order-object/">Inspect Touch in Order (Object) →</a>
  </div>
</section>

<section id="result-vs-process" class="wrap chapter" aria-labelledby="rvp-heading">
  <div class="intro">
    <div><p class="eyebrow">02 / Result &amp; Process Missions</p><h2 id="rvp-heading">What to achieve—and how to do it.</h2></div>
    <p>In <strong>Result</strong> tasks (<a href="families/?filter=result">14 families</a>), the final outcome defines success—yet watching the full video still shows a feasible build order and strategy. In <strong>Process</strong> tasks (<a href="families/?filter=process">8 families</a>), order, direction, or hidden steps also matter, so different instructions can end in the exact same scene. Toggle between the final frame and the full video below.</p>
  </div>
  <div class="rvp-grid">
    <article class="rvp-col">
      <div class="rvp-head">
        <h3><a href="families/block-build-bridge/">Block Build Bridge</a></h3>
        {_tag_link(r, "Result")}
      </div>
      <div class="rvp-media">
        <img class="rvp-still" src="media/block_bridge-exec-end.jpg" alt="Final frame of Block Build Bridge showing two openings, two-cube piers, and slate blue then rust beams">
        <video class="rvp-video" hidden muted playsinline controls preload="none" poster="media/block_bridge-exec-poster.jpg" data-src="media/block_bridge-exec.mp4" data-label="Full video · 3×"></video>
        <div class="media-badge"><span class="rvp-mode-label">Final frame</span><span>640 × 512</span></div>
      </div>
      <p class="rvp-desc">The final frame specifies the finished bridge, while the full video shows how to assemble piers and beams in a feasible order.</p>
      <div class="rvp-switch" role="group" aria-label="Toggle Block Build Bridge view">
        <button type="button" aria-pressed="true">Final frame</button>
        <button type="button" aria-pressed="false">Full video</button>
      </div>
    </article>

    <article class="rvp-col is-process">
      <div class="rvp-head">
        <h3><a href="families/train-cargo/">Train Cargo</a></h3>
        {_tag_link(r, "Process")}
      </div>
      <div class="rvp-media">
        <img class="rvp-still" src="media/train_cargo-exec-end.jpg" alt="Final frame of Train Cargo where the upper rust crate occludes the mustard yellow label underneath">
        <video class="rvp-video" hidden muted playsinline controls preload="none" poster="media/train_cargo-exec-poster.jpg" data-src="media/train_cargo-exec.mp4" data-label="Full video · 1.5×"></video>
        <div class="media-badge"><span class="rvp-mode-label">Final frame</span><span>640 × 512</span></div>
      </div>
      <p class="rvp-desc">Upper crates conceal the color labels underneath at the end, so only the full video reveals the bottom-to-top stacking order.</p>
      <div class="rvp-switch" role="group" aria-label="Toggle Train Cargo view">
        <button type="button" aria-pressed="true">Final frame</button>
        <button type="button" aria-pressed="false">Full video</button>
      </div>
    </article>

    <article class="rvp-col is-process">
      <div class="rvp-head">
        <h3><a href="families/wandwork-circling/">Wandwork Circling</a></h3>
        {_tag_link(r, "Process")}
      </div>
      <div class="rvp-media">
        <img class="rvp-still" src="media/wand_circling-exec-end.jpg" alt="Final frame of Wandwork Circling showing three lit rune stones and docked wand after the trail has faded">
        <video class="rvp-video" hidden muted playsinline controls preload="none" poster="media/wand_circling-exec-poster.jpg" data-src="media/wand_circling-exec.mp4" data-label="Full video · 2.5×"></video>
        <div class="media-badge"><span class="rvp-mode-label">Final frame</span><span>640 × 512</span></div>
      </div>
      <p class="rvp-desc">Lit runes mark completed targets, but the fading trail leaves visiting order, turn count, and clockwise vs. counterclockwise direction invisible at the end.</p>
      <div class="rvp-switch" role="group" aria-label="Toggle Wandwork Circling view">
        <button type="button" aria-pressed="true">Final frame</button>
        <button type="button" aria-pressed="false">Full video</button>
      </div>
    </article>
  </div>
  <p class="note" style="margin-top:18px">Even on Result tasks, watching the full video outperforms a final goal image when manipulation strategy matters—for example, Box Modules Basic unseen missions: 30.7 vs. 12.2. <a href="benchmark/#formats">Format comparisons →</a></p>
</section>

<section id="missions" class="dark" aria-labelledby="pour-heading">
  <div class="wrap chapter no-border">
    <div class="intro">
      <div><p class="eyebrow">03 / Counterfactual Evaluation</p><h2 id="pour-heading">Same starting table, different demonstrations.</h2></div>
      <p>A robot can complete a familiar task without watching the video at all. Every RoboVIF test case fixes the robot's starting scene and pairs it with conflicting demonstrations recorded in rearranged scenes (3 per case in 21 families; 2 in Jump Start Basic). Changing the video must change the robot's behavior—guessing from the scene alone succeeds at most 1 in 3 times.</p>
    </div>
    <div class="picks" role="group" aria-label="Select conflicting demonstration for Pour Manner">
      <button type="button" aria-pressed="true" data-order="white-green"
        data-inst-src="media/pour_manner-inst.mp4" data-inst-poster="media/pour_manner-inst-poster.jpg"
        data-exec-src="media/pour_manner-exec.mp4" data-exec-poster="media/pour_manner-exec-poster.jpg"
        data-note="Demonstration 1: pour white (corner) → green (corner) → blue (back) → yellow (back).">
        <i class="dot"></i>White → <i class="dot green"></i>Green → <i class="dot blue"></i>Blue → <i class="dot yellow"></i>Yellow
      </button>
      <button type="button" aria-pressed="false" data-order="white-blue"
        data-inst-src="media/pour_manner_s1-inst.mp4" data-inst-poster="media/pour_manner_s1-inst-poster.jpg"
        data-exec-src="media/pour_manner_s1-exec.mp4" data-exec-poster="media/pour_manner_s1-exec-poster.jpg"
        data-note="Demonstration 2: pour white (back) → blue (back) → yellow (corner) → green (back).">
        <i class="dot"></i>White → <i class="dot blue"></i>Blue → <i class="dot yellow"></i>Yellow → <i class="dot green"></i>Green
      </button>
      <button type="button" aria-pressed="false" data-order="yellow-blue"
        data-inst-src="media/pour_manner_s2-inst.mp4" data-inst-poster="media/pour_manner_s2-inst-poster.jpg"
        data-exec-src="media/pour_manner_s2-exec.mp4" data-exec-poster="media/pour_manner_s2-exec-poster.jpg"
        data-note="Demonstration 3: pour yellow (back) → blue (corner) → green (corner) → white (far).">
        <i class="dot yellow"></i>Yellow → <i class="dot blue"></i>Blue → <i class="dot green"></i>Green → <i class="dot"></i>White
      </button>
    </div>
    <p aria-live="polite" id="change">Demonstration 1: pour white (corner) → green (corner) → blue (back) → yellow (back).</p>
    <div class="player" data-pair="tea" data-label="Pour Manner counterfactual" data-autoplay="false">
      <div class="pair">
        <figure>
          <figcaption>Demonstration video <small>Different scene · 2×</small></figcaption>
          <video preload="none" muted playsinline poster="media/pour_manner-inst-poster.jpg" src="media/pour_manner-inst.mp4" aria-label="Pour Manner demonstration video in a different scene"></video>
        </figure>
        <figure>
          <figcaption>Robot execution <small>Fixed test table · 2×</small></figcaption>
          <video preload="none" muted playsinline poster="media/pour_manner-exec-poster.jpg" src="media/pour_manner-exec.mp4" aria-label="Pour Manner robot execution on fixed test table"></video>
        </figure>
      </div>
    </div>
    <div class="under">
      <p>Same starting tray, three conflicting demonstrations: all finish with four full cups, so success requires matching both pouring order and spout side across rearranged scenes.</p>
      <div style="display:flex;gap:18px;align-items:center;flex-wrap:wrap">
        <a id="permalink" href="?order=white-green#missions">Copy pair link</a>
        <a href="families/pour-manner/">Pour Manner details →</a>
      </div>
    </div>
  </div>
</section>

<section id="families" class="wrap chapter" aria-labelledby="fam-heading">
  <div class="intro">
    <div><p class="eyebrow">04 / The Benchmark</p><h2 id="fam-heading">22 manipulation families, over 10 million missions.</h2></div>
    <p>Covering everyday object rearrangement, block assembly, pouring, drawing, articulated lamp adjustment, and more—each with a rearranged test scene, automated grading, and LeRobot v3.0 training data. <a href="families/">Browse filterable catalog →</a></p>
  </div>
  <div class="home-groups">{''.join(group_cards)}</div>
</section>

<section id="results" class="wrap chapter" aria-labelledby="results-heading">
  <div class="intro">
    <div><p class="eyebrow">05 / Key Findings</p><h2 id="results-heading">What current robot policies can—and cannot—follow.</h2></div>
    <p>We evaluated five policy families across 22 tasks (39,252 training episodes) on new scenes, unseen missions, and novel recombinations of familiar parts. <a href="benchmark/#results">All 22-family tables →</a></p>
  </div>
  <div class="stat-strip" aria-label="Benchmark scale summary">
    <div><div class="stat-val">22</div><div class="stat-lbl">Manipulation families (<a href="families/?filter=result">14 Result</a> · <a href="families/?filter=process">8 Process</a>)</div></div>
    <div><div class="stat-val">&gt;10M</div><div class="stat-lbl">Distinct missions (17 discrete + 5 continuous families)</div></div>
    <div><div class="stat-val">39,252</div><div class="stat-lbl">Valid LeRobot v3.0 training episodes (120.87 GB; <a href="guide/#datasets">40,501 total on HF</a>)</div></div>
    <div><div class="stat-val">3×</div><div class="stat-lbl">Conflicting demos per test scene (<a href="benchmark/#taxonomy">2×</a> in Jump Start Basic)</div></div>
  </div>

  <div style="margin-top:28px">
    <p class="note" style="margin-top:0">Macro mean across all 22 families on a 0–100 scale, shown as <span class="sr">Success</span> <span class="pg">(Progress)</span>. <a href="benchmark/#taxonomy">How splits &amp; scoring work →</a></p>
    <div class="table-scroll">
      <table>
        <thead>
          <tr>
            <th class="sticky-col" rowspan="2">Method</th>
            <th colspan="2" class="group-th">Unseen Scene (HE)</th>
            <th colspan="2" class="group-th">Unseen Mission (HM)</th>
            <th colspan="2" class="group-th">Unseen Combo (UC, 9 tasks)</th>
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
    <p class="table-caption">Macro mean averages paired Basic/Advanced variants first (matching paper Table 1). †Zero-shot VLM agent (Qwen3.8-Flash) runs 10 unseen-mission cases per family (1 demo each). <a href="benchmark/#results">Inspect all 22 rows &amp; format studies →</a></p>
    <ul class="takeaways">
      <li><strong>Generalizing to new scenes is much easier than generalizing to new missions:</strong> A compact behavior-cloning policy trained on RoboVIF (BC-Aux) leads overall on video (49.2 unseen scenes), drops to 37.1 on unseen missions, and falls to 18.2 when recombining familiar parts into unseen combinations (X-VLA: 1.9).</li>
      <li><strong>Video beats final goal images and ordinary words when strategy or spatial precision matters:</strong> Full video outperforms last-frame goal images when strategy matters (Box Modules Basic unseen missions: 30.7 vs. 12.2) and wins on identical spatial targets (X-VLA Touch Spatial unseen scenes: 94.6 vs. 5.4), while ordinary text works well when targets have unambiguous names (Touch Object unseen scenes: 100.0 vs. 2.0).</li>
      <li><strong>Precise technical language narrows the gap to video—and pairing channels helps when they complement each other:</strong> Coordinate-level text lifts Paper Cut Basic unseen missions from 3.6 to 66.7 (video: 71.3), and combining video + text on Wandwork Circling reaches 64.0 on unseen scenes versus 29.0 for text alone and 0.0 for video alone.</li>
      <li><strong>Seeing a new instruction format is not enough to transfer to it:</strong> Controlled studies with pointing cues, schematic drawings, and a zero-shot VLM agent separate learning an instruction format from transferring to it—and interpreting a mission from executing it.</li>
    </ul>
  </div>
</section>

<section id="start" class="dark" aria-labelledby="start-heading">
  <div class="wrap chapter no-border">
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
  </div>
</section>

<section id="citation" class="wrap chapter no-border" aria-labelledby="cite-heading">
  <p class="eyebrow">07 / Citation</p>
  <h2 id="cite-heading">Cite RoboVIF</h2>
  <div class="cite-grid">
    <div>
      <p class="cite-title">{escape(PAPER_TITLE)}</p>
      <p class="cite-authors">Yuyang Liu<sup>*</sup>, Xueguang Lyu<sup>*</sup>, Yang Gao<sup>†</sup> · {escape(PAPER_AFFILIATION)}</p>
      <p class="cite-note">Preprint coming soon on arXiv (<code>arXiv:XXXX.XXXXX</code> placeholder).</p>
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
    blocks = []
    for g in FAMILY_GROUPS:
        entries = []
        for slug in g["families"]:
            f = FAMILIES_BY_SLUG[slug]
            tags = [f["mission_class"].lower()]
            entries.append(
                f'<article class="fam-entry" data-tags="{" ".join(tags)}">'
                f'<a class="fam-thumb" href="{slug}/">'
                f'<img loading="lazy" src="../media/{f["media_key"]}-exec-thumb.jpg" alt="{escape(f["name"])} scripted execution preview">'
                f'</a>'
                f'<div class="fam-body">'
                f'<div class="tags">{_tag_link(r, f["mission_class"], same_page_families=True)}</div>'
                f'<h4><a href="{slug}/">{escape(f["name"])}</a></h4>'
                f'<p>{escape(f["summary"])}</p>'
                f'<div class="fam-meta-inline"><span><code>{escape(f["cli_key"])}</code></span>'
                f'<span>{f["k"]} demos/scene</span></div>'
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

    body = f"""
<section class="page-head wrap">
  <div class="crumb"><a href="../">Home</a> / <span>Families</span></div>
  <p class="eyebrow">Task Catalog</p>
  <h1>22 Manipulation Families</h1>
  <p class="lead">Browse by task type. Open any family for paired 640 × 512 demonstration and test-scene videos, task rules, and baseline results.</p>
  <div class="taxonomy-legend" aria-label="Task type legend">
    <span class="taxonomy-legend-item">{_tag_link(r, "Result", same_page_families=True)} <span>Judged by final outcome (14)</span></span>
    <span class="taxonomy-legend-item">{_tag_link(r, "Process", same_page_families=True)} <span>Order, direction, or trajectory also matters (8)</span></span>
    <a class="taxonomy-legend-link" href="../benchmark/#taxonomy">Benchmark design &amp; evaluation →</a>
  </div>
  <div class="filter-bar fam-filters" role="group" aria-label="Filter families">
    <button type="button" data-filter="all" aria-pressed="true">All (22)</button>
    <button type="button" data-filter="result" aria-pressed="false">Result (14)</button>
    <button type="button" data-filter="process" aria-pressed="false">Process (8)</button>
    <span class="filter-count" aria-live="polite">Showing 22 of 22 families</span>
  </div>
</section>
<div class="wrap">
  {''.join(blocks)}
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
            '<tr><td class="sticky-col"><strong>Unseen combo (UC)</strong></td>'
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
    <div><div class="meta-k"><a href="../../benchmark/#taxonomy">Time limit &amp; demos</a></div><div class="meta-v">{f['budget']:,} steps ({f['budget']/20:.0f} s) · {f['k']} demos/case</div></div>
    <div><div class="meta-k">End-effector</div><div class="meta-v" style="font-weight:400">{escape(f['end_effector'])}</div></div>
    <div><div class="meta-k">Training dataset</div><div class="meta-v"><a href="{hf_url}">Hugging Face ↗</a> <span style="font-weight:400;color:var(--muted)">({escape(f['train_eps'])} eps · {escape(f['size_gb'])} GB)</span></div></div>
  </div>
</section>

<section class="wrap chapter" aria-labelledby="media-heading">
  <div class="intro">
    <div><p class="eyebrow">Paired Demonstration &amp; Execution</p><h2 id="media-heading">Demonstration video vs. test-scene execution.</h2></div>
    <p>{escape(f['example_caption'])} Both clips are 640 × 512 scripted oracle simulations.</p>
  </div>
  <div class="player" data-pair="{slug}" data-label="{escape(f['name'])}" data-autoplay="false">
    <div class="pair">
      <figure>
        <figcaption>Demonstration video <small>Different scene · {escape(f['speed_label'])}</small></figcaption>
        <video preload="none" muted playsinline poster="../../media/{f['media_key']}-inst-poster.jpg" src="../../media/{f['media_key']}-inst.mp4" aria-label="{escape(f['name'])} demonstration video"></video>
      </figure>
      <figure>
        <figcaption>Robot execution <small>Test scene · {escape(f['speed_label'])}</small></figcaption>
        <video preload="none" muted playsinline poster="../../media/{f['media_key']}-exec-poster.jpg" src="../../media/{f['media_key']}-exec.mp4" aria-label="{escape(f['name'])} robot execution in test scene"></video>
      </figure>
    </div>
  </div>
</section>

<section class="wrap chapter" aria-labelledby="spec-heading">
  <p class="eyebrow">Task Specification</p>
  <h2 id="spec-heading">Task rules, scene transfer &amp; evaluation.</h2>
  <div class="spec-grid">
    <div class="spec-block"><h3>What the robot must do</h3><p>{escape(f['robot_must_do'])}</p></div>
    <div class="spec-block"><h3>What changes in the new scene</h3><p>{escape(f['environment_transfer'])}</p></div>
    <div class="spec-block"><h3>How it is graded (<a href="../../benchmark/#taxonomy">Success &amp; Progress</a>)</h3><p>{escape(f['success_and_progress'])}</p></div>
    <div class="spec-block"><h3>What is held out · {splits_badge}</h3><p>{escape(f['held_out_rule'])} <a href="../../benchmark/#splits">Split rules →</a></p></div>
  </div>
  {caveat_html}
</section>

<section class="wrap chapter no-border" aria-labelledby="scores-heading">
  <p class="eyebrow">Baseline Results</p>
  <h2 id="scores-heading">Policy performance on {escape(f['name'])}.</h2>
  <p class="note" style="margin-top:8px">0–100 scale, shown as <span class="sr">Success</span> <span class="pg">(Progress)</span> across unseen scenes (HE), unseen missions (HM), and unseen combinations (UC). See <a href="../../benchmark/#taxonomy">design &amp; scoring</a>, <a href="../../benchmark/#results">all 22-family tables</a>, or <a href="../../guide/#quickstart">Quickstart &amp; Data</a>.</p>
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
          <td class="sticky-col"><strong>Unseen scene (HE)</strong></td>
          <td class="num">{_fmt_sp(mr['he_bc_v'])}</td><td class="num">{_fmt_sp(mr['he_bc_l'])}</td>
          <td class="num">{_fmt_sp(mr['he_xv_v'])}</td><td class="num">{_fmt_sp(mr['he_xv_l'])}</td>
          <td class="num">{_fmt_sp(mr['he_pi_v'])}</td><td class="num">{_fmt_sp(mr['he_pi_l'])}</td>
          <td class="num">{_fmt_sp(mr['he_ic_v'])}</td>
          <td class="num">—</td><td class="num">—</td>
        </tr>
        <tr>
          <td class="sticky-col"><strong>Unseen mission (HM)</strong></td>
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
        description=f"{f['name']} ({f['mission_class']}): paired 640x512 scripted recordings, task rules, and RoboVIF paper benchmark results.",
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
        "Held-out environment": "Unseen Scene (HE)",
        "Held-out mission": "Unseen Mission (HM)",
        "Unseen combination": "Unseen Combo (UC)",
    }

    goal_trs = "".join(
        f'<tr><td><a href="../families/{row["slug"]}/">{escape(row["family"])}</a></td>'
        f'<td>{escape(section04_split_labels.get(row["split"], row["split"]))}</td>'
        f'<td class="num">{_fmt_sp((row["video_s"], row["video_p"]))}</td>'
        f'<td class="num">{_fmt_sp((row["goal_s"], row["goal_p"]))}</td>'
        f'<td>{escape(row["delta"])}</td></tr>'
        for row in GOAL_IMAGE_RESULTS
    )

    tech_trs = "".join(
        f'<tr><td><a href="../families/{row["slug"]}/">{escape(row["family"])}</a></td>'
        f'<td>{escape(section04_split_labels.get(row["split"], row["split"]))}</td>'
        f'<td class="num">{_fmt_sp(row["video"])}</td>'
        f'<td class="num">{_fmt_sp(row["ordinary"])}</td>'
        f'<td class="num">{_fmt_sp(row["technical"])}</td></tr>'
        for row in TECH_LANG_RESULTS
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
  <p class="lead">How RoboVIF tests visual instruction following across new scenes and unseen missions, plus complete baseline tables for all 22 manipulation families (0–100 scale, one decimal).</p>
</section>

<section id="taxonomy" class="wrap chapter" aria-labelledby="tax-h">
  <p class="eyebrow">01 / Benchmark Design &amp; Evaluation</p>
  <h2 id="tax-h">How RoboVIF tests visual instruction following.</h2>
  <div class="taxonomy-grid">
    <article class="taxonomy-card accent">
      <div class="taxonomy-card-head">
        <h3>Result Tasks (14 families)</h3>
        {_tag_link(r, "Result")}
      </div>
      <p>Success depends only on the settled final state of the scene. Watching the full demonstration still helps whenever the video shows a feasible build order or manipulation strategy.</p>
    </article>

    <article class="taxonomy-card accent">
      <div class="taxonomy-card-head">
        <h3>Process Tasks (8 families)</h3>
        {_tag_link(r, "Process")}
      </div>
      <p>Success also depends on visiting order, direction, approach side, or hidden steps along the rollout—so conflicting demonstrations can finish in identical final scenes.</p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>22 Manipulation Families</h3>
      </div>
      <p>17 discrete families (&gt;10M distinct missions) plus 5 continuous families (Desk Lamp Basic/Advanced, Paper Cut Basic/Advanced, Touch in Order Spatial), totaling <strong>39,252</strong> training episodes (120.87 GB). <a href="../families/">Browse catalog →</a></p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>Unseen Scenes, Missions &amp; Combos (HE / HM / UC)</h3>
      </div>
      <p><strong>Unseen Scene (HE)</strong> tests trained missions in rearranged scenes (22 families). <strong>Unseen Mission (HM)</strong> tests brand-new missions absent from training in new scenes (22 families). <strong>Unseen Combo (UC)</strong> tests withheld recombinations of familiar parts (9 participating families). <a href="#splits">Split rules ↓</a></p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>Counterfactual Testing</h3>
      </div>
      <p>Each test case fixes the robot's starting scene and pairs it with conflicting demonstrations filmed in separate scenes (3 per case in 21 families; 2 in Jump Start Basic; 4 in the multimodal Wandwork Circling study), capping blind guessing from the table alone at 1 in 3 (or 1 in 2).</p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>Grading: Success, Confusion &amp; Progress</h3>
      </div>
      <p>Every rollout is checked against all conflicting instructions for that test scene and marked as <strong>Success</strong>, <strong>Confusion</strong> (fulfilling one of the other instructions by mistake), or <strong>Fail</strong>, alongside a 0–100 <strong>Progress</strong> score (100.0 only on full success).</p>
    </article>
  </div>
</section>

<section id="splits" class="wrap chapter" aria-labelledby="splits-h">
  <p class="eyebrow">02 / Evaluation Splits &amp; Rules</p>
  <h2 id="splits-h">How policies are tested and scored.</h2>
  <div class="table-scroll">
    <table>
      <thead><tr><th>Split</th><th>CLI key</th><th>Missions</th><th>Scenes</th><th>Role</th></tr></thead>
      <tbody>
        <tr><td><strong>Train</strong></td><td><code>train</code></td><td>Training-eligible missions</td><td>~1,800 oracle episodes / family</td><td>Training only</td></tr>
        <tr><td><strong>Validation</strong></td><td><code>validation</code></td><td>Trained missions</td><td>Held-out validation scenes</td><td>Checkpoint selection only</td></tr>
        <tr><td><strong>Unseen scene (HE)</strong></td><td><code>heldout_scene</code></td><td>Trained missions</td><td>Rearranged unseen scenes</td><td>Reported: 50 cases × 3 demos (2 in Jump Start Basic), 22 families</td></tr>
        <tr><td><strong>Unseen combo (UC)</strong></td><td><code>unseen_combination</code></td><td>Withheld combinations of familiar parts</td><td>Fresh scenes</td><td>Reported: 9 participating families</td></tr>
        <tr><td><strong>Unseen mission (HM)</strong></td><td><code>heldout_mission</code></td><td>Family-specific held-out missions</td><td>New scenes</td><td>Reported: 50 cases × 3 demos (2 in Jump Start Basic), 22 families</td></tr>
      </tbody>
    </table>
  </div>
  <ul id="protocol" class="takeaways">
    <li><strong>Observation-only video boundary:</strong> At reset, policies receive only the 224 × 224 20 fps RGB demonstration clip (no demonstrator actions, joint states, or text in the main video benchmark). At each control step, policies receive the 224 × 224 front camera image and 24-D robot state.</li>
    <li><strong>Shared time budget:</strong> All conflicting demonstrations for a family share the same fixed 20 Hz step limit (3× the 95th-percentile oracle length, minimum 300 steps), so episode length never leaks which instruction was given.</li>
    <li><strong>Verified solvability:</strong> Every published test case is oracle-checked so the scripted demonstrator solves all conflicting instructions for that scene without accidentally satisfying another one.</li>
  </ul>
</section>

<section id="results" class="wrap chapter" aria-labelledby="res-h">
  <p class="eyebrow">03 / Baseline Results</p>
  <h2 id="res-h">How current policies perform across all 22 families.</h2>
  <p class="note" style="margin-top:8px">Results on a 0–100 scale as <span class="sr">Success</span> <span class="pg">(Progress)</span> across <strong>Unseen Scene (HE)</strong>, <strong>Unseen Mission (HM)</strong>, and <strong>Unseen Combo (UC)</strong>. Open any family below for paired videos and task rules.</p>

  <div data-tabs style="margin-top:18px">
    <div class="tabs" role="tablist" aria-label="Benchmark table split view">
      <button type="button" role="tab" aria-selected="true" id="tab-he" aria-controls="panel-he">Unseen Scene (HE)</button>
      <button type="button" role="tab" aria-selected="false" id="tab-hm" aria-controls="panel-hm">Unseen Mission (HM)</button>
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
  <p class="table-caption">*Macro mean averages paired Basic/Advanced (or dual-variant) families first before averaging across task types, matching paper Table 1 &amp; Table 2. Per-family, per-modality policies are evaluated on up to 50 cases × 3 demos (2 in Jump Start Basic) per split; zero-shot VLM agent (Qwen3.8-Flash) runs 10 unseen-mission cases (1 demo each).</p>

  <h3 style="margin-top:32px">Unseen combinations (UC · 9 families)</h3>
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
  <h2 id="fmt-h">Video vs. goal images, text, pointers, and multimodal inputs.</h2>
  <p class="note" style="margin-top:8px">Hugging Face hosts standard video + ordinary language demonstrations; code recipes for generating additional instruction formats (goal images, technical language, schematics, pointers, multimodal) live in <a href="{INSTRUCTION_FORMATS_DOC_URL}">docs/instruction_formats.md ↗</a>.</p>
  <div class="columns">
    <div>
      <h3>Goal images vs. video (BC-Aux)</h3>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Family</th><th>Split</th><th class="num">Video</th><th class="num">Goal image</th><th>Paired diff.</th></tr></thead>
          <tbody>{goal_trs}</tbody>
        </table>
      </div>
      <p class="table-caption">Paired differences (+8.4 / +19.3) come from matched-case re-evaluation of the same video checkpoints alongside goal-image runs.</p>
    </div>
    <div>
      <h3>Technical vs. ordinary language (BC-Aux)</h3>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Family</th><th>Split</th><th class="num">Video</th><th class="num">Ordinary</th><th class="num">Technical</th></tr></thead>
          <tbody>{tech_trs}</tbody>
        </table>
      </div>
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
        "# Full 22-family evaluation (--quick runs 10 cases per split)\n"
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
  <p class="lead">Start in four steps: install the simulator, load the 22 Hugging Face datasets, evaluate a policy, or generate additional instruction formats in the <a href="{GITHUB_REPO_URL}">GitHub codebase ↗</a>.</p>
</section>

<section id="quickstart" class="wrap chapter" aria-labelledby="qs-h">
  <p class="eyebrow">01 / Install &amp; Evaluate</p>
  <h2 id="qs-h">Docker setup &amp; evaluation CLI.</h2>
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
  <h2 id="data-h">22 Hugging Face repositories (39,252 episodes, 120.87 GB).</h2>
  <p class="note" style="margin-top:6px">Hosted under <a href="{HF_ORG_URL}">huggingface.co/robovif ↗</a> in the <a href="{HF_FULL_COLLECTION_URL}">Full Suite (22 families) ↗</a> collection. Each repository provides ~1,800 oracle episodes (roughly half with perturbations and oracle recoveries) paired with clean 224 × 224 video instructions and ordinary-language captions.</p>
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
          <td class="sticky-col">Total (22 repos)</td><td></td><td>14 Result · 8 Process</td>
          <td class="num">39,252</td><td class="num">120.87</td>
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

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
    HF_LITE_COLLECTION_URL,
    HF_ORG_URL,
    INSTRUCTION_DIAGNOSTICS,
    MAIN_RESULTS,
    MAIN_RESULTS_MEAN,
    MAIN_TABLE_ORDER,
    MULTIMODAL_CIRCLING,
    PAPER_AFFILIATION,
    PAPER_TITLE,
    TECH_LANG_RESULTS,
    UC_RESULTS,
    UC_RESULTS_MEAN,
)

ASSET_VER = "v2-20261221c"

_TAG_SPECS: dict[str, tuple[str, str, str, str]] = {
    "Result": ("Result Mission", "result", "result", "Result Mission: final state only"),
    "Result Mission": ("Result Mission", "result", "result", "Result Mission: final state only"),
    "Process": ("Process Mission", "process", "process", "Process Mission: order, manner, or trajectory"),
    "Process Mission": ("Process Mission", "process", "process", "Process Mission: order, manner, or trajectory"),
    "RoboVIF-Lite": ("RoboVIF-Lite", "lite", "lite", "RoboVIF-Lite: 6-family fast subset"),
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
    """Render a clickable, standardized taxonomy badge (Result Mission, Process Mission, or RoboVIF-Lite)."""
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


def _shell(*, title: str, description: str, rel_root: str, active: str, body: str) -> str:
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
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="{escape(description)}">
<meta name="referrer" content="no-referrer">
<title>{escape(title)}</title>
<link rel="icon" href="{_p(rel_root, 'mark.svg')}">
<link rel="stylesheet" href="{_p(rel_root, 'style.css')}?v={ASSET_VER}">
<script src="{_p(rel_root, 'site.js')}?v={ASSET_VER}" defer></script>
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>
<header class="wrap">
  <a class="logo" href="{_p(rel_root, '')}"><img src="{_p(rel_root, 'mark.svg')}" alt="">RoboVIF</a>
  <nav aria-label="Primary">{nav_html}</nav>
  <a class="github" href="{GITHUB_REPO_URL}">GitHub ↗</a>
</header>
<main id="main">
{body}
</main>
<footer class="wrap">
  <a class="logo" href="{_p(rel_root, '')}"><img src="{_p(rel_root, 'mark.svg')}" alt="">RoboVIF</a>
  <div class="foot-links">
    <a href="{_p(rel_root, 'families/')}">22 Families</a>
    <a href="{_p(rel_root, 'benchmark/#taxonomy')}">Taxonomy</a>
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
        ("π<sub>0.5</sub> (3B, fine-tuned*)", m["he_pi_v"], m["he_pi_l"], m["hm_pi_v"], m["hm_pi_l"], uc["pi_v"], uc["pi_l"]),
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
        "  --cases 1 --out results/random_touch_object"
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
  <p class="lead">Inferring task requirements from an observation-only video demonstration and fulfilling them in a new environment across 22 robotic manipulation families.</p>
  <div class="mobile-picks" role="group" aria-label="Select showcase recording">
    <button type="button" aria-pressed="true">Block Build</button>
    <button type="button" aria-pressed="false">Wandwork</button>
    <button type="button" aria-pressed="false">Train Cargo</button>
  </div>
  <div class="reel">
    <figure class="selected">
      <video muted playsinline loop preload="none" poster="media/block_bridge-exec-thumb.jpg" src="media/block_bridge-exec.mp4" aria-label="Scripted execution of Block Build Bridge assembling a two-span bridge"></video>
      <figcaption><b><a href="families/block-build-bridge/">Block Build Bridge</a></b> {_tag_link(r, "Result")} <small>3×</small></figcaption>
    </figure>
    <figure>
      <video muted playsinline loop preload="none" poster="media/wand_circling-exec-thumb.jpg" src="media/wand_circling-exec.mp4" aria-label="Scripted execution of Wandwork Circling executing signed loops around rune stones"></video>
      <figcaption><b><a href="families/wandwork-circling/">Wandwork Circling</a></b> {_tag_link(r, "Process")} <small>2.5×</small></figcaption>
    </figure>
    <figure>
      <video muted playsinline loop preload="none" poster="media/train_cargo-exec-thumb.jpg" src="media/train_cargo-exec.mp4" aria-label="Scripted execution of Train Cargo stacking top-labeled crates onto rail cars"></video>
      <figcaption><b><a href="families/train-cargo/">Train Cargo</a></b> {_tag_link(r, "Process")} <small>1.5×</small></figcaption>
    </figure>
  </div>
  <div class="reel-tools">
    <button id="reel-toggle" class="toggle" type="button">Play clips</button>
    <button id="reel-reset" type="button" aria-label="Replay showcase clips">↺ Replay</button>
    <p>640 × 512 scripted oracle simulations (playback speed shown per clip).</p>
  </div>
  <div class="btn-row">
    <a class="cta" href="families/">Explore 22 families →</a>
    <a class="cta coming-soon" href="#citation" title="Preprint coming soon on arXiv">{_ICON_PAPER}<span>Paper</span></a>
    <a class="cta secondary" href="{GITHUB_REPO_URL}" title="Code on GitHub">{_ICON_GITHUB}<span>Code</span></a>
    <a class="cta secondary" href="{HF_ORG_URL}" title="Datasets on Hugging Face">{_ICON_HF}<span>Datasets</span></a>
  </div>
  <div class="hero-sublinks">
    <a href="benchmark/#taxonomy">Taxonomy &amp; concepts →</a>
    <a href="benchmark/#results">Paper results →</a>
    <a href="guide/">Quickstart &amp; datasets →</a>
    <a href="#citation">BibTeX ↓</a>
  </div>
</section>

<section id="contributions" class="wrap chapter" aria-labelledby="contrib-heading">
  <div class="intro">
    <div><p class="eyebrow">01 / Benchmark Overview</p><h2 id="contrib-heading">Separating instruction following from scene priors.</h2></div>
    <p>RoboVIF formalizes visual instruction following via LTL<sub>f</sub> missions (<a href="families/?filter=result">14 Result Mission</a>, <a href="families/?filter=process">8 Process Mission</a>) and counterfactual test cases pairing one fixed environment with mutually exclusive siblings. <a href="benchmark/#taxonomy">Full taxonomy &amp; protocol →</a></p>
  </div>
  <div class="stat-strip" aria-label="Benchmark scale summary">
    <div><div class="stat-val">22 / 12</div><div class="stat-lbl">Families across 12 groups (<a href="families/?filter=lite">6 RoboVIF-Lite</a>)</div></div>
    <div><div class="stat-val">&gt;10M</div><div class="stat-lbl">Discrete missions (17 fam.) + 5 continuous families</div></div>
    <div><div class="stat-val">39,252</div><div class="stat-lbl">LeRobot v3.0 training episodes (120.87 GB)</div></div>
    <div><div class="stat-val">K = 3</div><div class="stat-lbl">Mutually exclusive siblings (<a href="benchmark/#taxonomy">K = 2</a> Jump Start Basic)</div></div>
  </div>

  <div style="margin-top:32px">
    <h3>Headline paper results</h3>
    <p class="note" style="margin-top:6px">12-group-weighted mean on a 0–100 scale, shown as <span class="sr">Success</span> <span class="pg">(Progress)</span> across <a href="benchmark/#taxonomy">Held-out Environment (HE), Held-out Mission (HM), and Unseen Combinations (UC)</a>.</p>
    <div class="table-scroll">
      <table>
        <thead>
          <tr>
            <th class="sticky-col" rowspan="2">Method</th>
            <th colspan="2" class="group-th">Held-out env. (HE)</th>
            <th colspan="2" class="group-th">Held-out mission (HM)</th>
            <th colspan="2" class="group-th">Unseen comb. (UC, 9 fam.)</th>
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
    <p class="table-caption">*π<sub>0.5</sub> video reports the best fine-tuned recipe per family from the paper. †Zero-shot VLM agent (Qwen3.8-Flash) runs 10 HM cases per family (1 sibling each). <a href="benchmark/#results">All 22 families &amp; format studies →</a></p>
    <ul class="takeaways">
      <li><strong>Mission generalization lags scene generalization:</strong> BC-Aux video drops from 49.2 HE to 37.1 HM, and recombining familiar elements on the 9 UC families drops to 18.2 (X-VLA 1.9).</li>
      <li><strong>Video vs. language flips by cue structure:</strong> Video wins when spatial precision matters (X-VLA Touch Spatial HE: 94.6 vs. 5.4), while ordinary text wins on directly nameable targets (Touch Object HE: 100.0 vs. 2.0).</li>
      <li><strong>Format precision &amp; multimodality:</strong> Technical coordinates narrow the gap to video (Paper Cut Basic HM: 3.6 → 66.7), and combining video + text on Wandwork Circling (K=4) reaches 64.0 HE vs. 29.0 text-only and 0.0 video-only.</li>
    </ul>
  </div>
</section>

<section id="organize" class="wrap chapter" aria-labelledby="org-heading">
  <div class="intro">
    <div><p class="eyebrow">02 / Environment Transfer · Organize Placement</p><h2 id="org-heading">Same mission <span class="math">m</span>, rearranged scene <span class="math">e ≠ e′</span>.</h2></div>
    <p>Instruction video (<span class="math">e′</span>) and test environment (<span class="math">e</span>) place objects and receptacles at different coordinates. Trajectory replay fails; fulfilling <span class="math">φ<sub>m</sub></span> transfers the demonstrated object-to-receptacle mapping.</p>
  </div>
  <div class="player" data-pair="organize" data-label="Organize Placement" data-autoplay="false">
    <div class="pair">
      <figure>
        <figcaption>Video instruction <span class="math">(e′)</span> <small>Scripted · 2×</small></figcaption>
        <video preload="none" muted playsinline poster="media/organize_copy-inst-poster.jpg" src="media/organize_copy-inst.mp4" aria-label="Organize Placement video instruction in environment e prime"></video>
      </figure>
      <figure>
        <figcaption>Scripted execution <span class="math">(e)</span> <small>Test environment · 2×</small></figcaption>
        <video preload="none" muted playsinline poster="media/organize_copy-exec-poster.jpg" src="media/organize_copy-exec.mp4" aria-label="Organize Placement scripted execution in rearranged test environment e"></video>
      </figure>
    </div>
  </div>
  <div class="under">
    <p>Held-out environment example: distinct arm trajectories fulfill the same assignment.</p>
    <a href="families/organize-placement/">Organize Placement details →</a>
  </div>
</section>

<section id="missions" class="dark" aria-labelledby="pour-heading">
  <div class="wrap chapter no-border">
    <div class="intro">
      <div><p class="eyebrow">03 / Counterfactual Test Case · Pour Manner</p><h2 id="pour-heading">Fixed test scene.<br><em>K = 3 mutually exclusive siblings.</em></h2></div>
      <p>One fixed test environment <span class="math">e</span> is paired with <span class="math">K</span> mutually exclusive sibling missions cross-scored against each other; an instruction-blind policy is bounded at <span class="math">1/K</span> (33.3).</p>
    </div>
    <div class="picks" role="group" aria-label="Select sibling mission for Pour Manner">
      <button type="button" aria-pressed="true" data-order="white-green"
        data-inst-src="media/pour_manner-inst.mp4" data-inst-poster="media/pour_manner-inst-poster.jpg"
        data-exec-src="media/pour_manner-exec.mp4" data-exec-poster="media/pour_manner-exec-poster.jpg"
        data-note="Sibling 0: white (corner) → green (corner) → blue (back) → yellow (back).">
        <i class="dot"></i>White → <i class="dot green"></i>Green → <i class="dot blue"></i>Blue → <i class="dot yellow"></i>Yellow
      </button>
      <button type="button" aria-pressed="false" data-order="white-blue"
        data-inst-src="media/pour_manner_s1-inst.mp4" data-inst-poster="media/pour_manner_s1-inst-poster.jpg"
        data-exec-src="media/pour_manner_s1-exec.mp4" data-exec-poster="media/pour_manner_s1-exec-poster.jpg"
        data-note="Sibling 1: white (back) → blue (back) → yellow (corner) → green (back).">
        <i class="dot"></i>White → <i class="dot blue"></i>Blue → <i class="dot yellow"></i>Yellow → <i class="dot green"></i>Green
      </button>
      <button type="button" aria-pressed="false" data-order="yellow-blue"
        data-inst-src="media/pour_manner_s2-inst.mp4" data-inst-poster="media/pour_manner_s2-inst-poster.jpg"
        data-exec-src="media/pour_manner_s2-exec.mp4" data-exec-poster="media/pour_manner_s2-exec-poster.jpg"
        data-note="Sibling 2: yellow (back) → blue (corner) → green (corner) → white (far).">
        <i class="dot yellow"></i>Yellow → <i class="dot blue"></i>Blue → <i class="dot green"></i>Green → <i class="dot"></i>White
      </button>
    </div>
    <p aria-live="polite" id="change"></p>
    <div class="player" data-pair="tea" data-label="Pour Manner sibling" data-autoplay="false">
      <div class="pair">
        <figure>
          <figcaption>Video instruction <span class="math">(e′<sub>k</sub>)</span> <small>Scripted · 2×</small></figcaption>
          <video preload="none" muted playsinline poster="media/pour_manner-inst-poster.jpg" src="media/pour_manner-inst.mp4" aria-label="Pour Manner video instruction"></video>
        </figure>
        <figure>
          <figcaption>Scripted execution <span class="math">(e)</span> <small>Fixed test tray · 2×</small></figcaption>
          <video preload="none" muted playsinline poster="media/pour_manner-exec-poster.jpg" src="media/pour_manner-exec.mp4" aria-label="Pour Manner scripted execution on fixed test tray"></video>
        </figure>
      </div>
    </div>
    <div class="under">
      <p>All three siblings end with all four cups filled; fulfillment depends on cup order and spout approach side.</p>
      <div style="display:flex;gap:18px;align-items:center;flex-wrap:wrap">
        <a id="permalink" href="?order=white-green#missions">Copy pair link</a>
        <a href="families/pour-manner/">Pour Manner details →</a>
      </div>
    </div>
  </div>
</section>

<section id="result-vs-process" class="wrap chapter" aria-labelledby="rvp-heading">
  <div class="intro">
    <div><p class="eyebrow">04 / Result vs. Process Missions</p><h2 id="rvp-heading">When the final frame suffices—and when it does not.</h2></div>
    <p><strong>Result</strong> missions (14) judge only the settled final state <span class="math">s<sub>H</sub></span>; <strong>Process</strong> missions (8) also constrain events, order, manner, or trajectory along <span class="math">τ</span>. <a href="benchmark/#taxonomy">Taxonomy definitions →</a></p>
  </div>
  <div class="rvp-grid">
    <article class="rvp-col">
      <div class="rvp-head">
        <h3><a href="families/block-build-bridge/">Block Build Bridge</a></h3>
        {_tag_link(r, "Result")}
      </div>
      <div class="rvp-media">
        <img class="rvp-still" src="media/block_bridge-exec-end.jpg" alt="Final frame of Block Build Bridge showing two openings, two-cube piers, and slate blue then rust beams">
        <video class="rvp-video" hidden muted playsinline controls preload="none" poster="media/block_bridge-exec-poster.jpg" data-src="media/block_bridge-exec.mp4" data-label="Full video · 3× scripted"></video>
        <div class="media-badge"><span class="rvp-mode-label">Final frame (goal image)</span><span>640 × 512</span></div>
      </div>
      <p class="rvp-desc">Final state <span class="math">s<sub>H</sub></span> uniquely specifies spans, pier height, and beam colors; video adds build sequence guidance.</p>
      <div class="rvp-switch" role="group" aria-label="Toggle Block Build Bridge view">
        <button type="button" aria-pressed="true">Final frame (s<sub>H</sub>)</button>
        <button type="button" aria-pressed="false">Full video (τ)</button>
      </div>
    </article>

    <article class="rvp-col is-process">
      <div class="rvp-head">
        <h3><a href="families/train-cargo/">Train Cargo</a></h3>
        {_tag_link(r, "Process")}
      </div>
      <div class="rvp-media">
        <img class="rvp-still" src="media/train_cargo-exec-end.jpg" alt="Final frame of Train Cargo where the upper rust crate occludes the mustard yellow label underneath">
        <video class="rvp-video" hidden muted playsinline controls preload="none" poster="media/train_cargo-exec-poster.jpg" data-src="media/train_cargo-exec.mp4" data-label="Full video · 1.5× scripted"></video>
        <div class="media-badge"><span class="rvp-mode-label">Final frame (goal image)</span><span>640 × 512</span></div>
      </div>
      <p class="rvp-desc">Upper crates conceal lower top-face labels in <span class="math">s<sub>H</sub></span>; only the full video exposes bottom-to-top stack order.</p>
      <div class="rvp-switch" role="group" aria-label="Toggle Train Cargo view">
        <button type="button" aria-pressed="true">Final frame (s<sub>H</sub>)</button>
        <button type="button" aria-pressed="false">Full video (τ)</button>
      </div>
    </article>

    <article class="rvp-col is-process">
      <div class="rvp-head">
        <h3><a href="families/wandwork-circling/">Wandwork Circling</a></h3>
        {_tag_link(r, "Process")}
      </div>
      <div class="rvp-media">
        <img class="rvp-still" src="media/wand_circling-exec-end.jpg" alt="Final frame of Wandwork Circling showing three lit rune stones and docked wand after the trail has faded">
        <video class="rvp-video" hidden muted playsinline controls preload="none" poster="media/wand_circling-exec-poster.jpg" data-src="media/wand_circling-exec.mp4" data-label="Full video · 2.5× scripted"></video>
        <div class="media-badge"><span class="rvp-mode-label">Final frame (goal image)</span><span>640 × 512</span></div>
      </div>
      <p class="rvp-desc">Lit runes show completed targets, but the fading trail leaves visiting order, turn count, and CW/CCW direction absent from <span class="math">s<sub>H</sub></span>.</p>
      <div class="rvp-switch" role="group" aria-label="Toggle Wandwork Circling view">
        <button type="button" aria-pressed="true">Final frame (s<sub>H</sub>)</button>
        <button type="button" aria-pressed="false">Full video (τ)</button>
      </div>
    </article>
  </div>
  <p class="note" style="margin-top:18px">Even on Result missions, video demonstrations outperform last-frame goal images when execution strategy matters (e.g., Box Modules Basic HM: 30.7 vs. 8.0). <a href="benchmark/#formats">View full format studies →</a></p>
</section>

<section id="families" class="wrap chapter" aria-labelledby="fam-heading">
  <div class="intro">
    <div><p class="eyebrow">05 / Task Coverage</p><h2 id="fam-heading">22 families in 12 family groups.</h2></div>
    <p>Each family ships its own environment generator, oracle, evaluator, splits, and LeRobot v3.0 dataset. <a href="families/">Browse filterable catalog →</a> · <a href="families/?filter=lite">RoboVIF-Lite (6) →</a></p>
  </div>
  <div class="home-groups">{''.join(group_cards)}</div>
</section>

<section id="start" class="dark" aria-labelledby="start-heading">
  <div class="wrap chapter no-border">
    <p class="eyebrow">06 / Quickstart</p>
    <h2 id="start-heading">Run RoboVIF in one command.</h2>
    <div class="quick">
      <div>
        <p class="lead" style="font-size:17px">Evaluate Python or HTTP policies on any family, the 6-family <a href="families/?filter=lite">RoboVIF-Lite</a> subset, or all 22 families.</p>
        <div class="quick-links">
          <a href="guide/">Quickstart &amp; 22 HF datasets →</a>
          <a href="benchmark/">Taxonomy &amp; paper tables →</a>
          <a href="{GITHUB_REPO_URL}">Full docs on GitHub ↗</a>
        </div>
      </div>
      <div>
        {_code_block(home_quickstart_code, 'Copy command')}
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
        description="RoboVIF: A Robotic Visual Instruction Following Benchmark across 22 manipulation families in 12 family groups with counterfactual video-instruction evaluation.",
        rel_root=r,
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
            if f["lite"]:
                tags.append("lite")
            lite_html = _tag_link(r, "RoboVIF-Lite", same_page_families=True) if f["lite"] else ""
            entries.append(
                f'<article class="fam-entry" data-tags="{" ".join(tags)}">'
                f'<a class="fam-thumb" href="{slug}/">'
                f'<img loading="lazy" src="../media/{f["media_key"]}-exec-thumb.jpg" alt="{escape(f["name"])} scripted execution preview">'
                f'</a>'
                f'<div class="fam-body">'
                f'<div class="tags">{_tag_link(r, f["mission_class"], same_page_families=True)}{lite_html}</div>'
                f'<h4><a href="{slug}/">{escape(f["name"])}</a></h4>'
                f'<p>{escape(f["summary"])}</p>'
                f'<div class="fam-meta-inline"><span><code>{escape(f["cli_key"])}</code></span>'
                f'<span>K={f["k"]}</span></div>'
                f'</div>'
                f'</article>'
            )
        single_cls = " single" if len(entries) == 1 else ""
        blocks.append(
            f'<section class="group-block" id="{g["id"]}">'
            f'<div class="group-head"><div>'
            f'<p class="eyebrow" style="margin-bottom:6px">Family group · {len(entries)} {"family" if len(entries)==1 else "families"}</p>'
            f'<div class="group-title-row"><h2>{escape(g["name"])}</h2>{_tag_link(r, g["mission_class"], same_page_families=True)}</div>'
            f'</div><p>{escape(g["summary"])}</p></div>'
            f'<div class="group-rows{single_cls}">{"".join(entries)}</div>'
            f'</section>'
        )

    body = f"""
<section class="page-head wrap">
  <div class="crumb"><a href="../">Home</a> / <span>Families</span></div>
  <p class="eyebrow">Task Catalog</p>
  <h1>22 Families across 12 Family Groups</h1>
  <p class="lead">Filter by mission type or the 6-family RoboVIF-Lite subset. Open any family for paired 640 × 512 instruction/execution videos, task rules, and benchmark scores.</p>
  <div class="taxonomy-legend" aria-label="Mission taxonomy legend">
    <span class="taxonomy-legend-item">{_tag_link(r, "Result", same_page_families=True)} <span>Final state only (14)</span></span>
    <span class="taxonomy-legend-item">{_tag_link(r, "Process", same_page_families=True)} <span>Order, manner, or trajectory matters (8)</span></span>
    <span class="taxonomy-legend-item">{_tag_link(r, "RoboVIF-Lite", same_page_families=True)} <span>6-family fast subset (3 Result Mission, 3 Process Mission)</span></span>
    <a class="taxonomy-legend-link" href="../benchmark/#taxonomy">Full protocol &amp; definitions →</a>
  </div>
  <div class="filter-bar fam-filters" role="group" aria-label="Filter families">
    <button type="button" data-filter="all" aria-pressed="true">All (22)</button>
    <button type="button" data-filter="result" aria-pressed="false">Result Mission (14)</button>
    <button type="button" data-filter="process" aria-pressed="false">Process Mission (8)</button>
    <button type="button" data-filter="lite" aria-pressed="false">RoboVIF-Lite (6)</button>
    <span class="filter-count" aria-live="polite">Showing 22 of 22 families (12 family groups)</span>
  </div>
</section>
<div class="wrap">
  {''.join(blocks)}
</div>
"""
    return _shell(
        title="Families (22) · RoboVIF",
        description="Browse all 22 RoboVIF robotic manipulation families across 12 family groups with Result, Process, and RoboVIF-Lite filters.",
        rel_root=r,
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

    lite_tag = _tag_link(r, "RoboVIF-Lite") if f["lite"] else ""
    caveat_html = f'<div class="callout"><strong>Note:</strong> {escape(f["caveat"])}</div>' if f["caveat"] else ""

    mr = MAIN_RESULTS[slug]
    ucr = UC_RESULTS.get(slug)
    splits_badge = "HE · UC · HM" if ucr else "HE · HM"
    uc_row_html = ""
    if ucr:
        uc_row_html = (
            '<tr><td class="sticky-col"><strong>Unseen comb. (UC)</strong></td>'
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
    {lite_tag}
    <a class="taxonomy-ref" href="../../benchmark/#taxonomy">Mission taxonomy &amp; definitions →</a>
  </div>
  <h1>{escape(f['name'])}</h1>
  <p class="lead">{escape(f['summary'])}</p>
  {variant_html}
  <div class="meta-grid">
    <div><div class="meta-k">Family key</div><div class="meta-v"><code>{escape(f['cli_key'])}</code></div></div>
    <div><div class="meta-k"><a href="../../benchmark/#taxonomy">Budget &amp; siblings</a></div><div class="meta-v">{f['budget']:,} steps ({f['budget']/20:.0f} s) · K = {f['k']}</div></div>
    <div><div class="meta-k">End-effector</div><div class="meta-v" style="font-weight:400">{escape(f['end_effector'])}</div></div>
    <div><div class="meta-k">Training dataset</div><div class="meta-v"><a href="{hf_url}">Hugging Face ↗</a> <span style="font-weight:400;color:var(--muted)">({escape(f['train_eps'])} eps · {escape(f['size_gb'])} GB)</span></div></div>
  </div>
</section>

<section class="wrap chapter" aria-labelledby="media-heading">
  <div class="intro">
    <div><p class="eyebrow">Paired Scripted Recordings</p><h2 id="media-heading">Video instruction vs. test execution.</h2></div>
    <p>{escape(f['example_caption'])} Both clips are 640 × 512 scripted oracle simulations.</p>
  </div>
  <div class="player" data-pair="{slug}" data-label="{escape(f['name'])}" data-autoplay="false">
    <div class="pair">
      <figure>
        <figcaption>Video instruction <span class="math">(e′)</span> <small>Scripted · {escape(f['speed_label'])}</small></figcaption>
        <video preload="none" muted playsinline poster="../../media/{f['media_key']}-inst-poster.jpg" src="../../media/{f['media_key']}-inst.mp4" aria-label="{escape(f['name'])} video instruction"></video>
      </figure>
      <figure>
        <figcaption>Scripted execution <span class="math">(e)</span> <small>Test environment · {escape(f['speed_label'])}</small></figcaption>
        <video preload="none" muted playsinline poster="../../media/{f['media_key']}-exec-poster.jpg" src="../../media/{f['media_key']}-exec.mp4" aria-label="{escape(f['name'])} scripted execution in test environment"></video>
      </figure>
    </div>
  </div>
</section>

<section class="wrap chapter" aria-labelledby="spec-heading">
  <p class="eyebrow">Task Specification</p>
  <h2 id="spec-heading">Task, transfer, evaluator &amp; splits.</h2>
  <div class="spec-grid">
    <div class="spec-block"><h3>Required behavior</h3><p>{escape(f['robot_must_do'])}</p></div>
    <div class="spec-block"><h3>Environment transfer (<span class="math">e′ → e</span>)</h3><p>{escape(f['environment_transfer'])}</p></div>
    <div class="spec-block"><h3>Evaluator (<a href="../../benchmark/#taxonomy">Success &amp; Progress</a>)</h3><p>{escape(f['success_and_progress'])}</p></div>
    <div class="spec-block"><h3>Held-out rule · {splits_badge}</h3><p>{escape(f['held_out_rule'])} <a href="../../benchmark/#splits">Split protocol →</a></p></div>
  </div>
  {caveat_html}
</section>

<section class="wrap chapter no-border" aria-labelledby="scores-heading">
  <p class="eyebrow">Paper Benchmark Reference</p>
  <h2 id="scores-heading">Baseline results on {escape(f['name'])}.</h2>
  <p class="note" style="margin-top:8px">0–100 scale, <span class="sr">Success</span> <span class="pg">(Progress)</span>; see <a href="../../benchmark/#taxonomy">HE/HM/UC definitions</a> and <a href="../../benchmark/#results">full paper tables</a>. Need install or CLI usage? See <a href="../../guide/#quickstart">Quickstart &amp; Data</a>.</p>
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
          <td class="sticky-col"><strong>Held-out env. (HE)</strong></td>
          <td class="num">{_fmt_sp(mr['he_bc_v'])}</td><td class="num">{_fmt_sp(mr['he_bc_l'])}</td>
          <td class="num">{_fmt_sp(mr['he_xv_v'])}</td><td class="num">{_fmt_sp(mr['he_xv_l'])}</td>
          <td class="num">{_fmt_sp(mr['he_pi_v'])}</td><td class="num">{_fmt_sp(mr['he_pi_l'])}</td>
          <td class="num">{_fmt_sp(mr['he_ic_v'])}</td>
          <td class="num">—</td><td class="num">—</td>
        </tr>
        <tr>
          <td class="sticky-col"><strong>Held-out mission (HM)</strong></td>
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
        trs.append(f'<tr class="mean-row"><td class="sticky-col">12-group mean</td>{mean_cells}</tr>')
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
        '<tr class="mean-row"><td class="sticky-col">Group mean (6 groups)</td>'
        + "".join(f'<td class="num">{_fmt_sp(UC_RESULTS_MEAN[c])}</td>' for c in ["bc_v", "bc_l", "xv_v", "xv_l", "pi_v", "pi_l", "ic_v"])
        + "</tr>"
    )

    goal_trs = "".join(
        f'<tr><td><a href="../families/{row["slug"]}/">{escape(row["family"])}</a></td><td>{escape(row["split"])}</td>'
        f'<td class="num">{_fmt_sp((row["video_s"], row["video_p"]))}</td>'
        f'<td class="num">{_fmt_sp((row["goal_s"], row["goal_p"]))}</td>'
        f'<td>{escape(row["delta"])}</td></tr>'
        for row in GOAL_IMAGE_RESULTS
    )

    tech_trs = "".join(
        f'<tr><td><a href="../families/{row["slug"]}/">{escape(row["family"])}</a></td><td>{escape(row["split"])}</td>'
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
        f'<tr><td>{escape(row["split"])}</td>'
        f'<td class="num">{_fmt_sp(row["vl"])}</td>'
        f'<td class="num">{_fmt_sp(row["l"])}</td>'
        f'<td class="num">{_fmt_sp(row["v"])}</td></tr>'
        for row in MULTIMODAL_CIRCLING
    )

    body = f"""
<section class="page-head wrap">
  <div class="crumb"><a href="../">Home</a> / <span>Benchmark</span></div>
  <p class="eyebrow">Taxonomy, Protocol &amp; Paper Results</p>
  <h1>Benchmark Taxonomy &amp; Results</h1>
  <p class="lead">Canonical definitions of RoboVIF's mission taxonomy, counterfactual evaluation protocol, generalization splits, and verified paper tables (0–100 scale, one decimal).</p>
</section>

<section id="taxonomy" class="wrap chapter" aria-labelledby="tax-h">
  <p class="eyebrow">01 / Mission Taxonomy &amp; Benchmark Concepts</p>
  <h2 id="tax-h">Core concepts used across the site.</h2>
  <div class="taxonomy-grid">
    <article class="taxonomy-card accent">
      <div class="taxonomy-card-head">
        <h3>Result Mission (14 families)</h3>
        {_tag_link(r, "Result")}
      </div>
      <p>Fulfillment (<span class="math">τ ⊨ φ<sub>m</sub></span>) depends only on the settled final state <span class="math">s<sub>H</sub></span>. Video demonstrations still supply execution strategy and motion guidance on how to reach <span class="math">s<sub>H</sub></span>.</p>
    </article>

    <article class="taxonomy-card accent">
      <div class="taxonomy-card-head">
        <h3>Process Mission (8 families)</h3>
        {_tag_link(r, "Process")}
      </div>
      <p>Fulfillment also constrains events, order, manner, or trajectory along the rollout <span class="math">τ</span>, so distinct sibling missions can share observationally identical final states.</p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>12 Family Groups / 22 Families</h3>
      </div>
      <p>Ten paired Basic/Advanced or dual-variant groups plus two single-family groups (Pour Manner, Train Cargo): <strong>17 discrete families</strong> (&gt;10M missions) and <strong>5 continuous families</strong> (Desk Lamp Basic/Advanced, Paper Cut Basic/Advanced, Touch in Order Spatial), totaling <strong>39,252</strong> training episodes (120.87 GB). <a href="../families/">Browse catalog →</a></p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>RoboVIF-Lite (6 families)</h3>
        {_tag_link(r, "RoboVIF-Lite")}
      </div>
      <p>Balanced 6-family subset spanning <strong>3 Result Mission</strong> (Organize Placement, Bookcase Shelves Basic, Paper Cut Basic) and <strong>3 Process Mission</strong> (Touch in Order Object, Pour Manner, Wandwork Route) families for fast benchmarking.</p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>Counterfactual Siblings (<span class="math">K</span>) &amp; Metrics</h3>
      </div>
      <p>Each test case pairs one fixed test environment <span class="math">e</span> with <span class="math">K</span> mutually exclusive sibling missions (<span class="math">K = 3</span> in 21 families; <span class="math">K = 2</span> in Jump Start Basic; <span class="math">K = 4</span> in the multimodal Wandwork Circling study). Rollouts are cross-scored into <strong>Success</strong>, <strong>Confusion</strong>, or <strong>Fail</strong> (blind bound <span class="math">1/K</span>), plus normalized <strong>Progress</strong> in [0, 100] (100.0 iff success).</p>
    </article>

    <article class="taxonomy-card">
      <div class="taxonomy-card-head">
        <h3>Generalization Splits (HE / HM / UC)</h3>
      </div>
      <p><strong>HE</strong> (Held-out Environment): trained missions in unseen environments (22 families). <strong>HM</strong> (Held-out Mission): unseen missions absent from training in new environments (22 families). <strong>UC</strong> (Unseen Combinations): withheld recombinations of familiar components (9 families across 6 groups). <a href="#splits">Split rules ↓</a></p>
    </article>
  </div>
</section>

<section id="splits" class="wrap chapter" aria-labelledby="splits-h">
  <p class="eyebrow">02 / Evaluation Protocol &amp; Splits</p>
  <h2 id="splits-h">Five split roles &amp; rollout contract.</h2>
  <div class="table-scroll">
    <table>
      <thead><tr><th>Split</th><th>CLI key</th><th>Missions</th><th>Environments</th><th>Role</th></tr></thead>
      <tbody>
        <tr><td><strong>Train</strong></td><td><code>train</code></td><td>Training-eligible missions</td><td>~1,800 oracle episodes / family</td><td>Training only</td></tr>
        <tr><td><strong>Validation</strong></td><td><code>validation</code></td><td>Trained missions</td><td>Held-out validation scenes</td><td>Checkpoint selection only</td></tr>
        <tr><td><strong>Held-out environment (HE)</strong></td><td><code>heldout_scene</code></td><td>Trained missions</td><td>Unseen environments</td><td>Reported: 50 cases × K siblings (22 families)</td></tr>
        <tr><td><strong>Unseen combination (UC)</strong></td><td><code>unseen_combination</code></td><td>Withheld combinations of familiar parts</td><td>Fresh environments</td><td>Reported: 9 participating families (6 groups)</td></tr>
        <tr><td><strong>Held-out mission (HM)</strong></td><td><code>heldout_mission</code></td><td>Family-specific held-out unit / cell</td><td>New environments</td><td>Reported: 50 cases × K siblings (22 families)</td></tr>
      </tbody>
    </table>
  </div>
  <ul id="protocol" class="takeaways">
    <li><strong>Observation-only boundary:</strong> At reset, policies receive only the sibling's 224 × 224 20 fps RGB instruction clip (no actions, proprioception, or <code>mission_text</code> in the main video benchmark). At each step, policies receive the 224 × 224 front image and 24-D robot state.</li>
    <li><strong>Shared step budget:</strong> All siblings in a family share the same fixed 20 Hz step budget (<span class="math">3 × p95</span> of oracle rollout lengths, minimum 300 controls), so horizon leaks no sibling identity.</li>
    <li><strong>Oracle-certified admissibility:</strong> Every published test case is verified so the scripted oracle fulfills all <span class="math">K</span> siblings and none of its rollouts fulfills a different sibling.</li>
  </ul>
</section>

<section id="results" class="wrap chapter" aria-labelledby="res-h">
  <p class="eyebrow">03 / Verified Paper Results</p>
  <h2 id="res-h">Main benchmark results across all 22 families.</h2>
  <p class="note" style="margin-top:8px">Paper Table 1 on a 0–100 scale as <span class="sr">Success</span> <span class="pg">(Progress)</span>. Mean row weights the 12 family groups equally. See <a href="../families/">individual family pages</a> for specs and videos.</p>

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
  <p class="table-caption">Per-family, per-modality policies evaluated on up to 50 cases × K siblings per split; π<sub>0.5</sub> video reports the stronger fine-tuning recipe per family from the paper; zero-shot VLM agent (Qwen3.8-Flash) runs 10 HM cases (1 sibling each).</p>

  <h3 style="margin-top:32px">Unseen combinations (UC · 9 families across 6 groups)</h3>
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
  <p class="eyebrow">04 / Instruction Format Studies</p>
  <h2 id="fmt-h">Goal images, technical text, pointers &amp; multimodal inputs.</h2>
  <p class="note" style="margin-top:8px">Public releases pair video with ordinary language; the tables below summarize the paper's diagnostic instruction-format comparisons.</p>
  <div class="columns">
    <div>
      <h3>Goal images vs. video (BC-Aux)</h3>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Family</th><th>Split</th><th class="num">Video</th><th class="num">Goal image</th><th>Paired diff.</th></tr></thead>
          <tbody>{goal_trs}</tbody>
        </table>
      </div>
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
        title="Benchmark Taxonomy & Results · RoboVIF",
        description="RoboVIF mission taxonomy (Result, Process, RoboVIF-Lite), counterfactual evaluation splits, and verified paper benchmark tables across 22 families.",
        rel_root=r,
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
        f'<td class="num">{escape(f["size_gb"])}</td>'
        f'<td>{_tag_link(r, "RoboVIF-Lite") if f["lite"] else "—"}</td></tr>'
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
        "  --cases 1 --out results/random_touch_object\n\n"
        "# RoboVIF-Lite 6-family fast suite (10 HE + 10 HM cases each)\n"
        "robovif-eval --policy examples.adapters.custom_policy_adapter:CustomAdapterPolicy \\\n"
        "  --suite lite --quick --out results/custom_lite"
    )
    loader_code = (
        "from lerobot.datasets.lerobot_dataset import LeRobotDataset\n\n"
        'ds = LeRobotDataset("robovif/touch_in_order-object", video_backend="pyav")\n'
        'sample = ds[0]  # observation.images.front, observation.state (24-D), action (7-D)\n'
        'clip_path = ds.root / sample["instruction.video_reference"]  # 224x224 instruction clip'
    )

    body = f"""
<section class="page-head wrap">
  <div class="crumb"><a href="../">Home</a> / <span>Quickstart &amp; Data</span></div>
  <p class="eyebrow">Code &amp; Datasets</p>
  <h1>Quickstart &amp; 22-Family Datasets</h1>
  <p class="lead">Minimal commands to run the evaluator and load the 22 LeRobot v3.0 dataset repositories. For full local install, unified 24-D/7-D contracts, custom adapters, and HTTP server docs, see the <a href="{GITHUB_REPO_URL}">GitHub repository ↗</a>.</p>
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
      <p class="note" style="margin-top:6px">Evaluate Python or HTTP policies on single families, <a href="../families/?filter=lite">RoboVIF-Lite</a>, or all 22 families. See <a href="../benchmark/#taxonomy">taxonomy &amp; split definitions</a>.</p>
      {_code_block(quickstart_code, 'Copy eval commands')}
    </div>
  </div>
</section>

<section id="datasets" class="wrap chapter no-border" aria-labelledby="data-h">
  <p class="eyebrow">02 / Training Datasets (LeRobot v3.0)</p>
  <h2 id="data-h">22 Hugging Face repositories (39,252 episodes, 120.87 GB).</h2>
  <p class="note" style="margin-top:6px">Hosted under <a href="{HF_ORG_URL}">huggingface.co/robovif ↗</a> in <a href="{HF_FULL_COLLECTION_URL}">Full Suite (22 families) ↗</a> and <a href="{HF_LITE_COLLECTION_URL}">RoboVIF-Lite (6 families) ↗</a>. Each repository provides ~1,800 oracle episodes (roughly half with perturbations and oracle recoveries) paired with clean 224 × 224 video instructions and ordinary-language captions.</p>
  {_code_block(loader_code, 'Copy loader snippet')}

  <div class="table-scroll" style="margin-top:24px">
    <table>
      <thead>
        <tr>
          <th class="sticky-col">Family</th>
          <th>Hugging Face repo</th>
          <th><a href="../benchmark/#taxonomy">Type</a></th>
          <th class="num">Train eps</th>
          <th class="num">Size (GB)</th>
          <th><a href="../benchmark/#taxonomy">RoboVIF-Lite</a></th>
        </tr>
      </thead>
      <tbody>
        {dataset_trs}
        <tr class="mean-row">
          <td class="sticky-col">Total (22 repos)</td><td></td><td>14 Result Mission / 8 Process Mission</td>
          <td class="num">39,252</td><td class="num">120.87</td><td>6</td>
        </tr>
      </tbody>
    </table>
  </div>
  <p class="table-caption">Sizes are decimal GB. Code license: MIT; dataset license: CC BY 4.0.</p>
</section>
"""
    return _shell(
        title="Quickstart & Data · RoboVIF",
        description="Minimal RoboVIF quickstart, LeRobot v3.0 loader snippet, and all 22 Hugging Face dataset repositories.",
        rel_root=r,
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

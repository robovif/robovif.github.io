"""HTML page generators for the self-contained RoboVIF v2 research website.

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

ASSET_VER = "v2-20261219"

CUSTOM_ADAPTER_CODE = '''from __future__ import annotations

import numpy as np
from vifbench.interface import ActionChunk, Instruction, Observation, uniform


class CustomAdapterPolicy:
    """Minimal contract-compliant adapter template."""

    def __init__(self, num_frames: int = 16, chunk: int = 16, execute: int = 8):
        if num_frames < 1 or chunk < 1 or not 1 <= execute <= chunk:
            raise ValueError("num_frames >= 1 and 1 <= execute <= chunk required")
        self.num_frames = int(num_frames)
        self.chunk = int(chunk)
        self.execute = int(execute)
        self.identity = {
            "name": "custom-adapter-template",
            "sampler": f"uniform_with_ends:{self.num_frames}",
            "chunk": self.chunk,
            "execute": self.execute,
        }
        self._context = None
        self._text = None
        self._contract = None
        self._rng = np.random.default_rng(0)

    def reset(self, instruction: Instruction, seed: int) -> None:
        self._rng = np.random.default_rng(seed)
        self._contract = instruction.action_contract or {}
        if instruction.frames is not None:
            frames, _ = uniform(instruction.frames, self.num_frames)
            self._context = frames.astype(np.float32) / 255.0
            self._text = None
        else:
            self._context = None
            self._text = instruction.text

    def _predict_chunk(self, image: np.ndarray, state: np.ndarray) -> np.ndarray:
        """Replace with model forward pass; returns float32 [chunk, 7]."""
        _ = (image, state, self._context, self._text)
        actions = np.zeros((self.chunk, 7), dtype=np.float32)
        aux = (self._contract or {}).get("auxiliary", {})
        if aux.get("inert"):
            actions[:, 6] = 0.0
        return actions

    def act(self, obs: Observation) -> ActionChunk:
        actions = self._predict_chunk(obs.image, obs.state)
        return ActionChunk(np.clip(actions, -1.0, 1.0).astype(np.float32), execute=self.execute)
'''


def _p(rel_root: str, target: str) -> str:
    """Resolve a path relative to page root ('.', '..', '../..')."""
    if target == "":
        return "./" if rel_root == "." else rel_root + "/"
    return f"{rel_root}/{target}" if rel_root != "." else target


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
        ("guide", "Guide &amp; Data", _p(rel_root, "guide/")),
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
    <a href="{_p(rel_root, 'benchmark/')}">Protocol &amp; Results</a>
    <a href="{_p(rel_root, 'guide/')}">Guide &amp; Datasets</a>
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
    # Group directory links
    group_cards = []
    for g in FAMILY_GROUPS:
        fam_links = " · ".join(
            f'<a href="families/{slug}/">{escape(FAMILIES_BY_SLUG[slug]["short_name"] if len(g["families"]) > 1 else FAMILIES_BY_SLUG[slug]["name"])}</a>'
            for slug in g["families"]
        )
        first = FAMILIES_BY_SLUG[g["families"][0]]
        cls_tag = "process" if first["mission_class"] == "Process" else "result"
        group_cards.append(
            f'<div class="home-group">'
            f'<div class="home-group-top"><h3>{escape(g["name"])}</h3>'
            f'<span class="tag {cls_tag}">{escape(first["mission_class"])} · {escape(g["domain"])}</span></div>'
            f'<p>{escape(g["summary"])}</p>'
            f'<div class="home-group-links">{fam_links}</div>'
            f'</div>'
        )

    # Compact headline mean table on homepage
    m = MAIN_RESULTS_MEAN
    uc = UC_RESULTS_MEAN
    summary_rows = [
        ("BC-Aux (<0.02B, trained on RoboVIF)", m["he_bc_v"], m["he_bc_l"], m["hm_bc_v"], m["hm_bc_l"], uc["bc_v"], uc["bc_l"]),
        ("X-VLA (0.9B, fine-tuned)", m["he_xv_v"], m["he_xv_l"], m["hm_xv_v"], m["hm_xv_l"], uc["xv_v"], uc["xv_l"]),
        ("ICRT (DROID init, obs.-only video prompt)", m["he_ic_v"], None, m["hm_ic_v"], None, uc["ic_v"], None),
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

    goal_trs = "".join(
        "<tr>"
        f'<td><a href="families/{row["slug"]}/">{escape(row["family"])}</a></td>'
        f'<td>{escape(row["split"])}</td>'
        f'<td class="num">{_fmt_sp((row["video_s"], row["video_p"]))}</td>'
        f'<td class="num">{_fmt_sp((row["goal_s"], row["goal_p"]))}</td>'
        f'<td>{escape(row["delta"])}</td>'
        "</tr>"
        for row in GOAL_IMAGE_RESULTS
    )

    home_quickstart_code = (
        "export MUJOCO_GL=osmesa PYOPENGL_PLATFORM=osmesa\n"
        "robovif-eval --policy examples.random_policy:RandomPolicy \\\n"
        "  --families touch_in_order/object --splits heldout_scene \\\n"
        "  --cases 1 --rollout-seeds 0 --allow-generated \\\n"
        "  --out results/random_touch_object"
    )

    body = f"""
<section class="hero wrap" aria-labelledby="title">
  <p class="eyebrow">RoboVIF · Visual Instruction Following Benchmark</p>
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
  <p class="lead">RoboVIF formalizes and evaluates visual instruction following in robotic manipulation: inferring task requirements from an observation-only video demonstration and fulfilling them in a new environment.</p>
  <div class="mobile-picks" role="group" aria-label="Select showcase recording">
    <button type="button" aria-pressed="true">Block Build</button>
    <button type="button" aria-pressed="false">Wandwork</button>
    <button type="button" aria-pressed="false">Train Cargo</button>
  </div>
  <div class="reel">
    <figure class="selected">
      <video muted playsinline loop preload="none" poster="media/block_bridge-exec-thumb.jpg" src="media/block_bridge-exec.mp4" aria-label="Scripted execution of Block Build Bridge assembling a two-span bridge"></video>
      <figcaption><b><a href="families/block-build-bridge/">Block Build Bridge</a></b> Result · assembly <small>3×</small></figcaption>
    </figure>
    <figure>
      <video muted playsinline loop preload="none" poster="media/wand_circling-exec-thumb.jpg" src="media/wand_circling-exec.mp4" aria-label="Scripted execution of Wandwork Circling executing signed loops around rune stones"></video>
      <figcaption><b><a href="families/wandwork-circling/">Wandwork Circling</a></b> Process · signed loops <small>2.5×</small></figcaption>
    </figure>
    <figure>
      <video muted playsinline loop preload="none" poster="media/train_cargo-exec-thumb.jpg" src="media/train_cargo-exec.mp4" aria-label="Scripted execution of Train Cargo stacking top-labeled crates onto rail cars"></video>
      <figcaption><b><a href="families/train-cargo/">Train Cargo</a></b> Process · occluded stacks <small>1.5×</small></figcaption>
    </figure>
  </div>
  <div class="reel-tools">
    <button id="reel-toggle" class="toggle" type="button">Play clips</button>
    <button id="reel-reset" type="button" aria-label="Replay showcase clips">↺ Replay</button>
    <p>Native 640 × 512 scripted oracle simulations (playback speed noted per clip; no learned policy shown).</p>
  </div>
  <div class="btn-row">
    <a class="cta" href="families/">Explore all 22 families →</a>
    <a class="cta coming-soon" href="#citation">Paper (arXiv, coming soon)</a>
    <a class="cta secondary" href="{GITHUB_REPO_URL}">Code (GitHub) ↗</a>
    <a class="cta secondary" href="{HF_ORG_URL}">Datasets (Hugging Face) ↗</a>
  </div>
  <div class="hero-sublinks">
    <a href="benchmark/">Protocol &amp; paper results →</a>
    <a href="guide/">Install &amp; dataset guide →</a>
    <a href="#citation">BibTeX citation ↓</a>
  </div>
</section>

<section id="contributions" class="wrap chapter" aria-labelledby="contrib-heading">
  <div class="intro">
    <div><p class="eyebrow">01 / Core Contributions</p><h2 id="contrib-heading">Formalizing and testing visual instruction following.</h2></div>
    <p>A robot can succeed on a familiar environment without reading the demonstration. RoboVIF separates mission fulfillment from environmental priors through formal LTL<sub>f</sub> criteria, counterfactual video-instruction test cases, and systematic generalization splits.</p>
  </div>
  <div class="contrib-grid">
    <article class="contrib-item">
      <p class="contrib-num">01</p>
      <h3>Formal VIF Problem Setup</h3>
      <p>Defines tasks as admissible mission–environment pairs <span class="math">(m, e) ∈ T ⊆ M × E</span>, where each mission <span class="math">m</span> is judged by a finite-trace temporal logic formula <span class="math">φ<sub>m</sub></span> (<span class="math-rm">LTL<sub>f</sub></span>) over simulator states (<span class="math">τ ⊨ φ<sub>m</sub></span>). Distinguishes <strong>result missions</strong> (settled final state <span class="math">s<sub>H</sub></span> suffices) from <strong>process missions</strong> (action order, manner, or unknown dynamics constrain the full trace <span class="math">τ</span>) and requires isolating intended mission requirements from incidental details of the instruction environment <span class="math">e′</span>.</p>
    </article>
    <article class="contrib-item">
      <p class="contrib-num">02</p>
      <h3>22 Families &amp; Counterfactual Video Protocol</h3>
      <p>Instantiates <strong>22 manipulation families</strong> across <strong>12 family groups</strong> (14 Tabletop, 8 Furniture), spanning over 10M discrete missions plus continuous goal spaces (~1,800 oracle training episodes per family across typically 600 environments; 900 in Jump Start Basic, 600–910 recorded seeds in Furniture). Each counterfactual test case pairs one fixed test environment <span class="math">e</span> with <span class="math">K = 3</span> mutually exclusive sibling missions (<span class="math">K = 2</span> in Jump Start Basic), cross-scored in a <span class="math">K × K</span> matrix (<strong>Success / Confusion / Fail + Progress</strong>) across held-out environment, held-out mission, and unseen combination splits.</p>
    </article>
    <article class="contrib-item">
      <p class="contrib-num">03</p>
      <h3>Multi-Format Studies &amp; Empirical Findings</h3>
      <p>The v1.0 release pairs every mission's observation-only video instruction with ordinary language; the paper's diagnostic studies also analyze technical language (coordinates, distances, angles), goal images (selected result families), pointer videos, schematics, and multimodal video+language inputs. Evaluations across BC-Aux, X-VLA, π<sub>0.5</sub>, ICRT, and a zero-shot VLM agent quantify environment vs. mission generalization gaps and reveal when video supplies execution or spatial precision absent from goal images or everyday text.</p>
    </article>
  </div>

  <div class="stat-strip" aria-label="Benchmark scale summary">
    <div><div class="stat-val">22 / 12</div><div class="stat-lbl">Manipulation families across 12 family groups</div></div>
    <div><div class="stat-val">&gt;10M</div><div class="stat-lbl">Discrete missions plus continuous goal spaces</div></div>
    <div><div class="stat-val">40,501</div><div class="stat-lbl">LeRobot v3.0 episodes (120.87 GB, 22 repos)</div></div>
    <div><div class="stat-val">K = 3</div><div class="stat-lbl">Mutually exclusive siblings per case (K = 2 Jump Start Basic)</div></div>
  </div>

  <div style="margin-top:34px">
    <h3>Paper benchmark summary</h3>
    <p class="note" style="margin-top:6px">Reported values are paper benchmark evaluations from the RoboVIF manuscript (strictly distinct from the scripted oracle clips shown on this site). Rates are percentages on a 0–100 scale, shown as <span class="sr">Success</span> <span class="pg">(Progress)</span>, computed as the 12-group-weighted mean (averaged within each family group, then equally across groups).</p>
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
    <p class="table-caption">*π<sub>0.5</sub> video columns report test-selected recipes across <code>openpi</code>, <code>openpi640k</code>, and LeRobot fits; fixed <code>openpi</code> reaches 6.7 HE / 5.5 HM. †Zero-shot VLM agent (Qwen3.8-Flash) is evaluated on 10 HM cases per family (1 sibling each) rather than 50 cases × K siblings. <a href="benchmark/#results">Inspect all 22 family rows &amp; ablations →</a></p>
    <ul class="takeaways">
      <li><strong>Held-out missions remain harder than held-out environments:</strong> BC-Aux video drops from 49.2 HE to 37.1 HM across all 12 groups, and even recombining familiar components on the 9 unseen-combination families drops BC-Aux video to 18.2 (X-VLA video 1.9).</li>
      <li><strong>Modality reversals separate spatial specification from visual reading:</strong> Video outperforms ordinary language where spatial precision matters (X-VLA Touch Spatial HE: 94.6 vs. 5.4; Paper Cut Basic HE: 55.3 vs. 7.3), whereas ordinary language outperforms video for X-VLA when targets are directly nameable (Touch Object HE: 100.0 vs. 2.0; Train Cargo HE: 77.3 vs. 0.0).</li>
      <li><strong>Format precision vs. transfer:</strong> Technical coordinate language narrows the gap to video on BC-Aux (Paper Cut Basic HM: ordinary 3.6 → technical 66.7, video 71.3), while robot-video-trained policies do not transfer zero-shot to pointer videos (Bookcase Shelves Basic HE: 92.7 → 0.0) despite learning pointers directly (86.7 HE).</li>
      <li><strong>Complementary video + language conditioning:</strong> On Wandwork Circling (K=4 multimodal cases), combining motion video with rune-order text reaches 64.0 HE (87.5 progress), versus 29.0 language-only and 0.0 video-only.</li>
    </ul>
  </div>
</section>

<section id="organize" class="wrap chapter" aria-labelledby="org-heading">
  <div class="intro">
    <div><p class="eyebrow">02 / Environment Transfer · Organize Placement</p><h2 id="org-heading">Same mission <span class="math">m</span>, rearranged environment <span class="math">e ≠ e′</span>.</h2></div>
    <p>An instruction video executes <span class="math">m</span> in an independent instruction environment <span class="math">e′</span>. In the test environment <span class="math">e</span>, objects and receptacles shift to new coordinates: trajectory replay fails, while fulfilling <span class="math">τ ⊨ φ<sub>m</sub></span> transfers the object-to-receptacle bijection (orange → cork mat, pliers → wooden tray, screwdriver → white plate, tape → shallow bowl).</p>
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
    <p>Held-out environment case (seed 20000). Both rollouts satisfy the same assignment predicate <span class="math">φ<sub>m</sub></span> through distinct arm trajectories.</p>
    <a href="families/organize-placement/">Organize Placement specification →</a>
  </div>
</section>

<section id="missions" class="dark" aria-labelledby="pour-heading">
  <div class="wrap chapter no-border">
    <div class="intro">
      <div><p class="eyebrow">03 / Counterfactual Test Case · Pour Manner</p><h2 id="pour-heading">Fixed test environment.<br><em>K = 3 mutually exclusive siblings.</em></h2></div>
      <p>Each counterfactual test case pairs one shared test environment <span class="math">e</span> with mutually exclusive sibling missions <span class="math">m<sub>1</sub>, …, m<sub>K</sub> ∈ M(e)</span>. Every rollout is cross-scored against all <span class="math">K</span> siblings; an instruction-blind policy is bounded at <span class="math">1/K</span> (33.3 for <span class="math">K = 3</span>).</p>
    </div>
    <div class="picks" role="group" aria-label="Select sibling mission for Pour Manner seed 1000">
      <button type="button" aria-pressed="true" data-order="white-green"
        data-inst-src="media/pour_manner-inst.mp4" data-inst-poster="media/pour_manner-inst-poster.jpg"
        data-exec-src="media/pour_manner-exec.mp4" data-exec-poster="media/pour_manner-exec-poster.jpg"
        data-note="Sibling 0: white (corner) → green (corner) → blue (back) → yellow (back). Continuous carry on fixed test tray (seed 1000).">
        <i class="dot"></i>White → <i class="dot green"></i>Green → <i class="dot blue"></i>Blue → <i class="dot yellow"></i>Yellow
      </button>
      <button type="button" aria-pressed="false" data-order="white-blue"
        data-inst-src="media/pour_manner_s1-inst.mp4" data-inst-poster="media/pour_manner_s1-inst-poster.jpg"
        data-exec-src="media/pour_manner_s1-exec.mp4" data-exec-poster="media/pour_manner_s1-exec-poster.jpg"
        data-note="Sibling 1: white (back) → blue (back) → yellow (corner) → green (back). Same initial test tray, distinct cup sequence and spout sides.">
        <i class="dot"></i>White → <i class="dot blue"></i>Blue → <i class="dot yellow"></i>Yellow → <i class="dot green"></i>Green
      </button>
      <button type="button" aria-pressed="false" data-order="yellow-blue"
        data-inst-src="media/pour_manner_s2-inst.mp4" data-inst-poster="media/pour_manner_s2-inst-poster.jpg"
        data-exec-src="media/pour_manner_s2-exec.mp4" data-exec-poster="media/pour_manner_s2-exec-poster.jpg"
        data-note="Sibling 2: yellow (back) → blue (corner) → green (corner) → white (far). Same initial test tray, distinct cup sequence and spout sides.">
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
      <p>All three siblings terminate with all four cups filled; fulfillment depends on pouring order and spout-approach side in robot/table coordinates. Native 640 × 512 unbadged renders.</p>
      <div style="display:flex;gap:18px;align-items:center;flex-wrap:wrap">
        <a id="permalink" href="?order=white-green#missions">Copy pair link</a>
        <a href="families/pour-manner/">Pour Manner specification →</a>
      </div>
    </div>
  </div>
</section>

<section id="result-vs-process" class="wrap chapter" aria-labelledby="rvp-heading">
  <div class="intro">
    <div><p class="eyebrow">04 / Mission Structure · Result vs. Process</p><h2 id="rvp-heading">When the final frame is enough—and when it is not.</h2></div>
    <p>For a <strong>result mission</strong> (14 families), <span class="math">φ<sub>m</sub></span> reads only the settled final state <span class="math">s<sub>H</sub></span>; the video adds execution guidance on how to reach <span class="math">s<sub>H</sub></span>. For a <strong>process mission</strong> (8 families: sequence or unknown dynamics), <span class="math">φ<sub>m</sub></span> constrains trajectory events, so distinct sibling missions share observationally indistinguishable end states.</p>
  </div>
  <div class="rvp-grid">
    <article class="rvp-col">
      <div class="rvp-head">
        <h3><a href="families/block-build-bridge/">Block Build Bridge</a></h3>
        <span class="tag result">Result</span>
      </div>
      <div class="rvp-media">
        <img class="rvp-still" src="media/block_bridge-exec-end.jpg" alt="Final frame of Block Build Bridge showing two openings, two-cube piers, and slate blue then rust beams">
        <video class="rvp-video" hidden muted playsinline controls preload="none" poster="media/block_bridge-exec-poster.jpg" data-src="media/block_bridge-exec.mp4" data-label="Full video · 3× scripted"></video>
        <div class="media-badge"><span class="rvp-mode-label">Final frame (goal image)</span><span>640 × 512</span></div>
      </div>
      <p class="rvp-desc">The settled final frame uniquely specifies opening count (2), pier height (2 cubes), and beam color order (slate blue → rust from the reference house). Video supplies a feasible build sequence.</p>
      <div class="rvp-switch" role="group" aria-label="Toggle Block Build Bridge view">
        <button type="button" aria-pressed="true">Final frame (s<sub>H</sub>)</button>
        <button type="button" aria-pressed="false">Full video (τ)</button>
      </div>
    </article>

    <article class="rvp-col is-process">
      <div class="rvp-head">
        <h3><a href="families/train-cargo/">Train Cargo</a></h3>
        <span class="tag process">Process · Sequence</span>
      </div>
      <div class="rvp-media">
        <img class="rvp-still" src="media/train_cargo-exec-end.jpg" alt="Final frame of Train Cargo where the upper rust crate occludes the mustard yellow label underneath">
        <video class="rvp-video" hidden muted playsinline controls preload="none" poster="media/train_cargo-exec-poster.jpg" data-src="media/train_cargo-exec.mp4" data-label="Full video · 1.5× scripted"></video>
        <div class="media-badge"><span class="rvp-mode-label">Final frame (goal image)</span><span>640 × 512</span></div>
      </div>
      <p class="rvp-desc">Identifying color appears only on crate top faces. In <span class="math">s<sub>H</sub></span>, the upper rust crate on car 1 completely conceals the mustard-yellow crate underneath; only the full video exposes bottom-to-top stack order.</p>
      <div class="rvp-switch" role="group" aria-label="Toggle Train Cargo view">
        <button type="button" aria-pressed="true">Final frame (s<sub>H</sub>)</button>
        <button type="button" aria-pressed="false">Full video (τ)</button>
      </div>
    </article>

    <article class="rvp-col is-process">
      <div class="rvp-head">
        <h3><a href="families/wandwork-circling/">Wandwork Circling</a></h3>
        <span class="tag process">Process · Dynamics</span>
      </div>
      <div class="rvp-media">
        <img class="rvp-still" src="media/wand_circling-exec-end.jpg" alt="Final frame of Wandwork Circling showing three lit rune stones and docked wand after the trail has faded">
        <video class="rvp-video" hidden muted playsinline controls preload="none" poster="media/wand_circling-exec-poster.jpg" data-src="media/wand_circling-exec.mp4" data-label="Full video · 2.5× scripted"></video>
        <div class="media-badge"><span class="rvp-mode-label">Final frame (goal image)</span><span>640 × 512</span></div>
      </div>
      <p class="rvp-desc">Persistent rune illumination exposes completed targets (eliminating history-memory confounds), while the fading trail leaves visiting order, turn count (1 vs. 2), and CW/CCW direction absent from <span class="math">s<sub>H</sub></span>.</p>
      <div class="rvp-switch" role="group" aria-label="Toggle Wandwork Circling view">
        <button type="button" aria-pressed="true">Final frame (s<sub>H</sub>)</button>
        <button type="button" aria-pressed="false">Full video (τ)</button>
      </div>
    </article>
  </div>

  <div style="margin-top:34px">
    <h3>Empirical evidence: Video vs. Goal Image on Result Missions</h3>
    <p class="note" style="margin-top:6px">Even on result missions where <span class="math">s<sub>H</sub></span> uniquely defines <span class="math">φ<sub>m</sub></span>, video demonstrations outperform last-frame goal images when an efficient manipulation strategy matters (BC-Aux paper evaluation; 50 cases × 3 siblings, 3 seeds; 0–100 scale, <span class="sr">Success</span> <span class="pg">(Progress)</span>).</p>
    <div class="table-scroll">
      <table>
        <thead>
          <tr><th>Family</th><th>Split</th><th class="num">Video instruction</th><th class="num">Goal image (s<sub>H</sub>)</th><th>Paired video − goal diff.</th></tr>
        </thead>
        <tbody>{goal_trs}</tbody>
      </table>
    </div>
  </div>
</section>

<section id="families" class="wrap chapter" aria-labelledby="fam-heading">
  <div class="intro">
    <div><p class="eyebrow">05 / Task Coverage</p><h2 id="fam-heading">22 families in 12 family groups.</h2></div>
    <p>Every family ships its own environment generator, scripted oracle, evaluator, split windows, and LeRobot v3.0 training repository—sharing unified 7-D Tabletop and Furniture control contracts. <a href="families/">Open filterable catalog with HD posters →</a></p>
  </div>
  <div class="home-groups">{''.join(group_cards)}</div>
</section>

<section id="start" class="dark" aria-labelledby="start-heading">
  <div class="wrap chapter no-border">
    <p class="eyebrow">06 / Self-Contained Reference &amp; Quickstart</p>
    <h2 id="start-heading">Evaluate a policy on RoboVIF.</h2>
    <div class="quick">
      <div>
        <p class="lead" style="font-size:17px">Run a single Touch in Order Object case with the reference random policy, then plug in any Python model or HTTP <code>vif-policy/1</code> server under unified 24-D state and 7-D action contracts.</p>
        <div class="quick-links">
          <a href="guide/">Installation, contracts &amp; adapter →</a>
          <a href="benchmark/">Protocol, splits &amp; paper tables →</a>
          <a href="families/">All 22 family specs →</a>
        </div>
        <div class="quick-links" style="margin-top:12px">
          <a href="{GITHUB_REPO_URL}">GitHub repository ↗</a>
          <a href="{HF_FULL_COLLECTION_URL}">Hugging Face · Full 22 families ↗</a>
          <a href="{HF_LITE_COLLECTION_URL}">Hugging Face · RoboVIF-Lite (6 families) ↗</a>
        </div>
      </div>
      <div>
        {_code_block(home_quickstart_code, 'Copy command')}
        <p class="note"><strong>Development vs. reportable runs:</strong> <code>--allow-generated</code> renders test cases live from published seeds and marks rows <code>headline_eligible: false</code>. Reportable numbers require the certified CPU OSMesa runtime and frozen test sets via <code>--cases-dir</code>. See <a href="guide/">Guide &amp; Data</a> for v1.0 CLI compatibility notes and dataset loading.</p>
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
      <p class="cite-note">Preprint coming soon on arXiv. The <code>arXiv:XXXX.XXXXX</code> identifier below is a placeholder and will be updated as soon as the preprint is posted.</p>
    </div>
    <div>
      {_code_block(BIBTEX_CITATION, 'Copy BibTeX')}
    </div>
  </div>
</section>
"""
    return _shell(
        title=f"{PAPER_TITLE} · RoboVIF",
        description="RoboVIF: Do Robots Follow What They Are Shown? Benchmark for visual instruction following across 22 robotic manipulation families in 12 family groups with counterfactual video-instruction evaluation.",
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
            tags = [
                f["domain"].lower(),
                f["mission_class"].lower(),
            ]
            if f["lite"]:
                tags.append("lite")
            cls_tag = "process" if f["mission_class"] == "Process" else "result"
            lite_html = '<span class="tag lite">Lite</span>' if f["lite"] else ""
            entries.append(
                f'<article class="fam-entry" data-tags="{" ".join(tags)}">'
                f'<a class="fam-thumb" href="{slug}/">'
                f'<img loading="lazy" src="../media/{f["media_key"]}-exec-thumb.jpg" alt="{escape(f["name"])} scripted execution preview">'
                f'</a>'
                f'<div class="fam-body">'
                f'<div class="tags"><span class="tag {cls_tag}">{escape(f["mission_class"])}</span>'
                f'<span class="tag">{escape(f["domain"])}</span>{lite_html}</div>'
                f'<h4><a href="{slug}/">{escape(f["name"])}</a></h4>'
                f'<p>{escape(f["summary"])}</p>'
                f'<div class="fam-meta-inline"><span><code>{escape(f["cli_key"])}</code></span>'
                f'<span>Budget {f["budget"]:,} ({f["budget"]/20:.1f}s)</span>'
                f'<span>K={f["k"]}</span></div>'
                f'</div>'
                f'</article>'
            )
        single_cls = " single" if len(entries) == 1 else ""
        blocks.append(
            f'<section class="group-block" id="{g["id"]}">'
            f'<div class="group-head"><div><p class="eyebrow" style="margin-bottom:4px">{escape(g["domain"])} · {len(entries)} {"family" if len(entries)==1 else "families"}</p>'
            f'<h2>{escape(g["name"])}</h2></div><p>{escape(g["summary"])}</p></div>'
            f'<div class="group-rows{single_cls}">{"".join(entries)}</div>'
            f'</section>'
        )

    body = f"""
<section class="page-head wrap">
  <div class="crumb"><a href="../">Home</a> / <span>Families</span></div>
  <p class="eyebrow">Task Catalog</p>
  <h1>22 Families across 12 Family Groups</h1>
  <p class="lead">Fourteen Tabletop families and eight Furniture families spanning 14 result missions and 8 process missions. Every family has a dedicated specification page with paired 640 × 512 instruction and execution recordings, split rules, and paper benchmark scores.</p>
  <div class="filter-bar fam-filters" role="group" aria-label="Filter families">
    <button type="button" data-filter="all" aria-pressed="true">All (22)</button>
    <button type="button" data-filter="tabletop" aria-pressed="false">Tabletop (14)</button>
    <button type="button" data-filter="furniture" aria-pressed="false">Furniture (8)</button>
    <button type="button" data-filter="result" aria-pressed="false">Result (14)</button>
    <button type="button" data-filter="process" aria-pressed="false">Process (8)</button>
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
        description="Browse all 22 RoboVIF robotic manipulation families across 12 family groups with Tabletop/Furniture, Result/Process, and RoboVIF-Lite filters.",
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

    cls_tag = "process" if f["mission_class"] == "Process" else "result"
    lite_tag = '<span class="tag lite">RoboVIF-Lite</span>' if f["lite"] else ""

    split_rows = "".join(
        f'<tr><td><strong>{escape(name)}</strong></td><td><code>{escape(seeds)}</code></td><td class="num">{escape(cases)}</td><td>{escape(note)}</td></tr>'
        for name, seeds, cases, note in f["splits"]
    )
    caveat_html = f'<div class="callout"><strong>Protocol note:</strong> {escape(f["caveat"])}</div>' if f["caveat"] else ""

    # Paper benchmark row for this family
    mr = MAIN_RESULTS[slug]
    ucr = UC_RESULTS.get(slug)
    uc_row_html = ""
    if ucr:
        uc_row_html = (
            '<tr><td><strong>Unseen combination (UC)</strong></td>'
            f'<td class="num">{_fmt_sp(ucr["bc_v"])}</td><td class="num">{_fmt_sp(ucr["bc_l"])}</td>'
            f'<td class="num">{_fmt_sp(ucr["xv_v"])}</td><td class="num">{_fmt_sp(ucr["xv_l"])}</td>'
            f'<td class="num">{_fmt_sp(ucr["pi_v"])}</td><td class="num">{_fmt_sp(ucr["pi_l"])}</td>'
            f'<td class="num">{_fmt_sp(ucr["ic_v"])}</td><td class="num">—</td><td class="num">—</td></tr>'
        )

    hf_url = f"https://huggingface.co/datasets/{f['hf_repo']}"
    cli_snippet = (
        "export MUJOCO_GL=osmesa PYOPENGL_PLATFORM=osmesa\n"
        "robovif-eval --policy examples.random_policy:RandomPolicy \\\n"
        f"  --families {f['cli_key']} --splits heldout_scene \\\n"
        "  --cases 1 --rollout-seeds 0 --allow-generated \\\n"
        f"  --out results/{slug}"
    )

    if f["domain"] == "Tabletop":
        if f["group_id"] == "wandwork":
            end_state_note = (
                " Under the Tabletop scoring protocol, non-critical end-state checks (release, settle, holder return) "
                "are logged diagnostically without overriding completed-unit success absent wrong actions or physical "
                "invalidity; dropping the wand mid-air remains a process failure, and contact penetration beyond the "
                "20 mm policy-evaluation limit is physics-invalid."
            )
        else:
            end_state_note = (
                " Under the Tabletop scoring protocol, non-critical end-state checks (release, settle, holder/mat "
                "return) are logged diagnostically without overriding completed-unit success absent wrong actions or "
                "physical invalidity (contact penetration beyond the 20 mm policy-evaluation limit is physics-invalid)."
            )
    elif f["group_id"] == "desk-lamp":
        end_state_note = (
            " Unlike the three kinematic Furniture groups, Desk Lamp runs MuJoCo contact dynamics (<code>mj_step</code>) "
            "under the 20 mm policy-evaluation contact guard and requires the settled head pose to lie within tolerance."
        )
    else:
        end_state_note = (
            " Unlike Tabletop's end-state relaxation, Furniture result families retain end-of-episode held-object checks "
            "(all placed parts must be released, <code>held_at_end == 0</code>) and run as kinematic mocap rigs "
            "(<code>mj_forward</code>)."
        )

    body = f"""
<section class="page-head wrap">
  <div class="crumb"><a href="../../">Home</a> / <a href="../">Families</a> / <a href="../#{group['id']}">{escape(group['name'])}</a> / <span>{escape(f['name'])}</span></div>
  <div class="tags" style="margin-bottom:10px">
    <span class="tag {cls_tag}">{escape(f['mission_class'])} · {escape(f['mission_subtype'])}</span>
    <span class="tag">{escape(f['domain'])}</span>
    {lite_tag}
  </div>
  <h1>{escape(f['name'])}</h1>
  <p class="lead">{escape(f['summary'])}</p>
  {variant_html}
  <div class="meta-grid">
    <div><div class="meta-k">Family key</div><div class="meta-v"><code>{escape(f['cli_key'])}</code></div></div>
    <div><div class="meta-k">Step budget (20 Hz)</div><div class="meta-v">{f['budget']:,} controls ({f['budget']/20:.1f} s)</div></div>
    <div><div class="meta-k">Counterfactual siblings</div><div class="meta-v">K = {f['k']} (blind bound {100/f['k']:.1f})</div></div>
    <div><div class="meta-k">Training dataset</div><div class="meta-v"><a href="{hf_url}">{escape(f['hf_repo'])} ↗</a></div></div>
  </div>
</section>

<section class="wrap chapter" aria-labelledby="media-heading">
  <div class="intro">
    <div><p class="eyebrow">Paired Scripted Recordings</p><h2 id="media-heading">Video instruction vs. test execution.</h2></div>
    <p>{escape(f['example_caption'])} Both recordings are native 640 × 512 scripted oracle simulations (no learned policy shown).</p>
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
  <h2 id="spec-heading">Rules, transfer &amp; evaluation.</h2>
  <div class="spec-grid">
    <div class="spec-block"><h3>Information to infer from video</h3><p>{escape(f['read_from_video'])}</p></div>
    <div class="spec-block"><h3>Required manipulation behavior</h3><p>{escape(f['robot_must_do'])}</p></div>
    <div class="spec-block"><h3>Environment transfer (<span class="math">e′ → e</span>)</h3><p>{escape(f['environment_transfer'])}</p></div>
    <div class="spec-block"><h3>Mission &amp; sibling exclusivity</h3><p>{escape(f['mission_and_siblings'])}</p></div>
    <div class="spec-block"><h3>Evaluator: Success &amp; Progress</h3><p>{escape(f['success_and_progress'])}{end_state_note}</p></div>
    <div class="spec-block"><h3>Held-out unit &amp; generalization rule</h3><p>{escape(f['held_out_rule'])}</p></div>
  </div>
  <div class="meta-grid" style="margin-top:26px">
    <div><div class="meta-k">End-effector &amp; tool law</div><div class="meta-v" style="font-weight:400">{escape(f['end_effector'])}</div></div>
    <div><div class="meta-k">224 px policy view</div><div class="meta-v" style="font-weight:400">{escape(f['policy_view'])}</div></div>
    <div><div class="meta-k">Published HF splits</div><div class="meta-v" style="font-weight:400">{escape(f['hf_branches'])} ({escape(f['train_eps'])} train / {escape(f['val_eps'])} val)</div></div>
    <div><div class="meta-k">Dataset size</div><div class="meta-v" style="font-weight:400">{escape(f['size_gb'])} GB (LeRobot v3.0)</div></div>
  </div>
  {caveat_html}
</section>

<section class="wrap chapter" aria-labelledby="splits-heading">
  <p class="eyebrow">Published Splits &amp; Seed Windows</p>
  <h2 id="splits-heading">Evaluation splits for {escape(f['name'])}.</h2>
  <div class="table-scroll">
    <table>
      <thead><tr><th>Split</th><th>Environment seeds (inclusive)</th><th class="num">Cases</th><th>Rule</th></tr></thead>
      <tbody>{split_rows}</tbody>
    </table>
  </div>
  <p class="table-caption">Full evaluation scores the first 50 admitted test cases of each reported split × K siblings × 3 rollout seeds across 3 training seeds (5 spare seeds are published per evaluation split to replace refused cases; paper Tables 1–2 report single-seed fits). See <a href="../../benchmark/#splits">complete split protocol</a>.</p>
</section>

<section class="wrap chapter" aria-labelledby="scores-heading">
  <p class="eyebrow">Paper Benchmark Reference</p>
  <h2 id="scores-heading">Baseline performance on {escape(f['name'])}.</h2>
  <p class="note" style="margin-top:8px">Values reproduce the RoboVIF paper tables on a 0–100 percentage scale, shown as <span class="sr">Success</span> <span class="pg">(Progress)</span>. VLM agent is zero-shot on 10 HM cases (1 sibling each); π<sub>0.5</sub> video reports test-selected recipes. See <a href="../../benchmark/#results">full protocol notes</a>.</p>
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
          <td class="sticky-col"><strong>Held-out environment (HE)</strong></td>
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
</section>

<section class="wrap chapter no-border" aria-labelledby="run-heading">
  <p class="eyebrow">Run Locally</p>
  <h2 id="run-heading">Smoke-test {escape(f['name'])}.</h2>
  {_code_block(cli_snippet, 'Copy command')}
  <p class="note">Need setup, unified 7-D action contracts, or LeRobot v3.0 dataset loading? See the self-contained <a href="../../guide/">Guide &amp; Data</a> page.</p>
  <nav class="prev-next" aria-label="Family pagination">
    <a href="../{prev_f['slug']}/"><small>← Previous family</small><span>{escape(prev_f['name'])}</span></a>
    <a href="../"><small>Catalog</small><span>All 22 families</span></a>
    <a href="../{next_f['slug']}/" style="text-align:right"><small>Next family →</small><span>{escape(next_f['name'])}</span></a>
  </nav>
</section>
"""
    return _shell(
        title=f"{f['name']} · RoboVIF",
        description=f"{f['name']} ({f['domain']}, {f['mission_class']}): task specification, environment transfer, split rules, paired 640x512 scripted recordings, and benchmark results.",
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
    all_cols = he_cols + hm_cols + zs_cols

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

    seed_rows = []
    for f in FAMILIES:
        sp = {name: seeds for name, seeds, _, _ in f["splits"]}
        seed_rows.append(
            f'<tr><td class="sticky-col"><a href="../families/{f["slug"]}/">{escape(f["name"])}</a></td>'
            f'<td><code>{escape(f["cli_key"])}</code></td>'
            f'<td class="num">{f["budget"]:,}</td><td class="num">{f["k"]}</td>'
            f'<td><code>{escape(sp["Train"])}</code></td>'
            f'<td><code>{escape(sp["Validation"])}</code></td>'
            f'<td><code>{escape(sp["Held-out environment"])}</code></td>'
            f'<td><code>{escape(sp["Unseen combination"])}</code></td>'
            f'<td><code>{escape(sp["Held-out mission"])}</code></td></tr>'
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
  <p class="eyebrow">Protocol, Generalization Splits &amp; Verified Results</p>
  <h1>RoboVIF Evaluation Protocol &amp; Paper Results</h1>
  <p class="lead">Self-contained specification of the VIF formalism, counterfactual cross-scoring metrics, published split windows across all 22 families, and complete paper benchmark tables. All rates are percentages on a 0–100 scale (one decimal, no percent sign).</p>
</section>

<section id="formalism" class="wrap chapter" aria-labelledby="form-h">
  <p class="eyebrow">01 / Problem Formalization</p>
  <h2 id="form-h">Tasks, LTL<sub>f</sub> missions &amp; counterfactual cases.</h2>
  <div class="formula-box">
    <p><strong>Environment:</strong> controlled process without reward <span class="math">e = (S, A, O, P, O<sub>e</sub>, s<sub>0</sub><sup>e</sup>)</span> producing finite rollouts <span class="math">τ = (s<sub>0</sub>, a<sub>0</sub>, …, a<sub>H−1</sub>, s<sub>H</sub>)</span>.</p>
    <p><strong>Mission &amp; task space:</strong> each mission <span class="math">m</span> is defined by an LTL<sub>f</sub> formula <span class="math">φ<sub>m</sub></span> over state predicates; a rollout fulfills <span class="math">m</span> iff <span class="math">τ ⊨ φ<sub>m</sub></span>. Admissible pairs form the many-to-many relation <span class="math">T ⊆ M × E</span>, where each <span class="math">(m, e) ∈ T</span> is a task. Across the 22 families, 17 are discrete and 5 are continuous (Desk Lamp Basic/Advanced, Paper Cut Basic/Advanced, and Touch in Order Spatial, which uses continuous table coordinates scored with discrete prefix progress). Most process families expose completed progress visually (e.g., lit toys, filled cups, or lit runes), though visual observations are not strictly Markovian in Wandwork Route (0.65 s fading star trail), Pour Manner (cup fills do not encode prior pour order or sides), or already-lit target order in Touch in Order and Jump Start.</p>
    <p><strong>Counterfactual video test case:</strong> one fixed test environment <span class="math">e</span> paired with <span class="math">K</span> mutually exclusive sibling missions <span class="math">m<sub>1</sub>, …, m<sub>K</sub> ∈ M(e)</span> (<span class="math">∄ τ<sub>e</sub> : P<sub>e</sub>(τ<sub>e</sub>) &gt; 0, τ<sub>e</sub> ⊨ φ<sub>m<sub>i</sub></sub> ∧ φ<sub>m<sub>j</sub></sub></span> for <span class="math">i ≠ j</span>), each conveyed by an observation-only video instruction <span class="math">v<sub>k</sub></span> recorded in an independent instruction environment <span class="math">e′<sub>k</sub></span>. Every rollout is cross-scored against all <span class="math">K</span> siblings; an instruction-blind policy has success rate bounded by <span class="math">1/K</span> (33.3 for <span class="math">K = 3</span>; 50.0 for <span class="math">K = 2</span> in Jump Start Basic).</p>
  </div>
</section>

<section id="protocol" class="wrap chapter" aria-labelledby="prot-h">
  <p class="eyebrow">02 / Evaluation Protocol</p>
  <h2 id="prot-h">Rollouts, outcomes, metrics &amp; access rules.</h2>
  <div class="columns">
    <div>
      <h3>Rollout execution contract</h3>
      <ul class="takeaways">
        <li><strong>Observation &amp; instruction boundary:</strong> At reset, the policy receives the sibling's full 224 × 224 RGB clip at 20 fps (pixels only; no actions, proprioception, mission text, case ID, sibling index, seed, or object poses), the step budget, and the machine-readable action contract. At each decision step it receives the 224 × 224 front camera image and 24-D robot state. There is no wrist camera.</li>
        <li><strong>Fixed step budget:</strong> Every rollout executes the full family budget (<span class="math">3 × p95</span> of oracle rollout lengths across admitted test cases, minimum 300 controls at 20 Hz), shared identically across siblings so horizon leaks no sibling identity. Early <code>stop_at</code> holds zero deltas plus the last tool command. Simulated time pauses during policy inference.</li>
        <li><strong>Validity &amp; Tabletop vs. Furniture end-state rules:</strong> Action entries must be finite and within [−1.5, 1.5] (clipped to [−1.0, 1.0]); non-finite values, wrong shapes, values beyond ±1.5, or contact penetration beyond the 20 mm policy-evaluation limit (including Jump Start and Desk Lamp) terminate immediately as <strong>Fail</strong>. On Tabletop families, non-critical end-state checks (release, settle, holder/mat return) are logged diagnostically without disqualifying completed-unit success absent wrong actions or physical invalidity (a Wandwork mid-air drop remains a process failure). On Furniture result families (Bookcase Shelves, Box Modules, Paper Cut), releasing all placed parts (<code>held_at_end == 0</code>) remains required for success.</li>
      </ul>
    </div>
    <div>
      <h3>Scoring outcomes &amp; reporting</h3>
      <ul class="takeaways">
        <li><strong>Success / Confusion / Fail:</strong> Mutual exclusivity assigns every scored rollout exactly one outcome: fulfills its instructed sibling (<strong>Success</strong>), fulfills a different sibling (<strong>Confusion</strong>), or fulfills none (<strong>Fail</strong>). The three sum to 100.0.</li>
        <li><strong>Progress:</strong> For discrete Tabletop missions (including Touch in Order Spatial's prefix score), <code>completed / (required + wrong + invalidity)</code> in [0, 100] (invalidity adds at most 1; reaches 100.0 iff protocol success). Furniture families use each family evaluator's own score: net-credit slot/pin-hole score (half credit one hole off, zeroed if held) for Bookcase Shelves, net-of-breakage profile credit for Box Modules, per-cutout placement score for Paper Cut, and continuous pose closeness for Desk Lamp.</li>
        <li><strong>Unscored rollouts:</strong> Harness crashes, wall-clock timeouts (180 s/request, 10,800 s/rollout), transport errors, or policy exceptions are marked unscored and rerun from reset or reported separately—never counted as fails.</li>
        <li><strong>Full vs. quick eval &amp; access rules:</strong> The recommended community reporting standard (<code>robovif-eval-report</code>) aggregates the first 50 admitted cases per reported split × <span class="math">K</span> siblings × 3 rollout seeds across 3 training seeds (whereas the preprint's main tables report single-seed fits). <code>--quick</code> runs the first 10 HE and HM cases with 1 rollout seed. No test-time weight updates, oracle records, privileged state, or <code>mission_text</code> are permitted in the main video benchmark.</li>
      </ul>
    </div>
  </div>
</section>

<section id="splits" class="wrap chapter" aria-labelledby="splits-h">
  <p class="eyebrow">03 / Generalization Splits</p>
  <h2 id="splits-h">Five split roles &amp; 22-family seed windows.</h2>
  <div class="table-scroll">
    <table>
      <thead><tr><th>Split</th><th>CLI identifier</th><th>Missions</th><th>Environments</th><th>Role</th></tr></thead>
      <tbody>
        <tr><td><strong>Train</strong></td><td><code>train</code></td><td>Training-eligible missions</td><td>Typically 600 envs (900 Jump Start Basic; 600–910 recorded Furniture seeds)</td><td>Training &amp; diagnostics only</td></tr>
        <tr><td><strong>Validation</strong></td><td><code>validation</code></td><td>Trained missions</td><td>Fresh seeds past train range (HF branch on Tabletop; online sim on Furniture)</td><td>Checkpoint selection only; never reported</td></tr>
        <tr><td><strong>Held-out environment (HE)</strong></td><td><code>heldout_scene</code></td><td>Trained missions</td><td>Never seen in training</td><td>Reported: environment generalization</td></tr>
        <tr><td><strong>Unseen combination (UC)</strong></td><td><code>unseen_combination</code></td><td>Training-eligible missions withheld from training</td><td>Freshly sampled environments</td><td>Reported across 9 participating families (6 groups)</td></tr>
        <tr><td><strong>Held-out mission (HM)</strong></td><td><code>heldout_mission</code></td><td>Contains a family-specific held-out unit / continuous cell</td><td>New environments</td><td>Reported: mission generalization; never for selection</td></tr>
      </tbody>
    </table>
  </div>
  <p class="note">Each family publishes ~1,800 training episodes (offline Hugging Face <code>validation</code> branches for the 14 Tabletop repos; online simulation validation seeds for the 8 Furniture repos). Cases are admitted only when the oracle fulfills all <span class="math">K</span> siblings and cross-scoring confirms mutual exclusivity. Five spare seeds are published per evaluation split so refused seeds (Touch Spatial 11046; Organize Placement 40031; Coloring Advanced 11026, 12024; Block Build Castle 30011) are logged explicitly and replaced cleanly up to 50 admitted cases. While frozen test-case bundles (<code>--cases-dir</code>) are staged, <code>--allow-generated</code> materializes clips live and stamps <code>headline_eligible: false</code>.</p>

  <h3 style="margin-top:26px">Published seed windows (all 22 families)</h3>
  <div class="table-scroll">
    <table>
      <thead>
        <tr>
          <th class="sticky-col">Family</th><th>Key</th><th class="num">Budget</th><th class="num">K</th>
          <th>Train</th><th>Validation</th><th>Held-out env.</th><th>Unseen comb.</th><th>Held-out mission</th>
        </tr>
      </thead>
      <tbody>{''.join(seed_rows)}</tbody>
    </table>
  </div>
</section>

<section id="results" class="wrap chapter" aria-labelledby="res-h">
  <p class="eyebrow">04 / Verified Paper Results</p>
  <h2 id="res-h">Main benchmark table across all 22 families.</h2>
  <p class="note" style="margin-top:8px">Values reproduce paper Table 1 on a 0–100 percentage scale as <span class="sr">Success</span> <span class="pg">(Progress)</span>. Mean row weights the 12 family groups equally (averaging Basic/Advanced or split pairs within each group first). Switch split views below for compact scanning on any screen width.</p>

  <div data-tabs style="margin-top:18px">
    <div class="tabs" role="tablist" aria-label="Benchmark table split view">
      <button type="button" role="tab" aria-selected="true" id="tab-he" aria-controls="panel-he">Held-out Environment (HE)</button>
      <button type="button" role="tab" aria-selected="false" id="tab-hm" aria-controls="panel-hm">Held-out Mission (HM)</button>
      <button type="button" role="tab" aria-selected="false" id="tab-zs" aria-controls="panel-zs">Zero-shot VLM Agent (HM)</button>
      <button type="button" role="tab" aria-selected="false" id="tab-all" aria-controls="panel-all">All Columns (33 cols)</button>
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

    <div id="panel-all" role="tabpanel" aria-labelledby="tab-all" hidden>
      <div class="table-scroll">
        <table>
          <thead>
            <tr>
              <th class="sticky-col" rowspan="2">Family</th>
              <th colspan="7" class="group-th">Held-out Environment (HE)</th>
              <th colspan="7" class="group-th">Held-out Mission (HM)</th>
              <th colspan="2" class="group-th">Zero-shot VLM</th>
            </tr>
            <tr>
              <th class="num">BC V</th><th class="num">BC L</th><th class="num">XV V</th><th class="num">XV L</th><th class="num">π0.5 V</th><th class="num">π0.5 L</th><th class="num">ICRT V</th>
              <th class="num">BC V</th><th class="num">BC L</th><th class="num">XV V</th><th class="num">XV L</th><th class="num">π0.5 V</th><th class="num">π0.5 L</th><th class="num">ICRT V</th>
              <th class="num">VLM V</th><th class="num">VLM L</th>
            </tr>
          </thead>
          <tbody>{_main_rows(all_cols)}</tbody>
        </table>
      </div>
    </div>
  </div>
  <div class="callout">
    <strong>Method &amp; comparability caveats (aligned with the RoboVIF manuscript):</strong>
    (1) Preprint Tables 1–2 reflect pre-unification single-seed fits per family and modality, scored at the last saved checkpoint on up to 50 test cases × K siblings per split (150 rollouts, or 100 in Jump Start Basic where K = 2); BC-Aux auxiliary losses are derived from recorded demonstrations and training-seed initial scene layouts (not bundled in the published dataset), with Furniture kinematic executors and video step matchers reading learned auxiliary outputs at test time while other Tabletop specialists execute action chunks directly.
    (2) π<sub>0.5</sub> language cells use <code>openpi</code>; video cells report the stronger of <code>openpi</code> (8 frames, 3,126 or 10,001 updates) and LeRobot (16 frames, frozen VLM), whereas fixed <code>openpi</code> reaches a 12-group mean of 6.7 HE / 5.5 HM (<code>baselines/pi05_openpi</code> ships a single-stage <code>openpi</code> reference).
    (3) Zero-shot VLM agent (Qwen3.8-Flash via tool calls) scores 10 HM episodes per family and modality (one sibling per case), limiting direct comparison with full 50-case learned-policy evaluations.
  </div>

  <h3 style="margin-top:32px">Unseen combinations (9 participating families across 6 groups)</h3>
  <p class="note" style="margin-top:6px">Missions composed of familiar constituent elements withheld from training (paper Table 2, 0–100 scale).</p>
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
  <p class="eyebrow">05 / Instruction Format Studies</p>
  <h2 id="fmt-h">Goal images, technical language, pointers, schematics &amp; multimodal studies.</h2>
  <p class="note" style="margin-top:8px">The v1.0 public release ships observation-only video and ordinary-language instructions across all 22 families; goal images, technical language, pointer videos, schematics, and multimodal video+language pairings below were constructed for the paper's diagnostic studies.</p>
  <div class="columns">
    <div>
      <h3>Goal images vs. video (BC-Aux)</h3>
      <p class="note" style="margin-top:6px">Last-frame goal image repeated across 16 instruction slots vs. full video demonstration on result missions (50 cases × 3 siblings, 3 seeds).</p>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Family</th><th>Split</th><th class="num">Video</th><th class="num">Goal image</th><th>Paired diff.</th></tr></thead>
          <tbody>{goal_trs}</tbody>
        </table>
      </div>
    </div>
    <div>
      <h3>Technical vs. ordinary language (BC-Aux)</h3>
      <p class="note" style="margin-top:6px">Coordinate/angle technical sentences narrow the gap between qualitative ordinary text and video, especially on held-out missions.</p>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Family</th><th>Split</th><th class="num">Video</th><th class="num">Ordinary</th><th class="num">Technical</th></tr></thead>
          <tbody>{tech_trs}</tbody>
        </table>
      </div>
    </div>
  </div>

  <div class="columns" style="margin-top:30px">
    <div>
      <h3>Pointers, no-glow ablation &amp; joint-format training</h3>
      <p class="note" style="margin-top:6px">Success rates (0–100) showing zero-shot format transfer failure, BC-Aux vs. X-VLA cue sensitivity when toy glow is removed from instruction videos, and four-format joint training.</p>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Policy</th><th>Train format</th><th>Test format</th><th class="num">HE</th><th class="num">HM</th></tr></thead>
          <tbody>{''.join(diag_trs)}</tbody>
        </table>
      </div>
    </div>
    <div>
      <h3>Multimodal video + language (Wandwork Circling)</h3>
      <p class="note" style="margin-top:6px">BC-Aux on K=4 sibling cases where video specifies loop count/direction and text specifies target rune order (200 rollouts/split; V-only HE: first 25 cases, 100 rollouts).</p>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Split</th><th class="num">Video + Lang.</th><th class="num">Lang. only</th><th class="num">Video only</th></tr></thead>
          <tbody>{mm_trs}</tbody>
        </table>
      </div>
      <p class="table-caption">Neither single channel identifies the complete mission; HM stays near zero (1.0) because unseen rune descriptions require grounding novel shapes.</p>
    </div>
  </div>
</section>
"""
    return _shell(
        title="Benchmark Protocol & Results · RoboVIF",
        description="Formal VIF definition, counterfactual evaluation metrics, split seed windows, and verified paper benchmark tables across all 22 RoboVIF families.",
        rel_root=r,
        active="benchmark",
        body=body,
    )


def render_guide_page() -> str:
    r = ".."

    contract_rows = [
        ("Tabletop", "Touch in Order", "touch_in_order/object, touch_in_order/spatial", "0.050", "Active (0.25, left-composed)", "Inert (fingers closed)", "Native 224 × 224 center crop"),
        ("Tabletop", "Organize", "organize/copy_placement, organize/desk_zones", "0.050", "Active (0.25)", "Desired state [-1, +1] (±0.2/step slew)", "Native 224 × 224 center crop"),
        ("Tabletop", "Pour Manner", "pour_manner/pour_tea", "0.050", "Active (0.25)", "Desired state [-1, +1] (>0 close)", "Native 224 × 224 center crop"),
        ("Tabletop", "Coloring", "coloring/basic, coloring/advanced", "0.050", "Active (0.25)", "Desired state [-1, +1] (>0 close)", "Native 224 × 224 center crop"),
        ("Tabletop", "Block Build", "block_build/bridge, block_build/castle", "0.050", "Active (0.25)", "Desired state [-1, +1] (continuous)", "Native 224 × 224 center crop"),
        ("Tabletop", "Train Cargo", "train_cargo/load", "0.050", "Active (0.25)", "Desired state [-1, +1] (>0 close)", "Native 224 × 224 center crop"),
        ("Tabletop", "Wandwork", "wandwork/route, wandwork/circling", "0.050", "Active (0.25)", "Desired state [-1, +1] (>0 close)", "Full frame 640×512 → 224 (PIL BOX)"),
        ("Tabletop", "Jump Start", "jump_start/basic, jump_start/advanced", "0.050", "Active (0.25)", "Desired state [-1, +1] (>0 close)", "Full frame 640×512 → 224 (INTER_AREA)"),
        ("Furniture", "Bookcase Shelves", "bookcase_shelves/basic, bookcase_shelves/advanced", "0.050", "Inert", "Suction latch (>0.5 on, <-0.5 off)", "Full frame 640×512 → 224 (INTER_AREA)"),
        ("Furniture", "Box Modules", "box_modules/basic, box_modules/advanced", "0.050", "Inert", "Gripper latch (>0.5 close, <-0.5 open)", "Full frame 640×512 → 224 (INTER_AREA)"),
        ("Furniture", "Desk Lamp", "desk_lamp/basic, desk_lamp/advanced", "0.050 (measured_delta)", "Inert", "Inert (contact pointer ball; arm_qpos=0; 20 mm contact guard)", "Full frame 640×512 → 224 (INTER_AREA)"),
        ("Furniture", "Paper Cut", "paper_cut/basic, paper_cut/advanced", "0.050", "Active (0.25, left-composed)", "Suction latch (>0.5 on, <-0.5 off)", "Full frame 640×512 → 224 (INTER_AREA)"),
    ]
    contract_trs = "".join(
        f'<tr><td>{escape(d)}</td><td><strong>{escape(g)}</strong></td><td><code>{escape(k)}</code></td>'
        f'<td class="num">{escape(t)}</td><td>{escape(rot)}</td><td>{escape(tool)}</td><td>{escape(view)}</td></tr>'
        for d, g, k, t, rot, tool, view in contract_rows
    )

    dataset_trs = "".join(
        f'<tr><td class="sticky-col"><a href="../families/{f["slug"]}/">{escape(f["name"])}</a></td>'
        f'<td><a href="https://huggingface.co/datasets/{f["hf_repo"]}"><code>{escape(f["hf_repo"])}</code> ↗</a></td>'
        f'<td>{escape(f["domain"])}</td><td><code>{escape(f["hf_branches"])}</code></td>'
        f'<td class="num">{escape(f["train_eps"])}</td><td class="num">{escape(f["val_eps"])}</td>'
        f'<td class="num">{escape(f["size_gb"])}</td><td>{"Yes" if f["lite"] else "—"}</td></tr>'
        for f in FAMILIES
    )

    docker_code = (
        "git clone https://github.com/robovif/robovif.git && cd robovif\n"
        "docker build -f env/Dockerfile -t robovif .\n"
        'docker run --rm -it -v "$PWD/results:/opt/vif/src/results" robovif bash'
    )
    local_install_code = (
        "sudo apt-get install -y libosmesa6 libgl1 libegl1 libopengl0 gcc ffmpeg\n"
        "uv venv --python 3.10 .venv && . .venv/bin/activate\n"
        "uv pip sync env/requirements-bench.lock \\\n"
        "  --extra-index-url https://download.pytorch.org/whl/cpu \\\n"
        "  --index-strategy unsafe-best-match\n"
        "uv pip install --no-deps -e ."
    )
    quickstart_code = (
        "# 1. Single-family generated smoke test\n"
        "export MUJOCO_GL=osmesa PYOPENGL_PLATFORM=osmesa\n"
        "robovif-eval --policy examples.random_policy:RandomPolicy \\\n"
        "  --families touch_in_order/object --splits heldout_scene \\\n"
        "  --cases 1 --rollout-seeds 0 --allow-generated \\\n"
        "  --out results/random_touch_object\n\n"
        "# 2. RoboVIF-Lite 6-family fast-iteration suite (--quick: 10 HE + 10 HM cases, 1 seed)\n"
        "robovif-eval --policy examples.adapters.custom_policy_adapter:CustomAdapterPolicy \\\n"
        "  --suite lite --quick --allow-generated --out results/custom_lite\n\n"
        "# 3. Cross-process HTTP vif-policy/1 evaluation (isolates CUDA/torch from simulator env)\n"
        "python examples/policy_server.py --policy examples.random_policy:RandomPolicy --port 8710 &\n"
        "robovif-eval --server http://127.0.0.1:8710 \\\n"
        "  --families touch_in_order/object --splits heldout_scene \\\n"
        "  --cases 1 --rollout-seeds 0 --allow-generated --out results/http_smoke"
    )
    loader_code = (
        "import json\n"
        "from pathlib import Path\n"
        "import av\n"
        "import numpy as np\n"
        "from huggingface_hub import HfApi, snapshot_download\n"
        "from lerobot.datasets.lerobot_dataset import LeRobotDataset\n\n\n"
        "def load_snapshot(repo: str, revision: str, expected_split: str) -> LeRobotDataset:\n"
        '    sha = HfApi(token=False).repo_info(repo, repo_type="dataset", revision=revision).sha\n'
        '    root = Path("snapshots") / repo.split("/", 1)[1] / sha\n'
        '    snapshot_download(repo_id=repo, repo_type="dataset", revision=sha,\n'
        "                      local_dir=root, token=False)\n\n"
        '    info = json.loads((root / "meta/info.json").read_text())\n'
        '    release = info["vif_release"]\n'
        '    if release["split"] != expected_split:\n'
        '        raise ValueError(f"Expected {expected_split}, found {release[\'split\']}")\n'
        '    excluded = set(release.get("excluded_episodes", []))\n'
        '    episodes = [i for i in range(info["total_episodes"]) if i not in excluded]\n'
        '    return LeRobotDataset(repo, root=root, revision=sha, episodes=episodes,\n'
        '                          video_backend="pyav")\n\n\n'
        '# Example: pin and load Coloring Advanced train (~3.69 GB, filters episode 279)\n'
        'ds = load_snapshot("robovif/coloring-advanced", "main", "train")\n'
        'clip_path = ds.root / ds[0]["instruction.video_reference"]\n'
        "with av.open(str(clip_path)) as container:\n"
        '    video = np.stack([f.to_ndarray(format="rgb24")\n'
        "                      for f in container.decode(video=0)])"
    )

    body = f"""
<section class="page-head wrap">
  <div class="crumb"><a href="../">Home</a> / <span>Guide &amp; Data</span></div>
  <p class="eyebrow">Self-Contained Developer &amp; Dataset Reference</p>
  <h1>Install, Policy Interface &amp; 22-Family Datasets</h1>
  <p class="lead">Everything required to install the simulator, adapt an in-process or HTTP policy to RoboVIF's unified 24-D / 7-D contracts, and load all 22 LeRobot v3.0 dataset repositories on Hugging Face.</p>
  <div class="callout" style="margin-top:22px;margin-bottom:0">
    <strong>Release Status &amp; v1.0 Alignment:</strong>
    Live today in v1.0: the <code>vifbench</code> simulator, formal evaluators, and <code>robovif-eval</code> harness; all 22 Hugging Face LeRobot v3.0 datasets (paired observation-only video and ordinary-language instructions); live test-case generation via <code>--allow-generated</code> (with 5 spare seeds per evaluation split); and the reference π<sub>0.5</sub> (<code>openpi</code>) baseline.
    Staged next: pre-rendered frozen test-case bundles (<code>--cases-dir</code>, required for <code>headline_eligible: true</code> runs) and the open-source BC-Aux baseline.
    Relative to preprint runs, v1.0 unifies 24-D proprioception (<code>vif_full_proprio_v1</code>), 224 × 224 policy views (aligning <code>coloring/basic</code> to <code>center_crop</code>), 7-D world-frame action laws (<code>measured_delta</code> integration and 20 mm <code>POLICY_EVALUATION</code> contact guard on <code>desk_lamp</code>), explicit <code>kinematic_no_contact_physics</code> reporting on kinematic Furniture rigs, <code>lazy_policy_frames</code> across all 22 families (including <code>box_modules</code>), and profile/backend-bound instruction caching (<code>vifbench.instruction_cache.v2</code>).
  </div>
</section>

<section id="install" class="wrap chapter" aria-labelledby="inst-h">
  <p class="eyebrow">01 / Installation &amp; Certified Runtime</p>
  <h2 id="inst-h">Docker (certified CPU OSMesa) or local Linux install.</h2>
  <div class="columns">
    <div>
      <h3>Certified CPU OSMesa Docker image</h3>
      <p class="note" style="margin-top:6px">Ubuntu 22.04, Python 3.10.12, MuJoCo 3.3.2, robosuite 1.5.2 (hash-locked in <code>env/requirements-bench.lock</code>). Required for byte-deterministic replay and headline-eligible results.</p>
      {_code_block(docker_code, 'Copy Docker commands')}
      <p class="note">For faster local GPU-EGL development (non-byte-deterministic; not for final certified tables), pass <code>--target gpu-egl</code> and <code>--gpus all</code>.</p>
    </div>
    <div>
      <h3>Local Linux install (x86_64, Python 3.10)</h3>
      <p class="note" style="margin-top:6px">Install editable (<code>-e .</code>) so step-budget receipts can verify source SHA-256 hashes relative to the repository root.</p>
      {_code_block(local_install_code, 'Copy local install')}
      <p class="note">Outside the certified image, pass <code>--uncertified-runtime</code> (or set <code>VIF_UNCERTIFIED_RUNTIME=1</code>); results are stamped <code>"certified_runtime": false</code>. Block Build compiles a tiny C11 box-distance library via <code>gcc</code> on first use.</p>
    </div>
  </div>
  <div class="callout">
    <strong>Numeric kernel pinning for cross-CPU determinism:</strong> Always export <code>OPENBLAS_CORETYPE=Haswell</code>, <code>NPY_DISABLE_CPU_FEATURES="AVX512F AVX512CD AVX512_SKX AVX512_CLX AVX512_CNL AVX512_ICL"</code>, and single-threaded BLAS (<code>OMP/OPENBLAS/MKL/NUMEXPR_NUM_THREADS=1</code>) before Python starts. <code>robovif-eval</code> sets these automatically before importing NumPy.
  </div>
</section>

<section id="quickstart" class="wrap chapter" aria-labelledby="qs-h">
  <p class="eyebrow">02 / Evaluation CLI</p>
  <h2 id="qs-h">Quickstart &amp; HTTP policy server.</h2>
  <p class="note" style="margin-top:6px">Both <code>robovif-eval</code> / <code>robovif-eval-report</code> and aliases <code>vif-eval</code> / <code>vif-eval-report</code> are installed on <code>PATH</code>. Note: v1.0 also accepts <code>--subfamilies</code> / <code>--all-subfamilies</code> as backward-compatible CLI aliases for <code>--families</code> / <code>--all-families</code>.</p>
  {_code_block(quickstart_code, 'Copy quickstart')}
  <p class="note">Optional zero-physics-impact speedups: set <code>VIFBENCH_INSTRUCTION_CACHE_DIR=/path/to/cache</code> to reuse lossless live-rendered clips across runs (<code>vifbench.instruction_cache.v2</code> keys bind render profile, resolution, render-contract version, and <code>MUJOCO_GL</code> backend to prevent cross-resolution collisions), and set <code>VIFBENCH_VLA_IMAGE_TRANSPORT=shm</code> (same host) or <code>raw_binary</code> (cross-host) for HTTP frame transport. When rendering slow families such as Pour Manner on CPU, export <code>VIFBENCH_RENDER_TIMEOUT_SECONDS=7200</code>.</p>
</section>

<section id="contracts" class="wrap chapter" aria-labelledby="con-h">
  <p class="eyebrow">03 / Unified Observation &amp; Action Contracts</p>
  <h2 id="con-h">24-D proprioception, 7-D world setpoint actions &amp; HTTP wire spec.</h2>
  <div class="columns">
    <div>
      <h3>Observation layout (<code>vif_full_proprio_v1</code>)</h3>
      <p class="note" style="margin-top:6px"><code>obs.image</code> is <code>uint8[224, 224, 3]</code> RGB front camera; <code>obs.state</code> is read-only finite <code>float32[24]</code>:</p>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Slice</th><th class="num">Dim</th><th>Field</th><th>Meaning</th></tr></thead>
          <tbody>
            <tr><td><code>0:3</code></td><td class="num">3</td><td><code>eef_pos_xyz</code></td><td>Measured tool position in world frame (m)</td></tr>
            <tr><td><code>3:7</code></td><td class="num">4</td><td><code>eef_quat_wxyz</code></td><td>Measured tool-to-world quaternion <code>(w, x, y, z)</code></td></tr>
            <tr><td><code>7:9</code></td><td class="num">2</td><td><code>gripper_qpos</code></td><td>Two gripper / tool finger joint positions (m)</td></tr>
            <tr><td><code>9:16</code></td><td class="num">7</td><td><code>arm_qpos</code></td><td>Panda joints 1–7 (rad; <code>0</code> for Desk Lamp pointer ball)</td></tr>
            <tr><td><code>16:19</code></td><td class="num">3</td><td><code>command_eef_pos_xyz</code></td><td>Controller setpoint position in world frame (m; measured pointer-ball position for Desk Lamp)</td></tr>
            <tr><td><code>19:23</code></td><td class="num">4</td><td><code>command_eef_quat_wxyz</code></td><td>Controller setpoint quaternion (hemisphere-aligned to <code>3:7</code>)</td></tr>
            <tr><td><code>23</code></td><td class="num">1</td><td><code>gripper_command</code></td><td>Current controller tool / gripper command</td></tr>
          </tbody>
        </table>
      </div>
      <p class="table-caption">All 22 families (including Box Modules) support <code>lazy_policy_frames</code> so unused intermediate chunk observations skip rendering. In-process <code>Observation.command_memory</code> is populated for <code>NativePandaPlant</code>/<code>RobotTabletopEnv</code> (<code>None</code> for <code>BlockBuildEnv</code> and Furniture) and omitted over HTTP <code>/act</code> because <code>state[16:24]</code> already carries the setpoint pose and gripper command.</p>
    </div>
    <div>
      <h3>HTTP <code>vif-policy/1</code> routes</h3>
      <p class="note" style="margin-top:6px">Standard HTTP/1.1 + JSON (zero simulator dependencies server-side). Clips are content-addressed by SHA-256 and uploaded once across rollout seeds.</p>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Route</th><th>Payload / Purpose</th></tr></thead>
          <tbody>
            <tr><td><code>GET /health</code></td><td>Returns protocol <code>"vif-policy/1"</code>, model identity, and capabilities (<code>state_schema</code>, <code>max_chunk</code>, <code>deterministic</code>)</td></tr>
            <tr><td><code>HEAD /clips/&lt;sha&gt;</code></td><td><code>200</code> if clip cached, else <code>404</code></td></tr>
            <tr><td><code>PUT /clips/&lt;sha&gt;</code></td><td>Raw <code>uint8</code> clip bytes + <code>X-VIF-Shape: T,224,224,3</code></td></tr>
            <tr><td><code>POST /reset</code></td><td>Session ID, <code>clip_sha256</code> (or <code>text</code>), <code>step_budget</code>, <code>action_contract</code>, <code>seed</code></td></tr>
            <tr><td><code>POST /act</code></td><td><code>front_png</code> (base64 224×224 PNG), 24-D <code>state</code> → returns <code>actions</code>, <code>execute</code>, <code>stop_at</code></td></tr>
            <tr><td><code>POST /close</code></td><td>Releases per-rollout session state</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>

  <h3 style="margin-top:26px">Unified 7-D action contracts across all 12 family groups</h3>
  <p class="note" style="margin-top:6px">Every action row is <code>[dx, dy, dz, rx, ry, rz, tool]</code> at 20 Hz (entries finite in <code>[-1.5, 1.5]</code>, clipped to <code>[-1.0, 1.0]</code>; <code>|v| &gt; 1.5</code> or non-finite terminates as <code>action_invalid</code> fail). All 14 Tabletop families run MuJoCo contact dynamics (<code>mj_step</code>) with setpoint integration, a 0.10 m / 0.50 rad windup guard, and a 20 mm <code>POLICY_EVALUATION</code> contact guard. Among the 8 Furniture families (<code>furniture_world_setpoint_v1</code>, no windup guard), Bookcase Shelves, Box Modules, and Paper Cut run kinematic mocap rigs (<code>mj_forward</code>, logging <code>"contact_mode": "kinematic_no_contact_physics"</code>), whereas Desk Lamp runs MuJoCo contact dynamics (<code>mj_step</code>) under the 20 mm <code>POLICY_EVALUATION</code> contact guard and explicitly declares <code>"integration": "measured_delta"</code> relative to the measured pointer ball. Always inspect <code>instruction.action_contract</code> at runtime.</p>
  <div class="table-scroll">
    <table>
      <thead>
        <tr><th>Domain</th><th>Family group</th><th>Keys</th><th class="num">Trans. cap (m)</th><th>Rotation 3:6 (rad)</th><th>Tool channel 6</th><th>224 px policy view</th></tr>
      </thead>
      <tbody>{contract_trs}</tbody>
    </table>
  </div>
</section>

<section id="adapter" class="wrap chapter" aria-labelledby="adp-h">
  <p class="eyebrow">04 / Custom Policy Adapter</p>
  <h2 id="adp-h">Runnable Python adapter template.</h2>
  <p class="note" style="margin-top:6px">Drop-in template matching <code>examples/adapters/custom_policy_adapter.py</code>. Works both in-process via <code>--policy</code> and over HTTP behind <code>examples/policy_server.py</code>.</p>
  {_code_block(CUSTOM_ADAPTER_CODE, 'Copy adapter code')}
</section>

<section id="datasets" class="wrap chapter no-border" aria-labelledby="data-h">
  <p class="eyebrow">05 / Training &amp; Validation Datasets (LeRobot v3.0)</p>
  <h2 id="data-h">22 Hugging Face repositories (40,501 episodes, 120.87 GB).</h2>
  <p class="note" style="margin-top:6px">Hosted under <a href="{HF_ORG_URL}">huggingface.co/robovif ↗</a> in <a href="{HF_FULL_COLLECTION_URL}">RoboVIF v1.0 (all 22 families) ↗</a> and <a href="{HF_LITE_COLLECTION_URL}">RoboVIF-Lite v1.0 (6 families) ↗</a>. The 14 Tabletop repositories publish both <code>main</code> (train) and <code>validation</code> branches; the 8 Furniture repositories publish <code>main</code> only (validate Furniture checkpoints via online simulation on the published validation seeds). About half of training episodes carry DART perturbations with oracle recoveries; all video instructions and validation episodes are clean.</p>

  <div class="columns" style="margin-top:18px">
    <div>
      <h3>10-feature LeRobot v3.0 schema</h3>
      <div class="table-scroll">
        <table>
          <thead><tr><th>Key</th><th>Shape / Type</th><th>Meaning</th></tr></thead>
          <tbody>
            <tr><td><code>observation.images.front</code></td><td>224 × 224 × 3 MP4</td><td>Fixed front camera (H.264 4:4:4; decode via <code>video_backend="pyav"</code>)</td></tr>
            <tr><td><code>observation.state</code></td><td><code>float32[24]</code></td><td>Exact <code>vif_full_proprio_v1</code> proprioception</td></tr>
            <tr><td><code>action</code></td><td><code>float32[7]</code></td><td>Unified 20 Hz world-frame delta + tool command</td></tr>
            <tr><td><code>instruction.video_reference</code></td><td><code>string</code></td><td>Relative path to paired 224 × 224 instruction clip (<code>instructions/episode_NNNNNN.mp4</code>)</td></tr>
            <tr><td><code>mission_text</code></td><td><code>string</code></td><td>Ordinary-language sentence (language side benchmark only; <strong>excluded from main video benchmark</strong>)</td></tr>
            <tr><td><code>task</code></td><td><code>string</code></td><td>Neutral constant string ("Do the task shown in the video instruction.")</td></tr>
          </tbody>
        </table>
      </div>
      <p class="table-caption">No oracle step boundaries, contact/press events, phase labels, or simulator states are included. Exclude episode <code>279</code> in <code>robovif/coloring-advanced</code> train via <code>meta/info.json</code>.</p>
    </div>
    <div>
      <h3>Pinned-SHA download &amp; load with <code>LeRobotDataset</code> + PyAV</h3>
      <p class="note" style="margin-top:6px">Always (1) pass an explicit resolved commit SHA as <code>revision</code> (omitting it fails on <code>lerobot==0.4.4</code> looking for a <code>v3.0</code> tag), (2) isolate <code>root</code> per repo and commit SHA and assert <code>vif_release["split"] == expected_split</code> so <code>main</code> and <code>validation</code> caches never collide, (3) decode H.264 4:4:4 clips with <code>video_backend="pyav"</code>, and (4) fetch <code>instruction.video_reference</code> from the same commit SHA.</p>
      {_code_block(loader_code, 'Copy loader code')}
    </div>
  </div>

  <h3 style="margin-top:28px">All 22 Hugging Face dataset repositories</h3>
  <div class="table-scroll">
    <table>
      <thead>
        <tr>
          <th class="sticky-col">Family</th><th>Hugging Face repo</th><th>Domain</th><th>Git branches</th>
          <th class="num">Train eps</th><th class="num">Val eps</th><th class="num">Size (GB)</th><th>Lite</th>
        </tr>
      </thead>
      <tbody>
        {dataset_trs}
        <tr class="mean-row">
          <td class="sticky-col">Total (22 repos, 36 splits)</td><td></td><td>14 Tabletop + 8 Furniture</td>
          <td>22 main + 14 validation</td><td class="num">39,253</td><td class="num">1,248</td>
          <td class="num">120.87</td><td>6</td>
        </tr>
      </tbody>
    </table>
  </div>
  <p class="table-caption">*<code>robovif/coloring-advanced</code> retains episode 279 on disk for contiguous indexing; filter via <code>meta/info.json</code> <code>excluded_episodes</code>. Sizes are decimal GB (120.87 GB = 112.57 GiB). Code license: MIT; project-created data: CC BY 4.0.</p>
</section>
"""
    return _shell(
        title="Guide & Datasets · RoboVIF",
        description="Self-contained installation, evaluation CLI, unified 24-D/7-D contracts, HTTP vif-policy/1 wire spec, custom policy adapter, and 22-family LeRobot v3.0 dataset guide.",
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

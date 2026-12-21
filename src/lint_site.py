"""Static HTML, link, anchor, tag-vocabulary, and terminology gate for the RoboVIF site."""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import parse_qs

from data import (
    FAMILIES,
    GITHUB_REPO_URL,
    HF_FULL_COLLECTION_URL,
    HF_ORG_URL,
)

ALLOWED_EXTERNAL_URLS = {
    GITHUB_REPO_URL,
    HF_ORG_URL,
    HF_FULL_COLLECTION_URL,
    *(f"https://huggingface.co/datasets/{f['hf_repo']}" for f in FAMILIES),
}

ALLOWED_TAG_LABELS = {"Result Mission", "Process Mission"}
ALLOWED_FAMILY_FILTERS = {"all", "result", "process"}

FORBIDDEN_PROSE_PATTERNS = [
    (re.compile(r"\bsubfamil(?:y|ies)\b", re.I), "forbidden term 'subfamily' in prose"),
    (re.compile(r"\b(?:camera-ready|rebuttal|anonymous)\b", re.I),
     "forbidden review-process term"),
    (re.compile(r"\b(?:heldout_scene|heldout_mission|unseen_combination)\b"),
     "raw snake_case split name outside code"),
    (re.compile(r"\b(?:switchboard|svla|uni-robot-agent|a1\.b1|d2_order|d7_pins|d3_placement)\b", re.I),
     "internal code identifier outside code"),
    (re.compile(r"\bD-\d{3}\b"), "internal decision ID"),
    (re.compile(r"\beasy\b|\bhard\b", re.I), "deprecated difficulty label (use Basic/Advanced)"),
    (re.compile(r"first counterfactual benchmark", re.I), "unqualified overclaim"),
    (re.compile(r"language cannot express", re.I), "glossary-prohibited phrasing"),
    (re.compile(r"\b(?:Result|Process)(?:\s+Mission)?\s*·\s*[A-Za-z]"), "ad-hoc unstandardized Result/Process subtype label"),
]

FORBIDDEN_RAW_PATTERNS = [
    (re.compile(r"(?:^|[\s\"'(=])/(?:home|share|srv|var/www)/"), "local filesystem path leak"),
    (re.compile(r"\bD-\d{3}\b"), "internal decision ID"),
    (re.compile(r"\b(?:tabletop|furniture)\b", re.I), "legacy Tabletop/Furniture taxonomy term"),
    (re.compile(r"\bgit\s+branches\b", re.I), "internal HF Git branches plumbing"),
    (re.compile(r"\bpre-unification\b", re.I), "internal pre-unification history"),
    (re.compile(r"\b(?:mj_forward|mj_step|held_at_end|headline_eligible)\b"),
     "internal simulator/harness identifier"),
    (re.compile(r"--(?:allow-generated|cases-dir|uncertified-runtime|subfamilies|all-subfamilies)\b"),
     "internal or deprecated CLI flag"),
    (re.compile(r"\b(?:kinematic\s+mocap|kinematic_no_contact_physics|POLICY_EVALUATION|policy-evaluation\s+limit|measured_delta|lazy_policy_frames|NativePandaPlant|RobotTabletopEnv|BlockBuildEnv|openpi640k|pi05_openpi)\b", re.I),
     "internal engineering/code detail"),
    (re.compile(r"\b(?:11046|40031|11026|12024|30011)\b"), "internal refused seed ID"),
    (re.compile(r"\b(?:five\s+spare\s+seeds|recorded\s+furniture\s+seeds|episode\s+279|1,800\*|3,126\s+or\s+10,001)\b", re.I),
     "internal audit/dataset footnote"),
    (re.compile(r"\b(?:RoboVIF-Lite|Lite-6)\b|--suite\s+lite\b|\?filter=lite\b|\brobovif-lite\b", re.I),
     "removed RoboVIF-Lite reference"),
]

FORBIDDEN_URL_SUBSTRINGS = (".md", "/blob/", "#install-and-run")


class _PageAuditor(HTMLParser):
    def __init__(self, rel_path: str, site_root: Path):
        super().__init__(convert_charrefs=True)
        self.rel_path = rel_path
        self.page_dir = (site_root / rel_path).parent
        self.site_root = site_root
        self.errors: list[str] = []
        self.ids: set[str] = set()
        self.fragment_refs: list[tuple[str, str, str]] = []  # (target_rel, fragment, raw_href)
        self.tag_count = 0
        self._skip_depth = 0
        self._in_td = False
        self._td_text: list[str] = []
        self._tag_stack: list[tuple[str, list[str]]] = []

    def _check_prose(self, text: str, where: str) -> None:
        if not text or not text.strip():
            return
        for rx, msg in FORBIDDEN_PROSE_PATTERNS:
            m = rx.search(text)
            if m:
                self.errors.append(
                    f"{self.rel_path} [{where}]: {msg}: {m.group(0)!r} in {text.strip()[:90]!r}"
                )

    def _resolve_internal_target(self, clean_path: str) -> Path:
        if not clean_path:
            return (self.site_root / self.rel_path).resolve()
        resolved = (self.page_dir / clean_path).resolve()
        if resolved.is_dir():
            resolved = resolved / "index.html"
        return resolved

    def _check_url(self, url: str, attr: str) -> None:
        if not url:
            return
        if url.startswith(("http://", "https://")):
            for bad in FORBIDDEN_URL_SUBSTRINGS:
                if bad in url:
                    self.errors.append(
                        f"{self.rel_path}: forbidden external URL substring {bad!r} in {attr}={url!r}"
                    )
            if url not in ALLOWED_EXTERNAL_URLS:
                self.errors.append(
                    f"{self.rel_path}: non-allowlisted external URL in {attr}={url!r}"
                )
            return

        path_and_query, _, fragment = url.partition("#")
        clean_path, _, query = path_and_query.partition("?")

        if clean_path.startswith("/"):
            self.errors.append(
                f"{self.rel_path}: root-absolute URL not allowed ({attr}={url!r}); use relative links"
            )
            return

        resolved = self._resolve_internal_target(clean_path)
        if not resolved.exists():
            self.errors.append(
                f"{self.rel_path}: broken internal target {attr}={url!r} -> {resolved}"
            )
            return
        try:
            target_rel = resolved.relative_to(self.site_root.resolve()).as_posix()
        except ValueError:
            self.errors.append(f"{self.rel_path}: link escapes site root: {attr}={url!r}")
            return

        if attr == "href" and fragment:
            self.fragment_refs.append((target_rel, fragment, url))

        if attr == "href" and query and target_rel == "families/index.html":
            params = parse_qs(query)
            for flt in params.get("filter", []):
                if flt not in ALLOWED_FAMILY_FILTERS:
                    self.errors.append(
                        f"{self.rel_path}: invalid families filter {flt!r} in href={url!r}"
                    )

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k: (v or "") for k, v in attrs}
        if attr_map.get("id"):
            self.ids.add(attr_map["id"])

        classes = set(attr_map.get("class", "").split())
        if "tag" in classes:
            self.tag_count += 1
            if tag != "a" or not attr_map.get("href"):
                self.errors.append(
                    f"{self.rel_path}: .tag element must be a clickable <a href=...> (got <{tag}>)"
                )
            self._tag_stack.append((tag, []))

        if tag in ("code", "pre", "script", "style"):
            self._skip_depth += 1
        if tag == "td":
            self._in_td = True
            self._td_text = []
        for url_attr in (
            "href",
            "src",
            "poster",
            "data-src",
            "data-inst-src",
            "data-exec-src",
            "data-inst-poster",
            "data-exec-poster",
        ):
            if url_attr in attr_map:
                self._check_url(attr_map[url_attr], url_attr)
        for text_attr in ("alt", "aria-label", "data-note", "data-label", "content", "title"):
            if text_attr in attr_map and not (
                tag == "meta" and attr_map.get("name") in ("viewport", "referrer")
            ):
                self._check_prose(attr_map[text_attr], f"<{tag} {text_attr}>")
        if tag == "video":
            if attr_map.get("preload") != "none":
                self.errors.append(f"{self.rel_path}: <video> missing preload='none'")
            if "muted" not in attr_map or "playsinline" not in attr_map:
                self.errors.append(f"{self.rel_path}: <video> missing muted or playsinline")

    def handle_endtag(self, tag: str) -> None:
        if self._tag_stack and self._tag_stack[-1][0] == tag:
            _, parts = self._tag_stack.pop()
            label = " ".join("".join(parts).split())
            if label not in ALLOWED_TAG_LABELS:
                self.errors.append(
                    f"{self.rel_path}: non-standard .tag label {label!r}; "
                    f"allowed={sorted(ALLOWED_TAG_LABELS)}"
                )
        if tag in ("code", "pre", "script", "style") and self._skip_depth > 0:
            self._skip_depth -= 1
        if tag == "td" and self._in_td:
            self._in_td = False
            cell = "".join(self._td_text)
            if "%" in cell and "95% CI" not in cell:
                self.errors.append(f"{self.rel_path}: '%' sign found in table cell: {cell!r}")

    def handle_data(self, data: str) -> None:
        if self._tag_stack:
            self._tag_stack[-1][1].append(data)
        if self._in_td:
            self._td_text.append(data)
        if self._skip_depth == 0:
            self._check_prose(data, "text")


def audit_site(site_root: Path) -> list[str]:
    html_files = sorted(
        p for p in site_root.rglob("*.html") if "src" not in p.relative_to(site_root).parts
    )
    errors: list[str] = []
    if len(html_files) != 26:
        errors.append(f"Expected 26 HTML pages, found {len(html_files)}")

    page_ids: dict[str, set[str]] = {}
    all_fragment_refs: list[tuple[str, str, str, str]] = []  # (src_rel, target_rel, frag, raw_href)

    for path in html_files:
        rel = path.relative_to(site_root).as_posix()
        text = path.read_text(encoding="utf-8")
        auditor = _PageAuditor(rel, site_root)
        auditor.feed(text)
        errors.extend(auditor.errors)
        page_ids[rel] = auditor.ids
        for target_rel, frag, raw_href in auditor.fragment_refs:
            all_fragment_refs.append((rel, target_rel, frag, raw_href))
        for rx, msg in FORBIDDEN_RAW_PATTERNS:
            m = rx.search(text)
            if m:
                errors.append(f"{rel} [raw]: {msg}: {m.group(0)!r}")

    # Cross-page anchor verification (#fragment must exist on target page)
    for src_rel, target_rel, frag, raw_href in all_fragment_refs:
        if target_rel not in page_ids:
            errors.append(
                f"{src_rel}: fragment link {raw_href!r} points to non-HTML target {target_rel!r}"
            )
        elif frag not in page_ids[target_rel]:
            errors.append(
                f"{src_rel}: broken anchor #{frag} in href={raw_href!r} (not found in {target_rel})"
            )

    # Verify required taxonomy anchor exists on benchmark page
    if "taxonomy" not in page_ids.get("benchmark/index.html", set()):
        errors.append("benchmark/index.html: missing required #taxonomy anchor")

    # Also lint built JS and CSS
    for asset_name in ("site.js", "style.css"):
        asset_path = site_root / asset_name
        if asset_path.exists():
            asset_text = asset_path.read_text(encoding="utf-8")
            for rx, msg in FORBIDDEN_RAW_PATTERNS:
                m = rx.search(asset_text)
                if m:
                    errors.append(f"{asset_name}: {msg}: {m.group(0)!r}")
            for rx, msg in FORBIDDEN_PROSE_PATTERNS[:5]:
                m = rx.search(asset_text)
                if m:
                    errors.append(f"{asset_name}: {msg}: {m.group(0)!r}")
    return errors


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    errs = audit_site(root)
    if errs:
        for e in errs:
            print("LINT FAIL:", e, file=sys.stderr)
        sys.exit(1)
    print(f"LINT PASS: 26 HTML pages audited cleanly in {root}")

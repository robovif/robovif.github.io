"""Static HTML, link, anchor, metadata, and terminology gate for the RoboVIF site."""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import parse_qs

from data import (
    ARXIV_ABS_URL,
    ARXIV_PDF_URL,
    FAMILIES,
    GITHUB_REPO_URL,
    HF_FULL_COLLECTION_URL,
    HF_ORG_URL,
    INSTRUCTION_FORMATS_DOC_URL,
    SITE_URL,
)

ALLOWED_EXTERNAL_URLS = {
    ARXIV_ABS_URL,
    ARXIV_PDF_URL,
    GITHUB_REPO_URL,
    INSTRUCTION_FORMATS_DOC_URL,
    HF_ORG_URL,
    HF_FULL_COLLECTION_URL,
    *(f"https://huggingface.co/datasets/{f['hf_repo']}" for f in FAMILIES),
}

ALLOWED_TAG_LABELS = {"Result", "Process"}
ALLOWED_FAMILY_FILTERS = {"all", "result", "process"}

REQUIRED_META_PROPERTIES = {
    "og:type",
    "og:title",
    "og:description",
    "og:url",
    "og:image",
}
REQUIRED_META_NAMES = {
    "description",
    "twitter:card",
    "twitter:title",
    "twitter:description",
    "twitter:image",
}

FORBIDDEN_PROSE_PATTERNS = [
    (re.compile(r"\bsubfamil(?:y|ies)\b", re.I), "use 'family' instead of 'subfamily' in prose"),
    (re.compile(r"\b(?:heldout_scene|heldout_mission|unseen_combination)\b"),
     "raw snake_case split name outside code"),
    (re.compile(r"\beasy\b|\bhard\b", re.I), "deprecated difficulty label (use Basic/Advanced)"),
    (re.compile(r"\b(?:Result|Process)(?:\s+Mission)?\s*·\s*[A-Za-z]"),
     "non-standard Result/Process subtype label"),
]

FORBIDDEN_RAW_PATTERNS = [
    (re.compile(r"(?:^|[\s\"'(=])/(?:home|share|srv|var/www)/"), "local filesystem path leak"),
    (re.compile(r"--(?:subfamilies|all-subfamilies)\b"), "deprecated CLI flag"),
]


class _PageAuditor(HTMLParser):
    def __init__(self, rel_path: str, site_root: Path):
        super().__init__(convert_charrefs=True)
        self.rel_path = rel_path
        self.page_dir = (site_root / rel_path).parent
        self.site_root = site_root
        self.errors: list[str] = []
        self.ids: set[str] = set()
        self.fragment_refs: list[tuple[str, str, str]] = []  # (target_rel, fragment, raw_href)
        self.meta_properties: set[str] = set()
        self.meta_names: set[str] = set()
        self.has_canonical = False
        self.has_favicon_ico = False
        self.has_apple_touch_icon = False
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

    def _check_url(self, url: str, attr: str, *, allow_site_canonical: bool = False) -> None:
        if not url:
            return
        if url.startswith(("http://", "https://")):
            if allow_site_canonical and (url == SITE_URL or url.startswith(f"{SITE_URL}/")):
                return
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

        if tag == "meta":
            prop = attr_map.get("property", "")
            name = attr_map.get("name", "")
            content = attr_map.get("content", "")
            if prop:
                self.meta_properties.add(prop)
            if name:
                self.meta_names.add(name)
            if prop in ("og:url", "og:image") or name == "twitter:image":
                self._check_url(content, f"meta[{prop or name}]", allow_site_canonical=True)

        if tag == "link":
            rel = attr_map.get("rel", "")
            href = attr_map.get("href", "")
            if rel == "canonical":
                self.has_canonical = True
            if rel == "icon" and "favicon.ico" in href:
                self.has_favicon_ico = True
            if rel == "apple-touch-icon" and "apple-touch-icon.png" in href:
                self.has_apple_touch_icon = True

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

        allow_canonical = tag == "link" and attr_map.get("rel") == "canonical"
        for url_attr in (
            "href",
            "src",
            "poster",
            "data-href",
            "data-src",
            "data-inst-src",
            "data-exec-src",
            "data-inst-poster",
            "data-exec-poster",
            "data-full-src",
        ):
            if url_attr in attr_map:
                self._check_url(attr_map[url_attr], url_attr, allow_site_canonical=allow_canonical)

        skip_meta_prose = tag == "meta" and (
            attr_map.get("name") in ("viewport", "referrer", "twitter:card", "twitter:image")
            or attr_map.get("property") in ("og:type", "og:url", "og:image", "og:image:width", "og:image:height")
        )
        for text_attr in ("alt", "aria-label", "data-note", "data-label", "content", "title"):
            if text_attr in attr_map and not skip_meta_prose:
                self._check_prose(attr_map[text_attr], f"<{tag} {text_attr}>")

        if tag == "video":
            if attr_map.get("preload") not in ("none", "metadata"):
                self.errors.append(
                    f"{self.rel_path}: <video> missing preload='none' or preload='metadata'"
                )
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

    for req_asset in ("og-card.png", "favicon.ico", "apple-touch-icon.png", "mark.svg"):
        if not (site_root / req_asset).exists():
            errors.append(f"Missing required root asset: {req_asset}")

    page_ids: dict[str, set[str]] = {}
    all_fragment_refs: list[tuple[str, str, str, str]] = []

    for path in html_files:
        rel = path.relative_to(site_root).as_posix()
        text = path.read_text(encoding="utf-8")
        auditor = _PageAuditor(rel, site_root)
        auditor.feed(text)
        errors.extend(auditor.errors)
        page_ids[rel] = auditor.ids
        for target_rel, frag, raw_href in auditor.fragment_refs:
            all_fragment_refs.append((rel, target_rel, frag, raw_href))

        missing_og = REQUIRED_META_PROPERTIES - auditor.meta_properties
        if missing_og:
            errors.append(f"{rel}: missing OpenGraph meta tags: {sorted(missing_og)}")
        missing_meta = REQUIRED_META_NAMES - auditor.meta_names
        if missing_meta:
            errors.append(f"{rel}: missing meta tags: {sorted(missing_meta)}")
        if not auditor.has_canonical:
            errors.append(f"{rel}: missing <link rel='canonical'>")
        if not auditor.has_favicon_ico:
            errors.append(f"{rel}: missing favicon.ico link")
        if not auditor.has_apple_touch_icon:
            errors.append(f"{rel}: missing apple-touch-icon.png link")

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

    if "taxonomy" not in page_ids.get("benchmark/index.html", set()):
        errors.append("benchmark/index.html: missing required #taxonomy anchor")

    for asset_name in ("site.js", "style.css"):
        asset_path = site_root / asset_name
        if asset_path.exists():
            asset_text = asset_path.read_text(encoding="utf-8")
            for rx, msg in FORBIDDEN_RAW_PATTERNS:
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

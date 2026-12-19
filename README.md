# RoboVIF Project Website (`robovif.github.io`)

Static GitHub Pages website for **RoboVIF: Do Robots Follow What They Are Shown?** — served directly from the `main` branch root (`/` with `.nojekyll`).

- **Project Page:** <https://robovif.github.io>
- **Code:** <https://github.com/robovif/robovif>
- **Datasets (Hugging Face):** <https://huggingface.co/robovif>

## Preview locally

```bash
python3 -m http.server 8000
```

Then open <http://localhost:8000/> in a browser (Python's built-in HTTP server serves all 26 static HTML pages, self-hosted fonts, and 48 MP4 videos with zero external dependencies).

## Edit & regenerate HTML (no video re-encoding)

All 26 static HTML pages and web assets at the repository root are generated from the lightweight Python sources under `src/`:

- `src/data.py` — Structured metadata for all 22 families (12 family groups), split seed windows, and paper benchmark tables (with built-in group-weighted mean consistency checks).
- `src/pages.py` — HTML templates for the homepage, filterable 22-family catalog, 22 per-family specification pages, benchmark protocol/results page, and developer/dataset guide.
- `src/style.css` · `src/site.js` · `src/mark.svg` — Stylesheet, client-side video/filter/tab/copy helpers, and site mark.
- `src/lint_site.py` — Static HTML, relative-link, URL-allowlist, terminology, and self-containment validator.

After editing any file under `src/`, regenerate all 26 pages, copy `style.css` / `site.js` / `mark.svg` to the repository root, and run the static lint gate in under 1 second (without touching `media/`):

```bash
python3 src/pages.py
# Equivalent explicit entrypoint:
python3 src/rebuild_html.py
```

Run the static validator standalone at any time:

```bash
python3 src/lint_site.py .
```

## Repository layout

```text
.
├── .nojekyll                      # Disables Jekyll processing on GitHub Pages
├── index.html                     # Homepage (paper header, showcases, summary, citation)
├── families/
│   ├── index.html                 # Filterable 22-family / 12-group catalog
│   └── <family-slug>/index.html   # 22 dedicated family pages with paired videos
├── benchmark/index.html           # Formalism, protocol, split windows, full paper tables
├── guide/index.html               # Install, CLI, 24-D/7-D contracts, adapter, HF datasets
├── style.css · site.js · mark.svg # Built static web assets copied from src/
├── *.woff2 · *-license.txt        # Self-hosted Newsreader & DM Sans fonts
├── media/                         # 48 native 640x512 H.264 High yuv420p MP4s + posters
└── src/                           # Zero-dependency HTML generator & static linter
```

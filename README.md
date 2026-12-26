# Obsidian Developers

**Code. Secure. Innovate. Impact.** AI, cybersecurity and web engineering studio in Lucknow, India, founded by Shaurya Mittal.

Live site: https://shaurya1233.github.io/OBSIDIAN-DEVELOPERS-Z/

## Contents

| Path | Purpose |
|---|---|
| `index.html` | Main website (already in the repository) |
| `about/`, `projects/` | Standalone, search-friendly pages |
| `styles.css`, `script.js` | Styling and behaviour for those two pages |
| `images/` | Five named images, listed in `sitemap.xml` |
| `app.py`, `test_api.py` | Optional local server with `/api/enquiry`, and its tests |
| `example.ts`, `tsconfig.json` | Typed client example |
| `data.json` and other JSON/YAML | Site content and settings |

## Run locally

```bash
python app.py
python -m unittest test_api
```

Open http://127.0.0.1:8000. GitHub Pages serves static files only, so `app.py` does not run there.

## Contact

[Contact page](https://shaurya1233.github.io/OBSIDIAN-DEVELOPERS-Z/#/contact)

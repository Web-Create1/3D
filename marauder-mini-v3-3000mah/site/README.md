# Marauder Mini v6 case: presentation site

A static page with no build step: `index.html`, `app.js`, `models/` and `img/` (both written by `scripts/site_models_v6.py`).
The 3D viewer uses three.js r147, loaded from jsDelivr. The download buttons point to the files in this repository, pinned to one commit (`SHA` in `app.js`).
The v5 page is in the git history, at commit `65d3234`.

- **Preview locally:** run `python3 -m http.server` in this folder, then open http://localhost:8000.
- **Deploy on Vercel:** import the GitHub repo, set **Root Directory** to `marauder-mini-v3-3000mah/site` and Framework to **Other**, and leave the build command empty. With the CLI, run `vercel deploy --prod` from this folder.

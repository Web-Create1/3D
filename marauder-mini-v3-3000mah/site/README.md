# Marauder Mini v5 case: presentation site

A static page with no build step: `index.html`, `app.js`, `models/` (viewer meshes from `scripts/site_models_v5.py`) and `img/`.
The 3D viewer uses three.js r147, loaded from jsDelivr. The download buttons point to the files in this repository, pinned to commit `3310d5b`.

- **Preview locally:** run `python3 -m http.server` in this folder, then open http://localhost:8000.
- **Deploy on Vercel:** import the GitHub repo, set **Root Directory** to `marauder-mini-v3-3000mah/site` and Framework to **Other**, and leave the build command empty. With the CLI, run `vercel deploy --prod` from this folder.

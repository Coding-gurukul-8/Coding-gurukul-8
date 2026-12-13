# Install on your GitHub profile

1. Create a **public** repo named exactly `Coding-gurukul-8` (it already exists and is empty).
2. Copy `README.md` and the `assets/` folder into its root (`tools/`, `REPO_AUDIT.md` and this file are optional — leave them out).
3. ```bash
   git clone https://github.com/Coding-gurukul-8/Coding-gurukul-8.git
   cd Coding-gurukul-8
   # copy README.md and assets/ here
   git add README.md assets && git commit -m "Add space-themed profile README" && git push
   ```
4. Open https://github.com/Coding-gurukul-8 and hard-refresh.

Regenerate assets: `pip install pillow numpy`, then `python tools/gen_rocket.py`, `python tools/gen_svgs.py` and `python tools/gen_v2.py`, then `python tools/gen_v3.py` and `python tools/gen_v5_svg.py` (run inside `tools/`).

## Making a project banner clickable
Edit `links.json` and put the real URL in `repo` (and/or `demo`) for a project, then:
```bash
python tools/build_readme.py      # rebuilds README.md from README.template.md
python tools/gen_v3.py banners    # redraws the banners; a linked project gets an "OPEN REPOSITORY" button
```
Leave a value empty and that banner stays unlinked. Only `crop` is linked now, because it is the only project with a public repository.

Regenerating the character needs: pip install pillow numpy scipy

# Repository audit — Coding-gurukul-8 (13 Dec 2026)

Method: the GitHub REST API was rate-limited from the build environment, so the six public repositories were read from github.com, cloned, and checked with `git shortlog`, READMEs and directory listings. Stars/topics/homepage fields: none of the six has topics or a homepage set; star counts were not collected.

| Repo | Classification | Evidence | Treatment in README |
|---|---|---|---|
| crop-disease-detection | **Collaborative project** | 23 commits: 12 yours, 9 Kumar Gaurav, 2 Sadhana Bag. README lists 4 team members. Dirs: ml/, backend/ (FastAPI, Alembic, tests), frontend/, docs/. Latest commits: baseline CNN training pipeline, TensorBoard callbacks, saved baseline model. Stack as documented in README: TensorFlow/Keras, FastAPI, PostgreSQL, React/TypeScript. | Featured (Mission 04), linked, no accuracy claims |
| crop-disease-detection-prototype | **Prototype** of the above | 3 commits, all 12 Dec 2026, "Prompt 111"; Vite+React+TS template frontend only | Listed under More Experiments; not counted separately |
| Online_VLMS | **Fork** (jeetshaw04/Online-Movie-Order) | 44 commits, all by jeetshaw04; none by you | Listed as fork; stated plainly that no own contribution exists |
| PKG_Demo | **Early experiment** | 2 commits (Jul 2025), README + index.html | Listed |
| Priyanshu_Gupta_ | **Empty** | "This repository is empty"; description from 2023 | Listed as empty, not featured |
| Coding-gurukul-8 | Profile repo (empty until you push this) | — | — |

## Featured projects with NO public repository
Stationery World, DineLuxe/RestaurantOS, IPL Victory Predictor and Edukul do not exist on the public profile, so none can be verified or linked. They appear in the README as `DEVELOPER-SUPPLIED` (details from you), with no repo or demo URLs. **Edukul** is shown as `PLANNED` because your own notes describe it as a plan, not a built product. When you publish a repo, add its link to the matching card.

## Security finding — act on this
`crop-disease-detection/kaggle.json` is committed in a **public** repository (added in commit `f24d39f`) and contains a Kaggle username and API key. Revoke it at Kaggle → Settings → API → "Expire Token", create a new token, then remove the file (`git rm --cached kaggle.json`, add it to `.gitignore`). Deleting it in a new commit is not enough, because it remains in history. The repo also tracks `IMAGE_Processing.zip` and `crop-disease-detection.zip`.

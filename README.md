# Purpix BrickLab

Turn a photo of a house into a buildable brick model, with a parts list you can order and price.

> Auburn University · COMP 4710 Senior Design · Team #16
> An Dinh · Christos Argyropoulos · Carlos Oceguera · Sponsor: Leal "Al" Smith, Purpix Media LLC

---

## What it does

The website makes a **2D mosaic** from any photo today: a flat picture made of small square bricks, with a parts
list and a step-by-step build guide.

The **3D brick model** works from the command line: one front photo of a house becomes a 3D model, then a brick
model on a base plate, with a parts list matched to store part numbers and prices. Connecting it to the website is
the next step (see [Project status](#project-status)).

## How it works

![Pipeline: house photo, cut out, 3D model, brick grid, pick bricks, parts list](docs/diagrams/fig1.svg)

1. **Cut out the house.** Background removal (rembg with the u2net model) erases everything except the building.
2. **Make a 3D model.** From that one photo we find the walls, roof and chimney and build a 3D model (.glb).
3. **Turn it into a brick grid.** The model is scaled to 16, 20 or 24 studs wide and cut into cells one stud wide
   and one plate tall. Walls are kept 2 studs thick and hollow inside, the way a real brick house is built.
4. **Pick the fewest bricks.** An optimizer (OR-Tools CP-SAT) fills each layer with the fewest bricks from a fixed
   20-shape catalog, staggering joints so the walls hold together. Bricks come in white, black and red, on one
   green base plate.
5. **Parts list and price.** Every part is matched to its store ID, so the list can be ordered part by part and
   priced.

## Project status

| Part | Status |
|:--|:--|
| Sign-in, 2D mosaic studio, parts list, build guide, My Builds | ✅ Works on the website |
| Photo → 3D model (`one_photo/`) | ✅ Works from the command line |
| 3D model → bricks, parts list, prices (`mesh_voxel/`, `brick_optimizer/`) | ✅ Works from the command line |
| Website upload → 3D brick model | ⬜ Not connected yet: `/create-3d` calls `/api/jobs/3d`, which doesn't exist |
| Printable build instructions for the 3D model | ⬜ Not started |

**Targets:** whole run in **≤ 300 seconds**; under **300 pieces** with a small, fixed brick palette.

## Quick start

### 1. Install the tools

| Tool | Version | Needed for | Install |
|---|---|---|---|
| Git | any | everything | <https://git-scm.com> |
| uv | any | the Python pipeline | `brew install uv` or `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| Docker Desktop | current | the website + ML service together | <https://www.docker.com/products/docker-desktop/> |
| Node.js | 20.9 or newer | the website on its own | <https://nodejs.org> |
| make | any | the shortcuts below (built into macOS and Linux) | — |

uv downloads Python 3.11 for you, so you don't need to install Python yourself.

### 2. Get the sign-in keys

Sign-in uses Clerk. The account belongs to the sponsor, **Purpix Media**: ask the sponsor to add you to the Clerk
dashboard, then copy the keys from its **API Keys** page. Nothing else needs an account.

| File | Used by | Make it from | Keys |
|---|---|---|---|
| `.env.local` (repo root) | `docker compose up` | `.env.example` | `CLERK_SECRET_KEY` |
| `frontend/.env.local` | `npm run dev` | `frontend/.env.example` | `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`, `CLERK_SECRET_KEY` |

```bash
cp .env.example .env.local
cp frontend/.env.example frontend/.env.local
```

Both `.env.local` files are gitignored. Never commit them or paste the secret key anywhere else. The publishable key
is public and is already in `compose.yaml`.

### 3. Run it

**The brick pipeline (no Docker, no keys):**

```bash
make setup                                                  # Python 3.11 + libraries in ml/.venv, a few minutes
make test                                                   # pipeline tests
make photo PHOTO=ml/samples/drawn_house.jpg                 # photo → 3D model → bricks
make viewer                                                 # brick viewer on http://localhost:8765
```

The first `make photo` downloads the background-removal model (176 MB). Photos must face the front of the house
straight on, level, with both side walls in frame; a corner view such as
`ml/test/test_files/house-exterior-8717154.jpg` stops with "Could not find both side walls".

**The website and ML service (Docker):**

```bash
make up          # same as: docker compose up --build
```

Then open <http://localhost:3000>. The first build takes 10–20 minutes because it bakes the depth model (~100 MB)
into the image; later builds reuse it. `make down` stops everything.

| Service | Port | What it is |
|---|---|---|
| frontend | 3000 | the website |
| fastapi | 8000 | Python ML service (<http://localhost:8000/health> shows `{"ok": true}`) |
| worker | — | background jobs (Celery) |
| postgres | 5432 | job records |
| redis | 6379 | job queue |

**The website on its own (fast, for pages and styling):**

```bash
cd frontend && npm install && npm run dev
```

Anything that calls the ML service (mosaic generation, the depth view) needs the Docker setup, or at least the
fastapi container on port 8000.

BrickLab is not deployed anywhere; it runs on your machine.

## Tools in this repository

Everything needed to develop and check the pipeline is here. Run `make help` for the list.

| Tool | Command | What it does |
|---|---|---|
| Photo → bricks | `make photo PHOTO=house.jpg [STUDS=16]` | `ml/scripts/photo_to_bricks.py`: cut-out, 3D model, bricks, parts list and order total in one go. Writes to `ml/tmp/<photo name>/`. |
| Model → bricks | `make bricks GLB=model.glb [STUDS=16]` | `ml/scripts/glb_to_bricks.py`: any house `.glb` to bricks. Writes `occupancy.npz`, `bricks.npz`, `bricks.glb`, `bom.json`, `report.json`. Use `--up z` for models saved with Z up. |
| Brick viewer | `make viewer` | `ml/tools/viewer/`: open <http://localhost:8765>, pick a sample or drop a `.glb`, choose the size and see the original model, the brick grid and the brick model side by side, with a layer slider and the parts list with store IDs and prices. Needs internet for Three.js. Restart it after changing pipeline code. |
| Sample models | — | `ml/samples/`: four test house models with credits in [`ATTRIBUTION.md`](ml/samples/ATTRIBUTION.md). |
| Test photos | — | `ml/samples/drawn_house.jpg`: a simple drawn front view that runs end to end. `ml/test/test_files/house-exterior-8717154.jpg`: a corner view the pipeline rejects. |
| Tests | `make test` | pytest for `one_photo`, `mesh_voxel`, `brick_optimizer` and the older `brickification`. |
| Diagrams | `make diagrams` | `docs/diagrams/make.py` draws the Developer's Manual figures as SVG; `render.sh` turns them into PNG with Chrome. |
| Prices | — | Store IDs and prices are typed into `ml/src/ptb_ml/brick_optimizer/store_parts.py`. How to refresh them: [`docs/BRICK_CATALOG.md`](docs/BRICK_CATALOG.md#updating-prices-and-stock). |

Without make, every shortcut is one line in the [`Makefile`](Makefile); for example `make bricks` runs
`PYTHONPATH=ml/src ml/.venv/bin/python ml/scripts/glb_to_bricks.py model.glb --studs 16 --hollow 2 --catalog optimized-20`.
Always pass `--studs`: the script's default of 32 gives far more than 300 pieces.

## Repository layout

```
bricklab/
├── Makefile                     shortcuts: setup, test, viewer, bricks, photo, diagrams, up, down
├── compose.yaml                 frontend + fastapi + worker + postgres + redis
├── .env.example                 copy to .env.local for Docker
├── frontend/                    Next.js 16 · React 19 · Tailwind · Three.js
│   ├── app/
│   │   ├── page.tsx               landing
│   │   ├── create/                2D Mosaic Studio
│   │   ├── build/[id]/            mosaic result: parts list, build guide
│   │   ├── my-builds/             saved builds
│   │   ├── create-3d/             3D upload page (not connected yet)
│   │   ├── model/[jobId]/         3D model viewer (not connected yet)
│   │   ├── gallery/ pricing/ faq/ information pages
│   │   └── api/                   proxy routes: the browser never calls FastAPI directly
│   ├── components/                GlbViewer · MosaicViewer3D · Navbar · ui/
│   ├── lib/                       mosaic.ts (palette) · depth.ts · api.ts · builds.ts
│   ├── middleware.ts              Clerk sign-in gate
│   └── .env.example               copy to .env.local for npm run dev
│
├── ml/                          Python · FastAPI · Celery
│   ├── app.py                     HTTP endpoints
│   ├── tasks.py                   Celery background jobs
│   ├── mosaic_engine.py           mosaic palette · dithering · depth-aware colors
│   ├── db.py · storage.py · auth.py
│   ├── scripts/                   photo_to_bricks.py · glb_to_bricks.py
│   ├── tools/viewer/              local brick viewer
│   ├── samples/                   test house models + credits
│   ├── test/                      pytest suite and test photo
│   └── src/ptb_ml/
│       ├── one_photo/             photo → 3D house model (.glb)
│       ├── mesh_voxel/            3D model → stud/plate brick grid
│       ├── brick_optimizer/       brick grid → fewest bricks, parts list, prices
│       ├── instructions/          writes the brick model as .glb (reused)
│       ├── brickification/        ◐ older greedy brick placer, kept for comparison
│       ├── voxelization/          ◐ older grid fitting, settings reused
│       └── preprocess/ sfm/ sfm_qc/ priors/ shape_completion/ pipeline/
│                                  💤 previous team's multi-photo path, not used
│
└── docs/
    ├── diagrams/                  source for the manual's figures
    ├── BRICK_CATALOG.md           the 20 shapes, colors, store IDs, prices
    ├── DECISIONS.md               technical decisions and why
    ├── THIRD_PARTY.md             licenses: read before adding a library or model
    └── PREVIOUS_TEAM.md           what we inherited from the previous team
```

◐ partly reused · 💤 dormant: the previous team's photogrammetry path, kept as a possible future "walk around your
house" feature. `priors/` needs DSINE, which is licensed for non-commercial use only and must not ship (see
[`docs/THIRD_PARTY.md`](docs/THIRD_PARTY.md)).

## How the parts connect

![Data flow between the website, the ML service and the data stores](docs/diagrams/fig2.svg)

The browser only talks to the Next.js server. Its proxy routes in `frontend/app/api/` forward to FastAPI
(`ml/app.py`), which hands long jobs to the Celery worker through Redis. Job records are in PostgreSQL; photos and
results are in a local folder, or S3 when `S3_BUCKET` is set. The photo-to-brick pipeline is not called by the
worker yet.

## Documentation

| Doc | What's in it |
|---|---|
| Developer's Manual, User's Manual | The full guides, handed to the sponsor with the project. |
| [`docs/BRICK_CATALOG.md`](docs/BRICK_CATALOG.md) | The 20 brick shapes, colors, store IDs, prices and how to update them |
| [`docs/DECISIONS.md`](docs/DECISIONS.md) | Technical decisions and why we made them |
| [`docs/THIRD_PARTY.md`](docs/THIRD_PARTY.md) | Open-source licenses: **read before adding a library or swapping a model** |
| [`docs/PREVIOUS_TEAM.md`](docs/PREVIOUS_TEAM.md) | What we inherited, what works, what's broken |
| [`HANDOFF_NOTES.md`](HANDOFF_NOTES.md) | The previous team's own notes, kept as they wrote them. Their key-sharing steps are out of date: use [Get the sign-in keys](#2-get-the-sign-in-keys) above. |

## Credits

Built on work by the previous senior design team
([`Aleonawork/AIPurpixBrickLab`](https://github.com/Aleonawork/AIPurpixBrickLab)), shared by our sponsor.
Sample house models are by the Sketchfab authors listed in [`ml/samples/ATTRIBUTION.md`](ml/samples/ATTRIBUTION.md).

# codex-pet

Hatch, validate, and package **Codex-compatible** animated pets (8×9 sprite atlas, `pet.json`) from **Cursor**, using the bundled **hatch-pet** skill and Python toolchain.

**简体中文说明** → [doc/README_CN.md](doc/README_CN.md)

---

## Pet gallery

**JonP** (`jonp`) — chibi mascot with shades, grin, teal tee, and a small coffee cup (no cards or cages).

| Preview | Path |
|--------|------|
| QA contact sheet (all rows) | [`runs/hatch-jonp-coffee/qa/contact-sheet.png`](runs/hatch-jonp-coffee/qa/contact-sheet.png) |
| Packaged atlas (WebP) | [`.cursor/pets/jonp/spritesheet.webp`](.cursor/pets/jonp/spritesheet.webp) |
| Final run export (PNG) | [`runs/hatch-jonp-coffee/final/spritesheet.png`](runs/hatch-jonp-coffee/final/spritesheet.png) |

![JonP — QA contact sheet](runs/hatch-jonp-coffee/qa/contact-sheet.png)

<img src=".cursor/pets/jonp/spritesheet.webp" alt="JonP 8×9 spritesheet atlas" width="480" />

---

## Pet registry (list)

1. **JonP** (`jonp`)
   - **Display name:** JonP  
   - **Description:** Chibi JonP: shades, grin, teal tee, holds a small coffee cup—never a card or cage.  
   - **Manifest:** [`.cursor/pets/jonp/pet.json`](.cursor/pets/jonp/pet.json)  
   - **Spritesheet file:** `spritesheet.webp` (see `spritesheetPath` in `pet.json`)  
   - **Hatch run:** [`runs/hatch-jonp-coffee/`](runs/hatch-jonp-coffee/) (`pet_request.json`, prompts, QA, `final/`, …)

Add new pets under `.cursor/pets/<id>/pet.json` and extend this list to keep docs in sync.

---

## Architecture

### Overview

```mermaid
flowchart TB
  subgraph skill [Cursor skill: hatch-pet]
    SKILL[SKILL.md]
    REF[references]
    SCRIPTS[scripts]
  end
  subgraph run [Hatch run]
    REQ[pet_request.json]
    PROMPTS[prompts]
    QA[qa]
    FINAL[final atlas]
  end
  subgraph out [Install targets]
    REPO_PETS[".cursor/pets/"]
    CODEX_HOME["HATCH_PET_HOME / CODEX_HOME / ~/.codex/pets"]
  end
  SKILL --> SCRIPTS
  REF --> SCRIPTS
  SCRIPTS --> run
  run --> FINAL
  FINAL --> REPO_PETS
  FINAL --> CODEX_HOME
```

- **Skill:** [`.cursor/skills/hatch-pet/`](.cursor/skills/hatch-pet/) — workflow in `SKILL.md`; contracts and QA in `references/`.  
- **Run instance:** e.g. [`runs/hatch-jonp-coffee/`](runs/hatch-jonp-coffee/) — created by `prepare_pet_run.py`; fills `prompts/`, `frames/`, `qa/`, `final/`, etc.  
- **Contract:** Pet package = folder named by pet id + `pet.json` + `spritesheet.webp` (see **Data contract** below).  
- **Repo helper:** [`scripts/install_pet_from_run.py`](scripts/install_pet_from_run.py) reads `pet_request.json` and `final/spritesheet.webp`, then calls `package_custom_pet.py`.

### Layout

| Path | Role |
|------|------|
| `.cursor/skills/hatch-pet/` | **hatch-pet** skill: `SKILL.md`, `agents/`, `references/`, `scripts/` |
| `.cursor/skills/hatch-pet/scripts/` | Python pipeline (prepare, record, compose, validate, package, repair, previews) |
| `.cursor/pets/<id>/` | Example install location in this repo (`pet.json` + atlas) |
| `runs/hatch-jonp-coffee/` | Sample full hatch outputs |
| `scripts/install_pet_from_run.py` | Install from `--run-dir` into the configured pets root |

### Scripts (bundled)

| Script | Purpose |
|--------|---------|
| `prepare_pet_run.py` | Scaffold run dir, `pet_request.json`, `imagegen-jobs.json`, row prompts |
| `pet_job_status.py` | Job status for a run |
| `record_imagegen_result.py` | Ingest generated images from **outside** the run dir (`--cursor-agent-output`) |
| `generate_pet_images.py` | Optional API generation (`OPENAI_API_KEY`) |
| `extract_strip_frames.py` | Strip → frames |
| `compose_atlas.py` | Rows → 8×9 atlas |
| `validate_atlas.py` | Size / format checks |
| `finalize_pet_run.py` | Produce `final/spritesheet.webp`, QA contact sheet, validation JSON, preview videos |
| `package_custom_pet.py` | Write `pets/<id>/` + `pet.json` |
| `derive_running_left_from_running_right.py` | Mirror row when appropriate |
| `queue_pet_repairs.py` | Re-queue repairs |
| `make_contact_sheet.py` / `inspect_frames.py` | QA contact sheet / frame inspection |
| `render_animation_videos.py` (+ `.sh`) | Preview videos |

---

## Data contract (summary)

Full spec: [`.cursor/skills/hatch-pet/references/codex-pet-contract.md`](.cursor/skills/hatch-pet/references/codex-pet-contract.md).

- **Atlas:** PNG or WebP, **1536×1872**, **8×9** grid, cell **192×208**, transparent background; unused cells fully transparent.  
- **Package dir:** `…/pets/<pet-name>/` with `pet.json` + `spritesheet.webp`.  
- **`pet.json`:** `id`, `displayName`, `description`, `spritesheetPath`.

---

## Environment

| Variable | Meaning |
|----------|---------|
| `HATCH_PET_HOME` | Preferred root whose `pets/` receives packages; set to `~/.cursor` for Cursor-only pets |
| `CODEX_HOME` | Fallback when `HATCH_PET_HOME` is unset |
| Default | `~/.codex` (Codex CLI style) when neither is set |

---

## Quick start: install from a finished run

From the repo root (defaults to `runs/hatch-jonp-coffee`):

```powershell
python scripts/install_pet_from_run.py
```

Custom run / output:

```powershell
python scripts/install_pet_from_run.py --run-dir "F:\path\to\your\run" --output-dir "F:\path\to\pets\jonp"
```

Requires **Python 3** and **Pillow**:

```powershell
pip install pillow
```

To hatch a new pet from scratch, follow **Default workflow** in [`.cursor/skills/hatch-pet/SKILL.md`](.cursor/skills/hatch-pet/SKILL.md).

---

## License

MIT — see [`LICENSE`](LICENSE).

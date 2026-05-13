---
name: hatch-pet
description: >-
  Create, repair, validate, preview, and package Codex-compatible animated pets and
  spritesheets from character art, screenshots, AI-generated images, or references.
  Use when the user wants to hatch a digital pet, build an 8x9 atlas with transparent
  unused cells, row animation strips, QA contact sheets, preview videos, and pet.json
  packaging. In Cursor, primary visuals come from the agent's image generation; this
  skill uses bundled Python scripts for deterministic spritesheet assembly and
  ingestion via record_imagegen_result.py --cursor-agent-output.
---

# Hatch Pet (Cursor)

## Overview

Create a Codex-compatible animated pet from a concept, one or more reference images, or both. This skill owns pet-specific prompt planning, animation rows, frame extraction, atlas geometry, QA, previews, and packaging.

**Visual generation in Cursor**: Use Cursor's agent image-generation capability when the pet needs rendered art. Follow each job's prompt file (`prompts/`). Save each resulting image **outside** the pet run folder, then ingest with `record_imagegen_result.py --cursor-agent-output` (see below). Do not fabricate sprites with local Pillow drawing, SVG, HTML/CSS canvas, etc., as a substitute for proper generation.

User-facing inputs are optional. Infer pet name from concept or filenames when missing; infer description from references when missing. If no reference images exist, generate the base from text first, then use that base as the canonical reference for every animation row.

## Paths and directories

This skill is installed **inside this repository** at `.cursor/skills/hatch-pet/` (project scope, not the global `~/.cursor/skills/` tree).

**Skill dir** (bundled scripts)—set explicitly from the workspace root:

- Windows PowerShell: `$SKILL_DIR = Join-Path $PWD '.cursor\\skills\\hatch-pet'`
- bash/zsh (run from repo root): `SKILL_DIR="$(pwd)/.cursor/skills/hatch-pet"`

Use `SKILL_DIR` below as shorthand for that absolute path.

**Staging area** for raw generated sprites (recommended; keeps them outside `run/` so ingestion is valid)—also project-local:

- Repo-relative: `.cursor/hatch-pet-staging/` (under the same workspace root)
- Alternatively any absolute path **outside** the `--output-dir` run folder is valid.

Create `.cursor/hatch-pet-staging/` once if you use it.

**Packaged pets** after finalization:

- Default: `%USERPROFILE%\.codex\pets\<pet-id>` (Windows) or `~/.codex/pets/<pet-id>` (Codex CLI layout).
- Override with **`HATCH_PET_HOME`** pointing at the directory whose **`pets/`** subfolder receives packages (`HATCH_PET_HOME`, then **`CODEX_HOME`**, then **`~/.codex`** — see scripts). For Cursor’s `~/.cursor/pets` only, set **`HATCH_PET_HOME`** to **`%USERPROFILE%\.cursor`**. To keep pets inside this repo, point **`HATCH_PET_HOME`** at the workspace root or at **`<repo>/.cursor`** and ensure **`pets/`** exists there if needed.

## Generation delegation (Cursor)

1. Read the prompt for the active job (`imagegen-jobs.json` lists `prompt_file` and grounding `input_images`).
2. Produce the sprite strip or base asset with Cursor image generation matching that prompt exactly: terse, sprite-specific, digital-pet oriented. Do **not** add unrelated polish, hero art, photographic treatment, or product-style illustration wrappers.
3. Save the PNG (or WebP/JPEG if that is what the toolchain produced) **under the staging directory** or any path **outside** `run-dir`.
4. Ingest:

```bash
python "$SKILL_DIR/scripts/record_imagegen_result.py" \
  --run-dir /absolute/path/to/run \
  --job-id <job-id> \
  --source /absolute/path/to/generated.png \
  --cursor-agent-output
```

Hard boundary (unchanged intent from upstream): do not synthesize missing row strips in code when generation is unavailable—stop and explain the blocker instead.

Expect up to 10 generation jobs per full pet (1 base + 9 rows). **`running-left`** may be mirrored from **`running-right`** only after **`running-right`** is approved visually; see the mirror script below.

## Digital pet house style

Default art should match the Codex app's built-in digital pets: pixel-art-adjacent mascots, compact chibi proportions, chunky silhouettes, thick dark 1–2 px outlines, stepped/pixel edges, limited palettes, flat cel shading, simple faces, tiny limbs.

Do NOT default to glossy illustration, painterly rendering, anime key art, 3D, soft gradients, high-detail AA, realistic fur/textures.

## Transparency and effects

Same rules as the upstream curated skill: sprites end in transparent **192×208** cells. Prefer silhouette and pose; allowed effects must touch the pet, stay in-slot, opaque, pixel-hard. Forbidden: speed lines, floating sparkles detached from the pet, shadows on the floor, glows, blur, motion smears, text, grids, checkerboard faux transparency, messy chroma-key colors in the sprite, slot-crossing poses.

State nuances:

- **`idle`**: subtle only—no waving, running, jumps, emotions, props.
- **`waving`**: paw articulation only; no wave arcs or sparks.
- **`jumping`**: body position only; no shadows or dust.
- **`failed`**: attached tears/smoke/stars ok if rules above hold.
- **`review`**: focus via pose/eyes; no extra magnifiers or UI clutter unless part of identity.
- **`running-right`** / **`running-left`**: locomotion silhouette only—no trails.
- **`running`**: busy “working” loop—NOT literal sprinting gait.

(See [`references/animation-rows.md`](references/animation-rows.md) and QA rubric for full atlas contract.)

## Visible progress checklist

Before work starts, outline:

1. Getting `<name>` ready.
2. Imagining `<name>`'s main look.
3. Picturing `<name>`'s poses.
4. Hatching `<name>`.

Replace `<name>` with the chosen pet name or `your pet`.

## Default workflow

### 1) Prepare run

**PowerShell (Windows)**

```powershell
$SKILL_DIR = Join-Path $PWD ".cursor\\skills\\hatch-pet"
python "$SKILL_DIR\\scripts\\prepare_pet_run.py" `
  --pet-name "<Name>" `
  --description "<one sentence>" `
  --reference "F:\\path\\to\\reference.png" `
  --output-dir "F:\\path\\to\\run" `
  --pet-notes "<stable identity notes>" `
  --style-notes "<style cues>" `
  --force
```

**bash**

```bash
SKILL_DIR="$(pwd)/.cursor/skills/hatch-pet"
python "$SKILL_DIR/scripts/prepare_pet_run.py" \
  --pet-name "<Name>" \
  --description "<one sentence>" \
  --reference /absolute/path/to/reference.png \
  --output-dir /absolute/path/to/run \
  --pet-notes "<stable pet description>" \
  --style-notes "<style notes>" \
  --force
```

Arguments are optional except constraints you need (`--reference` repeatable). Text-only hatch: pass `--pet-notes` only.

### 2) Job queue

```bash
python "$SKILL_DIR/scripts/pet_job_status.py" --run-dir /absolute/path/to/run
```

### 3) Generate and record jobs in order

Complete **`base`** first. For each PNG save **outside** the run folder, record with **`--cursor-agent-output`**.

Row jobs must attach grounding images listed in **`imagegen-jobs.json`** (canonical base + layout guides + decoded base). Layout guides live under **`references/layout-guides/`**: use for spacing **only**; output must **not** show guide artifacts.

Finish **`running-right`** before **`running-left`**. If identity is symmetric enough, derive left from right:

```bash
python "$SKILL_DIR/scripts/derive_running_left_from_running_right.py" \
  --run-dir /absolute/path/to/run \
  --confirm-appropriate-mirror \
  --decision-note "<why flipping preserves identity>"
```

Otherwise generate **`running-left`** like any other row (with **`decoded/running-right.png`** attached as gait reference).

### 4) Finalize

When every job shows complete:

```bash
python "$SKILL_DIR/scripts/finalize_pet_run.py" --run-dir /absolute/path/to/run
```

Artifacts include **`final/spritesheet.webp`**, **`qa/contact-sheet.png`**, **`qa/videos/`**, validation JSON—review visually before handing off.

## Subagent rows (Cursor)

After **`base`** is recorded and **`references/canonical-base.png`** exists, row-strip visuals may be delegated to **child agents / Task tool**, unless the user opts out—same choreography as upstream: parent owns manifest and `record_imagegen_result.py`; subagents only return **saved file paths outside the run folder** plus a short QA sentence.

Template handoff excerpt:

```text
Generate the `<row-id>` row for this hatch-pet run.

Run dir: <absolute run dir>
Prompt file: <absolute prompt file>
Input images: (paths and roles from imagegen-jobs.json)

Follow transparency and artifact rules strictly. Produce one strip via Cursor image
generation only; save to the staging folder; do not ingest or edit manifests.

Return:
selected_source=<absolute path to saved png>
qa_note=<one sentence>
```

Parent then runs **`record_imagegen_result.py --cursor-agent-output`**.

## Repair

```bash
python "$SKILL_DIR/scripts/queue_pet_repairs.py" --run-dir /absolute/path/to/run
```

Regenerate reopened rows minimally; re-ingest each with **`--cursor-agent-output`**.

## Secondary fallback (`generate_pet_images.py`)

When Cursor image generation is impossible and the user accepts API-based generation, document why, then optionally:

```bash
python "$SKILL_DIR/scripts/generate_pet_images.py" \
  --run-dir /absolute/path/to/run \
  --model gpt-image-2 \
  --states all
```

Requires **`OPENAI_API_KEY`**.

## Rules (Cursor)

- Prefer Cursor image generation for all row/base art; ingest only through **`record_imagegen_result.py`** (with **`--cursor-agent-output`** for agent-created files outside the run).
- With `--cursor-agent-output`, chosen source files must remain **outside** the run directory (`run/`, including `decoded/`, `tmp/`, etc.).
- Do not hand-edit **`imagegen-jobs.json`** to fake completion.
- Base job may be prompt-only only when allowed; grounded rows **must** list real **`input_images`** on disk inside the run.
- Keep chroma key from **`pet_request.json`**—do not hardcode greenscreen.
- Treat identity drift across rows as a merge blocker even when JSON validation passes.

## Acceptance criteria

- Atlas **1536×1872**, **8×9** grid, **192×208** transparent cells where unused are empty.
- **`qa/review.json`** passes; contact sheet sanity-checked unless explicitly skipped.

For contract details see [`references/codex-pet-contract.md`](references/codex-pet-contract.md). This **pet-ai** repo can re-install from `runs/hatch-jonp-coffee` via [`scripts/install_pet_from_run.py`](../../../scripts/install_pet_from_run.py) at the workspace root.


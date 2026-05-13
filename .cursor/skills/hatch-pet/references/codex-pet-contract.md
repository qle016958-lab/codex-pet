# Codex Pet Contract

## Sprite Atlas

- Format: PNG or WebP.
- Dimensions: `1536x1872`.
- Grid: 8 columns x 9 rows.
- Cell: `192x208`.
- Background: transparent.
- Unused cells: fully transparent.

The webview animation uses CSS background positions from the fixed row and column counts. Do not add labels, gutters, borders, grid lines, shadows outside the cell, or extra frames.

## Local Custom Pet Package

Place files under:

```text
${HATCH_PET_HOME:-${CODEX_HOME:-$HOME/.codex}}/pets/<pet-name>/
├── pet.json
└── spritesheet.webp
```

(With neither `HATCH_PET_HOME` nor `CODEX_HOME`, Codex CLI defaults to `$HOME/.codex/pets/`. For Cursor-only pets under `~/.cursor/pets`, set `HATCH_PET_HOME` to your `~/.cursor` directory.)

Manifest shape:

```json
{
  "id": "pet-name",
  "displayName": "Pet Name",
  "description": "One short sentence.",
  "spritesheetPath": "spritesheet.webp"
}
```

The app loads custom pets from the folder name under that `pets/` root (this repo’s tooling defaults to `~/.codex/pets`; override with `HATCH_PET_HOME` or `CODEX_HOME` as above).

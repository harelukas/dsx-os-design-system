# DSX OS practice design system

Tokens and documentation for a small design system built in Figma: an operations console for GPU clusters, with an overview page, metric cards, a nodes table and a sidebar.

This is a personal practice project. It is not an official NVIDIA design system and does not describe any shipped NVIDIA interface.

## Files

| File | What it is |
|---|---|
| `tokens.json` | All design tokens in the W3C Design Tokens format: 55 primitives, 19 semantic colors in light and dark, 19 dimension tokens, and 5 typography tokens. |
| `DESIGN.md` | Documentation for people and AI agents: token layers, naming, colors with contrast figures, typography, layout, components and rules. |
| `figma-export/` | The raw read-only export from the Figma file that the two files above are generated from. |
| `scripts/` | The two generators. |

## Source of truth

The Figma file "DSX OS Design System" is the source of truth. `tokens.json` is generated from its variables, and `DESIGN.md` is generated from `tokens.json` plus the component export. Do not edit either by hand; change Figma, export again, and regenerate.

## Regenerate

Requires Python 3.

```
python3 scripts/build_tokens.py figma-export tokens.json 2026-12-14
python3 scripts/build_design_md.py tokens.json figma-export/components.json DESIGN.md
```

The last argument of `build_tokens.py` is the export date. Leave it out to use today's date.

`build_tokens.py` stops with an error if a primitive holds an alias, a semantic token holds a raw value, or a text style has an unbound field. `build_design_md.py` stops if any permitted text and background pair falls below 4.5:1.

## Notes

- Semantic tokens are stored as aliases to primitives, for example `{primitives.color.neutral.100}`.
- Line heights are absolute pixel values, as in Figma.
- Modes are stored as separate trees: `semantic.light`, `semantic.dark`, `dimension.default`.

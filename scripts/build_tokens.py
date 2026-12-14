"""Build tokens.json (W3C Design Tokens format) from the Figma variable export."""
import datetime
import json
import sys
from pathlib import Path

HUE_ORDER = ["neutral", "green", "red", "yellow", "blue"]


def set_path(tree, parts, token):
    node = tree
    for p in parts[:-1]:
        node = node.setdefault(p, {})
    if parts[-1] in node:
        raise SystemExit(f"duplicate token path: {'/'.join(parts)}")
    node[parts[-1]] = token


def ref(collection, mode, name):
    """DTCG alias string for a variable in a collection."""
    parts = name.split("/")
    prefix = [collection] if mode is None else [collection, mode]
    return "{" + ".".join(prefix + parts) + "}"


def token_type(name, figma_type):
    if figma_type == "COLOR":
        return "color"
    if name.startswith("font/weight/"):
        return "fontWeight"
    if name.startswith("font/family/"):
        return "fontFamily"
    if figma_type == "FLOAT":
        return "dimension"
    return "string"


def token_value(ttype, raw):
    if ttype == "dimension":
        return {"value": raw, "unit": "px"}
    return raw


def main(export_dir, out_path, export_date=None):
    export_date = export_date or datetime.date.today().isoformat()
    export_dir = Path(export_dir)
    variables = json.loads((export_dir / "variables.json").read_text())
    styles = json.loads((export_dir / "styles.json").read_text())
    by_name = {c["collection"]: c for c in variables}
    for needed in ("primitives", "semantic", "dimension"):
        if needed not in by_name:
            raise SystemExit(f"missing collection: {needed}")

    out = {
        "$description": (
            "Design tokens for the DSX OS practice design system. A personal practice project, "
            "not an official NVIDIA artifact. Generated from Figma variables; do not edit by hand. "
            "Line heights are absolute pixel values, as in Figma."
        ),
        "$extensions": {
            "dsx.source": {
                "tool": "Figma variables",
                "file": "DSX OS Design System",
                "exported": export_date,
                "modes": {c["collection"]: c["modes"] for c in variables},
            }
        },
    }

    # primitives: one mode, raw values, sorted into scale order
    prim = by_name["primitives"]

    def prim_key(row):
        _, hue, step = row[0].split("/")
        return (HUE_ORDER.index(hue) if hue in HUE_ORDER else len(HUE_ORDER), int(step))

    tree = {}
    for name, ftype, _scopes, desc, vals in sorted(prim["rows"], key=prim_key):
        if isinstance(vals[0], str) and vals[0].startswith("@"):
            raise SystemExit(f"primitive holds an alias: {name}")
        ttype = token_type(name, ftype)
        tok = {"$type": ttype, "$value": token_value(ttype, vals[0])}
        if desc:
            tok["$description"] = desc
        set_path(tree, name.split("/"), tok)
    out["primitives"] = tree

    # semantic: one tree per mode, aliases to primitives
    sem = by_name["semantic"]
    out["semantic"] = {}
    for i, mode in enumerate(sem["modes"]):
        tree = {}
        for name, ftype, scopes, desc, vals in sem["rows"]:
            v = vals[i]
            if not (isinstance(v, str) and v.startswith("@primitives:")):
                raise SystemExit(f"semantic value is not a primitive alias: {name} ({mode})")
            tok = {"$type": token_type(name, ftype), "$value": ref("primitives", None, v.split(":", 1)[1])}
            if desc:
                tok["$description"] = desc
            if scopes:
                tok["$extensions"] = {"com.figma": {"scopes": scopes.split(",")}}
            set_path(tree, name.split("/"), tok)
        out["semantic"][mode] = tree

    # dimension: one tree per mode, raw values
    dim = by_name["dimension"]
    out["dimension"] = {}
    for i, mode in enumerate(dim["modes"]):
        tree = {}
        for name, ftype, scopes, desc, vals in dim["rows"]:
            ttype = token_type(name, ftype)
            tok = {"$type": ttype, "$value": token_value(ttype, vals[i])}
            if desc:
                tok["$description"] = desc
            if scopes:
                tok["$extensions"] = {"com.figma": {"scopes": scopes.split(",")}}
            set_path(tree, name.split("/"), tok)
        out["dimension"][mode] = tree

    # typography: composite tokens from the text styles, referencing dimension tokens
    dim_mode = dim["modes"][0]
    dim_names = {r[0] for r in dim["rows"]}
    tree = {}
    for s in styles:
        for field, var in s["vars"].items():
            if var not in dim_names:
                raise SystemExit(f"text style {s['name']}: {field} is not bound to a dimension variable")
        tok = {
            "$type": "typography",
            "$value": {
                "fontFamily": ref("dimension", dim_mode, s["vars"]["family"]),
                "fontWeight": ref("dimension", dim_mode, s["vars"]["weight"]),
                "fontSize": ref("dimension", dim_mode, s["vars"]["size"]),
                "lineHeight": ref("dimension", dim_mode, s["vars"]["lineHeight"]),
            },
        }
        if s["description"]:
            tok["$description"] = s["description"]
        set_path(tree, s["name"].split("/"), tok)
    out["typography"] = tree

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main(*sys.argv[1:4])

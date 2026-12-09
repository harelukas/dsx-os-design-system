"""Build DESIGN.md from tokens.json plus the component export."""
import json
import sys
from pathlib import Path

STEPS = ["50", "100", "200", "300", "400", "500", "600", "700", "800", "900", "950"]


def is_token(node):
    return isinstance(node, dict) and "$value" in node


def flatten(tree, prefix=()):
    """Yield (path tuple, token) for every token in a tree, in file order."""
    for key, node in tree.items():
        if key.startswith("$"):
            continue
        if is_token(node):
            yield prefix + (key,), node
        elif isinstance(node, dict):
            yield from flatten(node, prefix + (key,))


def lookup(root, dotted):
    node = root
    for part in dotted.split("."):
        node = node[part]
    return node


def resolve(root, value):
    """Follow {a.b.c} aliases until a raw value is reached."""
    seen = 0
    while isinstance(value, str) and value.startswith("{") and value.endswith("}"):
        value = lookup(root, value[1:-1])["$value"]
        seen += 1
        if seen > 10:
            raise SystemExit("alias loop")
    return value


def alias_name(value):
    """'{primitives.color.neutral.100}' -> 'neutral/100'."""
    parts = value[1:-1].split(".")
    return "/".join(parts[2:])


def px(v):
    return f"{v['value']:g}{v['unit']}" if isinstance(v, dict) else str(v)


def luminance(hex_color):
    h = hex_color.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def yq(s):
    return json.dumps(s, ensure_ascii=False)


def main(tokens_path, components_path, out_path):
    root = json.loads(Path(tokens_path).read_text())
    components = json.loads(Path(components_path).read_text())
    source = root["$extensions"]["dsx.source"]
    sem_modes = source["modes"]["semantic"]
    dim_mode = source["modes"]["dimension"][0]
    light, dark = sem_modes[0], sem_modes[1]

    sem = {m: {"/".join(p): t for p, t in flatten(root["semantic"][m])} for m in sem_modes}
    dim = {"/".join(p): t for p, t in flatten(root["dimension"][dim_mode])}
    typo = {"/".join(p): t for p, t in flatten(root["typography"])}
    sem_names = list(sem[light].keys())
    hexes = {m: {n: resolve(root, t["$value"]) for n, t in sem[m].items()} for m in sem_modes}

    # text contrast, same pairing rule as the audit
    def last(n):
        return n.split("/")[-1]

    def prefix(n):
        return "/".join(n.split("/")[:-1])

    pairs = []
    for f in sem_names:
        if not last(f).startswith("color"):
            continue
        disabled = "disabled" in last(f)
        for b in sem_names:
            if not last(b).startswith("background"):
                continue
            if prefix(b) == prefix(f):
                ok = disabled == ("disabled" in last(b))
            else:
                ok = prefix(b).startswith("layer/") and not prefix(f).startswith(("interaction/", "border"))
            if ok:
                for m in sem_modes:
                    pairs.append((contrast(hexes[m][f], hexes[m][b]), f, b, m, disabled))
    live = sorted(p for p in pairs if not p[4])
    lowest = live[0]
    if lowest[0] < 4.5:
        raise SystemExit(f"text contrast below 4.5: {lowest}")

    L = []
    w = L.append

    # ---------- front matter ----------
    w("---")
    w('version: "alpha"')
    w('name: "DSX OS practice design system"')
    w("description: " + yq(
        "Tokens, text styles and components for an AI infrastructure operations console. "
        "A personal practice project, not an official NVIDIA artifact."))
    w("colors:")
    for n in sem_names:
        w(f"  {n.replace('/', '-')}: {yq(hexes[light][n])}")
    w("typography:")
    for n, t in typo.items():
        v = t["$value"]
        w(f"  {n.replace('/', '-')}:")
        w(f"    fontFamily: {yq(resolve(root, v['fontFamily']))}")
        w(f"    fontSize: {yq(px(resolve(root, v['fontSize'])))}")
        w(f"    fontWeight: {resolve(root, v['fontWeight']):g}")
        w(f"    lineHeight: {yq(px(resolve(root, v['lineHeight'])))}")
    w("rounded:")
    for n, t in dim.items():
        if n.startswith("radius/"):
            w(f"  {yq(n.split('/')[1])}: {yq(px(t['$value']))}")
    w("spacing:")
    for n, t in dim.items():
        if n.startswith("space/"):
            w(f"  {yq(n.split('/')[1])}: {yq(px(t['$value']))}")
    w("---")
    w("")

    # ---------- overview ----------
    n_prim = sum(1 for _ in flatten(root["primitives"]))
    w("# DSX OS practice design system")
    w("")
    w("## Overview")
    w("")
    w("A small design system for an operations console that manages GPU clusters: an overview page with "
      "metric cards, a nodes table and a sidebar. It is a personal practice project modeled on that kind of "
      "product. It is not an official NVIDIA design system and does not describe any shipped NVIDIA interface.")
    w("")
    w("The front matter above holds the light theme values. The tables below give both themes.")
    w("")
    w("**Source of truth.** The Figma file \"" + source["file"] + "\" holds the variables, text styles and "
      "components. `tokens.json` is generated from the Figma variables, and this file is generated from "
      f"`tokens.json`. Neither is edited by hand. Last export: {source['exported']}.")
    w("")
    w("**Token layers.**")
    w("")
    w("| Layer | Count | Modes | Holds | Used by |")
    w("|---|---|---|---|---|")
    w(f"| `primitives` | {n_prim} | `{source['modes']['primitives'][0]}` | Raw color values | Only by `semantic`. Hidden from design pickers |")
    w(f"| `semantic` | {len(sem_names)} | `{light}`, `{dark}` | Aliases to primitives, named by role | Components and screens |")
    w(f"| `dimension` | {len(dim)} | `{dim_mode}` | Spacing, radius and type values | Components, screens and text styles |")
    w("")
    w("**Naming.** Lowercase, kebab-case, slash-separated. Semantic colors read role, then variant, then "
      "property: `text/muted/color`, `layer/container/background`. A name ending in `color` is a foreground "
      "(text or icon). A name ending in `background` is a surface fill. States are a suffix on the property: "
      "`background-hover`, `background-active`, `color-disabled`. In CSS the slashes become dashes.")
    w("")

    # ---------- colors ----------
    w("## Colors")
    w("")
    w("Use semantic tokens only. Never reference a primitive from a component or a screen.")
    w("")
    w(f"| Token | {light.capitalize()} | {dark.capitalize()} | Use |")
    w("|---|---|---|---|")
    for n in sem_names:
        tl, td = sem[light][n], sem[dark][n]
        w(f"| `{n}` | `{alias_name(tl['$value'])}` `{hexes[light][n]}` | `{alias_name(td['$value'])}` `{hexes[dark][n]}` | "
          f"{tl.get('$description', '').rstrip('.')} |")
    w("")
    w("**Pairs.** A `color` token is meant to sit on the `background` token of the same group: "
      "`interaction/emphasis/color` on `interaction/emphasis/background`, `support/success/color` on "
      "`support/success/background`. Text and status colors may also sit on any `layer/` background.")
    w("")
    w(f"**Contrast.** Every permitted text and background pair reaches at least 4.5:1 in both themes "
      f"({len(live)} pair and theme combinations checked). The lowest is {lowest[0]:.2f}:1, "
      f"`{lowest[1]}` on `{lowest[2]}` in the {lowest[3]} theme. Disabled pairs are exempt and sit at "
      f"{min(p[0] for p in pairs if p[4]):.2f}:1 or higher.")
    w("")
    w("**States.** Each hover, active and selected background resolves to a different primitive from its "
      "resting state, from both page surfaces and from every other state, in both themes.")
    w("")
    w("**Primitive scales.** Listed for reference. Red, yellow and blue follow the lightness steps of the "
      "green scale, so the same step carries similar visual weight in every hue.")
    w("")
    w("| Hue | " + " | ".join(STEPS) + " |")
    w("|---|" + "---|" * len(STEPS))
    for hue, scale in root["primitives"]["color"].items():
        w(f"| {hue} | " + " | ".join(f"`{scale[s]['$value']}`" if s in scale else "" for s in STEPS) + " |")
    w("")

    # ---------- typography ----------
    w("## Typography")
    w("")
    fam = resolve(root, next(iter(typo.values()))["$value"]["fontFamily"])
    w(f"One typeface, {fam}, in two weights. Apply a text style to every text layer. Do not set family, "
      "size, weight or line height by hand.")
    w("")
    w("| Style | Size / line height | Weight | Use |")
    w("|---|---|---|---|")
    for n, t in typo.items():
        v = t["$value"]
        w(f"| `{n}` | {px(resolve(root, v['fontSize']))} / {px(resolve(root, v['lineHeight']))} | "
          f"{resolve(root, v['fontWeight']):g} | {t.get('$description', '').rstrip('.')} |")
    w("")
    w("Styles are named role, then size. Each field of a style is bound to a `dimension` variable "
      "(`font/family/*`, `font/weight/*`, `font/size/*`, `font/line-height/*`), so a change to a variable "
      "updates every style that uses it.")
    w("")

    # ---------- layout ----------
    w("## Layout")
    w("")
    w("All padding and gaps come from the spacing scale. A value that is not on the scale is a sign that a "
      "token is missing; add the token, do not type the number.")
    w("")
    w("| Token | Value | Use |")
    w("|---|---|---|")
    for n, t in dim.items():
        if n.startswith("space/"):
            w(f"| `{n}` | {px(t['$value'])} | {t.get('$description', '').rstrip('.')} |")
    w("")
    w("Page structure used by the overview screen, at 1440 by 900:")
    w("")
    w("- Sidebar: 240px wide, `layer/container/background`, a 1px `border/default/color` line on its right edge, "
      "padding `space/md`, gap `space/xs` between nav items.")
    w("- Main area: fills the remaining width, on `layer/canvas/background`, padding `space/xl`, gap `space/lg` "
      "between the page header, the metrics row and the table.")
    w("- Metrics row: cards share the width equally with a `space/md` gap.")
    w("- Table: fills the width; its five columns share it equally.")
    w("")
    w(f"The `dimension` collection has one mode, `{dim_mode}`. Sizes are named by scale step, not by pixel "
      "value, so a denser mode can be added later without renaming anything.")
    w("")

    # ---------- elevation ----------
    w("## Elevation & Depth")
    w("")
    w("There are no shadows and no elevation tokens. Depth is shown with two surface colors and a border: "
      "containers use `layer/container/background` on a page of `layer/canvas/background`, outlined with a 1px "
      "`border/default/color`. If a floating surface such as a menu or dialog is added, define an elevation "
      "token first.")
    w("")

    # ---------- shapes ----------
    w("## Shapes")
    w("")
    w("| Token | Value | Use |")
    w("|---|---|---|")
    for n, t in dim.items():
        if n.startswith("radius/"):
            w(f"| `{n}` | {px(t['$value'])} | {t.get('$description', '').rstrip('.')} |")
    w("")
    w("Borders are 1px. Table rows use a bottom border only.")
    w("")

    # ---------- components ----------
    w("## Components")
    w("")
    w("Build screens from instances of these components. Do not detach an instance, and do not override its "
      "colors or type. If a component cannot do what a screen needs, change the component.")
    w("")
    by_name = {c["name"]: c for c in components}
    sem_set = set(sem_names)

    def nested_sem(c, seen=None):
        seen = seen or set()
        acc = set()
        for u in c["uses"]:
            if u in by_name and u not in seen:
                seen.add(u)
                acc |= set(by_name[u]["tokens"]) & sem_set
                acc |= nested_sem(by_name[u], seen)
        return acc

    kinds = {"VARIANT": "variant", "TEXT": "text", "BOOLEAN": "boolean", "SLOT": "slot"}
    for c in components:
        w(f"### {c['name']}")
        w("")
        w(c["description"])
        w("")
        w("| Property | Type | Values | Default |")
        w("|---|---|---|---|")
        for p in c["props"]:
            values = ", ".join(f"`{o}`" for o in p["options"]) if p["options"] else ("true, false" if p["type"] == "BOOLEAN" else "any content" if p["type"] == "SLOT" else "any text")
            default = "" if p["default"] is None else ("true" if p["default"] is True else "false" if p["default"] is False else f"`{p['default']}`")
            w(f"| `{p['name']}` | {kinds.get(p['type'], p['type'].lower())} | {values} | {default} |")
        w("")
        if c["uses"]:
            w("Built from: " + ", ".join(f"`{u}`" for u in c["uses"]) + ".")
            w("")
        if c["textStyles"]:
            w("Text styles: " + ", ".join(f"`{s}`" for s in c["textStyles"]) + ".")
            w("")
        own = sorted((set(c["tokens"]) & sem_set) - nested_sem(c))
        if own:
            w("Color tokens: " + ", ".join(f"`{t}`" for t in own) + ".")
        else:
            w("Color tokens: none of its own. All color comes from the components it is built from.")
        w("")

    # ---------- do and don't ----------
    w("## Do and Don't")
    w("")
    w("Do:")
    w("")
    w("- Bind every fill, stroke and text color to a semantic token.")
    w("- Bind every padding, gap and corner radius to a `dimension` token.")
    w("- Apply a text style to every text layer.")
    w("- Pair a `color` token with the `background` token of its own group.")
    w("- Show status with a text label as well as color. Use `status-badge`.")
    w("- Set the theme once, as a variable mode on the screen frame.")
    w("- Give every token and component a description that says what it is for.")
    w("- Start a table from `table` and add rows in its `rows` slot.")
    w("")
    w("Don't:")
    w("")
    w("- Use a primitive (`color/...`) in a component or screen.")
    w("- Type a raw hex value or a raw number for spacing or radius.")
    w("- Use the brand green of `interaction/emphasis/background` as a text color. It is about 2.4:1 on white. "
      "For green text use `support/success/color`.")
    w("- Rely on color alone for state. A selected nav item changes background, weight and text color together.")
    w("- Detach an instance or override its colors and type.")
    w("- Set a variable mode on individual instances. Set it on their parent frame.")
    w("- Rename a token, property or component without checking where code refers to it.")
    w("")

    Path(out_path).write_text("\n".join(L))
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])

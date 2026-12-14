---
version: "alpha"
name: "DSX OS practice design system"
description: "Tokens, text styles and components for an AI infrastructure operations console. A personal practice project, not an official NVIDIA artifact."
colors:
  layer-canvas-background: "#eff2f6"
  layer-container-background: "#f5f9fc"
  layer-container-background-hover: "#e1e5e8"
  border-default-color: "#ced1d5"
  text-default-color: "#16191b"
  text-muted-color: "#55585b"
  interaction-emphasis-background: "#76b900"
  interaction-emphasis-background-hover: "#95ce39"
  interaction-emphasis-background-active: "#5e9400"
  interaction-emphasis-background-disabled: "#ced1d5"
  interaction-emphasis-color-disabled: "#787b7e"
  interaction-emphasis-color: "#090b0e"
  interaction-selected-background: "#ced1d5"
  status-failed-color: "#702926"
  status-failed-background: "#ffbcb6"
  support-success-color: "#324d00"
  support-success-background: "#b6e078"
  support-warning-color: "#663600"
  support-warning-background: "#e8d059"
typography:
  label-sm:
    fontFamily: "Inter"
    fontSize: "12px"
    fontWeight: 500
    lineHeight: "16px"
  label-md:
    fontFamily: "Inter"
    fontSize: "14px"
    fontWeight: 500
    lineHeight: "20px"
  metric-2xl:
    fontFamily: "Inter"
    fontSize: "32px"
    fontWeight: 400
    lineHeight: "40px"
  body-md:
    fontFamily: "Inter"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: "20px"
  heading-lg:
    fontFamily: "Inter"
    fontSize: "20px"
    fontWeight: 500
    lineHeight: "28px"
rounded:
  "sm": "6px"
  "full": "999px"
spacing:
  "xs": "4px"
  "sm": "8px"
  "md": "16px"
  "lg": "24px"
  "xl": "32px"
  "2xl": "48px"
---

# DSX OS practice design system

## Overview

A small design system for an operations console that manages GPU clusters: an overview page with metric cards, a nodes table and a sidebar. It is a personal practice project modeled on that kind of product. It is not an official NVIDIA design system and does not describe any shipped NVIDIA interface.

The front matter above holds the light theme values. The tables below give both themes.

**Source of truth.** The Figma file "DSX OS Design System" holds the variables, text styles and components. `tokens.json` is generated from the Figma variables, and this file is generated from `tokens.json`. Neither is edited by hand. Last export: 2026-12-14.

**Token layers.**

| Layer | Count | Modes | Holds | Used by |
|---|---|---|---|---|
| `primitives` | 55 | `value` | Raw color values | Only by `semantic`. Hidden from design pickers |
| `semantic` | 19 | `light`, `dark` | Aliases to primitives, named by role | Components and screens |
| `dimension` | 19 | `default` | Spacing, radius and type values | Components, screens and text styles |

**Naming.** Lowercase, kebab-case, slash-separated. Semantic colors read role, then variant, then property: `text/muted/color`, `layer/container/background`. A name ending in `color` is a foreground (text or icon). A name ending in `background` is a surface fill. States are a suffix on the property: `background-hover`, `background-active`, `color-disabled`. In CSS the slashes become dashes.

## Colors

Use semantic tokens only. Never reference a primitive from a component or a screen.

| Token | Light | Dark | Use |
|---|---|---|---|
| `layer/canvas/background` | `neutral/100` `#eff2f6` | `neutral/950` `#090b0e` | Used for the base canvas background behind containers |
| `layer/container/background` | `neutral/50` `#f5f9fc` | `neutral/900` `#16191b` | Used for container backgrounds such as cards and panels |
| `layer/container/background-hover` | `neutral/200` `#e1e5e8` | `neutral/800` `#242729` | Background of a container or table row while the pointer is over it |
| `border/default/color` | `neutral/300` `#ced1d5` | `neutral/700` `#3b3d40` | Used for default borders and outlines |
| `text/default/color` | `neutral/900` `#16191b` | `neutral/50` `#f5f9fc` | Used for primary text content |
| `text/muted/color` | `neutral/600` `#55585b` | `neutral/400` `#a8abae` | Used for secondary and muted text content |
| `interaction/emphasis/background` | `green/500` `#76b900` | `green/500` `#76b900` | Used for the backgrounds of emphasized interactive controls |
| `interaction/emphasis/background-hover` | `green/400` `#95ce39` | `green/400` `#95ce39` | Background of emphasized interactive controls while the pointer is over them |
| `interaction/emphasis/background-active` | `green/600` `#5e9400` | `green/600` `#5e9400` | Background of emphasized interactive controls while they are being pressed |
| `interaction/emphasis/background-disabled` | `neutral/300` `#ced1d5` | `neutral/800` `#242729` | Background of emphasized interactive controls that are disabled |
| `interaction/emphasis/color-disabled` | `neutral/500` `#787b7e` | `neutral/500` `#787b7e` | Label color on top of interaction/emphasis/background-disabled. Low contrast on purpose |
| `interaction/emphasis/color` | `neutral/950` `#090b0e` | `neutral/950` `#090b0e` | Label color on top of interaction/emphasis/background |
| `interaction/selected/background` | `neutral/300` `#ced1d5` | `neutral/700` `#3b3d40` | Background of the currently selected item in navigation or a list |
| `status/failed/color` | `red/800` `#702926` | `red/300` `#ffbcb6` | Used for text and shape indicators that communicate failure |
| `status/failed/background` | `red/300` `#ffbcb6` | `red/900` `#491816` | Background for failed indicators such as badges. Pairs with status/failed/color |
| `support/success/color` | `green/800` `#324d00` | `green/400` `#95ce39` | Used for text and shape indicators that communicate success |
| `support/success/background` | `green/300` `#b6e078` | `green/900` `#203100` | Background for success indicators such as badges. Pairs with support/success/color |
| `support/warning/color` | `yellow/800` `#663600` | `yellow/300` `#e8d059` | Used for text and shape indicators that communicate warning |
| `support/warning/background` | `yellow/300` `#e8d059` | `yellow/900` `#431f00` | Background for warning indicators such as badges. Pairs with support/warning/color |

**Pairs.** A `color` token is meant to sit on the `background` token of the same group: `interaction/emphasis/color` on `interaction/emphasis/background`, `support/success/color` on `support/success/background`. Text and status colors may also sit on any `layer/` background.

**Contrast.** Every permitted text and background pair reaches at least 4.5:1 in both themes (42 pair and theme combinations checked). The lowest is 5.36:1, `interaction/emphasis/color` on `interaction/emphasis/background-active` in the dark theme. Disabled pairs are exempt and sit at 2.78:1 or higher.

**States.** Each hover, active and selected background resolves to a different primitive from its resting state, from both page surfaces and from every other state, in both themes.

**Primitive scales.** Listed for reference. Red, yellow and blue follow the lightness steps of the green scale, so the same step carries similar visual weight in every hue.

| Hue | 50 | 100 | 200 | 300 | 400 | 500 | 600 | 700 | 800 | 900 | 950 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| neutral | `#f5f9fc` | `#eff2f6` | `#e1e5e8` | `#ced1d5` | `#a8abae` | `#787b7e` | `#55585b` | `#3b3d40` | `#242729` | `#16191b` | `#090b0e` |
| green | `#f6fceb` | `#eaf6d5` | `#d3edad` | `#b6e078` | `#95ce39` | `#76b900` | `#5e9400` | `#476f00` | `#324d00` | `#203100` | `#111a00` |
| red | `#fff6f5` | `#ffebe9` | `#ffd6d2` | `#ffbcb6` | `#ff9890` | `#ff6e68` | `#d2504d` | `#a03c39` | `#702926` | `#491816` | `#290b0a` |
| yellow | `#fcf9e8` | `#f7f2cf` | `#efe39f` | `#e8d059` | `#deb400` | `#cb9b00` | `#ac7500` | `#8b5300` | `#663600` | `#431f00` | `#270e00` |
| blue | `#f5f9ff` | `#e8f1ff` | `#d1e2ff` | `#b4d1ff` | `#90baff` | `#6aa2ff` | `#427ee3` | `#315fac` | `#214279` | `#12294f` | `#07152d` |

## Typography

One typeface, Inter, in two weights. Apply a text style to every text layer. Do not set family, size, weight or line height by hand.

| Style | Size / line height | Weight | Use |
|---|---|---|---|
| `label/sm` | 12px / 16px | 500 | Small label for captions, statuses and table metadata |
| `label/md` | 14px / 20px | 500 | Medium label for buttons, tabs and form controls |
| `metric/2xl` | 32px / 40px | 400 | Large number for a single key value, such as the main figure on a metric card |
| `body/md` | 14px / 20px | 400 | Default text for table cells and running content |
| `heading/lg` | 20px / 28px | 500 | Page title |

Styles are named role, then size. Each field of a style is bound to a `dimension` variable (`font/family/*`, `font/weight/*`, `font/size/*`, `font/line-height/*`), so a change to a variable updates every style that uses it.

## Layout

All padding and gaps come from the spacing scale. A value that is not on the scale is a sign that a token is missing; add the token, do not type the number.

| Token | Value | Use |
|---|---|---|
| `space/xs` | 4px | Tightest spacing. Inside small elements such as badges, and between stacked nav items |
| `space/sm` | 8px | Small spacing. Gaps between related items and vertical padding in compact controls |
| `space/md` | 16px | Default spacing. Padding inside cards and controls, and gaps between sibling components |
| `space/lg` | 24px | Large spacing. Gaps between sections of a page |
| `space/xl` | 32px | Extra large spacing. Padding around the main content area of a page |
| `space/2xl` | 48px | Largest spacing. Separation between major, unrelated blocks |

Page structure used by the overview screen, at 1440 by 900:

- Sidebar: 240px wide, `layer/container/background`, a 1px `border/default/color` line on its right edge, padding `space/md`, gap `space/xs` between nav items.
- Main area: fills the remaining width, on `layer/canvas/background`, padding `space/xl`, gap `space/lg` between the page header, the metrics row and the table.
- Metrics row: cards share the width equally with a `space/md` gap.
- Table: fills the width; its five columns share it equally.

The `dimension` collection has one mode, `default`. Sizes are named by scale step, not by pixel value, so a denser mode can be added later without renaming anything.

## Elevation & Depth

There are no shadows and no elevation tokens. Depth is shown with two surface colors and a border: containers use `layer/container/background` on a page of `layer/canvas/background`, outlined with a 1px `border/default/color`. If a floating surface such as a menu or dialog is added, define an elevation token first.

## Shapes

| Token | Value | Use |
|---|---|---|
| `radius/sm` | 6px | Default corner radius for cards, buttons and inputs |
| `radius/full` | 999px | Fully rounded corners, for pills and badges |

Borders are 1px. Table rows use a bottom border only.

## Components

Build screens from instances of these components. Do not detach an instance, and do not override its colors or type. If a component cannot do what a screen needs, change the component.

### metric-card

Shows one key metric with a label, a large value and a status badge. Use in a row of cards at the top of an overview page.

| Property | Type | Values | Default |
|---|---|---|---|
| `label` | text | any text | `GPU utilization` |
| `value` | text | any text | `87%` |
| `status` | variant | `healthy`, `warning`, `failed` | `healthy` |

Built from: `status-badge`.

Text styles: `label/sm`, `metric/2xl`.

Color tokens: `border/default/color`, `layer/container/background`, `text/default/color`, `text/muted/color`.

### button

Primary action button. Use for the single most important action on a page or in a section.

| Property | Type | Values | Default |
|---|---|---|---|
| `label` | text | any text | `Create workload` |
| `icon` | instance_swap | any text | `135:433` |
| `show icon` | boolean | true, false | false |
| `state` | variant | `default`, `hover`, `active`, `disabled` | `default` |

Built from: `icon-plus`.

Text styles: `label/md`.

Color tokens: `interaction/emphasis/background`, `interaction/emphasis/background-active`, `interaction/emphasis/background-disabled`, `interaction/emphasis/background-hover`, `interaction/emphasis/color`, `interaction/emphasis/color-disabled`.

### status-badge

Small pill showing the state of a node, workload or job. Always includes a text label, so status is never shown by color alone.

| Property | Type | Values | Default |
|---|---|---|---|
| `status` | variant | `healthy`, `warning`, `failed` | `healthy` |

Text styles: `label/sm`.

Color tokens: `status/failed/background`, `status/failed/color`, `support/success/background`, `support/success/color`, `support/warning/background`, `support/warning/color`.

### table-row

A single table row. Use it inside the rows slot of table, not on its own.

| Property | Type | Values | Default |
|---|---|---|---|
| `show pool` | boolean | true, false | true |
| `show utilization` | boolean | true, false | true |
| `show gpus` | boolean | true, false | true |
| `resource` | text | any text | `gpu-node-014` |
| `gpus` | text | any text | `6 / 8` |
| `utilization` | text | any text | `87%` |
| `pool` | text | any text | `training-a` |
| `state` | variant | `default`, `hover` | `default` |

Built from: `status-badge`.

Text styles: `body/md`.

Color tokens: `border/default/color`, `layer/container/background`, `layer/container/background-hover`, `text/default/color`.

### table-header

Column headings for table. Already included in table.

| Property | Type | Values | Default |
|---|---|---|---|
| `show pool` | boolean | true, false | true |
| `show utilization` | boolean | true, false | true |
| `show gpus` | boolean | true, false | true |
| `resource` | text | any text | `Node` |
| `status` | text | any text | `Status` |
| `gpus` | text | any text | `GPUs` |
| `utilization` | text | any text | `Utilization` |
| `pool` | text | any text | `Pool` |

Text styles: `label/sm`.

Color tokens: `border/default/color`, `layer/container/background`, `text/muted/color`.

### table

Data table with a header and a rows slot. Start here. Add, remove or reorder rows inside the slot.

| Property | Type | Values | Default |
|---|---|---|---|
| `rows` | slot | any content |  |

Built from: `table-header`, `table-row`.

Color tokens: none of its own. All color comes from the components it is built from.

### nav-item

One entry in the sidebar navigation. Set the text with the label property and mark the current page with the selected state.

| Property | Type | Values | Default |
|---|---|---|---|
| `label` | text | any text | `label` |
| `icon` | instance_swap | any text | `135:425` |
| `state` | variant | `default`, `hover`, `selected` | `default` |

Built from: `icon-overview`.

Text styles: `body/md`, `label/md`.

Color tokens: `interaction/selected/background`, `layer/container/background-hover`, `text/muted/color`.

### icon-overview

Used for the Overview navigation item.

| Property | Type | Values | Default |
|---|---|---|---|

Color tokens: `text/default/color`.

### icon-nodes

Used for the Nodes navigation item.

| Property | Type | Values | Default |
|---|---|---|---|

Color tokens: `text/default/color`.

### icon-workloads

Used for the Workloads navigation item.

| Property | Type | Values | Default |
|---|---|---|---|

Color tokens: `text/default/color`.

### icon-settings

Used for the Settings navigation item.

| Property | Type | Values | Default |
|---|---|---|---|

Color tokens: `text/default/color`.

### icon-plus

Used on the Create workload button.

| Property | Type | Values | Default |
|---|---|---|---|

Color tokens: `text/default/color`.

## Do and Don't

Do:

- Bind every fill, stroke and text color to a semantic token.
- Bind every padding, gap and corner radius to a `dimension` token.
- Apply a text style to every text layer.
- Pair a `color` token with the `background` token of its own group.
- Show status with a text label as well as color. Use `status-badge`.
- Set the theme once, as a variable mode on the screen frame.
- Give every token and component a description that says what it is for.
- Start a table from `table` and add rows in its `rows` slot.

Don't:

- Use a primitive (`color/...`) in a component or screen.
- Type a raw hex value or a raw number for spacing or radius.
- Use the brand green of `interaction/emphasis/background` as a text color. It is about 2.4:1 on white. For green text use `support/success/color`.
- Rely on color alone for state. A selected nav item changes background, weight and text color together.
- Detach an instance or override its colors and type.
- Set a variable mode on individual instances. Set it on their parent frame.
- Rename a token, property or component without checking where code refers to it.

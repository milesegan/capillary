# Perfusion UI style guide

Keep the transfer list easy to scan while rates and progress change. Give controls room to click and use space between groups to show which settings belong together.

Start with [theme.blood](../ui/theme.blood) for spacing, color, typography and value formatting. Look in [widgets.blood](../ui/widgets.blood) for reusable controls. The source defines exact values and behavior. Update this guide alongside changes to shared conventions.

## Spacing and alignment

Sizes are in logical points. A 2× screenshot shows twice as many pixels.

| Token | Points | Where to use it |
| --- | ---: | --- |
| `PANEL_INSET` | 16 | Workspace side margins, inspector column padding and popover edges |
| `DIALOG_INSET` | 22 | Left and right edges of every dialog section, all sides of standalone dialog bodies |
| `SECTION_GAP` | 16 | Between form groups and around dividers, vertical padding in dialog headers and footers |
| `CONTROL_GAP` | 10 | Between controls in a form or toolbar, between table columns |
| `ITEM_GAP` | 8 | Related items such as preset chips, file rows and inspector actions |

Choose by purpose even when two tokens have the same value. Let the parent own the outer inset and use its `gap` for siblings. Avoid adding another inset to the first or last child. A divider in a column gets the column gap on each side.

- **Workspace** — Align the filter bar, table header, inspector header and footer. Keep the title bar clear of the macOS window controls and the transfer status rail flush to the window edge.
- **Dialogs** — Align the title, body labels and footer to the same left edge. Align the last field and trailing action to the same right edge. Let long lists scroll inside the body so actions stay reachable.
- **Popovers** — Let `pop_shell` supply the outer padding. Align headings with the content below them, including any inner menu row padding. Recheck edge placement when changing the menu height or width.

## Typography

| Role | Size | Weight and treatment |
| --- | ---: | --- |
| Window, dialog and empty-state titles | 16 | Semibold |
| Transfer names | 13 | Regular when idle, medium when active, semibold when selected |
| Body, fields and controls | 13 | Regular for content, medium for labels and secondary buttons, semibold for primary buttons |
| Supporting text, metadata and column headers | 11 | Regular for details, medium for headers. Reserve uppercase for short labels |

Use `font` for text and `font_mono` for technical strings such as hashes. Use `font_tnum` for aligned numeric values. It handles a macOS measurement issue with tabular digits. Keep numeric columns right-aligned and give the name column the flexible width.

Reuse `amount`, `ratio_text`, `rate_short` and `rate_full`. The table uses short rates and an em dash for zero. The bandwidth summary uses full units and shows zero explicitly.

## Color and state

Pass tokens through `rgb` or `rgba`. The font helpers take tokens directly. `Palette.Display` maps dark RGB values to light equivalents. When adding a color, check for an existing value and define its light appearance in the same change. Equal RGB values share a mapping.

| Tokens | Purpose |
| --- | --- |
| `BG`, `PANEL`, `STRIP` | Window background, panels and toolbar bands |
| `SURFACE`, `SURFACE_HOVER`, `TRACK` | Controls, hovered controls and unfilled tracks |
| `HAIRLINE`, `BORDER`, `BORDER_STRONG` | Row separators, section boundaries and prominent outlines |
| `INK1`, `INK2`, `INK3`, `INK4` | Primary text, secondary text, supporting labels and faint details, in descending emphasis |
| `ROW_ALT`, `ROW_ACTIVE`, `ROW_HOVER`, `ROW_SEL` | Alternating rows, activity, hover and selection. Selection stays visible on hover |
| `ROSE` | Primary action, download rate and progress, removal actions |
| `GREEN` | Upload rate, seeding and ratio |
| `BLUE` | Peer counts and informational details |
| `AMBER` | Stalls, errors and warnings |

Use the matching `*_SOFT` background for tinted badges. Primary buttons pair `ROSE_INK` with `ROSE`, `ROSE_HOVER` and `ROSE_PRESS`. Include a label, icon or other visible cue when color conveys state.

## Controls and interaction

- Give `button_box` explicit idle, hover and pressed backgrounds. Omitted colors can inherit the window’s startup theme after a theme change. Use `panel_button_style()` for flat controls on `PANEL`.
- Reuse `button` (28 high, radius 7), `pill_btn` (radius 6), `input_style` (default height 30, radius 6), `toggle_pill`, `rule` and `vrule`. Use one prominent primary action per group.
- Follow [modals.blood](../ui/modals.blood) for dialogs (radius 12) and [popovers.blood](../ui/popovers.blood) for menus (radius 10). Keep keyboard actions scoped to the open dialog. Focus the main input on entry and keep clicks from reaching the list underneath.
- Preserve [transfer row](../ui/workspace.blood) heights of 42 standard and 28 compact. Keep the play/pause target mounted at 32 wide by the full row height. Limit its hover highlight to the centered 22 × 22 face. Verify that clicking elsewhere selects the row and right-click opens the menu near the pointer.
- Keep fixed widths and gaps in sync between header and rows using `table_columns`. Check the `list` fixture at 900 × 600 with both optional columns enabled. Compact rows drop file counts before sacrificing the name.
- Follow [inspector.blood](../ui/inspector.blood) for adaptive panel height. Derive chart widths from the column width and both insets. Keep transfer rows visible above the expanded inspector on small windows.

## Checking a change

Run the checks in [AGENTS.md](../AGENTS.md). Build a fresh binary and render the affected [showcase views](../dev/showcase.blood) offscreen. For example, to review bandwidth controls and the surrounding workspace, run these commands from the repository root.

```sh
blood build -o /tmp/perfusion-preview
/tmp/perfusion-preview --screenshot /tmp/bandwidth.png bw 900 600
/tmp/perfusion-preview --screenshot /tmp/workspace.png default 1180 740
/tmp/perfusion-preview --screenshot /tmp/light.png light 1180 740
```

Check both themes and densities, especially long names, clipped labels, column alignment and scrollable content. Use `system-light` to check standard rows and folder controls with a light palette over dark window defaults. Other fixtures start in compact mode. The `light` view shows the main workspace. Use the app’s Appearance settings to check standard density and light versions of other views. For interaction changes, exercise keyboard focus, hover, selection and edge placement in headless UI tests.

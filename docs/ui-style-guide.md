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
| `ITEM_GAP` | 8 | Related items such as preset groups, file rows and inspector actions |

Choose by purpose even when two tokens have the same value. Let the parent own the outer inset and use its `gap` for siblings. Avoid adding another inset to the first or last child. A divider in a column gets the column gap on each side.

- **Workspace** — Align the filter bar, table header, inspector header and footer. Keep the title bar clear of the macOS window controls and the transfer status rail flush to the window edge.
- **Dialogs** — Align the title, body labels and footer to the same left edge. Align the last field and trailing action to the same right edge. Let long lists scroll inside the body so actions stay reachable.
- **Popovers** — Let `pop_shell` supply the outer padding. Use `PANEL_INSET` for forms and the tighter `MENU_PAD` for menus. Align headings with the content below them, including any inner menu row padding. Recheck edge placement when changing the menu height or width.

## Typography

| Role | Size | Weight and treatment |
| --- | ---: | --- |
| Window, dialog and empty-state titles | 16 | Semibold |
| Transfer names | 13 | Regular when idle, medium when active, semibold when selected |
| Body, fields and controls | 13 | Regular for content, medium for labels and secondary buttons, semibold for primary buttons |
| Supporting text, metadata and column headers | 11 | Regular for details, medium for headers. Use uppercase only for table column headers |

Use `font` for text and `font_mono` for technical strings such as hashes. Use `font_tnum` for aligned numeric values. It handles a macOS measurement issue with tabular digits. Keep numeric columns right-aligned and give the name column the flexible width.

Reuse `amount`, `ratio_text`, `rate_short` and `rate_full`. Sizes in GiB keep about three significant digits. The table uses short rates and an em dash for zero. The bandwidth summary uses full units and shows zero explicitly.

## Color and state

Pass tokens through `rgb` or `rgba`. The font helpers take tokens directly. `Palette.Display` maps dark RGB values to light equivalents. When adding a color, check for an existing value and define its light appearance in the same change. Equal RGB values share a mapping.

| Tokens | Purpose |
| --- | --- |
| `BG`, `PANEL`, `STRIP` | Window background, panels and toolbar bands |
| `SURFACE`, `SURFACE_HOVER`, `TRACK` | Controls, hovered controls and unfilled tracks |
| `HAIRLINE`, `BORDER`, `BORDER_STRONG` | Row separators, section boundaries and prominent outlines |
| `INK1`, `INK2`, `INK3`, `INK4` | Primary text, secondary text, supporting labels and faint details, in descending emphasis |
| `ROW_ALT`, `ROW_HOVER`, `ROW_SEL` | Alternating rows, hover and selection. Selection stays visible on hover |
| `SEG_BG`, `SEG_SEL` | Segmented control container and its selected segment |
| `TRACK_SEL` | Unfilled progress track on a selected row |
| `ROSE` | Brand, primary action, download rate and progress, removal in menus and confirmations |
| `GREEN` | Upload rate and seeding progress |
| `BLUE` | Selection, switched-on controls and update notices |
| `AMBER` | Stalls, errors and warnings |

Keep each color to its purpose. Row state belongs in the status dot, progress bar and badge. The edge rail marks selection only. Show percentages, ratios and peer counts in ink colors. Keep Remove buttons neutral until the confirmation dialog.

Use the matching `*_SOFT` background for tinted badges. Primary buttons pair `ROSE_INK` with `ROSE`, `ROSE_HOVER` and `ROSE_PRESS`. Include a label, icon or other visible cue when color conveys state.

## Segmented controls

Use `segmented_control` in [widgets.blood](../ui/widgets.blood) for a short list of mutually exclusive choices. Use a toggle for an independent on/off setting, a button for an action and a menu for a long or dynamic list. Keep the scheduled cap as a toggle.

- Pass a stable key, item count, `SegmentStyle` and a callback returning a `Segment` for each index. Derive `selected` from app state. Map the index to the real action, especially when display order differs from filter IDs.
- The shared widget owns the rounded container, 2 pt inset and gaps, hover feedback, click targets and selection accessibility states. Use the default 30 pt height for settings. Inspector tabs and transfer filters use 28 pt. Filters can supply a separate count and warning state.
- Use content-sized segments for tabs and filters. For bandwidth presets use `fill: true` for equal widths and dividers. Pair `ROSE_SOFT` with `ROSE` for download and `GREEN_SOFT` with `GREEN` for upload. Only zero means Unlimited. Leave all presets unselected when the user has set a custom rate.
- Show Normal, High and Skip as 26 pt segments in Review Files and in editable file rows when the window is at least 1060 pt wide. Narrow inspectors use a single cycling button to preserve filename space. Keep at least one nonempty file selected.
- Check `bw`, `bw-light` and `appearance` alongside the workspace at 900 × 600. Keep labels on one line and make the entire segment clickable.

## Controls and interaction

- Match the inspector button to actual panel visibility. If no transfer is selected, one click should select the first visible transfer and open the inspector.
- Keep toolbar actions out of native window dragging. Reserve the brand and unused title bar space for dragging.
- Keep controls steady when their state changes. Reserve enough width for both Expand and Collapse, keep segment label weights constant and place the clear button inside the search field. Return focus to search after clearing.
- Give `button_box` explicit idle, hover and pressed backgrounds. Omitted colors can inherit the window’s startup theme after a theme change. Use `panel_button_style()` for flat controls on `PANEL`.
- Use SF Symbols through `icon` or `icon_btn` for new controls. Give icon-only buttons a label so screen readers can name them. Names come from text, not from `describe`.
- Pass `empty: true` to `input_style` while a field shows its placeholder, so it does not look like entered text.
- Show menu actions only when the selected transfers can use them. Name the result, such as Start Seeding or Stop Seeding.
- Reuse `button` (28 high, radius 7), `pill_btn` (radius 6), `input_style` (default height 30, radius 6), `toggle_pill`, `rule` and `vrule`. Use one prominent primary action per group.
- Follow [modals.blood](../ui/modals.blood) for dialogs (radius 12) and [popovers.blood](../ui/popovers.blood) for menus (radius 10). Keep keyboard actions scoped to the open dialog. Focus the main input on entry and keep clicks from reaching the list underneath.
- Preserve [transfer row](../ui/workspace.blood) heights of 42 standard and 28 compact. Keep the play/pause target mounted at 32 wide by the full row height. Limit its hover highlight to the centered 22 × 22 face. Verify that clicking elsewhere selects the row and right-click opens the menu near the pointer.
- Keep fixed widths and gaps in sync between header and rows using `table_columns`. Check the `list` fixture at 900 × 600 with both optional columns enabled. Compact rows drop file counts before sacrificing the name.
- Follow [inspector.blood](../ui/inspector.blood) for adaptive panel height. Derive chart widths from the column width and both insets, and chart heights from the panel height. Draw each chart series in its own canvas, because a canvas drops triangles beyond 128. `CHART_SAMPLES` keeps a series within that limit. Plot upload history while seeding and download history otherwise. Keep transfer rows visible above the expanded inspector on small windows.

## Motion

Use the two non-bouncing presets in [theme.blood](../ui/theme.blood), both drawn from Blood’s `ui.motion.SWIFT`. Use `QUICK_MOTION` (150 ms) for fades and `STANDARD_MOTION` (200 ms) for changes in position or size. Use the same timing in both directions. Pass the preset to `v.spring` or `motion_transition` and keep duration literals out of components. Keep click targets, text and live readings responsive. Render the first frame at the current value.

| Element | Motion |
| --- | --- |
| Segments and switches | Move only the selection background or thumb. Scope shared tags to the control so repeated file rows stay independent. |
| Inspector | Reveal or hide the inspector inside a clipped container. Match the expansion and collapse timing to the reveal. Derive panel and chart heights together. |
| Progress and ratio | Use `v.spring_size()` with an explicit standard transition on stable, fixed-width fills, including at zero and full. Key inspector progress by transfer. Update numeric labels immediately. |
| Popovers and dialogs | Use `overlay_opacity` from the persistent root to fade from 45% to full opacity. Starting at zero prevents immediate keyboard focus and hit testing. Dismiss immediately. |
| Toasts | Use `fade_enter` and `fade_exit` with `QUICK_MOTION` on the toast wrapper. The fading copy must have no active hit target. |

Respect macOS Reduce Motion through `Palette.motion()`. When disabled, use final values and skip shared transitions, springs and fades. Avoid stacking a style transition on a property already driven by `v.spring`. Exercise intermediate and settled frames with explicit ticks in [motion_test.blood](../ui/motion_test.blood).

## Checking a change

Run the checks in [AGENTS.md](../AGENTS.md). Build a fresh binary and render the affected [showcase views](../dev/showcase.blood) offscreen. For example, to review bandwidth controls and the surrounding workspace, run these commands from the repository root.

```sh
blood build -o /tmp/perfusion-preview
/tmp/perfusion-preview --screenshot /tmp/bandwidth.png bw 900 600
/tmp/perfusion-preview --screenshot /tmp/workspace.png default 1180 740
/tmp/perfusion-preview --screenshot /tmp/light.png light 1180 740
```

Check both themes and densities, especially long names, clipped labels, column alignment and scrollable content. Use `system-light` to check standard rows and folder controls with a light palette over dark window defaults. Other fixtures start in compact mode. The `light` view shows the main workspace. Use the app’s Appearance settings for other theme and density combinations. For interaction changes, exercise keyboard focus, hover, selection and edge placement in headless UI tests.

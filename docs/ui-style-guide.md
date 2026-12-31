# Capillary UI style guide

Keep the transfer list easy to scan while rates and progress change.

Tokens and formatting live in [theme.blood](../ui/theme.blood), shared controls in [widgets.blood](../ui/widgets.blood). They define exact values, so this guide only says when to use what. Name any size or color used more than once, and update this guide when a shared convention changes.

## Localization

- Use the active `s.words` catalog for controls, accessibility text, menus and messages. Add required fields to [Strings](../locales/strings.blood) and supply them in every [language catalog](../locales/). Keep fields required and construct each catalog in full.
- For text with arguments, add a required function field to [Messages](../locales/messages.blood) and expose it as a method such as `s.words.file_count(n)`. Translate the whole message, including plural forms, in each language’s `*_messages()` constructor. Keep worker events typed and format their messages in the UI using the active language.
- Use typed state for transfer details and errors. Keep control IDs, actions, paths, user content and protocol values independent of the display language. Search and the inspector share `status_text`.
- Use the first supported macOS language at launch and fall back to English. When adding a language, extend the language enum, system tag matching, label and message selectors, and screenshot coverage together.
- Review all languages at both window sizes in light and dark mode. English captures have no prefix. The others use `de-`, `fr-`, `es-`, `zh-` and `ja-`.

## Spacing

| Token | Use |
| --- | --- |
| `PANEL_INSET` | Workspace side margins, inspector columns, popover edges |
| `DIALOG_INSET` | Sides of every dialog section, all sides of standalone dialog bodies |
| `SECTION_GAP` | Between form groups, around dividers, above and below dialog headers and footers |
| `FORM_GAP` | Between rows on dense settings pages |
| `CONTROL_GAP` | Between controls, between table columns |
| `ITEM_GAP` | Between related items, such as file rows or inspector actions, and the side padding of menu and file rows |
| `ICON_GAP`, `TEXT_GAP` | Between an icon and its label, between a title and its subtitle |

- Choose by purpose, even when two tokens are equal. The parent owns the inset and the `gap`, so don't add insets to its first or last child.
- Workspace: align the filter bar, table header, and inspector header and footer. Keep the title bar clear of the window controls and the status rail flush to the window edge.
- Dialogs: align the title, labels and footer on the left, and the last field and trailing action on the right. Scroll long lists inside the body so actions stay reachable, at `DIALOG_LIST_H` for a full-height body. Dialogs that are mostly text are `DIALOG_TEXT_W` wide. Inset a list of padded rows by that much less, so row text lines up with the title.
- Popovers: `pop_shell` supplies the padding, `PANEL_INSET` for forms and `MENU_PAD` for menus. Align headings with the text of the rows below. Recheck edge placement after changing a menu's size.

## Corners and shadows

| Token | Use |
| --- | --- |
| `RADIUS_BADGE` | Badges, column headers, small text buttons |
| `RADIUS_INNER` | Anything nested in a rounded container: segments, menu rows, file rows |
| `RADIUS_CONTROL` | Buttons, fields, dropdowns, segmented control containers |
| `RADIUS_POPOVER` | Popovers, menus, toasts |
| `RADIUS_DIALOG` | Dialogs, empty-state card |

Bars and switch tracks are capsules, dots and thumbs are circles. Build floating surfaces with `floating_style` and `SHADOW_TOAST`, `SHADOW_POPOVER` or `SHADOW_DIALOG`.

## Typography

| Role | Size | Weight |
| --- | ---: | --- |
| Window, dialog and empty-state titles | 16 | Semibold |
| Panel headings, selection count, primary buttons | 13 | Semibold |
| Live rates | 13 | Semibold, except medium for upload in the table and regular in the selection summary |
| Active percentages, ratios and ETAs | 13 | Medium |
| Form labels (`form_label`), project names in About, secondary buttons | 13 | Medium |
| Transfer names | 13 | Regular when idle, medium when active, semibold when selected |
| Body text, fields, toasts | 13 | Regular |
| Metadata and column headers | 11 | Regular for details, medium for headers. Only table column headers are uppercase |

- Use `font` for text, `font_mono` for hashes and other technical strings, and `font_tnum` for aligned numbers. Don't set tabular digits directly.
- Right-align numeric columns and give the name column the flexible width.
- Format values with `amount`, `ratio_text`, `rate_short` (table, em dash for zero) and `rate_full` (everywhere else, explicit zero).

## Icons

| Token | Use |
| --- | --- |
| `ICON_SMALL` | Chevrons on dropdowns and folders |
| `ICON_TEXT` | Beside 13 pt text, menu checkmarks, and buttons shorter than `CONTROL_H`, such as row play/pause |
| `ICON_BUTTON` | Icon-only buttons at `CONTROL_H`, and the brand mark in the title bar |

- Use SF Symbols through `icon` or `icon_btn` instead of text glyphs. `icon_btn` picks the size itself.
- The size is the box around the symbol, which draws a little smaller. Compare the drawn symbol with the text beside it, not the numbers.
- The empty-state brand mark is the one exception.

## Color

Pass tokens through `rgb` or `rgba`. The font helpers take them directly. Every new color needs a light value in `Palette.Display`. The map is keyed by dark value, so tokens with equal dark values share a light one.

| Tokens | Use |
| --- | --- |
| `BG`, `PANEL`, `STRIP` | Window, panels, toolbar bands |
| `SURFACE`, `SURFACE_HOVER`, `TRACK` | Controls, hovered controls, unfilled tracks |
| `HAIRLINE`, `BORDER`, `BORDER_STRONG` | Row separators, section boundaries, prominent outlines |
| `INK1` to `INK4` | Primary text, secondary text, supporting labels, faint details |
| `ROW_ALT`, `ROW_HOVER`, `ROW_SEL`, `TRACK_SEL` | Table rows, and the progress track on a selected row. Selection stays visible on hover |
| `SEG_BG`, `SEG_SEL` | Segmented control container and selected segment |
| `ROSE` | Brand, download rate and progress, removal in menus |
| `ROSE_FILL`, `ROSE_HOVER`, `ROSE_PRESS` | Primary buttons and the Remove confirmation, with `ROSE_INK` text |
| `GREEN` | Upload rate, seeding |
| `BLUE` | Selection, switched-on controls, update notices |
| `AMBER` | Stalls, errors and warnings, not settings such as a bandwidth cap |
| `*_SOFT` | Background of a badge or selection tinted with that color |

- Take a transfer's color from `state_color` for its progress bar, chart and inspector rate, so the row and inspector agree. A zero rate outside the table uses `INK2`. The status dot also goes quiet when no data moves.
- Show row state only in the dot, the progress bar, and the badge or status line. An unselected title brightens only while data moves, so an error never outranks a working transfer. The edge rail marks selection. Percentages, ratios and peer counts stay in ink colors.
- Keep Remove buttons neutral until the confirmation dialog.
- Give a toast an `AMBER` dot for a problem and a neutral one for a confirmation. Report confirmations through `notify`.
- Back up color with a label, icon or other cue.
- Give text at least 4.5:1 contrast in both themes. That includes hovered, pressed and focused backgrounds, so take pressed ones from `pressed_under`. A test in `theme.blood` checks the pairs in use, so add new ones to it. Disabled labels and `INK4` details are exempt.

## Controls

- Reuse `primary_btn`, `pill_btn`, `icon_btn`, `dropdown_btn`, `segmented_control`, `toggle_pill`, `input_style`, `form_label`, `rule` and `vrule`. Everything is `CONTROL_H` high except file priorities. Use one primary action per group. Label secondary buttons in `INK1`, or `INK2` when they only dismiss or change the view, such as Cancel, Clear and Expand.
- Take available actions from `abilities`, and seeding from `seed_command`. Menus omit actions that don't apply. Everywhere else, disable them with `enabled: false`, including buttons that are busy.
- Use one name per action: Add Magnet…, Open Torrent…, Resume, Pause, Start Seeding, Stop Seeding, Move to Front of Queue, Move to Back of Queue, Verify Files, Reveal in Finder, Move Files…, Remove…. Where space is tight, use Open…, Queue ↑, Verify, Reveal and Move…. End a name with … when it opens a dialog. Use title case for buttons and menus, sentence case for settings and descriptions.
- Keep controls steady as state changes. Reserve width for both Expand and Collapse, keep segment label weights constant, and keep the clear button inside the search field. Return focus to search after clearing.
- Screen readers name a control from its text, not from `describe`. Give icon-only buttons a label, and pass `toggle_pill` the label drawn beside it. Use `describe` for state, such as a selected menu row. A row's value replaces the text that names it, so include the name. A field's placeholder is also its name, so write "Magnet link", not an example.
- Column headers brighten their label on hover, with no background. A pressed or focused one gets a background that extends `HEADER_PAD` past the column, so the label stays aligned with its values.
- Give `button_box` explicit idle, hover and pressed backgrounds, or it can keep the startup theme's colors. Use `panel_button_style` for flat controls on `PANEL`.
- Pass `empty: true` to `input_style` while a field shows its placeholder.
- Keep toolbar actions out of window dragging. Only the brand and empty title bar space drag.

### Segmented controls

Use one for a short list of exclusive choices, a toggle for on/off (including the scheduled cap), a button for an action and a menu for a long or dynamic list.

- Derive `selected` from app state, and map each index to its real action, since display order can differ from filter IDs.
- Size segments to their content for tabs and filters. Use `fill: true` for bandwidth presets, with rose for download and green for upload. Only zero means Unlimited, and a custom rate selects no preset.
- Show Normal, High and Skip in Review Files, and in editable file rows from `WIDE_W`. Narrower inspectors use one cycling button. Keep at least one nonempty file selected.
- Keep labels on one line and the whole segment clickable.

## Screens

- **Table** ([workspace.blood](../ui/workspace.blood)): take fixed column widths and gaps from `table_columns` in both header and rows. Compact rows drop file counts before shortening the name. Give each column one meaning in every state: Progress is always the downloaded share, and Ratio has its own column.
- **Play/pause target**: keep it mounted and the full row height, with hover only on the smaller centered face. Clicking elsewhere selects the row, and right-click opens the menu at the pointer.
- **Inspector** ([inspector.blood](../ui/inspector.blood)): its toolbar button reflects whether the panel is actually visible. With nothing selected, one click selects the first visible transfer and opens it. Keep transfer rows visible above the expanded panel on small windows.
- **Charts**: derive width from the column and insets, and height from the panel. Show upload history while seeding, and download and upload together for unfinished transfers. Those two use separate scales, so label each with its peak. Record both once a second. Draw each series in its own canvas within `CHART_SAMPLES`.
- **Progress bars** use `PROGRESS_H` in the inspector and quit dialog. The table keeps its slimmer track.
- **Appearance** uses selectable previews for theme choices. Use the actual palettes and row density, show both palettes for System, and keep the whole preview and caption clickable.
- **Dialogs and menus** ([modals.blood](../ui/modals.blood), [popovers.blood](../ui/popovers.blood)): scope keyboard actions to the open dialog, focus the main input on entry and block clicks to the list underneath.

## Motion

Use `QUICK_MOTION` for fades and `STANDARD_MOTION` for position and size, with the same timing both ways. Pass them to `v.spring` or `motion_transition`, but never drive one property with both. Render the first frame at the current value. Never delay click targets, text or live readings.

| Element | Motion |
| --- | --- |
| Segments and switches | Move only the selection background or thumb. Scope shared tags to the control so repeated file rows stay independent |
| Inspector | Reveal inside a clipped container. Expand and collapse with the same timing, deriving panel and chart heights together |
| Progress | `v.spring_size()` with an explicit standard transition on fixed-width fills that stay mounted at zero and full. Key inspector progress by transfer. Numbers update immediately |
| Popovers and dialogs | Fade in with `overlay_opacity` from the persistent root. Dismiss immediately |
| Quitting | Keep the window responsive. After 400 ms, fade in the quit dialog. Use a rose segment that eases at both ends of the track. With Reduce Motion, omit the fade and bar. |
| Toasts | `fade_enter` and `fade_exit` on the wrapper. The fading copy takes no clicks |

With Reduce Motion on, `Palette.motion()` is false: use final values and skip transitions, springs and fades. Test intermediate and settled frames in [motion_test.blood](../ui/motion_test.blood).

## Checking a change

Run the checks in [AGENTS.md](../AGENTS.md), then run `./scripts/visual-test` to compare 2× Retina captures across themes, densities and window widths against `ui/baselines/` (or render individual [showcase views](../dev/showcase.blood) from a fresh build):

```sh
./scripts/visual-test
blood build -o /tmp/capillary-preview
/tmp/capillary-preview --screenshot /tmp/workspace.png default 1180 740
/tmp/capillary-preview --screenshot /tmp/list.png list 900 600
```

- Check both themes and densities for long names, clipped labels, column alignment and scrolling. `light` covers the light workspace, `system-light` covers standard rows and light colors over dark window defaults, and most other views are dark and compact.
- For the table, check `list` at 900 × 600 with both optional columns on. For segmented controls, check `bw`, `bw-light` and `appearance`.
- Cover keyboard focus, hover, selection and edge placement with headless UI tests.

# Capillary

A fast, native BitTorrent client for Mac — [plastaq.com/capillary](https://www.plastaq.com/capillary/).

Capillary keeps your downloads clear and easy to manage in a single window—with live speed graphs, flexible file selection, bandwidth scheduling, and native Dark and Light modes.

![Capillary on macOS showing downloads in progress](docs/screenshot.webp)

## Download

1. Download the latest `.dmg` from [GitHub Releases](https://github.com/milesegan/capillary/releases).
2. Open the disk image and drag **Capillary** into your **Applications** folder.

Requires a Mac with Apple Silicon (M1 or later) running macOS 26 or later. Capillary checks for signed updates automatically, or anytime from **Transfers → Check for Updates…**.

## Highlights

- **Add downloads any way you like:** Drop `.torrent` files onto the window, double-click them in Finder, click `magnet:` links in your browser, or press `⌘N` to paste a link.
- **Choose what to download:** Preview the files inside a torrent before starting and mark each file as **High**, **Normal**, or **Skip**.
- **See everything at a glance:** Switch between **Compact** and **Standard** rows, sort by any column, search instantly, filter by status or tracker, and select multiple transfers to pause, resume, or remove them together.
- **Keep your internet usable:** Click the live speed meter in the toolbar to set instant download or upload caps, or schedule caps for certain hours of the day.
- **Dig into the details (`⌘I`):** Open the Inspector at the bottom of the window to check speed history, individual file progress, peers, and per-transfer limits without losing your place.
- **Safe and reliable:** Downloads resume where they left off after a pause or restart, and removing a transfer from the list never deletes files you have already finished downloading.

## Language

Capillary supports English, German, French, Spanish, Simplified Chinese and Japanese. It uses the first supported language in your macOS preferences and falls back to English. Switch immediately in **Settings → Appearance → Language**.

## Keyboard Shortcuts

| Shortcut | Action |
| --- | --- |
| `⌘N` | Add a magnet link |
| `⌘O` | Open a `.torrent` file |
| `⌘I` | Show or hide the Inspector |
| `⌘,` | Open Settings |
| `⌘P` | Pause or resume selected transfers |
| `⌘A` | Select all visible transfers |
| `⌘R` | Reveal a completed download in Finder |
| `Esc` | Close the current menu or dialog |

Double-click a finished download to reveal it in Finder, or double-click an active transfer to open the Inspector.

## Building from Source

Capillary is written in [Blood](https://github.com/anomalyco/blood). See [docs/development.md](docs/development.md) for build instructions, CLI usage, tests, and technical details, and [docs/ui-style-guide.md](docs/ui-style-guide.md) for UI guidelines.

## License

Capillary is open source under the [MIT License](LICENSE).

# Capillary

A native macOS BitTorrent client written in [Blood](https://github.com/anomalyco/blood).

Capillary implements its BitTorrent engine, GPU-accelerated desktop UI, and app icon generator in Blood, with minimal AppKit hooks for macOS file dialogs, drag-and-drop, Finder integration, menu bar status, and Dock progress.

![Capillary desktop UI showing public-domain BitTorrent transfers in progress](docs/screenshot.webp)

## Features

- **High-density transfer table** with Compact and Standard row densities, Dark / Light / System themes, sortable columns, status filters, tracker filtering, live search, and bulk selection.
- **Live throughput & bandwidth controls** with real-time download/upload rates, sparklines, global speed caps, and scheduled throttling.
- **Docked Inspector (`⌘I`)** with per-transfer speed traces, file priorities, connected peers, trackers, and per-transfer limits.
- **Pre-download file selection** for `.torrent` files and magnets (when **Choose files first** is enabled), with per-file **High**, **Normal**, and **Skip** priorities.
- **BitTorrent v1, v2, and hybrid** support over TCP and outgoing uTP, with UDP/HTTP(S) trackers, IPv4/IPv6 peers, read-only DHT, PEX, optional legacy MSE encryption, piece-level resume, and automatic seeding with ratio and idle limits.
- **CLI mode** for one-shot terminal downloads.

## Requirements

- Apple Silicon macOS (`arm64`)
- Blood toolchain (`v0.0.25` or compatible)

## Build & Run

```sh
blood check && blood test && blood lint
blood build -o capillary

mkdir -p Capillary.app/Contents/MacOS Capillary.app/Contents/Resources
./capillary --make-icon
mv Capillary.icns Capillary.app/Contents/Resources/
cp capillary Capillary.app/Contents/MacOS/Capillary
codesign --force --sign - Capillary.app

open Capillary.app
```

Drop `.torrent` files or magnet links onto the window, double-click `.torrent` files in Finder, click `magnet:` links in your browser, or use `⌘O` / `⌘N`.

## Keyboard Shortcuts

| Shortcut | Action |
| --- | --- |
| `⌘N` / `⌘O` | Add magnet link / Open `.torrent` file |
| `⌘I` | Toggle Inspector |
| `⌘,` | Open Settings |
| `⌘P` | Pause or resume selected transfers |
| `⌘A` | Select all visible transfers |
| `⌘R` | Reveal completed transfer in Finder |
| `↑` / `↓` | Move selection (`⇧↑` / `⇧↓` to extend) |
| `⌘`-click / `⇧`-click | Multi-select or range-select transfers |
| Right-click / `⌃`-click | Open transfer context menu |
| `Esc` | Dismiss active popover, modal, or bulk selection |

Double-clicking a finished transfer reveals it in Finder; double-clicking an active or paused transfer opens the Inspector.

## CLI

```sh
./capillary [--mse] '<magnet-link-or-torrent-file>' [output-path]
```

Run `./capillary --help` for all options. Existing output paths are never overwritten; automatic resume and seeding are GUI features.

## Storage & Notes

- **App state** lives in `~/Library/Application Support/Capillary/` (migrated automatically on first launch from the earlier name, Perfusion). Single-instance locking uses `transfers.json`.
- **Downloads** write directly to `.part` files in the destination folder and rename each file as soon as its pieces verify. Removing an unfinished transfer deletes its partial files; completed files always remain on disk.
- **Experimental scope:** Incoming uTP is not supported, DHT is read-only, NAT-PMP port mapping is optional (**Settings → Network**), and MSE does not provide anonymity.

## Development

See [docs/development.md](docs/development.md) for visual regression tests (`./scripts/visual-test`), offscreen screenshots, loopback fixtures, benchmarks, engine limits, and the release checklist. See [docs/ui-style-guide.md](docs/ui-style-guide.md) before changing the UI.

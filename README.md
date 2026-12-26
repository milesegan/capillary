# Transfusion

A native macOS BitTorrent client written in [Blood](https://github.com/anomalyco/blood).

Transfusion implements its BitTorrent engine, high-density desktop UI, procedural icon generator, and loopback test peers in Blood, using Blood's GPU-accelerated `pkg/ui` toolkit with minimal AppKit hooks for macOS file dialogs, drag-and-drop, Finder integration, menu bar status, and Dock progress.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="docs/screenshot-light.webp">
  <img alt="Transfusion desktop UI showing public-domain BitTorrent transfers in progress" src="docs/screenshot-dark.webp">
</picture>

## Highlights

### Telemetry Deck UI
- **Sidebar-free, high-density transfer table** designed for hundreds of transfers, with **Dense (28px)** and **Standard (36px)** row densities, Dark / Light / System themes, and sortable columns (`Transfer`, `Progress / Ratio`, `Size`, `Down`, `Up`, `Peers`, `ETA`, plus toggleable `Added` and `Tracker` columns via `⋯`).
- **Live telemetry header** with real-time download/upload throughput, a dual-series sparkline, and a clickable bandwidth popover for instant global speed caps and scheduled throttling.
- **Fast filtering & bulk control** with status segments (`All`, `Active`, `Down`, `Seed`, `Paused`, `Done`, `Err`), a tracker host popover, live search, hover-reveal row play/pause, right-click context menu, and a contextual bulk-action bar when multiple transfers are selected.
- **Docked Inspector Deck** (`⌘I`) with Peek and Expand heights, per-transfer speed trace, 32-segment piece map, quick actions, multi-select aggregate totals, and tabbed details (**Overview**, **Files**, **Peers**, **Trackers**, **Limits**).
- **Pre-download file review** for `.torrent` files (and magnets with **Choose files first** enabled), allowing per-file **High**, **Normal**, and **Skip** priorities before downloading.

### BitTorrent Engine
- **v1, v2, and hybrid** `.torrent` files and magnet links (hybrid torrents use their v1 representation).
- **Peer discovery & transport:** UDP and HTTP(S) trackers, IPv4 and compact IPv6 peers, read-only trackerless DHT lookup, Peer Exchange (PEX), pipelined piece requests with priority and rarest-first selection, outgoing uTP fallback, and optional legacy MSE encryption.
- **Resume & integrity:** Piece-level resume verification, private partial storage until completion, selective file publication, manual verification, and optional seeding with global or per-transfer ratio and idle cutoffs.
- **CLI mode:** One-shot terminal downloads alongside the full desktop app.

## Requirements

- Apple Silicon macOS (`arm64`)
- Blood toolchain (`v0.0.23` or compatible)

## Build & Run

```sh
blood check
blood test
blood lint
blood build -o transfusion

mkdir -p Transfusion.app/Contents/MacOS Transfusion.app/Contents/Resources
./transfusion --make-icon
mv Transfusion.icns Transfusion.app/Contents/Resources/
cp transfusion Transfusion.app/Contents/MacOS/Transfusion
codesign --force --sign - Transfusion.app

open Transfusion.app
```

You can drop `.torrent` files or magnet links directly onto the window, or open them via `⌘O` / `⌘N`. The app bundle registers as an alternate handler without overriding your system defaults.

## Keyboard Shortcuts

| Shortcut | Action |
| --- | --- |
| `⌘N` | Add magnet link |
| `⌘O` | Open `.torrent` file |
| `⌘I` | Toggle docked Inspector Deck |
| `⌘,` | Open Settings (`General`, `Bandwidth`, `Network`, `Appearance`) |
| `⌘P` | Pause or resume selected transfers |
| `⌘A` | Select all visible transfers |
| `⌘R` | Reveal completed transfer in Finder |
| `↑` / `↓` | Move selection (`⇧↑` / `⇧↓` to extend) |
| `⌘`-click / `⇧`-click | Multi-select / range-select transfers |
| Right-click | Open transfer context menu |
| `Esc` | Dismiss active popover, modal, or bulk selection |

Double-clicking a finished transfer reveals it in Finder; double-clicking an active or paused transfer opens the Inspector.

## Command-Line Usage

Run the binary directly for a one-shot download (automatic resume and seeding are GUI features):

```sh
./transfusion [--mse] '<magnet-uri-or-torrent-path>' [output-path]
```

- Pass a new directory name as `output-path` for multi-file torrents.
- Existing output paths are never overwritten.
- Run `./transfusion --make-icon` to regenerate `Transfusion.icns`.

## UI Screenshots (Public-Domain Fixture)

Render deterministic 2× Retina screenshots offscreen using a built-in fixture of public-domain transfers spanning active downloads, seeding, stalled, paused, queued, completed, and error states:

```sh
# Single screenshot (defaults: screenshot.png, view=default, 1180x740)
./transfusion --screenshot [output.png] [view] [width] [height]

# Regenerate the README screenshots (PNG -> lossless WebP)
./transfusion --screenshot docs/screenshot-dark.png default
./transfusion --screenshot docs/screenshot-light.png light
uv run --with pillow python3 -c "from PIL import Image
for n in ('screenshot-dark', 'screenshot-light'):
    Image.open(f'docs/{n}.png').save(f'docs/{n}.webp', 'WEBP', lossless=True, quality=100, method=6)"
rm docs/screenshot-dark.png docs/screenshot-light.png

# Capture a full gallery into a directory (default: screenshots/)
./transfusion --screenshot-all [dir]
```

Available `view` presets: `default`, `light`, `list`, `expanded`, `files`, `peers`, `bw`, `tracker`, `bulk`, `settings`, `review`, `empty`.

## Persistence & Storage

- **App state:** Stored in `~/Library/Application Support/Transfusion/` (transfer list, magnet/tracker metadata, preferences, cached torrent metadata, and selective verification digests). Keep this directory private.
- **Partial data:** Stored alongside the destination as hidden `.transfusion-<id>.part` and `.part.files` entries until published.
- **Lifecycle:** Active and queued transfers automatically restart on launch; paused transfers remain paused. Removing an unfinished transfer deletes its partial data after confirmation; removing a completed transfer always leaves published files untouched on disk.
- **Single instance:** Enforced via a lock on `transfers.json`.

## Protocol Scope & Limitations

Transfusion is an experimental client. Current scope and bounds:

- **Concurrency & transport:** Parallel piece downloads over TCP with outgoing uTP fallback (single outstanding packet in the uTP sender); seeding accepts one incoming TCP connection at a time; DHT lookup is read-only; NAT-PMP port mapping is optional (leave the router IPv4 field blank in **Settings → Network** to disable).
- **Seeding:** Automatic seeding is off by default. Enable it in **Settings → General** or toggle seeding per completed transfer from the row context menu, bulk bar, or **Inspector → Limits**. Only complete downloads with cached metadata can be seeded.
- **Torrent limits:** Metadata up to 4 MiB, piece length up to 16 MiB, and up to 209,715 pieces per transfer. V2 layer requests validate complete aligned batches against file roots (partial proof requests are unsupported). Symlink entries are rejected.
- **MSE encryption:** **Require MSE** (`--mse` on CLI) enables legacy encrypted TCP peer sessions. It does not conceal tracker traffic, authenticate peers, or provide anonymity; leave it off for standard TCP/uTP compatibility.
- **Testing scope:** Unit tests and loopback fixtures exercise the production engine end-to-end; public swarm behavior, NAT-PMP routers, and third-party client interoperability require separate testing.

## Local Loopback Fixtures

In a fresh, empty directory, you can exercise the full transfer engine locally using the built-in test seeder:

```sh
client=/path/to/transfusion
"$client" --fixture swarm > magnet &
seed=$!
sleep 1
"$client" "$(cat magnet)"
wait "$seed"
cmp expected.bin fixture.bin
```

Available fixture modes (run each in a separate empty directory):

- `swarm` — standard v1 TCP swarm
- `v2` — BitTorrent v2 transfer
- `utp` — uTP transport fallback
- `http` — HTTP tracker announce
- `encrypted` — MSE encrypted session (pass `--mse` to the downloading client)
- `multi torrent` — multi-file magnet + `sample.torrent` (verify `cat Fixture/first.bin Fixture/nested/middle.bin Fixture/last.bin` matches `expected.bin`, and `Fixture/nested/empty.txt` is empty)
- `multi resume` — slow multi-file seeder that accepts reconnections for GUI pause/resume testing

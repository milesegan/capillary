# Capillary

A native macOS BitTorrent client written in [Blood](https://github.com/anomalyco/blood).

Capillary implements its BitTorrent engine, high-density desktop UI, procedural icon generator, and loopback test peers in Blood, using Blood's GPU-accelerated `pkg/ui` toolkit with minimal AppKit hooks for macOS file dialogs, drag-and-drop, Finder integration, menu bar status, and Dock progress.

![Capillary desktop UI showing public-domain BitTorrent transfers in progress](docs/screenshot.webp)

## Highlights

### Telemetry Deck UI
- **Sidebar-free, high-density transfer table** designed for hundreds of transfers, with **Dense (28px)** and **Standard (42px)** row densities, Dark / Light / System themes, and sortable columns (`Transfer`, `Progress`, `Size`, `Down`, `Up`, `Ratio`, `Peers`, `ETA`, plus toggleable `Added` and `Tracker` columns via `⋯`).
- **Live telemetry header** with real-time download/upload throughput, a dual-series sparkline, and a clickable bandwidth popover for instant global speed caps and scheduled throttling.
- **Fast filtering & bulk control** with status segments (`All`, `Active`, `Downloading`, `Seeding`, `Paused`, `Done`, `Errors`), a tracker host popover, live search, hover-reveal row play/pause, right-click context menu, and a contextual bulk-action bar when multiple transfers are selected.
- **Docked Inspector Deck** (`⌘I`) with collapsed and expanded heights, per-transfer speed trace, progress summary, quick actions, multi-select aggregate totals, and tabbed details (**Overview**, **Files**, **Peers**, **Trackers**, **Limits**).
- **Pre-download file review** for `.torrent` files (and magnets with **Choose files first** enabled), allowing per-file **High**, **Normal**, and **Skip** priorities before downloading.

### BitTorrent Engine
- **v1, v2, and hybrid** `.torrent` files and magnet links (hybrid torrents use their v1 representation).
- **Peer discovery & transport:** UDP and HTTP(S) trackers, IPv4 and compact IPv6 peers, read-only DHT lookup, Peer Exchange (PEX), pipelined piece requests with priority and rarest-first selection, outgoing uTP alongside TCP, and optional legacy MSE encryption.
- **Resume & integrity:** Piece-level resume verification, visible `.part` files during downloads, selective file publication, manual verification, and automatic seeding with optional ratio and idle limits.
- **CLI mode:** One-shot terminal downloads alongside the full desktop app.

## Requirements

- Apple Silicon macOS (`arm64`)
- Blood toolchain (`v0.0.25` or compatible)

## Build & Run

```sh
blood check
blood test
blood lint
blood build -o capillary

mkdir -p Capillary.app/Contents/MacOS Capillary.app/Contents/Resources
./capillary --make-icon
mv Capillary.icns Capillary.app/Contents/Resources/
cp capillary Capillary.app/Contents/MacOS/Capillary
codesign --force --sign - Capillary.app

open Capillary.app
```

You can drop `.torrent` files or magnet links directly onto the window, double-click `.torrent` files in Finder, click `magnet:` links in your browser, or open them via `⌘O` / `⌘N`.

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
./capillary [--mse] '<magnet-uri-or-torrent-path>' [output-path]
```

- Pass a new directory name as `output-path` for multi-file torrents.
- Existing output paths are never overwritten.
- Run `./capillary --version`, `./capillary --check-update`, or `./capillary --update` to check or install signed app bundle updates.
- Run `./capillary --make-icon` to regenerate `Capillary.icns`.

## Packaging, Notarization & Self-Update

Capillary uses [blood-self-update](https://github.com/milesegan/blood-self-update) to check GitHub Releases once a day (and on demand via **Transfers → Check for Updates…** or **Settings → General**). Before replacing `Capillary.app`, the updater verifies both the release's `SHA256SUMS.txt` digest and the staged bundle's Apple Developer ID signature (`codesign --verify --deep --strict` pinned to the publisher Team ID), swaps the bundle atomically, and relaunches.

Signed and notarized releases are built automatically by [`.github/workflows/release.yml`](.github/workflows/release.yml) when pushing a semver tag (`vX.Y.Z` matching `package.blood`, `app/updater.blood`, and `Capillary.app/Contents/Info.plist`). Configure these repository secrets in GitHub:

| Secret | Description |
| --- | --- |
| `APPLE_CERT_P12_BASE64` | Base64-encoded `Developer ID Application` `.p12` certificate |
| `APPLE_CERT_PASSWORD` | Export password for the `.p12` certificate (optional if empty) |
| `APPLE_SIGNING_IDENTITY` | Signing identity name (e.g. `Developer ID Application: Miles Egan (6E78X6CEHB)`) |
| `APPLE_TEAM_ID` | Apple Developer Team ID (`6E78X6CEHB`) |
| `APPLE_NOTARY_KEY_BASE64` | Base64-encoded App Store Connect API `.p8` key |
| `APPLE_NOTARY_KEY_ID` | App Store Connect API Key ID |
| `APPLE_NOTARY_ISSUER_ID` | App Store Connect API Issuer ID |

Each tagged release publishes:
- `Capillary-<version>-arm64.dmg` — signed, notarized, and stapled disk image for installation
- `capillary-v<version>-aarch64-apple-darwin.tar.gz` — signed, notarized, and stapled app bundle archive used by in-app self-update
- `SHA256SUMS.txt` — SHA-256 digests for both artifacts

## UI Screenshots (Public-Domain Fixture)

Render deterministic 2× Retina screenshots offscreen using a built-in fixture of public-domain transfers spanning active downloads, seeding, stalled, paused, queued, completed, and error states:

```sh
# Single screenshot (defaults: screenshot.png, view=default, 1180x740)
./capillary --screenshot [output.png] [view] [width] [height]

# Regenerate the README screenshot (PNG -> lossless WebP)
./capillary --screenshot docs/screenshot.png default
uv run --with pillow python3 -c "from PIL import Image; Image.open('docs/screenshot.png').save('docs/screenshot.webp', 'WEBP', lossless=True, quality=100, method=6)"
rm docs/screenshot.png

# Capture a full gallery into a directory (default: screenshots/)
./capillary --screenshot-all [dir]
```

Available `view` presets: `default`, `light`, `system-light`, `list`, `expanded`, `files`, `peers`, `bw`, `bw-light`, `tracker`, `context`, `columns`, `bulk`, `new`, `remove`, `settings`, `appearance`, `update`, `review`, `empty`.

## Persistence & Storage

- **App state:** Stored in `~/Library/Application Support/Capillary/` (transfer list, magnet/tracker metadata, preferences, cached torrent metadata, and selective verification digests). Keep this directory private. On first launch, Capillary takes over the folder from the app's earlier name, Perfusion.
- **Partial data:** Downloads write directly to `.part` files in the selected folders. Each file gets its final name as soon as its pieces verify, even while other files are downloading. Capillary records file identities for resume and checks saved pieces against the torrent metadata. Only shared piece boundaries with skipped files need extra storage.
- **Lifecycle:** Active and queued transfers automatically restart on launch; paused transfers remain paused. Removing an unfinished transfer deletes its partial files after confirmation. Completed files stay on disk, even when other files in the same torrent are unfinished.
- **Single instance:** Enforced via a lock on `transfers.json`.

## Protocol Scope & Limitations

Capillary is an experimental client. Current scope and bounds:

- **Download workers** probe up to sixteen addresses at once to find a first peer. They start with up to four sending peers per torrent and can grow to eight or sixteen when more sources could help. Peers that choke Capillary or have nothing it needs yet stay connected without using up that target. After 35 seconds they can give way to an untried address, unless they are taking pieces from us. Capillary keeps meeting new peers even with enough senders, up to sixty connections per torrent (sixteen are always available to each download, and busy torrents borrow the rest from a shared pool that shrinks as **Simultaneous downloads** rises), and sets aside surplus seeds to make room for peers that need data. Partly received pieces are kept when a peer chokes or disconnects. Peer exchange and the torrent's other trackers supply new addresses before the current ones run out. Public downloads can also fall back to DHT when enabled. Peers that sent verified data get up to two retries after disconnecting. The desktop shares a budget of 160 active peer workers across downloads, metadata probes and seeding, and extra download workers leave sixteen of them free. The simultaneous downloads setting separately controls active torrents and defaults to ten.
- **Transport:** Capillary tries each address over TCP and uTP at the same time and keeps whichever answers first, preferring TCP when both do. uTP has selective acknowledgements, resends and LEDBAT congestion control in both directions, so it gives way when the link's queues grow. Incoming uTP is not supported; DHT lookup is read-only; NAT-PMP port mapping is optional (leave the router IPv4 field blank in **Settings → Network** to disable).
- **Sharing while downloading:** Peers on active download connections can request pieces as soon as they pass verification. These uploads count toward the ratio and respect upload limits. Automatic seeding controls sharing after completion.
- **Seeding:** After publication, Capillary keeps live download connections, accepts incoming TCP peers and dials peers found through every tracker, peer exchange and, for public torrents, DHT. It leaves known seeds alone for four hours and unreachable addresses for fifteen minutes, and returns to interested peers after one. Up to 8 retained or incoming connections and 32 outbound dials or uploads can run at once across the app, subject to the shared 160-peer budget; when that runs low, only 8 outbound workers keep going. Turn off automatic seeding or set ratio and idle limits in **Settings → General**, or start and stop seeding per completed transfer from the row context menu, bulk bar, or **Inspector → Limits**. Only complete downloads with cached metadata can be seeded.
- **Torrent limits:** Metadata up to 4 MiB, piece length up to 16 MiB, and up to 209,715 pieces per transfer. V2 layer requests validate complete aligned batches against file roots (partial proof requests are unsupported). Symlink entries are rejected.
- **MSE encryption:** **Require MSE** (`--mse` on CLI) allows only legacy encrypted peer sessions, over TCP or uTP. With it off, Capillary still accepts encrypted peers and offers encryption to helper and seeding peers that hang up on a plain handshake. It does not conceal tracker traffic, authenticate peers, or provide anonymity; leave it off to reach the most peers.
- **Testing scope:** Unit tests and loopback fixtures exercise the production engine end-to-end; public swarm behavior, NAT-PMP routers, and third-party client interoperability require separate testing.

## Local Loopback Fixtures

In a fresh, empty directory, you can exercise the full transfer engine locally using the built-in test seeder:

```sh
client=/path/to/capillary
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

## Benchmarking download workers

The scheduler samples received bytes once a second. Below 2 MiB/s per worker, it can double the target if more peers and enough work remain. It skips expansion during rate limiting and when the first piece buffer per worker would exceed 64 MiB in total. After expansion, a throughput gain below 10% triggers a return to the previous target. Surplus helpers finish outstanding requests before leaving, and the scheduler keeps peers that hold unique pieces. These thresholds are heuristics.

Build each revision with `blood build --release -o /tmp/capillary-baseline` or `blood build --release -o /tmp/capillary-adaptive`, then run the comparison on macOS with Python 3.

```sh
python3 dev/bench_swarm.py --runs 3 /tmp/capillary-baseline /tmp/capillary-adaptive
```

The benchmark alternates client order and verifies every output byte. Each private torrent uses 256 KiB pieces. The churn profile starts four peers at 1 MiB/s each. Three disconnect after sending 1 MiB and accept new connections for the remainder of the 16 MiB download. The outage profile disconnects the only peer after 1 MiB and verifies that the client reconnects to finish the 4 MiB file. The choke profile has eight peers. Later connections wait 15 seconds before unchoking, and every peer chokes for a second after each 2 MiB. The other profiles use 20 loopback peers. The slow swarm offers 0.5 MiB/s per connection. The mixed swarm offers 0.5 MiB/s on the first four payload connections and 4 MiB/s on later connections. The shared swarm divides 4 MiB/s across all peers. These profiles use 32 MiB files. The fast swarm uses a 64 MiB file and 8 MiB/s per connection.

The CSV reports end-to-end time, throughput, peak payload connections, connections at 75% of block requests, peak resident memory and CPU seconds. Each run measures a single CLI download. The desktop worker budget is exercised separately by `blood test`.

# Development & Testing

This document covers building from source, CLI usage, local testing, visual regression tests, UI screenshots, loopback fixtures, benchmarks, engine internals, and release checks. For UI conventions, see the [Capillary UI style guide](ui-style-guide.md).

## Requirements & Build

- Apple Silicon macOS (`arm64`), macOS 26+
- [Blood](https://github.com/anomalyco/blood) toolchain (`v0.0.25` or compatible)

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

## CLI Usage

Run the binary directly for a one-shot terminal download (automatic resume and seeding are GUI features):

```sh
./capillary [--mse] '<magnet-link-or-torrent-file>' [output-path]
```

Run `./capillary --help` for all options (`--mse`, `--version`, `--check-update`, `--update`, `--make-icon`). Existing output paths are never overwritten.

## Storage & Protocol Scope

- **App state:** Stored in `~/Library/Application Support/Capillary/` (migrated automatically on first launch from the earlier name, Perfusion). Single-instance locking uses `transfers.json`.
- **Partial data:** Downloads write directly to `.part` files in the destination folder and rename each file as soon as its pieces verify. Removing an unfinished transfer deletes its partial files; completed files always remain on disk.
- **BitTorrent support:** v1, v2, and hybrid torrents (hybrid uses v1), UDP and HTTP(S) trackers, IPv4 and compact IPv6 peers, read-only DHT, PEX, pipelined piece requests with priority and rarest-first selection, TCP and outgoing uTP, and optional legacy MSE encryption (does not provide anonymity).

## Checks

Run from the repository root:

```sh
blood check
blood test
blood lint
```

## Visual Regression Tests

Run `./scripts/visual-test` from the repository root on a Mac with Metal (`uv` installs `pillow` on demand). The suite (`ui/visual_tests.blood`) renders 26 screens across light and dark mode at `1180 × 740` and `900 × 600` points (2× Retina), plus `system-light` over dark window defaults: workspace views, all Inspector tabs, all popovers, all modals (including all four Settings tabs), empty/no-match/toast states, and standard row density. Native macOS file dialogs and alerts are outside the captures.

Ordinary `blood test` runs skip captures unless `CAPILLARY_VISUAL_DIR` is set. Run `blood test` and `./scripts/visual-test` sequentially because concurrent Blood test runs can supersede one another.

Git ignores `ui/baselines/` and the temporary captures in `build/`. In a fresh checkout, copy the reviewed `ui/baselines/` directory or run `./scripts/visual-test --update` on a known-good revision and inspect the images before switching to your changes.

The script compares decoded RGBA pixels against `ui/baselines/` and exits nonzero on a mismatch, writing new screenshots and magenta `.diff.png` overlays to `build/visual-*`. Review differences before running `./scripts/visual-test --update` to refresh baselines. If a screen is removed or renamed, delete its obsolete PNGs explicitly.

## UI Screenshots

Render deterministic 2× Retina screenshots offscreen using the built-in public-domain fixture:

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

## Local Loopback Fixtures

In a fresh, empty directory, exercise the full transfer engine locally using the built-in test seeder:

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

## Benchmarking Download Workers

The scheduler samples received bytes once a second. Below 2 MiB/s per worker, it can double the worker target when more peers and remaining work are available. It skips expansion during rate limiting and whenever the first piece buffer per worker would exceed 64 MiB in total. After expanding, a throughput gain below 10% returns to the previous target. Surplus helpers finish outstanding requests before leaving, and the scheduler keeps peers that hold unique pieces.

Build each revision (for example, `blood build --release -o /tmp/capillary-baseline` and `blood build --release -o /tmp/capillary-adaptive`), then run the comparison on macOS with Python 3:

```sh
python3 dev/bench_swarm.py --runs 3 /tmp/capillary-baseline /tmp/capillary-adaptive
```

The benchmark alternates client order and verifies every output byte. Every profile uses a private torrent with 256 KiB pieces. Pass `--profile NAME` to run just one:

- `churn` — 16 MiB, 4 peers at 1 MiB/s each; 3 disconnect after sending 1 MiB and accept reconnections.
- `outage` — 4 MiB, 1 peer at 1 MiB/s that disconnects after 1 MiB to verify reconnection.
- `choke` — 32 MiB, 8 peers at 0.5 MiB/s each; later connections wait 15 seconds before unchoking, and every peer chokes for 1 second after each 2 MiB.
- `slow` — 32 MiB, 20 peers at 0.5 MiB/s per connection.
- `mixed` — 32 MiB, 20 peers; the first 4 payload connections run at 0.5 MiB/s and later connections run at 4 MiB/s.
- `shared` — 32 MiB, 20 peers sharing a combined 4 MiB/s cap.
- `fast` — 64 MiB, 20 peers at 8 MiB/s per connection.
- `tail` — 8 MiB, 4 peers at 4 MiB/s, except one that sends 16 KiB/s.
- `stall` — 8 MiB, 4 peers at 4 MiB/s; one stops answering halfway through a piece.
- `silent` — 8 MiB, 4 peers at 4 MiB/s, plus 4 that accept a connection and never answer.
- `corrupt` — 8 MiB, 4 peers at 1 MiB/s; one sends bad data.

The CSV reports end-to-end time, throughput, peak payload connections, connections at 75% of block requests, peak resident memory, CPU seconds, and data sent more than once. Each run measures a single CLI download; the desktop worker budget is exercised separately by `blood test`.

## Engine Bounds & Internals

- **Download workers:** Probes up to 16 addresses at once to find a first peer; starts at up to 4 sending peers per torrent and scales to 8 or 16 when additional sources help. Choked or idle peers stay connected without counting against that target and can yield after 35 seconds unless downloading from us. Up to 60 connections per torrent (16 reserved per download; extra connections borrowed from a shared pool that shrinks as **Simultaneous downloads** rises), within a 160-worker app-wide peer budget (leaving 16 free during expansion). **Simultaneous downloads** defaults to 10. Peers that sent verified data get up to two retries after disconnecting.
- **Finishing:** A piece starts with one peer, but a peer with nothing else to fetch shares its remaining blocks. Once no untouched pieces remain, a block that has waited a second is also requested from another peer, and the slower request is cancelled. A piece that fails its hash with blocks from several peers is fetched again from one peer, which identifies a bad source. When the last piece is verified, other connections get half a second to wind down.
- **Transport:** Races TCP and uTP in parallel per address, preferring TCP when both answer. uTP implements selective acknowledgments, retransmissions, and LEDBAT congestion control in both directions. Incoming uTP is unsupported; DHT is read-only; NAT-PMP is optional.
- **Seeding:** Keeps live download connections, accepts incoming TCP peers, and dials peers from trackers, PEX, and (for public torrents) DHT. Backs off known seeds for 4 hours, unreachable addresses for 15 minutes, and interested peers for 1 minute. Runs up to 8 retained/incoming and 32 outbound workers (8 outbound when the 160-peer budget runs low).
- **Torrent limits:** Metadata up to 4 MiB, piece length up to 16 MiB, up to 209,715 pieces per transfer. BitTorrent v2 layer requests validate complete aligned batches against file roots (partial proof requests are unsupported). Symlink entries are rejected.
- **Failures:** Each error type has one meaning. `PeerError` says why a connection ended (stopped, silent, hung up, or a local socket problem), `std.Malformed` means we could not accept the bytes, and `std.sys.IoError` in a peer session always means our own files. Convert network errors where they happen, so that they never look like disk errors.
- **Testing scope:** Unit tests and loopback fixtures exercise the production engine end to end; public swarm behavior, NAT-PMP routers, and third-party client interoperability require separate testing.

## Disk Image

`scripts/build-dmg` draws the installer window's background and lays out the icons. The release workflow uses it too. To preview a change, run it on any signed Capillary.app and open the result in Finder:

```sh
./scripts/build-dmg /Applications/Capillary.app /tmp/Capillary.dmg
open /tmp/Capillary.dmg
```

Finder draws the icon labels in black or white to suit the system theme, so keep the band behind them readable with both.

## Release Checklist

Before tagging a Capillary release, run these checks from the repository root:

- [ ] Bump the version in `package.blood`, `app/updater.blood`, and `Capillary.app/Contents/Info.plist` (`CFBundleShortVersionString` and `CFBundleVersion`).
- [ ] If dependencies or the Blood version changed, update `app/credits.blood` from their licenses and Blood's `THIRD-PARTY-NOTICES.md`. The About dialog shows it.
- [ ] Run `blood check`, `blood lint`, and `blood test`.
- [ ] Run `./scripts/visual-test` against the reviewed local baselines. Investigate differences, fix regressions, and refresh references only for intentional changes. Rerun to confirm a pass.
- [ ] Push the matching `vX.Y.Z` tag and confirm the release workflow publishes the signed, notarized DMG, self-update archive, and `SHA256SUMS.txt`.

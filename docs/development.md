# Development & Testing

For UI conventions, see the [Capillary UI style guide](ui-style-guide.md). For how the download engine works and the limits it uses, read the comments in [engine/](../engine).

## Requirements & Build

- A Mac that can [run Capillary](../README.md#download)
- [Blood](https://github.com/anomalyco/blood), ideally the version the [release workflow](../.github/workflows/release.yml) uses

```sh
blood build -o capillary

mkdir -p Capillary.app/Contents/MacOS Capillary.app/Contents/Resources
./capillary --make-icon
mv Capillary.icns Capillary.app/Contents/Resources/
cp capillary Capillary.app/Contents/MacOS/Capillary
codesign --force --sign - Capillary.app

open Capillary.app
```

For release builds, use `blood build --release --lto full -o capillary`. Full link-time optimization lets the compiler inline the language selector and load just the requested formatter.

## CLI Usage

Run the binary directly for a one-shot terminal download (automatic resume and seeding are GUI features):

```sh
./capillary [--mse] '<magnet-link-or-torrent-file>' [output-path]
```

Run `./capillary --help` for the options. Existing output paths are never overwritten.

## Storage & Protocol Scope

- **App state:** Stored in `~/Library/Application Support/Capillary/` (moved there on first launch from Perfusion, the app's earlier name).
- **Partial data:** Downloads write directly to `.part` files in the destination folder and rename each file as soon as its pieces verify. Removing an unfinished transfer deletes its partial files; completed files always remain on disk.
- **Missing files:** Every few seconds the app checks that each transfer’s files are still there. If any are gone, the transfer stops and shows “Files missing”. When they return, for example with a reconnected drive, a finished transfer carries on and an unfinished one is paused. Resume downloads the missing files again and keeps the rest.
- **BitTorrent support:** v1, v2, and hybrid torrents (hybrid uses v1), UDP and HTTP(S) trackers, IPv4 and compact IPv6 peers, read-only DHT, PEX, pipelined piece requests with priority and rarest-first selection, TCP and outgoing uTP, and optional legacy MSE encryption (does not provide anonymity). NAT-PMP port mapping is optional. Incoming uTP, partial v2 proof requests and torrents with symlinks are not supported.

## Checks

Run from the repository root:

```sh
blood check
blood test
blood lint
```

The [pre-commit hook](../.githooks/pre-commit) runs them before each commit. Turn it on once per clone:

```sh
git config core.hooksPath .githooks
```

Tests never open a socket. Provide `TestHost` instead of `std.sys.Host`, and add `TestNet` for code that needs a network: its connections live in memory. Both are in [dev/fixture.blood](../dev/fixture.blood).

For code that handles outside input or many orders of events, add a property test: it checks a rule against many generated cases. See [engine/property_tests.blood](../engine/property_tests.blood). When a few parties can act in any order, explore every order instead, as [app/presence_tests.blood](../app/presence_tests.blood) does with the app’s own code.

Tests exercise the production engine end to end. The [loopback fixtures](#local-loopback-fixtures) run it over real sockets. Public swarms, NAT-PMP routers and other clients need separate testing.

## Visual Regression Tests

Run `./scripts/visual-test` from the repository root on a Mac with Metal (`uv` installs `pillow` on demand). [ui/visual_tests.blood](../ui/visual_tests.blood) lists the screens, themes and window sizes it renders. Native macOS file dialogs and alerts are outside the captures.

Ordinary `blood test` runs skip captures unless `CAPILLARY_VISUAL_DIR` is set. Run `blood test` and `./scripts/visual-test` sequentially because concurrent Blood test runs can supersede one another.

Git ignores `ui/baselines/` and the temporary captures in `build/`. In a fresh checkout, copy the reviewed `ui/baselines/` directory or run `./scripts/visual-test --update` on a known-good revision and inspect the images before switching to your changes.

The script compares decoded RGBA pixels against `ui/baselines/` and exits nonzero on a mismatch, writing new screenshots and magenta `.diff.png` overlays to `build/visual-*`. Review differences before running `./scripts/visual-test --update` to refresh baselines. If a screen is removed or renamed, delete its obsolete PNGs explicitly.

## UI Screenshots

Render deterministic 2× Retina screenshots offscreen using the built-in public-domain fixture:

```sh
# Single screenshot
./capillary --screenshot [output.png] [view] [width] [height]

# Regenerate the README screenshot (PNG -> lossless WebP)
./capillary --screenshot docs/screenshot.png default
uv run --with pillow python3 -c "from PIL import Image; Image.open('docs/screenshot.png').save('docs/screenshot.webp', 'WEBP', lossless=True, quality=100, method=6)"
rm docs/screenshot.png

# Capture a gallery into a directory
./capillary --screenshot-all [dir]
```

A test in [dev/showcase.blood](../dev/showcase.blood) lists every view.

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

Build each revision (for example, `blood build --release -o /tmp/capillary-baseline` and `blood build --release -o /tmp/capillary-adaptive`), then run the comparison on macOS with Python 3:

```sh
python3 dev/bench_swarm.py --runs 3 /tmp/capillary-baseline /tmp/capillary-adaptive
```

The benchmark alternates client order and verifies every output byte. Pass `--profile NAME` to run one of the swarms described in [bench_swarm.py](../dev/bench_swarm.py). Each run measures a single CLI download. `blood test` covers the desktop worker budget.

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
- [ ] Run the [checks](#checks).
- [ ] Run `./scripts/visual-test` against the reviewed local baselines. Investigate differences, fix regressions, and refresh references only for intentional changes. Rerun to confirm a pass.
- [ ] Push the matching `vX.Y.Z` tag and confirm the release workflow publishes the signed, notarized DMG, self-update archive, and `SHA256SUMS.txt`.

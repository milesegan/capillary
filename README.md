# Transfusion 0.5

Open `~/c/transfusion/Transfusion.app` on Apple silicon macOS. The application, transfer engine, UI, test peers and icon generator are Blood source. The Blood UI packages use the native host. The app calls AppKit from Blood for menus, dialogs and Finder.

## Using the app

- **⌘N** opens the magnet panel. Enable **Choose files first** to fetch metadata and pause before downloading content. Change priorities in **Inspector → Files**, then resume. Some peers may be unavailable when reconnecting.
- **⌘O** opens a torrent. Review the destination and file selection before starting. You can also drop a local torrent or magnet into the window. The bundle registers as an alternate handler. This installation does not change system defaults.
- Click **Normal** to cycle through **High**, **Skip** and **Normal** in the preview or while paused. At least one nonempty file must remain selected. Progress counts verified pieces, which can include bytes shared with skipped files. Only selected files are published.
- Click a transfer title to select it. Command-click more titles for bulk Start, Pause or Remove. Search and filter narrow the list. Use **⌘I** for General, Files, Peers, Trackers, Activity and Options. General includes queue ordering, verification, Finder and Move. Move works on finished transfers after stopping seeding. Verification uses the download worker queue.
- **Cancel & Delete** asks before removing a job and deleting its private partial data. Removing completed transfers always leaves the published files in place.
- **⌘,** opens settings for default destination, appearance, density, size and speed column widths, notifications, network options and bandwidth. Speed limits are KiB/s. Zero means unlimited globally or inherit locally. Schedules use local hours. Equal hours disable them. Pause and resume to pick up new peer options.
- Automatic seeding is off by default. Enable it for future completions or use **Options → Start seeding** on a complete torrent. Sharing makes verified data available to peers while the app runs. Only full downloads with cached metadata can be shared. Set a ratio percentage or idle-minute cutoff. Zero disables the corresponding global cutoff. Leaving the NAT-PMP router field empty disables port mapping.
- The menu bar displays speeds while active. The Dock badge shows combined download progress. Completion notifications depend on macOS settings.

## Persistence and scope

The GUI stores the transfer list with magnet and tracker parameters, settings, verified metadata and selective verification digests in `~/Library/Application Support/Transfusion/`. Keep this private. Hidden `.transfusion-<id>.part` and `.part.files` entries live at the destination. Active and queued downloads restart on launch. Paused transfers stay paused. Resume checks individual pieces and fetches damaged or missing ones. Existing destination names are never intentionally overwritten. A single app instance manages the list. Older completed rows without cached metadata may need the original torrent for inspection or verification.

- Up to four simultaneous downloads with up to four TCP peers each, pipelined requests, priority and rarest-first selection. UDP and HTTP(S) trackers, IPv4 and compact IPv6 peers, bounded trackerless DHT lookup, peer exchange and outgoing uTP fallback. DHT lookup is read-only. Seeding accepts one incoming TCP connection at a time. The uTP sender uses a single outstanding packet.
- V1 and v2 torrent files and magnets. Hybrid torrents use their v1 representation. V2 layer requests support complete aligned batches and validate against the file roots. Partial proof requests are unsupported. Metadata is limited to 4 MiB, pieces to 16 MiB and 209,715 pieces per transfer. Symlink extraction is rejected.
- **Require MSE** selects legacy encrypted TCP peer sessions. It does not conceal tracker traffic, authenticate peers or provide anonymity. Leave it off for ordinary TCP and uTP compatibility.
- This is an experimental client. Loopback fixtures exercise the production engine. Public swarm behavior, router mappings, macOS notification delivery and interoperability with third-party clients require separate testing.

## Command line

Run `./transfusion [--mse] '<magnet or .torrent path>' [output-path]` for a one-shot download. Use a new output directory name for multi-file torrents. Automatic resume and seeding are GUI features.

## Build and test

```sh
cd ~/c/transfusion
blood test
blood check
blood lint
blood build -o transfusion
mkdir -p Transfusion.app/Contents/MacOS Transfusion.app/Contents/Resources
./transfusion --make-icon
mv Transfusion.icns Transfusion.app/Contents/Resources/
cp transfusion Transfusion.app/Contents/MacOS/Transfusion
codesign --force --sign - Transfusion.app
```

In a new, empty directory, run the following with the built executable.

```sh
client=~/c/transfusion/transfusion
"$client" --fixture swarm > magnet &
seed=$!
sleep 1
"$client" "$(cat magnet)"
wait "$seed"
cmp expected.bin fixture.bin
```

Repeat in separate fresh directories with `v2`, `utp`, `http` or `encrypted` instead of `swarm`. For the encrypted fixture pass `--mse` to the downloading client. Use `--fixture multi torrent` for a matching magnet and sample.torrent. Compare the concatenation of Fixture/first.bin, Fixture/nested/middle.bin and Fixture/last.bin against expected.bin and check that Fixture/nested/empty.txt is empty. Use `--fixture multi resume` for a slow GUI test that accepts reconnections.

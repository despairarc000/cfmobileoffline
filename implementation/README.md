# Bot motion check

An optional offline viewer for an existing screen recording. It measures how a marked feature moves relative to two parts of the scenery. The built-in example works without a recording. No install on the phone, new match, APK modification or upload is required.

**Evidence level** — a visible image measurement. The tool cannot identify a controller or actor life, establish a route or a wait, measure world distances, authenticate a build or determine why someone stopped. The [one-match card](../knowledge-system/vault/OWNER_SINGLE_MATCH_OBSERVATION_CARD_2026-12-31.md) remains sufficient for an ordinary report. The [engine receipt](../knowledge-system/vault/TEAM_MOTION_OBSERVATION_RECEIPT_2026-12-31.md) has a separate purpose.

## Use

Build one offline file with Node.js from this directory. Output must be a fresh path outside the checkout.

```sh
out=$(mktemp -d)
node build.js "$out/Bot-Motion-Check.html"
```

Open the HTML in a browser that supports video frame callbacks, canvas, image bitmaps and the selected local video format. Browser previews that disable scripts may only display the layout. The example is generated locally. Play or scrub it to see why a stationary cart can still appear to move.

1. Choose **Open video**, select a steady interval and fine-tune the start in 0.1 s steps. Leave at least one second of usable material.
2. Mark a distinctive detail on one subject and two stationary map corners at similar depth. Spread the corners apart. Avoid the HUD, other characters, repeating patterns and shadows.
3. Select **Check motion**. Review the overlay throughout. Only confirm continuous visibility if all three marks remain on the intended features. An unknown build, another mode, an unchecked interval or the stationary diagnostic stays measurement-only. Those details are viewer declarations.
4. Optionally save a numeric JSON summary. The file excludes the clip, audio, absolute point locations, filename and absolute playback time. No automatic network requests, uploads, local storage or changes to the source video. Closing the clip clears its in-page state. A manually downloaded summary stays on the device.

## Method

The [reader](reader.js) seeks at 100 ms intervals for up to five seconds. It waits for both seek completion and a presentation timestamp, with one retry. The default target is 5 ms inside the interval to avoid boundary rounding. An acceptable presentation time falls between 95 ms before and 2 ms after that target. Samples keep requested and decoded offsets relative to their respective starts. These are media times, not game timestamps. Short, unsupported or unreliable intervals have no complete measurement. Compressed thumbnails are used only for reviewing a finished scan.

The [tracker](motion.js) reduces the longer dimension to at most 640 px and compares three original 21 × 21 luminance patches sampled every other pixel. Each search covers ±24 px around the prior location. The normalized correlation minimum is 0.80. A second peak at least 6 px away must trail by more than 0.08. Search edges, low texture, ambiguous matches, incompatible scenery shifts over 3 px, repeated near-identical frames for 600 ms and loss of the target stop measurement. There is no automatic reacquisition.

At each time, subtract the mean of the two reference shifts from the subject shift. The plotted quantities are distances from the initial point in analysis pixels. A peak of at least 8 px indicates a visible shift. At most 3 px indicates little relative motion. The middle stays uncertain. The low-motion figure is the longest sampled interval of at least 600 ms inside a bounding box whose diagonal is at most 3 px. A return to the start can have a large peak and a small final offset. These provisional thresholds cannot prove immobility or a stall. Changes in depth, rotation, zoom, similar textures, an animated limb or two references moving together can produce misleading results.

## Checks on 1 January 2027

The [example](example.js) uses the horizontal positions from the [blocked route in the earlier Godot run](https://github.com/despairarc000/cfmobileoffline/tree/c6190f63d845424a019b5d08873b236b83ed55a2/implementation). At 60 Hz take every sixth point through 4.9 s, add 14 m to X, multiply by 52 px/m and round. The illustrated cart and pan are calibration data. All 50 image measurements matched the supplied offsets. Screen peak was 152 px and relative peak was 107 px. The longest low-motion interval was 1.9 s, a different quantity from the controller’s stall timeout.

The engine suite passed 19 groups. The browser workflow used Chromium 158.0.8127.0 on Linux with a 390 × 844 touch viewport and a 1210 × 825 desktop viewport. The six calibration clips were generated locally. A one-pixel tolerance applies to recovered positions. All outputs remained local. No original match, physical phone or Unity runtime was tested.

| Clip | Result |
|---|---|
| H.264 route and VP9 route | 50 samples each, 107 px relative peak, 103 px final offset |
| Camera pan alone | 49 px screen shift, 0 px relative shift |
| Camera motion cancelling subject motion | 0 px screen shift, 49 px relative shift |
| Subject covered at 2 s | Stopped with lost subject after 20 samples |
| Reference moved separately at 2 s | Stopped with inconsistent landmarks after 20 samples |

An independent 720 × 1024, 30 fps portrait replay from the earlier experiment exposed an intermittent stale frame. A seek-only trial missed one point by 5.10 analysis pixels. Checking presentation time brought the maximum error to 0.71 px and the mean to 0.46 px across 51 samples on the five-second detour interval. The replay remained review-only. This comparison checks an illustration with known positions, without validating any real-match actor.

## Reproduce the checks

Tested with Node 24.24.0, FFmpeg 7.1.6 with libx264 and libvpx-vp9, Playwright 1.62.1 and @napi-rs/canvas 0.1.100. Set CHROMIUM to a local Chromium executable, or use the Playwright-managed Chromium. Only the tests need those packages. The offline viewer has no external dependencies.

```sh
npm install --prefix "$out" --no-save @napi-rs/canvas@0.1.100 playwright@1.62.1
export NODE_PATH="$out/node_modules"
node test_motion.js
node test_example.js
mkdir "$out/clips"
node make_clips.js "$out/clips"
node test_ui.js "$out/Bot-Motion-Check.html" "$out/clips"
```

The optional [portrait cross-check](test_replay.js) takes the offline HTML, the local prior replay MP4 and the earlier 60 Hz detour JSON, in that order. It verifies the media digest before using that replay’s projection. The replay is separate from the six reproducible clips. No footage or generated artifacts belong on this branch.

The build combines [the page](shell.html), [tracking](motion.js), [decoding](reader.js), [example](example.js) and [controls](app.js). SHA-256 of the tested HTML is `ab1311808190aa6b3c65cd0076b89f1a94fa12664f99ed37ede78a26780efaad`. The source digest list accompanies this receipt. To roll back, close and discard the local viewer. Game state never changes.

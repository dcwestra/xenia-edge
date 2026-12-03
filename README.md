<p align="center">
    <img height="160px" src="https://raw.githubusercontent.com/xenia-canary/xenia/master/assets/icon/256.png" />
</p>

<h1 align="center">Xenia Edge — edge-linux fork</h1>

<p align="center">
An unofficial fork of <a href="https://github.com/has207/xenia-edge">Xenia Edge</a> focused on Linux, AMD/Batocera support, <strong>Kinect</strong>, rendering accuracy and performance — <strong>developed with an AI coding assistant</strong>.
</p>

> [!IMPORTANT]
> **This is not the official Xenia Edge.** It is a personal fork, not affiliated with or endorsed by Xenia, Xenia Canary or Xenia Edge.
> Please **do not report problems with this fork to the upstream projects**, and do not send its changes upstream on its behalf — use this repository's issue tracker instead.
> For the official emulator, see [has207/xenia-edge](https://github.com/has207/xenia-edge). Its original README is kept here as [README.upstream.md](README.upstream.md).

## How this fork was made: AI disclosure

**The code changes in this fork were written by an AI coding assistant**, Anthropic's Claude (Claude Code), working in this repository at the direction of the repository owner ([@dcwestra](https://github.com/dcwestra)).

How the work was done:

- **The owner set the goals and tested every change on their own hardware.** They played the games, reported what they saw, captured screenshots and logs, and decided what to keep.
- **The AI did the engineering.** It read the emulator's code, proposed and wrote the changes, built them, ran the unit tests and investigated problems. That included profiling, Vulkan validation, reading guest memory and disassembling game code, and analyzing crash dumps.
- **No Xenia developer has reviewed these changes.** The owner directs and tests the work but is not an emulator developer.

What that means for you:

- **Expect mistakes.** The changes compile, pass the existing unit tests and fixed the problems they were aimed at in the games that were tested. They have not had the scrutiny upstream changes get.
- **Commits are marked.** Every commit made with the AI carries a `Co-Authored-By: Claude` trailer, so you can always tell what it touched.
- **Testing covered a small set.** *Fable II*, *Fable III*, *Red Dead Redemption*, and the Kinect games *Fable: The Journey*, *Kinect Sports*, *Kinect Adventures!*, *Kinect Star Wars* and *Dance Central 2*. Two machines:
  - Fedora 44 on an NVIDIA Quadro T2000 laptop, with a Kinect for Xbox 360 (model 1414).
  - Batocera 43 on an AMD Radeon RX 5700 with an Intel i7-9700.

  Other games and hardware may behave differently, for better or worse.
- **Going upstream.** AI-assisted pull requests are welcome upstream; what the maintainer asks not to receive is unsolicited fixes for issues on the tracker (see [AGENTS.md](AGENTS.md)). This fork's changes are being offered upstream as small, single-commit pull requests.

## Kinect for Xbox 360

**This fork plays Kinect games with a real Kinect for Xbox 360 sensor on Linux.** Upstream Xenia has no Kinect camera support, so these games can't be played there.

Tested by the owner with a Kinect for Xbox 360 (model 1414) on Fedora 44:

- ***Fable: The Journey*** is playable. Getting the game's attention, Kinect ID sign-in and saving, horse brushing, reins and steering all work.
- ***Kinect Sports*** is playable. The hand-cursor menus, signing in, bowling and the stadium crowd area all work, and **players appear as their Xbox avatars**, fully dressed and with animated faces.
- ***Kinect Adventures!*** plays River Rush: jumping and steering the raft by side-stepping both work, and **players appear as their Xbox avatars**.
- ***Kinect Star Wars*** plays.
- ***Dance Central 2*** is playable: menus, songs and scoring all work, and so do its voice commands. Its music needs a [title keys file](#title-keys-file) you supply. Without one it stays on its loading screen after you sign in.

### How it works

Kinect games do their own skeletal tracking and Kinect ID face matching, in code shipped on the disc. The console only supplies the camera feed and a few system services, and that is what this fork adds:

- **The camera.** Depth and color at 640x480 and 30 fps, read straight from the sensor over USB (libusb), and delivered to the game the way the console does.
- **The tilt motor, LED and accelerometer.** Games can aim the sensor at the floor and the player, as on a console.
- **The microphones.** The Kinect's four-microphone array, for voice commands. Its firmware is uploaded to the sensor over USB, as the console does. Without a Kinect, or without the firmware, the PC's microphone stands in.
- **Kinect ID.** The identity data games store, and the links between Kinect IDs and profiles.
- **The Kinect system dialogs.** The pause message and the sign-in prompt, with a hand cursor to press their buttons.
- **Xbox avatars.** Avatars are built from the system avatar asset pack, the same data the console uses. Kinect Sports carries the pack on its disc, and discs with a Kinect system update (such as *Fable: The Journey*) carry a newer one.
  - Bodies, heads with animated eyes, eyebrows and mouths, nose, chin and ear shapes, hair, clothes, shoes, accessories and the avatar's colors are all decoded from it, with the body hidden under clothes as on the console.
  - Games can dress players in their own outfits: *Kinect Sports* puts its sports kits on them.
  - The first game with the pack on its disc installs it, so later avatar games have it too.
  - A profile without an avatar gets one generated from its profile ID, saved to the profile.
- **An avatar editor.** **Profile → (your profile) → Edit avatar…** edits a signed-in profile's avatar with a live preview, and saves it to the profile, so every game shows the same avatar.

### Setting it up

1. Plug the Kinect in with its power and USB adapter. `libusb-1.0` must be installed; most distributions have it.
2. Give your user access to the sensor with the udev rule in [`tools/kinect/`](tools/kinect/). The file explains how to install it. Then replug the Kinect.
3. Copy the game configs from [`game-configs/`](game-configs/) (`4D530A1A` for *Fable: The Journey*, `4D5308C9` for *Kinect Sports*, `4D5308ED` for *Kinect Adventures!*, `4D53090E` for *Kinect Star Wars*, `373307D2` for *Dance Central 2*) into your Xenia `config/` folder. They turn on `allow_nui_initialization`, plus `allow_avatar_initialization` for *Kinect Sports* and *Kinect Adventures!*. On Batocera, the game's **KINECT** and **XBOX AVATARS** advanced options do this instead (see [Installing on Batocera](#installing-on-batocera)).
4. For voice commands, the Kinect's microphones need its audio firmware, which isn't on game discs. Download the Xbox 360 USB system update from Microsoft (`SystemUpdate_17559_USB.zip`) and set `kinect_audio_firmware_path` to the `$SystemUpdate/FFFE07DF00000001` file in it. The sensor forgets the firmware when it loses power, so it's uploaded again whenever a game first listens.
5. Stand about 2-3 m in front of the sensor. *Kinect Sports* doesn't track seated players.

Related settings:

- `kinect_tilt` (on): lets games move the tilt motor.
- `kinect_record_path` and `kinect_playback_path`: record a session to a file and play it back later without a sensor. Recording takes about 22 MB/s.
- `kinect_microphone` (`auto`): where games hear from. `auto` uses the Kinect's microphones, or the PC's recording device if they can't be used. `kinect` or `host` uses only one of them, and `off` hides the microphone array from games.
- `kinect_host_microphone`: the PC recording device to use, by part of its name. Empty uses the default one.
- `kinect_microphone_gain` (8): boosts the Kinect's microphones, which come off USB quieter than games expect.
- `log_kinect`: logs the camera and Kinect service traffic, and every 10 seconds what the microphones hear.
- `avatar_asset_pack_path`: the system avatar package (`FFFE07DF00000002` from a disc's `$SystemUpdate` folder, or *Kinect Sports'* `AvatarAssetPack`), for avatar games whose disc doesn't carry one.

### No Kinect? A webcam can stand in

Without a Kinect, a webcam (USB or a laptop's own) can take its place. Games track players from the Kinect's depth picture, which a webcam doesn't have, so the fork makes one: it finds the player's pose in the webcam's picture with MediaPipe's pose model, and draws a body in that pose as the depth a Kinect would see of them, standing in front of it in an empty room. The games' own trackers then find the drawn body as they would a real player. Color is the webcam's picture, lined up with the body.

1. Run [`tools/kinect/get_webcam_files.sh`](tools/kinect/get_webcam_files.sh). It downloads MediaPipe's pose model and converts it for ONNX Runtime, and downloads ONNX Runtime too unless the system has it (Fedora: `sudo dnf install onnxruntime`). Everything goes in the `kinect` folder of Xenia's storage folder.
2. Copy the game configs as for a Kinect (step 3 above).
3. Stand where the webcam sees you, or sit: when your legs are out of view, standing legs are drawn for you. Where you first settle is the play distance: nearer the webcam than `kinect_webcam_distance`, you stand that far from the Kinect; further back, as far as you are from the webcam (up to 3.6 m), and the game's tilt then leaves room above your head for raised arms and jumps, as a real Kinect's does. Stepping toward or away from the webcam from there, sideways and jumping all come through.
4. Press **F9** (or **View > Kinect View**) for the **Kinect view**: what the game sees and the players it tracks, the webcam's picture with the pose found in it, and advice on aiming the webcam or where to stand. From the game list it opens in a window of its own, so you can aim the webcam and find your spot before starting a game; it closes as the game starts and comes back in the game's corner if you keep it on. It works with a Kinect too.

Related settings:

- `kinect_camera` (`auto`): `auto` uses a Kinect, or a webcam without one. `kinect` or `webcam` uses only one of them.
- `kinect_webcam`: the webcam to use, by part of its name. Empty uses the first one.
- `kinect_webcam_fov` (70): the webcam's field of view along its long side, in degrees.
- `kinect_webcam_rotation` (0): how far the webcam's picture is turned clockwise, 0, 90, 180 or 270. A webcam on its side (90 or 270) sees a standing player head to toe from much nearer. The Kinect view (F9) shows the picture the right way up when this is right.
- `kinect_webcam_distance` (2.6): the nearest the player stands from the Kinect, in meters (see step 3).
- `kinect_webcam_player_height` (1.70): how tall the player is, in meters.
- `kinect_webcam_models_path` and `kinect_onnxruntime_path`: where the pose models and ONNX Runtime are, if not in the `kinect` folder.
- `kinect_view`: shows the Kinect view from the start.

### Limits

- **Linux only**, and only the original **Kinect for Xbox 360 (model 1414)**. The Xbox One Kinect isn't supported.
- **A webcam sees one player.** Depth toward and away from it is estimated from one picture, so it's rougher than a Kinect's. The tilt motor is simulated.
- **Five games tested, all playable.** Other Kinect games may reach parts that aren't implemented yet.
- **The microphones skip the sensor's own processing.** Games get the four microphones and their average, not the sensor's beamformed mix, which needs the console's Kinect audio calibration. Dance Central 2's voice commands work with this.
- **Avatars are still missing some details.** Height and weight aren't applied yet. The editor only offers the items in the avatar pack, not marketplace or award items.
- **On Batocera, the Kinect camera works.** Its microphones and the webcam stand-in haven't been tried there yet.

## Key changes

Unless noted, every new behavior is controlled by a configuration option (cvar), so it can be turned off if it causes trouble.

### Rendering accuracy

- **Texture fetch offsets at the sampled mip level** (`texture_fetch_offsets_at_lod`, on). Xenia scaled texel offsets by the base texture size even when sampling a smaller mip; upstream already had a FIXME about this.
  - In *Fable III*, the depth-pyramid reducer then copied one corner texel per level instead of a conservative minimum. The game's GPU culling hid castle walls and objects behind trees, so they flickered in and out.
  - Fixed at the root, with no game-specific workaround. Correct culling draws more, so busy areas can run a little slower than before.
- **Per-shader depth bias** (`shader_depth_bias`). This is for content that relies on exact ties in the 360's 24-bit depth. *Fable II*'s dog fur shells flicker without it; a recommended config is in [`game-configs/`](game-configs/).
- **Occlusion queries no longer count Xenia's own copies between render targets.** A query that began right after a clear also counted the full-screen draw that copies the cleared data into the next render target. *Fable II* measures how much of the moon is visible this way, so its glow showed at full strength through trees and hills.
- **Vertex shader dot products are rounded once** (`alu_dot_products_round_once`, on). Each product is rounded like a multiplication and the sum once, so two shaders computing the same value with different instructions agree. *Fable II* draws its bending plants twice with different shaders, and a last-bit difference showed as white or blue patches on plants next to the hero and the dog. This needs 64-bit float support on the GPU.
- **Render-to-texture readback can no longer hang or crash when the GPU can't map guest memory directly.** On AMD/RADV, GPU output read back by the CPU was copied into memory the game had just protected. The copy faulted while holding the emulator's global lock and hung the game on a loading screen.
- **A clear warning when Vulkan falls back to a software renderer** (for example llvmpipe, after a driver update without a reboot), instead of a silent black screen. Hardware GPUs are now always preferred.
- **A warning when the Vulkan pipeline cache was made by another driver version.** After a driver update, pipelines are rebuilt during play, which shows up as brief flashing or missing objects.

### Performance

- **Upload hoisting** (`vulkan_hoist_shared_memory_uploads`, on). CPU-to-GPU memory uploads that nothing earlier in a submission used are moved to its start, instead of ending the render pass for each one.
  - *Fable II* gameplay went from **28.4 to 42.6 fps** on the T2000 in the owner's A/B test.
- **Skipping unused stencil-bit passes** (`vulkan_skip_unused_transfer_stencil_bits`, on). This applies on GPUs without `VK_EXT_shader_stencil_export`, such as NVIDIA.
  - Copies into depth targets need 8 extra draws for the stencil bits. A small compute pass now finds which bits are actually set, and conditional rendering skips the draws for bits that aren't.
  - This saves about 0.6 ms per frame in *Fable II*.
- **A lock-free guest clock.** Upstream's guest clock dropped the fractional tick on every read, so games that poll the timebase saw guest time run slow: **7.8% slow** in the new `clock_test`. Reading the clock also took a lock on a hot path.
- **Scheduling fixes:** sub-millisecond guest waits and absolute timeouts are handled correctly, multi-object waits use a futex, and spinning guest threads re-check their timeouts without extra system calls.

### Compatibility

- **Title keys.** Games can decrypt with keys they hand the console (`XeKeysSetKey`, `XeKeysAesCbc`). Where the console uses a different key from the one handed over, as for *Dance Central 2*'s songs, you supply both in a [title keys file](#title-keys-file). This fork includes no keys.

### Linux and Batocera

- **Runs on Batocera 43 and other distributions with an older glibc and C++ runtime.** The `XENIA_PORTABLE_LINUX` build option links the C++ runtime statically, binds the few glibc 2.43-only symbols to older versions and drops the PCRE2 dependency.
- **Batocera integration** ([`tools/batocera/`](tools/batocera/)). It adds **xenia-edge** as a third Xbox 360 emulator choice in EmulationStation, next to Batocera's Wine-based Xenia builds.
  - It goes through Batocera's own launcher, so controllers, the hotkey exit, power and video modes all keep working.
  - Everything is installed under `/userdata`, so it survives Batocera updates, and saves are shared with the Wine builds.
  - **One command installs it** from this fork's releases; see [Installing on Batocera](#installing-on-batocera).
  - **Advanced game options.** Hold A on a game and choose *Advanced game options*: Xenia Edge gets its own menu (resolution and scaling, anti-aliasing, frame rate limit, MangoHud, render target path, occlusion queries, texture cache limits, and Kinect and avatars, to turn on per game). Options that mean the same as for Batocera's Xenia Canary share its settings.
- **X11-only GTK builds work.** Batocera's GTK has no Wayland backend, and the window code called a Wayland function on startup.
- **The picture no longer freezes while the game keeps running.** Repaint requests from the GPU thread could race with the UI thread whenever an overlay, such as an achievement pop-up, was on screen, and get lost for good.
- **Starting in fullscreen hides the menu bar** on Linux.
- **Reliability fixes:**
  - SDL no longer swallows SIGTERM/SIGINT.
  - Crashes write a backtrace to the log.
  - The pipeline cache is saved atomically, per GPU, every minute.
  - GPU staging buffers are freed without draining the GPU.
  - A warning appears when `vm.max_map_count` is too low for demanding games; the Batocera launcher raises it automatically.
  - The in-game menu no longer renders its text as black boxes when the only CJK font installed is one the UI can't load.

### Diagnostics for investigating problems

- **`log_fps`:** every few seconds, logs the frame rate, the longest frame (split into waiting for the guest, guest waits and GPU waits), GPU time by kind of work, render target copy statistics, readback statistics and how many frames are queued.
- **Shift+F12:** saves a burst of 90 frames as PNGs, with a per-draw log for each frame (shaders, texture bindings, resolves, CPU readbacks).
- **Cvars for deeper investigation:** `log_function_disassembly` (logs the PPC, IR and x64 of one guest function), `perf_map` (lets `perf` name JIT code), `log_shared_memory_range` and `shader_texture_fetch_zero`.
- **Shader cache merging:** [`tools/merge_shader_storage.py`](tools/merge_shader_storage.py) merges one machine's shader and pipeline storage into another's, so a new machine can start with pipelines already known.

### Game-specific files

These are separate from the code, and every patch is **off by default**. Copy what you want into your Xenia storage folder.

- [`game-patches/`](game-patches/) holds patches for *Fable II* and *Fable III*. They sit alongside the community [game-patches](https://github.com/xenia-canary/game-patches) files, because Xenia merges every patch file for a game.
  - A working *Fable II* Collector's Edition unlock. The community version crashes this game version when the Guild Cave loads.
  - A *Fable III* Limited Collector's Edition unlock. It is new, and its in-game result is not yet confirmed.
  - The *Fable II* Realtime Texture Morphing patch, from himdo's research. In this fork it is only needed if `readback_resolve` is off.
- [`game-configs/`](game-configs/) holds recommended per-game settings for *Fable II* and the Kinect games.

### Title keys file

Some games hand the console a key, then decrypt their own data with a different key that the console's hypervisor makes from it. How the hypervisor does that isn't known, so Xenia can't. *Dance Central 2* works this way for its music. Without the right keys its menu music never decodes, and it stays on its loading screen.

**This fork doesn't include these keys or say where to get them.** If you have them, list them in a title keys file and Xenia uses them when a game sets one. Whether you may obtain and use them depends on the law where you live.

- **Where:** `keys/title_keys.toml` in your Xenia storage folder (on Linux, usually `~/.local/share/Xenia/keys/title_keys.toml`), or any file named by the `title_keys_path` option.
- **Format:** TOML, with one `[[title_key]]` entry per key:

  ```toml
  [[title_key]]
  set = "000102030405060708090A0B0C0D0E0F"  # the key the game hands the console
  use = "F0E0D0C0B0A090807060504030201000"  # the key the console uses instead
  ```

  Each value is the key's 16 bytes as 32 hexadecimal digits, first byte first, with no spaces or `0x`. Upper and lower case both work. The values above are placeholders. *Dance Central 2* needs four entries.
- **Finding a game's `set` values:** when a game sets a key the file doesn't list, the Xenia log shows the value, for example `XeKeysSetKey: the title set key 0xE0 to 000102…, which the title keys file doesn't list.`
- **Checking the file:** the log says how many keys Xenia read from it, and names the line of any entry it couldn't use.
- Xenia reads the file the first time a game sets a key, so restart Xenia after changing it.

## Known issues

- *Fable II* can still show a small white or blue patch on a plant next to the hero or the dog, less often than before. The flashing characters seen on NVIDIA and the moon's glow through hills are fixed.
- AMD/RADV can't map the emulator's guest memory directly (`VK_EXT_external_memory_host` rejects shared memory). Readback therefore goes through an extra copy, which is safe but slower than on NVIDIA.
- These changes were tested on the games listed above only. Everything else is as upstream left it, for better or worse.

## Installing on Batocera

For Batocera 43 on an x86-64 PC with a Vulkan GPU. On the Batocera machine, as root (log in over SSH, or open a terminal on it), run:

```sh
curl -fsSL https://github.com/dcwestra/xenia-edge/releases/latest/download/install-batocera.sh | sh
```

It downloads the latest [release](https://github.com/dcwestra/xenia-edge/releases) and checks that every library the emulator needs is on the system and that it fits Batocera's launcher. Then it adds **xenia-edge** as an Xbox 360 emulator. If a check fails, nothing is changed. Restart EmulationStation afterwards (**Main menu → Quit → Restart EmulationStation**) for it to show up.

- **Choosing it.** For one game, set *Emulator* to **xenia-edge** in the game's advanced options. For every Xbox 360 game, set it under **Game settings → Per system advanced configuration → Xbox 360**.
- **Kinect games.** In the game's advanced options, set **KINECT** to *Enabled*, and **XBOX AVATARS** too for *Kinect Sports* and *Kinect Adventures!*. Batocera runs games as root, so the udev rule isn't needed. For voice commands, put the firmware file from step 4 of [Setting it up](#setting-it-up) on the machine and set `kinect_audio_firmware_path` to it in `/userdata/system/configs/xenia-edge/xenia-edge.config.toml`.
- **Updating.** Run the same command again. The binary it replaces is kept as `xenia_edge.previous`.
- **Options**, after `sh -s --` (for example `... | sh -s -- --check`): `--check` checks everything but changes nothing, `--restart-es` restarts EmulationStation when done, `--release <tag>` installs an older release, and `--uninstall` removes it again, keeping settings, saves and caches.
- **Where things are.** Settings and patches: `/userdata/system/configs/xenia-edge`. Logs: `/userdata/system/logs/xenia-edge`. Saves: `/userdata/saves/xbox360`, shared with Batocera's own Xenia builds.

## Building

Linux needs clang. See [docs/building.md](docs/building.md) for dependencies.

```sh
./xb setup
./xb build --config=release
```

### Building for Batocera (or another older distribution)

1. Configure a separate build tree with the portable option, generate its `version.h`, and build:

    ```sh
    cmake -S . -B build-batocera -G "Ninja Multi-Config" \
          -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ \
          -DXENIA_PORTABLE_LINUX=ON
    python3 -c "import importlib.util as u; s = u.spec_from_file_location('xb', 'xenia-build.py'); m = u.module_from_spec(s); s.loader.exec_module(m); m.generate_version_h('build-batocera')"
    cmake --build build-batocera --config Release --target xenia-app
    ```

    If your toolchain has no static `libstdc++.a` (Fedora: package `libstdc++-static`), unpack one somewhere and pass `-DXENIA_PORTABLE_LINUX_STATIC_LIB_DIR=<directory>`.

    [`tools/batocera/build.sh`](tools/batocera/build.sh) does all of this step, with the static `libstdc++.a`'s directory in `STATIC_LIB_DIR`.

2. Install it on a Batocera machine reachable over SSH:

    ```sh
    tools/batocera/deploy.sh <ssh host> [local Xenia storage folder to copy patches/ and config/ from]
    ```

    The script first checks that the binary will load there: glibc 2.40 at most, and a static C++ runtime. Files it would replace are kept as backups.

3. Restart EmulationStation, then choose **xenia-edge** as the emulator for a game or for the whole Xbox 360 system.

To make a release for [`install.sh`](tools/batocera/install.sh) instead, commit, build, and run `tools/batocera/package.sh`. It writes the archive, its checksum and `install-batocera.sh` into `build-batocera/release/`, to attach to a GitHub release.


# Kinect webcam colour fix — patch for `dcwestra/xenia-edge`

Fork: `komilsadeghi/xenia-kinect` (branch `edge-linux`)
Parent: `dcwestra/xenia-edge` (branch `edge-linux`)
Upstream: `xenia-project/xenia`

Everything here is **one file**: `src/xenia/kernel/nui/pscam_device.cc`.
No other file, no build-system change, no new dependency.

## What the patch changes

1. **Format of the colour frame handed to the title** (`BayerToYuv422`).
   The title's NUI runtime only accepts a 640x480 colour buffer at 16 bits a
   pixel — YUV 4:2:2, chroma first (`U Y0 V Y1`), in video range (16–235 luma,
   16–240 chroma). The webcam stand-in was handing over an 8-bit Bayer mosaic
   instead, which the runtime records and never displays. The mosaic is now
   demosaiced (GB/RG) and converted to that YUV, BT.601.

2. **The title's gains are no longer applied** (`ViewColorFrame`).
   `settings.gains` is the console camera's own exposure control, raised until a
   face looks bright enough. A webcam has already exposed and white-balanced
   the picture, so applying the title's gains again just kept darkening every
   frame the title judged too dim (they ran away to 32.0 32.0 32.0 in a test
   session).

3. **The title's colour window is ignored** (`const bool window = false;`).
   A title's window means "hand me the quarter of the picture around the face
   I found, at twice the size". Titles that show players the picture — Kinect
   Adventures' photos and its in-game view — got that zoomed crop instead of the
   room, and a crop centred on the detected face moves and zooms on its own, so
   the picture size changed under the player. A webcam is already framed for the
   player, so the whole frame is always delivered — still registered to depth,
   still at the size the webcam gave it.

## How to apply it to your fork

```bash
git clone https://github.com/komilsadeghi/xenia-kinect.git
cd xenia-kinect
git checkout edge-linux

# option A — apply the patch
git apply /path/to/0001-kinect-webcam-colour.patch

# option B — just copy the file over
cp /path/to/row/src/xenia/kernel/nui/pscam_device.cc src/xenia/kernel/nui/pscam_device.cc

git diff --stat          # should show exactly 1 file changed
git add src/xenia/kernel/nui/pscam_device.cc
git commit -m "nui/pscam: fix webcam colour frames for Kinect titles

Hand the title a real 640x480 YUV 4:2:2 (U Y0 V Y1, video range) frame
instead of the webcam's 8-bit Bayer mosaic, which the NUI runtime rejected.
Stop applying the title's gains, which are the camera's own auto-exposure
and only darkened an already exposed webcam picture. Ignore the title's
colour window, which delivers a 2x zoomed crop around the tracked face and
made the in-game picture change size and lose the player's movement.

Tested on Fedora 44 (KDE, Wayland) with xenia_edge and Kinect Adventures."
git push origin edge-linux
```

Then open the PR from `komilsadeghi:edge-linux` into `dcwestra:edge-linux`
(GitHub shows a "Compare & pull request" banner right after the push; see the
main instructions for the URL).

## Build (Linux)

Same as the parent repo: `./xb slang` then configure and build `xenia-app`;
the binary is `build/bin/Linux/Release/xenia_edge`. See `bild/` for the
ready-made AppImage.



## Credits

- [Xenia](https://github.com/xenia-project/xenia), [Xenia Canary](https://github.com/xenia-canary/xenia-canary) and [Xenia Edge](https://github.com/has207/xenia-edge), whose developers built the emulator this fork changes.
- [himdo/Fable-2-Recomp](https://github.com/himdo/Fable-2-Recomp) (MIT), for the *Fable II* texture-morphing and dog-fur findings, and just-harry for the morphing diagnosis.
- [DanielCoffey1/Fable-III-PC](https://github.com/DanielCoffey1/Fable-III-PC), whose research pointed at the *Fable III* visibility shader. Only its findings were used, no code.
- The [game-patches](https://github.com/xenia-canary/game-patches) community.
- Davi Carlos's [kixenia](https://github.com/davicarlos/kixenia), whose Kinect audio code (BSD) and notes on xam and the Kinect's audio firmware (CC BY 4.0) the microphone support follows.
- [libfreenect](https://github.com/OpenKinect/libfreenect), for the Kinect's USB protocols.

## License

Same as upstream: BSD, see [LICENSE](LICENSE). Third-party components keep their own licenses.

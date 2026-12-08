---
name: ps4-patches
description: >-
  Create and improve the GoldHEN game patches in this repository (the XML files in /data/GoldHEN/patches on a PS4, reached over FTP): low-resolution patches (720p, 540p, 360p, scale percentages), FPS patches, and turning patches on or off on the console. Use when asked to add a game, make or change a resolution or FPS patch, port a patch to another game version, diagnose a patched game that crashes or shows a wrong picture, or check which patches are on. Also in Spanish: "haz un parche de 540p", "baja la resolución de <juego>", "agrega <juego> al repo".
---

# GoldHEN game patches on the PS4

GoldHEN applies patches to a game's memory when the game boots. Each game has one XML file on the console; each patch inside it has an on/off switch stored in a separate small file. The format below was read from the GoldHEN patch database build 2024-06-11 (296 files, 1310 patches), and the switch hash rule was checked against every switch file on a console.

This repository holds one folder per supported game under `games/`, each with its `<TITLEID>.xml`, a bilingual guide and, where a game needed investigation, a `NOTES.md` with the addresses and what was tried. Read the game's `NOTES.md` before changing its patches, and write one for every new game.

Use the helper for every step that touches the console:

```
PS4_HOST=<console address> python3 skills/ps4-patches/scripts/ps4patch.py <command>
```

| Command | What it does |
|---|---|
| `pull` | Mirror the console's patches into `work/mirror` |
| `list CUSA00900` | Patches in a file, with on / off / new state |
| `find 'resol' --lines` | Search names and titles across the mirror, with patch lines |
| `derive FILE --from NAME --name NEW --res WxH` | Clone a width/height resolution patch at another resolution |
| `check FILE` | Validate before uploading |
| `push FILE [--as ID ...]` | Back up the console copy, upload, read back and compare |
| `enable FILE NAME` / `disable FILE NAME` | Write the switch file for one patch |
| `eboot TITLEID OUT --wait 30` | Download the decrypted executable of a running game |
| `shots DIR [--title ID]` | Download the screenshots taken on the console |

Ask the user for the console's address and pass it as `PS4_HOST`; the GoldHEN FTP server listens on port 2121 and takes anonymous logins. Run `pull` first in a session: the mirror is what `list` and `find` read. `FILE` can be a path or a title id, which is looked up in `games/*/` first and then in `work/`. The `work/` folder (mirror, backups, scratch copies) is ignored by git.

## Where things are on the console

```
/data/GoldHEN/patches/xml/<TITLEID>.xml        one file per title id
/data/GoldHEN/patches/settings/0x<hash>.txt    "1\n" or "0\n", one per patch
/data/GoldHEN/patches/misc/patch_ver.txt       database build date
/data/GoldHEN/config.ini                       [PluginLoader] Game_Patch_Enabled = 1
```

- The file is named after the title id of the **installed** game (Bloodborne USA is `CUSA00900`). Regional copies (`CUSA00207.xml`, …) are byte-identical files that list every id in `<TitleID>`; only the one matching the installed game is read. Push to the others with `--as` only if asked.
- Patching is done by GoldHEN itself. `game_patch.prx` in `/data/GoldHEN/plugins` is the same code as a plugin and does not need to be loaded.
- Updating patches from the GoldHEN menu replaces the xml folder with the official database, so custom patches disappear. `push` keeps a backup of what it replaced in `work/backup/`; push the file from `games/<game>/` again after an update.

## File format

```xml
<?xml version="1.0" encoding="utf-8"?>
<Patch>
    <TitleID>
        <ID>CUSA00900</ID>
    </TitleID>
    <Metadata Title="Bloodborne"
              Name="Resolution Patch (720p)"
              Note="Optional text shown in the menu.\nLiteral backslash-n for a line break."
              Author="..."
              PatchVer="1.0"
              AppVer="01.09"
              AppElf="eboot.bin">
        <PatchList>
            <Line Type="bytes32" Address="0x055289f8" Value="0x00000500"/>
        </PatchList>
    </Metadata>
    <!-- more <Metadata> blocks, one per patch -->
</Patch>
```

- `AppVer` must equal the game's installed version (`01.09`), or be `mask` to apply to any version (used with pattern lines).
- `AppElf` is the executable the patch targets. Almost always `eboot.bin`; some games ship several (`big4-mp.elf`, `bh1hd.elf`).
- `Note` is optional. Escape `&`, `<`, `"` as XML entities.

### Line types

Addresses are virtual addresses with the image at base `0x400000` (GoldHEN turns address randomization off), so they match a disassembler loaded at that base. Lowest address in the whole database: `0x401c22`.

| Type | Address | Value | Written as |
|---|---|---|---|
| `byte` | `0x…` | `0x75` | 1 byte |
| `bytes16` / `bytes32` / `bytes64` | `0x…` | `0x00000500` | the number, little-endian (`00 05 00 00`) |
| `bytes` | `0x…` | `b880070000` | those bytes, in that order (machine code goes here) |
| `float32` | `0x…` | `0.67` | IEEE float |
| `utf8` / `utf16` | `0x…` | text | the string |
| `mask` | byte pattern, `??` = any | hex bytes | at the first match, plus optional `Offset="+6"` |
| `mask_jump32` | byte pattern | hex bytes | code cave: needs `Target` (pattern of the cave location) and `Size` (bytes replaced at the source, at least 5); optional `Offset` |

Always write `bytesNN` values with `0x`. A few official patches write `Value="1280"` bare and it is not established whether that is read as decimal or hex. `float64` is assumed to exist but never appears in the database.

Two enabled patches that write the same address both apply; the later one in the file wins. When making a variant of a patch, switch the original off.

## The on/off switch

The settings file name is a 64-bit hash of the patch's identity:

```
h = 5381
for each string in (Title, Name, AppVer, "/data/GoldHEN/patches/xml/<TITLEID>.xml", AppElf):
    for each byte c:  h = (h * 33) XOR c      (mod 2^64)
file = /data/GoldHEN/patches/settings/0x%016x.txt   containing "1\n" or "0\n"
```

Consequences:

- Renaming a patch or changing its `AppVer` gives it a new switch, which starts **off**. Editing only the `<Line>` values keeps the switch as it was.
- A new patch needs `enable`, or the user turns it on from the game's Options → GoldHEN patch menu.
- The same patch under another title id has a different hash, because the path is part of it.
- Patches load when the game boots: close and reopen the game after any change.

## Workflow

1. `pull`, then `list <TITLEID>` to see what exists and what is on.
2. Confirm the installed game version matches the patch's `AppVer` (game icon → Options → Information). Offsets from one version are wrong on another.
3. For a new game, copy its stock file from `work/mirror/xml/` to `games/<game>/<TITLEID>.xml` and edit that copy; never edit the mirror. `derive` writes to `work/custom/` unless `-o` names the game's file.
4. Add the variant as a **new `<Metadata>` block with its own Name**, leaving the original intact so the user can switch back.
5. `check`, then `push` and `enable`/`disable`. These change the console: do them when the user asked for the patch to be installed, and say what was switched.
6. Tell the user to restart the game, then ask for a screenshot (SHARE button) and fetch it with `shots`. Screenshots are far more reliable than descriptions: "it is in a corner" can mean several different things. Nothing about picture quality or stability can be confirmed without the console.
7. When a patch is confirmed, add or update the game's folder: the XML, a guide in English and Spanish with the user's screenshots, a `NOTES.md`, and the row in the supported-games table of the root `README.md`. Keep experimental names and failed variants out of the committed XML.

## Recipes

Find a model first: `find '<game or kind>' --lines`. The database has roughly 100 distinct resolution patches and they fall into three families.

### 1. Width and height stored as integers (most common)

Two 32-bit numbers, usually 4 bytes apart, in data or as instruction immediates.

```
Mad Max          bytes32 0x00e8ef48 0x00000500     bytes32 0x00e8ef4c 0x000002d0
Dark Souls III   bytes   0x05d22d84 00050000d0020000
God of War       mask "c7 05 ?? ?? ?? ?? 80 07 00 00" Value="00050000" Offset="+6"
```

Change the two numbers. `derive` does this for `bytes32` values and for little-endian occurrences inside `bytes`/`mask` values, and prints each change for review.

| Resolution | Width | Height | Width LE | Height LE |
|---|---|---|---|---|
| 1920×1080 | `0x780` | `0x438` | `80070000` | `38040000` |
| 1600×900 | `0x640` | `0x384` | `40060000` | `84030000` |
| 1280×720 | `0x500` | `0x2d0` | `00050000` | `d0020000` |
| 960×540 | `0x3c0` | `0x21c` | `c0030000` | `1c020000` |
| 854×480 | `0x356` | `0x1e0` | `56030000` | `e0010000` |
| 640×360 | `0x280` | `0x168` | `80020000` | `68010000` |

Prefer 960×540 when the user just wants "lower than 720p": it is exactly half of 1080p, so the upscale is clean. 854 is not a multiple of 8 and some engines misbehave with such widths; if 854×480 shows artifacts or crashes, try 848×480 (`0x350`).

First find out **which** size the patch changes. If it is the screen buffer the game registers with the system (`sceVideoOut`), nothing under 1280×720 can work: the system refuses the buffer and the game closes at boot with CE-34878-0.

### Going below 720p

The method that worked, in the order to try it:

1. Lower the size values and boot. If the game closes at boot, the values feed the screen buffers; capture the crash (see below) to find the buffer-creation code.
2. Keep the game's own idea of the screen small and force only the size passed when the buffers are registered with the system to 1280×720. Pinning the game's *stored* screen size to 720p instead undoes the whole change, because rendering follows that stored size.
3. Ask for a screenshot. If the picture now sits unstretched in the top-left corner, the render is small and only the final copy is missing a scale.
4. Stretch with the shared `gnmscale/CornerStretch.fx` (GnmScale plugin, ReShade tab). Add a technique to that file if the game needs a corner size it does not have yet; the scale is `corner size / frame size`. Name the patch so it says it needs the stretch, and put the technique name in the patch's `Note`.

`games/bloodborne/NOTES.md` is the worked example, with every address and the variants that did not work.

### Diagnosing a crash

The console's log stream is on TCP port 3232 (`nc $PS4_HOST 3232 > work/klog.txt`, start it before the user launches the game). A crash prints the signal, registers, `rip` and a backtrace of addresses in the same `0x400000`-based numbering as the patches, so they can be looked up directly in the decrypted `eboot.bin` (disassemble with capstone; map address → file offset with the ELF program headers).

Not every `80 07 00 00` in a resolution patch is the render size. Bloodborne's 720p patch sets the buffer to 1280×720 at `0x055289f8/fc` and separately hard-codes **1920×1080** (`mov eax, 1920` / `mov eax, 1080`) at `0x01a44c55` and `0x01a452c7` so the interface is still laid out for a 1080p screen. For another resolution only the first two lines change:

```
derive CUSA00900 --from "Resolution Patch (720p)" --name "Resolution Patch (480p)" --res 854x480
```

### 2. A scale factor stored as a float

```
Dragon Age: Inquisition   float32 0x01306896 0.67          (fraction of native)
Resident Evil 2           bytes32 0x043c62d7 0x3f2b851f    (the same 0.67, written as raw bits)
Crash N. Sane Trilogy     float32 at two addresses, both must match
Unreal Engine 4 games     percentage: c7 40 04 <float> = 66.7, 50.0, 100.0
```

Change the number. Fraction for a target height on a 1080p game: 0.83 → 900p, 0.67 → 720p, 0.5 → 540p, 0.444 → 480p. Check from the game's other variants whether it wants a fraction (`0.67`) or a percentage (`66.7`). When the float is embedded in a `bytes` value, encode it little-endian: `struct.pack('<f', 66.7).hex()`.

Useful raw values: 0.5 `0000003f`, 0.67 `1f852b3f`, 50.0 `00004842`, 66.7 `66668542`, 100.0 `0000c842`.

### 3. Master code plus variants

Some games need a code cave first ("Resolution Patch (Master Code)", "ENABLE FIRST") that makes the game read the scale from a fixed place; the variants then overwrite one float inside it (Final Fantasy VII Remake: `c7400400003442` at `0x0569d7d8`, the last four bytes are the float). A new variant is a copy of an existing one with those four bytes changed, and it only works with the master code on.

### 4. A scale index in the game's own settings (Red Dead Redemption 2)

Some console builds keep the PC version's graphics settings, including a resolution scale. Then nothing has to be forced on the screen buffers and no outside stretch is needed: the game scales its 3D scene and keeps the interface sharp. Red Dead Redemption 2 1.32 is this case; the addresses, the settings table and what each partial patch did are in `games/red-dead-redemption-2/NOTES.md`.

What carries over to other games:

- **Look for the settings names.** Strings such as `scalingMode`, `motionBlur`, `ssao`, `taa` next to each other mean the settings block is there. The parser's member table (name hash plus a type byte per entry) gives the order and type of the fields; lay them out with normal alignment and anchor the result on one field whose offset is known. Check it against the access widths in the function that applies the settings: byte reads must land on bools, `vmovss` on floats.
- **Set the value in the live settings, not only where it is consumed.** Forcing just the render-size calculation gave a small scene drawn unscaled in a corner; replacing just the copy to the global did nothing. The working patch writes the value into the settings node at the moment the game applies its settings (a jump to a code cave that does `mov dword [node+offset], N` and then the displaced instructions) and also forces it where the size is computed.
- **Code caves.** The zero-filled tail of the code mapping, between the end of the first segment's file data and the next page boundary, is executable and safe to write with `bytes` lines. A cave cannot write to itself at run time, so it has no variables.
- **Several switchable settings through one hook.** A "master code" patch hooks the apply function once and jumps to a cave of fixed-size slots filled with `nop`; every other patch fills its own slots with one `mov [node+offset], value` each. Patches that are off leave `nop`s. Keep the master block first in the file and generate the whole set with a script so slot addresses stay consistent.
- **A lower resolution does not always buy frame rate.** On a base console this game ran no faster at 360p than at 540p and the settings patches moved it by 1 or 2 fps: the CPU was the limit. Measure before adding more GPU-side patches.

### Other kinds

- **FPS**: usually a frame-time float (`0.016666667` = 60, `0.033333333` = 30), a flip-rate/vsync argument (`be 01 00 00 00` = 30 fps cap), or a `jz`→`jmp` (`74`→`eb`). Unlocking FPS without delta-time fixes speeds up the game logic in many engines; the database notes say when.
- **Skip intro, disable an effect, debug menus**: overwrite a call or branch with `90` (nop), `eb` (jump always), `c3` (return), `b8 01 00 00 00` (`mov eax,1`) or `31 c0` (`xor eax,eax`). Keep the byte count of the instruction being replaced.

## When the game has no patch

A value can only be changed once its address is known. In order of effort:

1. Search for an existing patch: the official [GoldHEN Patch Repository](https://github.com/GoldHEN/GoldHEN_Patch_Repository), then community collections. A patch for another version of the same game gives the byte pattern to look for, even though its addresses are wrong.
2. Port by pattern: with a decrypted `eboot.bin` of the installed version, find the same instruction bytes and take the new address (file offset → address via the ELF program headers, plus `0x400000`), or write the patch as a `mask` line with `AppVer="mask"` so it survives updates.
3. Find it from scratch in a disassembler (Ghidra with the image base at `0x400000`): look for `80 07 00 00` near `38 04 00 00`, or for calls that set up the video output and render targets.

The console's FTP server accepts a raw `DECRYPT` command that toggles decrypting executables on download (reply `200 SELF decryption enabled.` / `disabled.`; it is not listed by `FEAT`). The game's files are only mounted while the game runs, under `/mnt/sandbox/pfsmnt/<TITLEID>-patch0/eboot.bin` (update) or `-app0` (base), so ask the user to start the game first; the `eboot` command waits for it, toggles decryption and downloads the file (slow: about 90 KB/s was measured, so a 94 MB executable takes over 15 minutes). Keep executables in `work/`, never in a game's folder: they are copyrighted game code. Do not guess addresses without the executable. A wrong address at best does nothing and at worst crashes the game at boot; the fix is to switch the patch off.

## Reporting back

State which file and title id changed, which patches are now on and off, where the backup is, and that the result is untested until the user boots the game. The project's goal is a steadier frame rate and a cooler console, so when the user reports results ask for the FPS and temperature readings from the GoldHEN overlay and record them in the game's guide only when they were actually measured.

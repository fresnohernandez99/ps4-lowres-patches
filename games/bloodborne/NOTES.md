# Bloodborne 1.09: technical notes

Addresses are for `eboot.bin` of `CUSA00900` version 1.09, with the image at base `0x400000` (the numbering GoldHEN patches use).

## What the patches change

Both low-resolution patches are the stock "Resolution Patch (720p)" with different size values plus two extra lines.

| Address | Stock 720p patch | Low-resolution patch | Meaning |
|---|---|---|---|
| `0x055289f8` | `0x00000500` (1280) | `0x000003c0` (960) or `0x00000280` (640) | screen width the game works with |
| `0x055289fc` | `0x000002d0` (720) | `0x0000021c` (540) or `0x00000168` (360) | screen height the game works with |
| `0x02594aa6` | not present | `b900050000909090` (`mov ecx, 1280`) | width of the buffers registered with the system |
| `0x02594abd` | not present | `b9d0020000909090` (`mov ecx, 720`) | height of the buffers registered with the system |

The remaining 22 lines of the stock patch are unchanged. They hard-code 1920×1080 at `0x01a44c55` and `0x01a452c7` so the interface is laid out for a 1080p screen whatever the buffer size.

## How the game uses these values

- The two size values at `0x055289f8/fc` are read at boot (`0x02196a6b`, `0x02196a7a`) into the descriptor used to create the graphics device.
- The device object (pointer stored at `0x059406c8`) keeps the screen size at offsets `+0x180` and `+0x184`. Rendering code reads the size from there, so the 3D world follows it.
- The screen buffers are created in a loop at `0x02594a20`, which loads the same `+0x180/+0x184` values (`0x02594aa6`, `0x02594abd`) into the descriptor passed to the buffer-creation routine at `0x02ad5a80`. That routine opens the video output and registers the buffers with the system (`0x02ad5e90`).
- The system refuses buffers smaller than 1280×720. With small size values alone the routine fails, its result is used anyway, and the game closes at boot with a read fault at `rip 0x02ad6b02` (called from `0x02594c0b`).
- The two extra lines replace the loads in that loop with constants, so the buffers are 1280×720 while the device still stores the small size.
- The game copies its finished picture into the screen buffer without scaling, so it occupies the top-left corner. The stretch is done outside the game, by `gnmscale/CornerStretch.fx`.

## Variants that did not work

| Change | Result |
|---|---|
| Size values only: 960×540, 854×480, 1024×576, 960×544, 848×480 | Closes at boot (CE-34878-0). Alignment to 16 pixels makes no difference. |
| Percentage table at `0x04b35000`, entry 3 (`0x04b3500c`) from 100 to 75 or 50 | Boots, no visible change. |
| Small size values, device descriptor forced to 1280×720 at `0x02196a6b` / `0x02196a7a` | Menu and interface small in a corner, 3D world at full 720p. |
| The same, plus frame-start viewport forced to 1280×720 at `0x02358554` | Everything at 720p, even with 320×180 values. |
| Size values at 720p, device descriptor small, the device's stored size forced to 1280×720 through a code cave from `0x025947da` | Everything at 720p: the stored size is what rendering follows. |
| Small size values, stored size forced to 1280×720, frame-start viewport forced | Everything at 720p. |
| The working patch plus frame-start viewport forced at `0x02358554` | 3D world small in the corner, interface full screen. |
| The same plus the 3D scene viewport forced at `0x0042a147` / `0x0042a157` | No change from the previous row. |

## Open

- Stretching inside the game, so GnmScale is not needed. It requires finding and rewriting the final copy of the 3D picture to the screen buffer. Neither viewport above controls it.
- Measured comparison of FPS and temperature between 720p, 540p and 360p in the same spot.

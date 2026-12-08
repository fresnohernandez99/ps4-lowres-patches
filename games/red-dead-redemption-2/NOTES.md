# Red Dead Redemption 2 1.32: technical notes

Addresses are for `eboot.bin` of `CUSA08519` version 1.32, with the image at base `0x400000` (the numbering GoldHEN patches use). The executable is position independent: its first segment has virtual address 0, so a patch address is the virtual address plus `0x400000`.

## Resolution scale

The console build still carries the PC version's graphics settings. One of them, `scalingMode`, is an index into two ratio tables:

| Index | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Ratio | 1/1 | 1/2 | 2/3 | 3/4 | 4/5 | 5/6 | 7/8 | 9/10 | 11/12 | 14/15 | 29/30 |

Indexes 11 to 15 are ratios above 1 (5/4, 3/2, 7/4, 2/1, 5/2). Numerators are at `0x07220660` and denominators at `0x072206a0`, 32 bits each, indexed by `index - 1`.

| Address | Stock code | What it does |
|---|---|---|
| `0x00786846` | `mov eax, [r12+0x13c]` then `mov [0x087ec408], eax` | The settings-apply step copies the index from the live settings node to a global. |
| `0x00587b92` | `mov edx, [0x087ec408]` | The render-size function loads the index, looks up the ratio and writes the scaled size to `0x087ec414` (width) and `0x087ec418` (height). The base size is at `0x087ec40c` / `0x087ec410`. |

A resolution patch writes the index in three places:

| Address | Patch | Why |
|---|---|---|
| `0x0794bf80` | `mov dword [r12+0x13c], N` / `mov eax, N` / `mov [0x087ec408], eax` / `jmp 0x00786854` | Code cave in the zero-filled tail of the code mapping. Sets the index in the live settings node and in the global. |
| `0x00786846` | `jmp 0x0794bf80` and nine `nop` | Sends the apply step through the cave. |
| `0x00587b92` | `mov edx, N` / `nop` | Forces the index where the render size is computed. |

The 360p patch uses index 1 and changes the first denominator (`0x072206a0`) from 2 to 3, turning the game's 1/2 ratio into 1/3.

### What each part does on its own

| Change | Result |
|---|---|
| Only the global store at `0x00786846` replaced by a constant | No visible change. |
| Only the load at `0x00587b92` forced | The scene renders at the small size but is drawn unscaled in the top-left corner of the 1080p frame; cutscenes show further nested boxes. |
| `checkerboardEnabled` (`+0x0e9`) set to 1 together with a resolution patch | Same corner picture on a base PS4: the scaled scene is drawn unscaled in the top-left corner. No checkerboard patch is shipped for this reason. |
| All three lines | Full-screen picture at the scaled size, in gameplay and cutscenes. |

So the stretch to full screen follows the index stored in the live settings node, not the global.

## Unlock FPS

At `0x05853024` the video-output setup computes the flip rate passed to `sceVideoOutSetFlipRate` (`lea esi, [rax-1]` / `test eax, eax` / `cmove esi, eax`, from the global `0x095affd0`, which the apply step fills from the `vSync` setting). The patch replaces those eight bytes with `xor esi, esi` and `nop`, so the rate is always 0 (60 Hz). This is the 1.32 equivalent of the stock 1.29 "Unlock FPS" patch.

## The settings node

The settings-apply function starts at `0x007861e0`. From `0x007863db` on, `r12` points to the live settings node, and the function copies fields from it into the globals the renderer reads.

The order and type of the fields come from the parser member table in the data segment (`0x07efc268` to `0x07efd160`): each entry starts with the case-sensitive Jenkins one-at-a-time hash of the setting's name, followed by a type byte (0 bool, 5 and 6 integer, 7 float, `0x0e` enumeration). The offsets below were computed from those types with normal alignment and anchored on `scalingMode` at `+0x13c`; the access widths used by the apply function match every field it reads. In memory the `advancedGraphics` block comes first, then `graphics`, then `video`.

Quality levels are `kSettingLevel_Low` 0, `Medium` 1, `High` 2, `Ultra` 3. The values the console build uses by default were not read.

| Offset | Setting | Type | Read by the apply step |
|---|---|---|---|
| `+0x0a8` | `advancedGraphics.API` | level / enum, 32-bit |  |
| `+0x0ac` | `advancedGraphics.asyncComputeEnabled` | bool, 1 byte |  |
| `+0x0ad` | `advancedGraphics.transferQueuesEnabled` | bool, 1 byte |  |
| `+0x0b0` | `advancedGraphics.shadowSoftShadows` | level / enum, 32-bit |  |
| `+0x0b4` | `advancedGraphics.motionBlur` | bool, 1 byte | yes |
| `+0x0b8` | `advancedGraphics.motionBlurLimit` | float |  |
| `+0x0bc` | `advancedGraphics.particleLightingQuality` | level / enum, 32-bit | yes |
| `+0x0c0` | `advancedGraphics.waterReflectionResX` | integer, 32-bit | yes |
| `+0x0c4` | `advancedGraphics.waterReflectionResY` | integer, 32-bit | yes |
| `+0x0c8` | `advancedGraphics.waterReflectionSSR` | bool, 1 byte |  |
| `+0x0cc` | `advancedGraphics.waterRefractionQuality` | level / enum, 32-bit |  |
| `+0x0d0` | `advancedGraphics.waterReflectionQuality` | level / enum, 32-bit |  |
| `+0x0d4` | `advancedGraphics.waterSimulationQuality` | integer, 32-bit |  |
| `+0x0d8` | `advancedGraphics.waterLightingQuality` | level / enum, 32-bit |  |
| `+0x0dc` | `advancedGraphics.furDisplayQuality` | level / enum, 32-bit |  |
| `+0x0e0` | `advancedGraphics.maxTexUpgradesPerFrame` | integer, 32-bit | yes |
| `+0x0e4` | `advancedGraphics.shadowGrassShadows` | level / enum, 32-bit | yes |
| `+0x0e8` | `advancedGraphics.shadowParticleShadows` | bool, 1 byte |  |
| `+0x0e9` | `advancedGraphics.checkerboardEnabled` | bool, 1 byte | yes |
| `+0x0ea` | `advancedGraphics.shadowLongShadows` | bool, 1 byte |  |
| `+0x0eb` | `advancedGraphics.directionalShadowsAlpha` | bool, 1 byte |  |
| `+0x0ec` | `advancedGraphics.worldHeightShadowQuality` | float | yes |
| `+0x0f0` | `advancedGraphics.directionalScreenSpaceShadowQuality` | float | yes |
| `+0x0f4` | `advancedGraphics.ambientMaskVolumesHighPrecision` | bool, 1 byte |  |
| `+0x0f8` | `advancedGraphics.scatteringVolumeQuality` | level / enum, 32-bit |  |
| `+0x0fc` | `advancedGraphics.volumetricsRaymarchQuality` | level / enum, 32-bit | yes |
| `+0x100` | `advancedGraphics.volumetricsLightingQuality` | level / enum, 32-bit |  |
| `+0x104` | `advancedGraphics.volumetricsRaymarchResolutionUnclamped` | bool, 1 byte |  |
| `+0x108` | `advancedGraphics.terrainShadowQuality` | level / enum, 32-bit |  |
| `+0x10c` | `advancedGraphics.damageModelsDisabled` | bool, 1 byte | yes |
| `+0x110` | `advancedGraphics.decalQuality` | level / enum, 32-bit | yes |
| `+0x114` | `advancedGraphics.ssaoFullScreenEnabled` | bool, 1 byte |  |
| `+0x118` | `advancedGraphics.ssaoType` | integer, 32-bit | yes |
| `+0x11c` | `advancedGraphics.ssdoSampleCount` | integer, 32-bit |  |
| `+0x120` | `advancedGraphics.ssdoUseDualRadii` | bool, 1 byte |  |
| `+0x124` | `advancedGraphics.ssdoResolution` | level / enum, 32-bit |  |
| `+0x128` | `advancedGraphics.ssdoTAABlendEnabled` | bool, 1 byte |  |
| `+0x12c` | `advancedGraphics.ssroSampleCount` | integer, 32-bit |  |
| `+0x130` | `advancedGraphics.snowGlints` | bool, 1 byte |  |
| `+0x134` | `advancedGraphics.POMQuality` | level / enum, 32-bit |  |
| `+0x138` | `advancedGraphics.probeRelightEveryFrame` | bool, 1 byte | yes |
| `+0x13c` | `advancedGraphics.scalingMode` | level / enum, 32-bit | yes |
| `+0x140` | `advancedGraphics.reflectionMSAA` | integer, 32-bit |  |
| `+0x144` | `advancedGraphics.lodScale` | float | yes |
| `+0x148` | `advancedGraphics.grassLod` | float | yes |
| `+0x14c` | `advancedGraphics.pedLodBias` | float | yes |
| `+0x150` | `advancedGraphics.vehicleLodBias` | float | yes |
| `+0x154` | `advancedGraphics.sharpenEnabled` | bool, 1 byte |  |
| `+0x158` | `advancedGraphics.sharpenIntensity` | float |  |
| `+0x15c` | `advancedGraphics.treeQuality` | level / enum, 32-bit | yes |
| `+0x160` | `advancedGraphics.deepsurfaceQuality` | level / enum, 32-bit |  |
| `+0x164` | `advancedGraphics.treeTessellationEnabled` | bool, 1 byte | yes |
| `+0x168` | `graphics.tessellation` | level / enum, 32-bit | yes |
| `+0x16c` | `graphics.shadowQuality` | level / enum, 32-bit | yes |
| `+0x170` | `graphics.farShadowQuality` | level / enum, 32-bit |  |
| `+0x174` | `graphics.reflectionQuality` | level / enum, 32-bit | yes |
| `+0x178` | `graphics.mirrorQuality` | level / enum, 32-bit |  |
| `+0x17c` | `graphics.ssao` | level / enum, 32-bit | yes |
| `+0x180` | `graphics.textureQuality` | level / enum, 32-bit |  |
| `+0x184` | `graphics.particleQuality` | level / enum, 32-bit | yes |
| `+0x188` | `graphics.waterQuality` | level / enum, 32-bit |  |
| `+0x18c` | `graphics.volumetricsQuality` | level / enum, 32-bit |  |
| `+0x190` | `graphics.lightingQuality` | level / enum, 32-bit | yes |
| `+0x194` | `graphics.ambientLightingQuality` | level / enum, 32-bit | yes |
| `+0x198` | `graphics.anisotropicFiltering` | integer, 32-bit |  |
| `+0x19c` | `graphics.taa` | level / enum, 32-bit |  |
| `+0x1a0` | `graphics.fxaaEnabled` | bool, 1 byte | yes |
| `+0x1a4` | `graphics.msaa` | integer, 32-bit | yes |
| `+0x1a8` | `graphics.graphicsQualityPreset` | float |  |
| `+0x1ac` | `graphics.useTiledLighting` | bool, 1 byte |  |
| `+0x1b0` | `video.adapterIndex` | integer, 32-bit | yes |
| `+0x1b4` | `video.outputIndex` | integer, 32-bit | yes |
| `+0x1b8` | `video.resolutionIndex` | integer, 32-bit |  |
| `+0x1bc` | `video.screenWidth` | integer, 32-bit | yes |
| `+0x1c0` | `video.screenHeight` | integer, 32-bit |  |
| `+0x1c4` | `video.refreshRateIndex` | integer, 32-bit |  |
| `+0x1c8` | `video.refreshRateNumerator` | integer, 32-bit | yes |
| `+0x1cc` | `video.refreshRateDenominator` | integer, 32-bit |  |
| `+0x1d0` | `video.windowed` | integer, 32-bit |  |
| `+0x1d4` | `video.vSync` | integer, 32-bit | yes |
| `+0x1d8` | `video.tripleBuffered` | bool, 1 byte | yes |
| `+0x1dc` | `video.ReflexSettings` | level / enum, 32-bit |  |
| `+0x1e0` | `video.pauseOnFocusLoss` | bool, 1 byte |  |
| `+0x1e1` | `video.constrainMousePointer` | bool, 1 byte |  |

## Settings patches

"Graphics Settings (Master Code, ENABLE FIRST)" replaces the eight-byte `mov rax, [r12+0x1bc]` at `0x007865e8` with a jump to a cave at `0x0794b000`. The cave is a run of 12-byte slots filled with `nop`, followed by the displaced instruction and a jump back to `0x007865f0`. That point is before the apply function reads any graphics field.

Each settings patch fills its own slots with `mov dword [r12+offset], value` (12 bytes) or `mov byte [r12+offset], value` plus three `nop`. A patch that is off leaves its slots as `nop`. A settings patch without the master code writes into the cave but is never executed.

When two patches set the same field, the one later in the file runs later and wins.

`make_settings_patches.py` in this folder rebuilds the master code and every settings patch in `CUSA08519.xml`, so slot addresses stay consistent when a patch is added. Patch names are the identity of the on/off switches on the console; keep them when regenerating.

## Ambient population

`0x018416d0` is the function labelled `CPedPopulation::AddAmbientPedToPopulation` in the executable's profiler strings. It already returns 0 when a flag at `[rdi+0x9c]` is set. "No Ambient Population" makes it return 0 always (`xor eax, eax` / `ret`).

## Measured

Base PS4, GoldHEN overlay, opening chapter (night, snow), "Unlock FPS" on:

| Patches | Cutscene | Riding | Camera at the ground | CPU temperature |
|---|---|---|---|---|
| 540p | 35 to 40 fps | 45 to 47 fps | 54 fps | 82 to 84 °C |
| 540p and the first ten settings patches | 36 to 40 fps | 45 fps | 56 fps | 81 to 83 °C |

Going from 540p to 360p gave no higher frame rate. Together these suggest the frame rate in this part of the game is limited by the CPU, not the GPU.

## Open

- The settings patches from "Minimum Draw Detail" down, and "No Ambient Population", have not been run on a console.
- Whether lower `lodScale`, `grassLod`, `pedLodBias` and `vehicleLodBias` values mean less detail.
- Which settings are already at their lowest level on the console.
- Population density as a value instead of on/off.
- A port of the 1.29 "Skip Intro" patch.

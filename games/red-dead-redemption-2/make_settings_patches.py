#!/usr/bin/env python3
"""Regenerate the settings-based patches in CUSA08519.xml (Red Dead Redemption 2 1.32).

Everything from the master code block onwards is rebuilt; the blocks before it
(official 01.29 patches, resolution patches, Unlock FPS) are kept as they are.
Patch names are stable so the on/off switches on the console survive.
"""
import os, struct, sys

PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'CUSA08519.xml')
CAVE, HOOK, RESUME, SLOT = 0x794b000, 0x7865e8, 0x7865f0, 12
F = lambda v: struct.unpack('<I', struct.pack('<f', v))[0]
NEEDS = " Needs the Graphics Settings master code."

# (name, note, [(kind, node offset, value)])  kind: d = 32-bit, b = byte
GROUPS = [
 ("Disable Motion Blur", "Turns the motion blur setting off.", [('b',0xb4,0)]),
 ("Disable Anti-Aliasing (TAA + FXAA)", "Sets temporal AA to its lowest level and FXAA off. Edges get jagged.", [('d',0x19c,0),('b',0x1a0,0)]),
 ("Disable Ambient Occlusion", "Sets SSAO to its lowest level (the game treats 0 as off).", [('d',0x17c,0)]),
 ("Low Volumetrics (fog, clouds, light shafts)", "Volumetrics, raymarch, volumetric lighting and scattering to the lowest level.", [('d',0x18c,0),('d',0xfc,0),('d',0x100,0),('d',0xf8,0)]),
 ("Low Shadows", "Shadow, far shadow, soft, grass, terrain shadows to the lowest level; long and particle shadows off.", [('d',0x16c,0),('d',0x170,0),('d',0xb0,0),('d',0xe4,0),('d',0x108,0),('b',0xea,0),('b',0xe8,0)]),
 ("Low Reflections and Water", "Reflection, mirror, water, water reflection/refraction to the lowest level; screen-space water reflections off.", [('d',0x174,0),('d',0x178,0),('d',0x188,0),('d',0xd0,0),('d',0xcc,0),('b',0xc8,0)]),
 ("Low Lighting", "Lighting, ambient lighting and particle lighting to the lowest level.", [('d',0x190,0),('d',0x194,0),('d',0xbc,0)]),
 ("Low Particles", "Particle quality to the lowest level.", [('d',0x184,0)]),
 ("Low Surface Detail", "Tessellation, tree tessellation, parallax mapping, decals, fur, trees and deep snow/mud to the lowest level.", [('d',0x168,0),('b',0x164,0),('d',0x134,0),('d',0x110,0),('d',0xdc,0),('d',0x15c,0),('d',0x160,0)]),
 ("Reduced Draw Detail (experimental)", "Geometry detail scale 0.5, grass detail 0.3, water simulation lowest. Aimed at CPU load. The direction of these scales is a guess.", [('d',0x144,F(0.5)),('d',0x148,F(0.3)),('d',0xd4,0)]),
 ("Minimum Draw Detail (experimental)", "Geometry detail scale 0.25 and grass detail 0. Stronger version of Reduced Draw Detail; wins over it when both are on.", [('d',0x144,F(0.25)),('d',0x148,F(0.0))]),
 ("Reduced Character and Vehicle Detail (experimental)", "Character and vehicle detail bias -0.5, so simpler models are used sooner. The direction of the bias is a guess.", [('d',0x14c,F(-0.5)),('d',0x150,F(-0.5))]),
 ("Disable Damage Models", "Sets the damage-models-disabled setting.", [('b',0x10c,1)]),
 ("Disable Probe Relight Every Frame", "Stops light probes from being relit every frame.", [('b',0x138,0)]),
 ("Fewer Texture Upgrades Per Frame", "Limits texture upgrades to one per frame. Textures sharpen more slowly.", [('d',0xe0,1)]),
 ("Checkerboard Rendering (experimental)", "Turns the game's checkerboard setting on. Meant for PS4 Pro; may do nothing or corrupt the image on a base console.", [('b',0xe9,1)]),
]
# Patches that do not go through the settings node: (name, note, [(address, bytes)])
DIRECT = [
 ("No Ambient Population (experimental)", "Stops ambient people and animals from spawning (mission characters stay). A test of how much the population costs, not a way to play.", [(0x18416d0, bytes.fromhex('31c0c3'))]),
]

def ins(kind, off, val):
    if kind == 'd':
        return bytes.fromhex('41c78424') + struct.pack('<II', off, val)
    return bytes.fromhex('41c68424') + struct.pack('<IB', off, val) + b'\x90' * 3

def block(name, note, lines):
    body = ''.join(f'            <Line Type="bytes" Address="0x{a:08x}" Value="{v.hex()}"/>\n' for a, v in lines)
    return (f'    <Metadata Title="Red Dead Redemption 2"\n              Name="{name}"\n'
            f'              Note="{note}"\n              Author="GOku99"\n              PatchVer="1.0"\n'
            f'              AppVer="01.32"\n              AppElf="eboot.bin">\n        <PatchList>\n{body}'
            f'        </PatchList>\n    </Metadata>\n')

x = open(PATH).read()
marker = '    <Metadata Title="Red Dead Redemption 2"\n              Name="Graphics Settings (Master Code'
x = x[:x.index(marker)] if marker in x else x[:x.rindex('</Patch>')]

nslots = sum(len(g[2]) for g in GROUPS)
tail_at = CAVE + nslots * SLOT
tail = bytes.fromhex('498b8424bc010000')
tail += b'\xe9' + struct.pack('<i', RESUME - (tail_at + len(tail) + 5))
assert tail_at + len(tail) < 0x794bf80, 'cave would reach the resolution cave'
fill = b'\x90' * (nslots * SLOT)
master = [(CAVE + k, fill[k:k + 48]) for k in range(0, len(fill), 48)]
master += [(tail_at, tail), (HOOK, b'\xe9' + struct.pack('<i', CAVE - (HOOK + 5)) + b'\x90' * 3)]
out = block("Graphics Settings (Master Code, ENABLE FIRST)",
            "Needed by every settings patch below. Does nothing on its own.", master)
slot = 0
for name, note, items in GROUPS:
    lines = []
    for kind, off, val in items:
        lines.append((CAVE + slot * SLOT, ins(kind, off, val)))
        slot += 1
    out += block(name, note + NEEDS, lines)
for name, note, lines in DIRECT:
    out += block(name, note, lines)
open(PATH, 'w').write(x + out + '</Patch>\n')
print(f'{nslots} slots, tail at {tail_at:#x}, {len(GROUPS) + len(DIRECT) + 1} patches written')

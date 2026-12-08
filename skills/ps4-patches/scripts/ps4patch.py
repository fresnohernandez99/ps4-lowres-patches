#!/usr/bin/env python3
"""Work with GoldHEN game patch XML files on a PS4 over FTP.

Commands:
  pull [DIR]                      mirror /data/GoldHEN/patches from the console
  list FILE_OR_TITLEID            patches in a file, their settings hash and on/off state
  find REGEX                      search patch names/titles across the local mirror
  derive FILE --from NAME --name NEW --res WxH [--src-res WxH] [--app-ver V] [-o OUT]
                                  clone a resolution patch with another resolution
  check FILE                      validate a patch file before pushing it
  push FILE [--as TITLEID ...]    back up the console copy, upload, read back and compare
  enable|disable FILE NAME [--app-ver V] [--as TITLEID]
                                  write the on/off settings file for one patch
  eboot TITLEID OUT [--wait MIN]  download the decrypted executable of a running game
  shots DIR [--title TITLEID]     download screenshots taken on the console

Environment: PS4_HOST (the console's address, required), PS4_FTP_PORT (default 2121),
PS4_PATCH_DIR (working folder, default <repository>/work).
"""
import argparse
import ftplib
import io
import os
import re
import struct
import sys
import time
import xml.etree.ElementTree as ET

HOST = os.environ.get("PS4_HOST")
PORT = int(os.environ.get("PS4_FTP_PORT", "2121"))
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", ".."))
WORK = os.environ.get("PS4_PATCH_DIR", os.path.join(REPO, "work"))
REMOTE = "/data/GoldHEN/patches"
IMAGE_BASE = 0x400000
TYPES = {"byte": 1, "bytes16": 2, "bytes32": 4, "bytes64": 8}
KNOWN = set(TYPES) | {"bytes", "float32", "float64", "utf8", "utf16", "mask", "mask_jump32"}
REQUIRED = ("Title", "Name", "Author", "PatchVer", "AppVer", "AppElf")
M64 = (1 << 64) - 1


def settings_hash(title, name, app_ver, title_id, app_elf):
    """Name of the on/off file: djb2 (xor variant, seed 5381) chained over five strings."""
    h = 5381
    for s in (title, name, app_ver, "%s/xml/%s.xml" % (REMOTE, title_id), app_elf):
        for c in s.encode("utf-8"):
            h = ((h * 33) ^ c) & M64
    return "0x%016x" % h


def connect():
    if not HOST:
        sys.exit("set PS4_HOST to the console's address, e.g. PS4_HOST=192.168.1.50")
    f = ftplib.FTP()
    f.connect(HOST, PORT, timeout=30)
    f.login()
    return f


def fetch(f, path):
    buf = io.BytesIO()
    try:
        f.retrbinary("RETR " + path, buf.write)
    except ftplib.error_perm:
        return None
    return buf.getvalue()


def own(path):
    """When run as root, hand new files to the owner of the home directory."""
    if os.geteuid() == 0:
        st = os.stat(os.path.expanduser("~"))
        target = os.environ.get("SUDO_UID")
        uid = int(target) if target else st.st_uid
        try:
            os.chown(path, uid, -1)
        except OSError:
            pass


def makedirs(path):
    parts = []
    while path and not os.path.isdir(path):
        parts.append(path)
        path = os.path.dirname(path)
    for p in reversed(parts):
        os.mkdir(p)
        own(p)


def save(path, data):
    makedirs(os.path.dirname(path))
    with open(path, "wb") as o:
        o.write(data)
    own(path)


def resolve(arg):
    """A path, or a title id looked up in the local mirror."""
    if os.path.isfile(arg):
        return arg
    import glob
    candidates = glob.glob(os.path.join(REPO, "games", "*", arg + ".xml"))
    candidates += [os.path.join(WORK, sub, arg + ".xml") for sub in ("custom", "mirror/xml")]
    for p in candidates:
        if os.path.isfile(p):
            return p
    sys.exit("not found: %s (run `pull` first, or give a path)" % arg)


def title_id_of(path):
    return os.path.basename(path)[:-4]


def metadata(path):
    return list(ET.parse(path).getroot().iter("Metadata"))


def cmd_pull(a):
    dst = a.dir or os.path.join(WORK, "mirror")
    f = connect()
    for d in ("xml", "settings", "misc"):
        f.cwd("%s/%s" % (REMOTE, d))
        names = [os.path.basename(n) for n in f.nlst() if os.path.basename(n) not in (".", "..")]
        for n in names:
            save(os.path.join(dst, d, n), fetch(f, n) or b"")
        print("%-8s %d files" % (d, len(names)))
    f.quit()
    print("mirror:", dst)


def cmd_list(a):
    path = resolve(a.file)
    tid = a.as_id or title_id_of(path)
    sdir = os.path.join(WORK, "mirror", "settings")
    for m in metadata(path):
        at = m.attrib
        h = settings_hash(at["Title"], at["Name"], at["AppVer"], tid, at["AppElf"])
        sp = os.path.join(sdir, h + ".txt")
        state = open(sp).read().strip() if os.path.isfile(sp) else "-"
        state = {"1": "on ", "0": "off", "-": "new"}.get(state, state)
        print("%s %s  %-6s %-22s %3d lines  %s" % (state, h, at["AppVer"], at["AppElf"], len(list(m.iter("Line"))), at["Name"]))
    if os.path.isdir(sdir):
        print("(state comes from the local mirror; `new` = never toggled on the console, so off)")
    else:
        print("(no local mirror yet: run `pull` to see which patches are on)")


def cmd_find(a):
    xdir = os.path.join(WORK, "mirror", "xml")
    rx = re.compile(a.regex, re.I)
    seen = set()
    for n in sorted(os.listdir(xdir)):
        if not n.endswith(".xml"):
            continue
        for m in metadata(os.path.join(xdir, n)):
            at = m.attrib
            if not rx.search(at["Title"] + " | " + at["Name"]):
                continue
            lines = tuple(tuple(sorted(l.attrib.items())) for l in m.iter("Line"))
            key = (at["Title"], at["Name"], at["AppVer"], lines)
            dup = key in seen
            seen.add(key)
            if dup and not a.all:
                continue
            print("## %s | %s | %s | %s | %s" % (n[:-4], at["Title"], at["Name"], at["AppVer"], at["AppElf"]))
            if at.get("Note"):
                print("   note:", at["Note"])
            if a.lines:
                for l in m.iter("Line"):
                    la = l.attrib
                    extra = " ".join("%s=%s" % (k, la[k]) for k in ("Offset", "Size", "Target") if k in la)
                    print("   %-11s %s  %s %s" % (la["Type"], la["Address"], la["Value"], extra))


def parse_res(s):
    w, h = s.lower().split("x")
    return int(w), int(h)


def cmd_derive(a):
    path = resolve(a.file)
    text = open(path, encoding="utf-8").read()
    blocks = [b for b in re.finditer(r"[ \t]*<Metadata\b.*?</Metadata>[ \t]*\n?", text, re.S)
              if re.search(r'Name="%s"' % re.escape(a.source), b.group(0))
              and (not a.app_ver or 'AppVer="%s"' % a.app_ver in b.group(0))]
    if len(blocks) != 1:
        sys.exit("%d patches named %r match (use --app-ver to pick one)" % (len(blocks), a.source))
    block = blocks[0].group(0)
    nw, nh = parse_res(a.res)
    if a.src_res:
        ow, oh = parse_res(a.src_res)
    else:
        m = re.search(r"(\d{3,4})p", a.source)
        if not m:
            sys.exit("cannot tell the source resolution from the name, pass --src-res WxH")
        oh = int(m.group(1))
        ow = {2160: 3840, 1440: 2560, 1080: 1920, 900: 1600, 720: 1280, 540: 960}.get(oh) or sys.exit("pass --src-res WxH")
    changes = []

    def line(m):
        tag = m.group(0)
        typ = re.search(r'Type="([^"]*)"', tag).group(1)
        val = re.search(r'Value="([^"]*)"', tag).group(1)
        new = val
        if typ == "bytes32":
            v = int(val, 16)
            if v == ow:
                new = "0x%08x" % nw
            elif v == oh:
                new = "0x%08x" % nh
        elif typ in ("bytes", "mask", "mask_jump32"):
            low = val.lower()
            for old, rep in ((ow, nw), (oh, nh)):
                o, r = struct.pack("<I", old).hex(), struct.pack("<I", rep).hex()
                i = low.find(o)
                while i != -1:
                    if i % 2 == 0:
                        low = low[:i] + r + low[i + 8:]
                    i = low.find(o, i + 2)
            new = low if low != val.lower() else val
        if new != val:
            changes.append((typ, re.search(r'Address="([^"]*)"', tag).group(1), val, new))
            tag = tag.replace('Value="%s"' % val, 'Value="%s"' % new)
        return tag

    new_block = re.sub(r"<Line\b[^>]*/>", line, block)
    new_block = new_block.replace('Name="%s"' % a.source, 'Name="%s"' % a.name, 1)
    if not changes:
        sys.exit("nothing in that patch holds %dx%d as 32-bit integers; it is a scale/code patch, edit it by hand" % (ow, oh))
    end = blocks[0].end()
    out_text = text[:end] + new_block + text[end:]
    out = a.out or os.path.join(WORK, "custom", os.path.basename(path))
    save(out, out_text.encode("utf-8"))
    for typ, addr, old, new in changes:
        print("%-8s %s  %s -> %s" % (typ, addr, old, new))
    print("wrote", out)
    print("review the changed lines: a matching number can be something other than the render size")


def check_file(path):
    errs, warns = [], []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        return ["not well-formed XML: %s" % e], warns
    tid = title_id_of(path)
    ids = [i.text for i in root.iter("ID")]
    if root.tag != "Patch":
        errs.append("root element must be <Patch>")
    if tid not in ids:
        warns.append("file name %s is not among the <ID> entries %s" % (tid, ids))
    seen = {}
    for m in root.iter("Metadata"):
        at = m.attrib
        who = "%s [%s]" % (at.get("Name"), at.get("AppVer"))
        for k in REQUIRED:
            if k not in at:
                errs.append("%s: missing attribute %s" % (who, k))
        if any(k not in at for k in REQUIRED):
            continue
        key = (at["Title"], at["Name"], at["AppVer"], at["AppElf"])
        if key in seen:
            warns.append("%s: duplicate Title+Name+AppVer+AppElf, both share one on/off switch" % who)
        seen[key] = 1
        if at["AppVer"] != "mask" and not re.fullmatch(r"\d\d\.\d\d", at["AppVer"]):
            warns.append("%s: AppVer %r is not NN.NN or mask" % (who, at["AppVer"]))
        lines = list(m.iter("Line"))
        if not lines:
            errs.append("%s: no <Line> entries" % who)
        for l in lines:
            la = l.attrib
            typ, addr, val = la.get("Type"), la.get("Address"), la.get("Value")
            where = "%s: %s @ %s" % (who, typ, addr)
            if typ not in KNOWN:
                errs.append("%s: unknown Type" % where)
                continue
            if addr is None or val is None:
                errs.append("%s: Address and Value are required" % where)
                continue
            if typ.startswith("mask"):
                toks = addr.split()
                if not toks or any(not re.fullmatch(r"[0-9a-fA-F]{2}|\?\?", t) for t in toks):
                    errs.append("%s: pattern must be space-separated hex bytes or ??" % where)
                elif sum(t != "??" for t in toks) < 6:
                    warns.append("%s: short pattern, may match in the wrong place" % where)
                if at["AppVer"] != "mask":
                    warns.append("%s: mask line in a patch pinned to version %s" % (where, at["AppVer"]))
                if "Offset" in la and not re.fullmatch(r"[+-]?\d+", la["Offset"]):
                    errs.append("%s: Offset must be a decimal number" % where)
                if typ == "mask_jump32":
                    if "Target" not in la or "Size" not in la:
                        errs.append("%s: needs Target and Size" % where)
                    elif int(la["Size"]) < 5:
                        errs.append("%s: Size under 5 cannot hold a 32-bit jump" % where)
            else:
                if not re.fullmatch(r"0x[0-9a-fA-F]+", addr):
                    errs.append("%s: Address must be 0x hex" % where)
                elif int(addr, 16) < IMAGE_BASE:
                    warns.append("%s: address below image base 0x400000" % where)
            if typ in TYPES:
                if not re.fullmatch(r"(0x)?[0-9a-fA-F]+", val):
                    errs.append("%s: Value must be a hex number" % where)
                elif int(val, 16) >= 1 << (8 * TYPES[typ]):
                    errs.append("%s: Value does not fit in %d bytes" % (where, TYPES[typ]))
            elif typ in ("bytes", "mask", "mask_jump32"):
                if not re.fullmatch(r"([0-9a-fA-F]{2})+", val):
                    errs.append("%s: Value must be hex bytes with no spaces or 0x" % where)
            elif typ.startswith("float"):
                try:
                    float(val)
                except ValueError:
                    errs.append("%s: Value is not a number" % where)
    return errs, warns


def cmd_check(a):
    path = resolve(a.file)
    errs, warns = check_file(path)
    for w in warns:
        print("warning:", w)
    for e in errs:
        print("ERROR:", e)
    print("%s: %d errors, %d warnings, %d patches" % (path, len(errs), len(warns), len(metadata(path)) if not errs else 0))
    if errs:
        sys.exit(1)


def cmd_push(a):
    path = resolve(a.file)
    errs, _ = check_file(path)
    if errs:
        sys.exit("refusing to push, `check` reports errors:\n  " + "\n  ".join(errs))
    data = open(path, "rb").read()
    f = connect()
    stamp = time.strftime("%Y%m%d-%H%M%S")
    for tid in (a.as_id or [title_id_of(path)]):
        remote = "%s/xml/%s.xml" % (REMOTE, tid)
        old = fetch(f, remote)
        if old == data:
            print(tid, "already identical on the console")
            continue
        if old is not None:
            bp = os.path.join(WORK, "backup", "%s.%s.xml" % (tid, stamp))
            save(bp, old)
            print(tid, "backup:", bp)
        f.storbinary("STOR " + remote, io.BytesIO(data))
        if fetch(f, remote) != data:
            sys.exit("%s: read-back differs from what was sent" % tid)
        print(tid, "uploaded and read back identical (%d bytes)" % len(data))
        keep = os.path.join(WORK, "custom", tid + ".xml")
        if os.path.abspath(keep) != os.path.abspath(path):
            save(keep, data)
    f.quit()
    print("restart the game for the patches to load")


def cmd_toggle(a):
    path = resolve(a.file)
    tid = a.as_id or title_id_of(path)
    hits = [m.attrib for m in metadata(path) if m.attrib["Name"] == a.name and (not a.app_ver or m.attrib["AppVer"] == a.app_ver)]
    if not hits:
        sys.exit("no patch named %r in %s" % (a.name, path))
    f = connect()
    val = b"1\n" if a.cmd == "enable" else b"0\n"
    for at in hits:
        h = settings_hash(at["Title"], at["Name"], at["AppVer"], tid, at["AppElf"])
        remote = "%s/settings/%s.txt" % (REMOTE, h)
        f.storbinary("STOR " + remote, io.BytesIO(val))
        ok = fetch(f, remote) == val
        save(os.path.join(WORK, "mirror", "settings", h + ".txt"), val)
        print("%s %s [%s] -> %s %s" % (a.cmd, at["Name"], at["AppVer"], remote, "ok" if ok else "READ-BACK DIFFERS"))
    f.quit()


def cmd_eboot(a):
    """The game's files are only mounted while it runs; the FTP server decrypts on request."""
    deadline = time.time() + a.wait * 60
    while True:
        f = connect()
        names = [os.path.basename(n) for n in f.nlst("/mnt/sandbox/pfsmnt")]
        src = next((n for n in (a.title + "-patch0", a.title + "-app0") if n in names), None)
        if src:
            break
        f.quit()
        if time.time() > deadline:
            sys.exit("%s is not running (nothing mounted under /mnt/sandbox/pfsmnt)" % a.title)
        time.sleep(10)
    time.sleep(20 if a.wait else 0)
    for _ in range(2):
        reply = f.sendcmd("DECRYPT")
        if "enabled" in reply:
            break
    else:
        sys.exit("the FTP server did not enable decryption: " + reply)
    path = "/mnt/sandbox/pfsmnt/%s/%s" % (src, a.elf)
    makedirs(os.path.dirname(os.path.abspath(a.out)))
    with open(a.out, "wb") as o:
        f.retrbinary("RETR " + path, o.write)
    f.sendcmd("DECRYPT")
    f.quit()
    own(a.out)
    head = open(a.out, "rb").read(4)
    print("%s -> %s, %d bytes" % (path, a.out, os.path.getsize(a.out)))
    if head != b"\x7fELF":
        sys.exit("the file is not a decrypted ELF")


def cmd_shots(a):
    root = "/user/av_contents/photo"
    f = connect()
    found = []

    def walk(d, depth=0):
        out = []
        try:
            f.retrlines("LIST " + d, out.append)
        except ftplib.all_errors:
            return
        for l in out:
            p = l.split(None, 8)
            if len(p) < 9 or p[8] in (".", ".."):
                continue
            full = d + "/" + p[8]
            if l[0] == "d":
                if depth < 4:
                    walk(full, depth + 1)
            elif p[8].lower().endswith((".jpg", ".png")):
                found.append(full)

    walk(root)
    n = 0
    for path in sorted(found):
        parts = path.split("/")
        if a.title and a.title not in parts:
            continue
        out = os.path.join(a.dir, "%s_%s" % (parts[-3], parts[-1]))
        if os.path.exists(out):
            continue
        save(out, fetch(f, path) or b"")
        n += 1
        print("saved", out)
    f.quit()
    print("%d new, %d on the console" % (n, len(found)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("pull"); x.add_argument("dir", nargs="?"); x.set_defaults(fn=cmd_pull)
    x = s.add_parser("list"); x.add_argument("file"); x.add_argument("--as", dest="as_id"); x.set_defaults(fn=cmd_list)
    x = s.add_parser("find"); x.add_argument("regex"); x.add_argument("--lines", action="store_true")
    x.add_argument("--all", action="store_true", help="also show identical copies under other title ids"); x.set_defaults(fn=cmd_find)
    x = s.add_parser("derive"); x.add_argument("file"); x.add_argument("--from", dest="source", required=True)
    x.add_argument("--name", required=True); x.add_argument("--res", required=True); x.add_argument("--src-res")
    x.add_argument("--app-ver"); x.add_argument("-o", "--out"); x.set_defaults(fn=cmd_derive)
    x = s.add_parser("check"); x.add_argument("file"); x.set_defaults(fn=cmd_check)
    x = s.add_parser("push"); x.add_argument("file"); x.add_argument("--as", dest="as_id", nargs="+"); x.set_defaults(fn=cmd_push)
    for name in ("enable", "disable"):
        x = s.add_parser(name); x.add_argument("file"); x.add_argument("name"); x.add_argument("--app-ver")
        x.add_argument("--as", dest="as_id"); x.set_defaults(fn=cmd_toggle)
    x = s.add_parser("eboot"); x.add_argument("title"); x.add_argument("out"); x.add_argument("--elf", default="eboot.bin")
    x.add_argument("--wait", type=int, default=0, help="minutes to wait for the game to start"); x.set_defaults(fn=cmd_eboot)
    x = s.add_parser("shots"); x.add_argument("dir"); x.add_argument("--title"); x.set_defaults(fn=cmd_shots)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()

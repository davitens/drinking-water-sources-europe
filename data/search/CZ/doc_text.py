"""Plain text of a Word 97-2003 .doc file (OLE compound file, piece table), standard library only."""
import struct


def _streams(b):
    ssz = 1 << struct.unpack_from("<H", b, 30)[0]
    mssz = 1 << struct.unpack_from("<H", b, 32)[0]
    nfat, dir0, _, cutoff, mfat0, nmfat, difat0, ndifat = struct.unpack_from("<iiiIiiii", b, 44)
    sec = lambda i: b[512 + i * ssz: 512 + (i + 1) * ssz]
    difat = list(struct.unpack_from("<109i", b, 76))
    d = difat0
    while d >= 0 and ndifat > 0:
        s = sec(d); difat += list(struct.unpack_from(f"<{ssz // 4 - 1}i", s)); d = struct.unpack_from("<i", s, ssz - 4)[0]; ndifat -= 1
    fat = []
    for f in difat[:nfat]:
        fat += struct.unpack_from(f"<{ssz // 4}i", sec(f))
    def chain(i):
        out = []
        while i >= 0 and len(out) < len(fat):
            out.append(sec(i)); i = fat[i]
        return b"".join(out)
    dirs = chain(dir0)
    ents = []
    for k in range(len(dirs) // 128):
        e = dirs[k * 128:(k + 1) * 128]
        n = struct.unpack_from("<H", e, 64)[0]
        ents.append((e[:max(n - 2, 0)].decode("utf-16le"), e[66], struct.unpack_from("<i", e, 116)[0], struct.unpack_from("<I", e, 120)[0],
                     struct.unpack_from("<iii", e, 68)))
    root = ents[0]
    top, todo = [], [root[4][2]]  # siblings of the root's child: top-level entries only (skip embedded objects)
    while todo:
        k = todo.pop()
        if 0 <= k < len(ents):
            top.append(ents[k]); todo += [ents[k][4][0], ents[k][4][1]]
    ministream = chain(root[2])
    minifat = list(struct.unpack_from(f"<{len(chain(mfat0)) // 4}i", chain(mfat0))) if nmfat else []
    def minichain(i, size):
        out = []
        while i >= 0 and len(out) * mssz < size:
            out.append(ministream[i * mssz:(i + 1) * mssz]); i = minifat[i]
        return b"".join(out)
    return {n: (minichain(s, sz) if sz < cutoff else chain(s))[:sz] for n, t, s, sz, _ in top if t == 2}


def doc_text(path):
    st = _streams(open(path, "rb").read())
    wd = st["WordDocument"]
    flags = struct.unpack_from("<H", wd, 0x0A)[0]
    table = st["1Table" if flags & 0x0200 else "0Table"]
    fc_clx, lcb_clx = struct.unpack_from("<II", wd, 0x01A2)
    clx = table[fc_clx:fc_clx + lcb_clx]
    i = 0
    while clx[i] == 1:  # skip Prc
        i += 3 + struct.unpack_from("<H", clx, i + 1)[0]
    lcb = struct.unpack_from("<I", clx, i + 1)[0]
    plc = clx[i + 5:i + 5 + lcb]
    n = (lcb - 4) // 12
    cps = struct.unpack_from(f"<{n + 1}I", plc)
    out = []
    for k in range(n):
        fc = struct.unpack_from("<I", plc, 4 * (n + 1) + 8 * k + 2)[0]
        length = cps[k + 1] - cps[k]
        if fc & 0x40000000:
            o = (fc & 0x3FFFFFFF) // 2
            out.append(wd[o:o + length].decode("cp1252", "replace"))
        else:
            out.append(wd[fc:fc + 2 * length].decode("utf-16le", "replace"))
    t = "".join(out)
    return t.replace("\r", "\n").replace("\x07", "\t").replace("\x0b", "\n").replace("\x0c", "\n")


if __name__ == "__main__":
    import sys
    print(doc_text(sys.argv[1]))

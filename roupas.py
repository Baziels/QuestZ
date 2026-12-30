from collections import defaultdict
import struct


def outfits(d, compact=True):
    groups = defaultdict(list)
    count, start = struct.unpack_from("<II", d, 32)
    for g, slot, item, qty, flag, extra in struct.iter_unpack(
        "<6H", d[start : start + 12 * count]
    ):
        groups[g].append((slot, item))
    table = bytearray()
    index = {}
    for j in range(48, 48 + 77 * 208, 208):
        n, p = struct.unpack_from("<II", d, j + 120)
        rows = []
        expanded = False
        for pos in range(p, p + 32 * n, 32):
            row = bytearray(d[pos : pos + 32])
            kind, item = struct.unpack_from("<II", row)
            row[8:16] = bytes(8)
            struct.pack_into("<f", row, 24, 100)
            if kind != 9:
                rows.append(row)
                continue
            parts = groups[item]
            if tuple(x for x, y in parts) not in ((0, 1), (0, 1, 3), (0, 1, 2, 3)):
                raise ValueError("Conjunto desconhecido")
            expanded = True
            for slot, code in parts:
                piece = bytearray(struct.pack("<II", slot, code) + row[8:])
                if compact and slot != 0:
                    struct.pack_into("<I", piece, 16, 2)
                rows.append(piece)
        if expanded:
            index[j] = (len(rows), len(table))
            table.extend(b"".join(rows))
    return bytes(table), index

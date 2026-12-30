import struct


def unpack(data):
    n, k = struct.unpack_from("<II", data, 8)
    bits = "".join(f"{x:08b}" for x in data[16 : 16 + k][::-1])
    pos = 0

    def get(b):
        nonlocal pos
        pos += b
        return int(bits[pos - b : pos], 2)

    out = bytearray()
    while len(out) < n:
        if not get(1):
            out.append(get(8))
            continue
        dist = get(13) + 3
        l = 3
        for b in [2, 3, 5] + [8] * 700:
            v = get(b)
            l += v
            if v < (1 << b) - 1:
                break
        for _ in range(l):
            out.append(out[-dist])
    return bytearray(data[16 + k : 16 + k + 256] + out[::-1])

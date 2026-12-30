from codec import unpack
from pathlib import Path
import struct
from hashlib import sha256
import subprocess, os

offset = 189179904
size = 40088
import ctypes as c
from ctypes import wintypes as w

k = c.WinDLL("kernel32", use_last_error=True)


class Region(c.Structure):
    _fields_ = [
        ("base", c.c_void_p),
        ("alloc", c.c_void_p),
        ("prot", w.DWORD),
        ("part", w.WORD),
        ("size", c.c_size_t),
        ("state", w.DWORD),
        ("access", w.DWORD),
        ("kind", w.DWORD),
    ]


class GameClosed(Exception):
    pass


def connect(root):
    import csv

    rows = list(
        csv.reader(
            subprocess.check_output(
                ["tasklist", "/FI", "IMAGENAME eq DBXV.exe", "/FO", "CSV", "/NH"],
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            .decode("oem")
            .splitlines()
        )
    )
    ids = [int(r[1]) for r in rows if r and r[0].lower() == "dbxv.exe"]
    if not ids:
        raise GameClosed("O jogo está fechado.")
    if len(ids) != 1:
        raise ValueError("Abra o Xenoverse e aguarde a tela inicial.")
    h = k.OpenProcess(0x438, False, ids[0])
    if not h:
        raise c.WinError(c.get_last_error())
    path = c.create_unicode_buffer(1024)
    if (
        not k.QueryFullProcessImageNameW(h, 0, path, c.byref(w.DWORD(1024)))
        or Path(path.value) != root / "DBXV.exe"
    ):
        k.CloseHandle(h)
        raise ValueError("Selecione a pasta do jogo que está aberto.")
    return h


def read(h, a, n):
    b = c.create_string_buffer(n)
    if k.ReadProcessMemory(h, c.c_void_p(a), b, n, None):
        return b.raw
    return b""


def locate(h, d):
    a = 0
    r = Region()
    while a < 0x100000000 and k.VirtualQueryEx(
        h, c.c_void_p(a), c.byref(r), c.sizeof(r)
    ):
        if r.state == 4096 and r.access == 4 and r.kind == 131072:
            for p in range(a, a + r.size, 4194304):
                b = read(h, p, min(4194304 + 64, a + r.size - p))
                for sig in [b"!" + d[1:48]]:
                    x = b.find(sig)
                    while x >= 0:
                        yield p + x, sig
                        x = b.find(sig, x + 1)
        a += r.size


import time
from roupas import outfits


def apply(h, d, mode):
    found = set(a for a, s in locate(h, d))
    if len(found) != 1:
        return False
    a = found.pop()
    b = read(h, a, len(d))
    if len(b) != len(d):
        return False
    changes = []
    table, index = outfits(d, mode != "5")
    base = None
    for j, (count, off) in index.items():
        n, p = struct.unpack_from("<II", d, j + 120)
        cur, rel = struct.unpack_from("<II", b, j + 120)
        if (cur, rel) == (n, p - j):
            continue
        candidate = (a + j + rel - off) & 0xFFFFFFFF
        if cur != count or base not in (None, candidate):
            return False
        base = candidate
    if base:
        existing = read(h, base, len(table))
        if existing != table:
            if existing != outfits(d, mode == "5")[0]:
                raise ValueError("Tabela de roupas incompatível.")
            # Preserva a tabela em uso até validar a nova cópia.
            base = None

    def field(p, v, enabled):
        old = b[p : p + len(v)]
        orig = bytes(d[p : p + len(v)])
        if old not in (orig, v):
            raise ValueError("Campos inesperados.")
        new = v if enabled else orig
        if old != new:
            changes.append((p, old, new))

    for i in range(77):
        j = 48 + i * 208
        if b[j : j + 20] != d[j : j + 20]:
            return False
        field(j + 168, struct.pack("<6H", 1, 1, 1, 1, 1, 1), mode in ("1", "4", "5"))
        for x, stride, chance in [(120, 32, 24), (128, 20, 16)]:
            n, p = struct.unpack_from("<II", d, j + x)
            if (
                not (x == 120 and j in index)
                and n
                and struct.unpack_from("<II", b, j + x) != (n, p - j)
            ):
                return False
            for t in range(p, p + n * stride, stride):
                field(t + 8, bytes(8), mode in ("1", "4", "5"))
                field(t + chance, struct.pack("<f", 100), mode != "3")
    # Bloco temporário de dados de recompensa, sem permissão de execução.
    if mode in ("1", "5") and not base:
        k.VirtualAllocEx.restype = c.c_void_p
        base = k.VirtualAllocEx(h, None, len(table), 0x3000, 4)
        if not base:
            raise c.WinError(c.get_last_error())
        if (
            not k.WriteProcessMemory(h, c.c_void_p(base), table, len(table), None)
            or read(h, base, len(table)) != table
        ):
            raise ValueError("Falha ao preparar os trajes.")
    for j, (count, off) in index.items():
        n, p = struct.unpack_from("<II", d, j + 120)
        values = (
            (count, (base + off - a - j) & 0xFFFFFFFF)
            if mode in ("1", "5")
            else (n, p - j)
        )
        target = struct.pack("<II", *values)
        for part in ((4, 0) if mode in ("1", "5") else (0, 4)):
            pos = j + 120 + part
            old = b[pos : pos + 4]
            new = target[part : part + 4]
            if old != new:
                changes.append((pos, old, new))
    done = []
    try:
        for p, old, new in changes:
            if read(h, a + p, len(old)) != old:
                raise ValueError("Tabela mudou.")
            if not k.WriteProcessMemory(h, c.c_void_p(a + p), new, len(new), None):
                raise c.WinError(c.get_last_error())
            done.append((p, old, new))
        after = read(h, a, len(d))
        if any(after[p : p + len(new)] != new for p, old, new in changes):
            raise ValueError("Falha ao verificar.")
    except Exception:
        for p, old, new in reversed(done):
            if read(h, a + p, len(new)) == new:
                k.WriteProcessMemory(h, c.c_void_p(a + p), old, len(old), None)
        raise
    return True


def load(root):
    with (root / "data2.cpk").open("rb") as f:
        f.seek(offset)
        raw = f.read(size)
    if (
        sha256(raw).hexdigest()
        != "51c5d7814f124443de476c45426517d602850b025b08b9e450e75485786c0b51"
    ):
        raise ValueError("Pacote incompatível.")
    return unpack(raw)


def run(root, mode):
    if mode not in "12345" or len(mode) != 1:
        raise ValueError("Modo inválido")
    d = load(root)
    try:
        h = connect(root)
    except GameClosed:
        if mode == "3":
            raise
        os.startfile("steam://rungameid/323470")
        h = None
    try:
        for _ in range(60):
            if not h:
                try:
                    h = connect(root)
                except GameClosed:
                    time.sleep(1)
                    continue
            if apply(h, d, mode):
                return
            time.sleep(1)
        raise ValueError("Tabela não encontrada. Tente na tela inicial.")
    finally:
        if h:
            k.CloseHandle(h)

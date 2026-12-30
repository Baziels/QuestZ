import struct
import unittest
import engine, library
from roupas import outfits


class QuestTests(unittest.TestCase):
    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            engine.run(None, "0")

    def test_outfit(self):
        data = bytearray(17000)
        struct.pack_into("<II", data, 32, 3, 16500)
        struct.pack_into("<II", data, 168, 1, 16400)
        struct.pack_into("<II", data, 16400, 9, 777)
        for i, slot in enumerate((0, 1, 3)):
            struct.pack_into("<6H", data, 16500 + i * 12, 777, slot, 42, 1, 1, 0)
        compact, index = outfits(data)
        detailed, _ = outfits(data, False)
        self.assertEqual(index, {48: (3, 0)})
        self.assertEqual(
            [i for i in range(len(compact)) if compact[i] != detailed[i]], [48, 80]
        )
        self.assertEqual(
            [x[0] for x in struct.iter_unpack("<6IfI", compact)], [0, 1, 3]
        )
        struct.pack_into("<H", data, 16502, 7)
        with self.assertRaises(ValueError):
            outfits(data)

    @unittest.skipUnless(library.detect(), "Requer instalação local")
    def test_local(self):
        data = engine.load(library.detect())
        a, idx = outfits(data)
        b, ids = outfits(data, False)
        self.assertEqual(idx, ids)
        self.assertEqual(len(idx), 47)
        self.assertEqual(len(a), len(b))
        diff = [j for j in range(len(a)) if a[j] != b[j]]
        self.assertEqual(len(diff), 156)
        self.assertTrue(all(j % 32 == 16 and a[j] == 2 and b[j] == 0 for j in diff))

import os
import tempfile
import unittest
import warnings
from types import SimpleNamespace
from unittest.mock import patch

import numpy

from CharMorph.lib import materials, morphs, utils


class PackedDataCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.counts = numpy.array([20000, 20000, 3], dtype=numpy.int16)
        self.indices = numpy.arange(40003, dtype=numpy.uint16)
        self.names = numpy.frombuffer(b"first\0second\0third", dtype=numpy.uint8)

    def test_morph_pack_offsets_do_not_overflow(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "morphs.npz")
            numpy.savez(path, names=self.names, cnt=self.counts, idx=self.indices,
                        delta=numpy.zeros((40003, 3), dtype=numpy.float32))
            with warnings.catch_warnings():
                warnings.simplefilter("error", RuntimeWarning)
                pack = morphs.MorphPack(path, {})
                self.assertEqual(pack["second"].idx.tolist(), self.indices[20000:40000].tolist())
                self.assertEqual(pack["third"].idx.tolist(), [40000, 40001, 40002])

    def test_vertex_group_offsets_do_not_overflow(self):
        data = {"names": self.names, "cnt": self.counts, "idx": self.indices,
                "weights": numpy.ones(40003, dtype=numpy.float32)}
        with warnings.catch_warnings():
            warnings.simplefilter("error", RuntimeWarning)
            groups = list(utils.vg_read_npz(data))
        self.assertEqual(groups[1][1].tolist(), self.indices[20000:40000].tolist())
        self.assertEqual(groups[2][1].tolist(), [40000, 40001, 40002])
        self.assertEqual(len(groups[2][2]), 3)


class ColorSpaceCompatibilityTests(unittest.TestCase):
    def test_linear_texture_uses_non_color_when_linear_is_unavailable(self):
        image = SimpleNamespace(colorspace_settings=SimpleNamespace(name=""))
        with patch.object(materials, "colorspaces", {"Non-Color"}):
            materials.apply_tex_settings(image, "Linear")
        self.assertEqual(image.colorspace_settings.name, "Non-Color")


if __name__ == "__main__":
    unittest.main()

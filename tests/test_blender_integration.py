"""Run in a fresh background Blender process with the character data installed."""

import os
import tempfile
import unittest

import bpy
import numpy

import CharMorph
from CharMorph.lib import morphs, morpher_cores, utils


def uv_layers(mesh):
    result = {}
    for layer in mesh.uv_layers:
        coords = numpy.empty(len(layer.data) * 2, dtype=numpy.float32)
        layer.data.foreach_get("uv", coords)
        result[layer.name] = coords
    return result


def evaluated_coordinates(obj):
    bpy.context.view_layer.update()
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    try:
        return utils.verts_to_numpy(mesh.vertices)
    finally:
        evaluated.to_mesh_clear()


def coordinates_without_modifiers(obj):
    states = [(modifier, modifier.show_viewport) for modifier in obj.modifiers]
    try:
        for modifier, _ in states:
            modifier.show_viewport = False
        return evaluated_coordinates(obj)
    finally:
        for modifier, enabled in states:
            modifier.show_viewport = enabled


class BlenderCharacterIntegrationTests(unittest.TestCase):
    def test_import_preserves_shape_keys_sliders_and_uvs(self):
        CharMorph.register()
        try:
            name = os.environ.get("CHARMORPH_TEST_CHARACTER", "antonia")
            char = CharMorph.charlib.library.chars[name]
            source = utils.import_obj(char.blend_file(), char.char_obj, link=False)
            self.assertIsNotNone(source)
            source_uvs = uv_layers(source.data)
            self.assertTrue(source_uvs)

            ui = bpy.context.window_manager.charmorph_ui
            self.assertTrue(ui.use_sk and ui.import_morphs and ui.import_expressions)
            ui.base_model = name
            self.assertEqual(bpy.ops.charmorph.import_char(), {"FINISHED"})
            obj = bpy.context.active_object
            keys = obj.data.shape_keys.key_blocks
            morph_keys = [key for key in keys if key.name.startswith("L2_")]
            expression_keys = [key for key in keys if key.name.startswith("L3_")]
            self.assertTrue(morph_keys)
            self.assertTrue(expression_keys)
            self.assertTrue(all(key.value == 0 for key in morph_keys + expression_keys))
            self.assertEqual(source_uvs.keys(), uv_layers(obj.data).keys())
            for layer, coords in source_uvs.items():
                numpy.testing.assert_array_equal(coords, uv_layers(obj.data)[layer])

            shape_morpher = CharMorph.common.manager.morpher
            external_morpher = morpher_cores.NumpyMorpher(obj, morphs.MorphStorage(char))
            self.assertEqual(shape_morpher.morphs_l1.keys(), external_morpher.morphs_l1.keys())
            for character_type in shape_morpher.morphs_l1:
                shape_morpher.set_L1(character_type, update=False)
                external_morpher.set_L1(character_type)
                shape_sliders = {m.name for m in shape_morpher.morphs_l2 if m.name}
                external_sliders = {m.name for m in external_morpher.morphs_l2 if m.name}
                self.assertEqual(shape_sliders, external_sliders, character_type)
                properties = bpy.context.window_manager.charmorphs.bl_rna.properties
                self.assertTrue(all("prop_" + slider in properties for slider in shape_sliders))

            shape_morpher.set_L1(char.default_type, update=False)
            external_morpher.set_L1(char.default_type)
            numpy.testing.assert_allclose(coordinates_without_modifiers(obj), external_morpher.get_final(), atol=1e-5)
            baseline = evaluated_coordinates(obj)
            controls = bpy.context.window_manager.charmorphs
            shape_morpher.push_undo = lambda _name, _value: None
            changed = False
            changed_slider = None
            saved_value = None
            for morph in shape_morpher.morphs_l2:
                if not morph.name or morph.max <= 0:
                    continue
                setattr(controls, "prop_" + morph.name, min(0.75, morph.max))
                changed = not numpy.allclose(baseline, evaluated_coordinates(obj), atol=1e-6)
                setattr(controls, "prop_" + morph.name, 0)
                if changed:
                    changed_slider = morph.name
                    saved_value = min(0.5, morph.max)
                    break
            self.assertTrue(changed, "Morph sliders did not change the character mesh")
            for layer, coords in source_uvs.items():
                numpy.testing.assert_array_equal(coords, uv_layers(obj.data)[layer])

            changed = False
            for key in expression_keys:
                if not (key.name.startswith("L3__") or key.name.startswith("L3_" + char.default_type + "_")):
                    continue
                key.value = 1
                changed = not numpy.allclose(baseline, evaluated_coordinates(obj), atol=1e-6)
                key.value = 0
                if changed:
                    break
            self.assertTrue(changed, "Expression shape keys did not change the character mesh")
            for layer, coords in source_uvs.items():
                numpy.testing.assert_array_equal(coords, uv_layers(obj.data)[layer])

            setattr(controls, "prop_" + changed_slider, saved_value)
            key_count = len(keys)
            with tempfile.TemporaryDirectory() as directory:
                path = os.path.join(directory, "character.blend")
                self.assertEqual(bpy.ops.wm.save_as_mainfile(filepath=path), {"FINISHED"})
                self.assertEqual(bpy.ops.wm.open_mainfile(filepath=path), {"FINISHED"})
                obj = bpy.context.active_object
                self.assertIsNotNone(obj)
                self.assertEqual(len(obj.data.shape_keys.key_blocks), key_count)
                for layer, coords in source_uvs.items():
                    numpy.testing.assert_array_equal(coords, uv_layers(obj.data)[layer])
                self.assertAlmostEqual(getattr(bpy.context.window_manager.charmorphs,
                                               "prop_" + changed_slider), saved_value, places=3)
        finally:
            CharMorph.unregister()


if __name__ == "__main__":
    unittest.main()

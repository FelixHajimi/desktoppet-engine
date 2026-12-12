import logging
import os
import sys
import tempfile
import time
import types
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = os.path.dirname(os.path.abspath(__file__))
if "desktoppet" not in sys.modules:
    package = types.ModuleType("desktoppet")
    package.__path__ = [ROOT]
    package.__package__ = "desktoppet"
    sys.modules["desktoppet"] = package
from desktoppet.api import UpdateFuncItem
from desktoppet.common.dir import DirPath, Image, Pet, Resource
from desktoppet.common.modules import (
    VERSION,
    PetConfig,
    Setting,
    Translater,
    Variable,
)
from desktoppet.common.state import state
from desktoppet.physics import step
from desktoppet.plugin_manager import PluginManager

LIB_ZIP = os.path.join(ROOT, "data", "plugin", "Lib.zip")


def make_pet_config(
    pet_size=(32, 32), acceleration=(0, 0), elasticity=None, friction=None
) -> PetConfig:
    return PetConfig(
        id="test",
        name="Test",
        description={"en-us": "Test"},
        author="test",
        icon="",
        version=[VERSION],
        pet_size=list(pet_size),
        load_plugin=[],
        acceleration=list(acceleration),
        elasticity=dict(elasticity or {}),
        friction=dict(friction or {}),
    )


def make_variable(position=(0, 0), motion=(0, 0)) -> Variable:
    return Variable(
        press_pos=None,
        position=list(position),
        motion=list(motion),
        physical_sim=True,
        anim_switch=True,
        last_pos=None,
    )


def setup_state(pet_root: str):
    state.setting = Setting(load_pet="test", language="zh-cn")
    state.pet_config = make_pet_config()
    state.dir_path = DirPath(
        log="",
        pet=(
            "",
            Pet(
                plugin=("", []),
                resource=("", Resource(image=("", Image(icon={}, movie={})))),
                config=os.path.join(pet_root, "config.json"),
            ),
        ),
        plugin=(os.path.dirname(LIB_ZIP), [LIB_ZIP]),
        resource=("", Resource(image=("", Image(icon={}, movie={})))),
        language="",
        setting="",
    )
    state.translater = Translater({}, "zh-cn")
    state.logger = logging.getLogger("test")
    state.left_edge = 0
    state.right_edge = 100
    state.top_edge = 0
    state.bottom_edge = 100


class DummyWindow:
    def __init__(self):
        self.v = make_variable()
        self.plugin_manager = None


class PhysicsTest(unittest.TestCase):
    def test_left_boundary_is_clamped(self):
        v = make_variable(position=(0, 0), motion=(-10, 0))
        step(v, make_pet_config(pet_size=(10, 10)), 0, 100, 0, 100)
        self.assertEqual(v.position, [0, 0])
        self.assertEqual(v.motion[0], 0)

    def test_right_boundary_is_clamped(self):
        v = make_variable(position=(95, 0), motion=(10, 0))
        step(v, make_pet_config(pet_size=(10, 10)), 0, 100, 0, 100)
        self.assertEqual(v.position, [90, 0])
        self.assertEqual(v.motion[0], 0)

    def test_bottom_boundary_is_clamped(self):
        v = make_variable(position=(0, 95), motion=(0, 10))
        step(v, make_pet_config(pet_size=(10, 10)), 0, 100, 0, 100)
        self.assertEqual(v.position, [0, 90])
        self.assertEqual(v.motion[1], 0)

    def test_elasticity_decays_motion(self):
        v = make_variable(position=(95, 0), motion=(10, 0))
        config = make_pet_config(
            pet_size=(10, 10), elasticity={"right": 50, "left": 50}
        )
        step(v, config, 0, 100, 0, 100)
        self.assertEqual(v.motion[0], -5)
        self.assertEqual(v.position, [85, 0])


class TranslaterTest(unittest.TestCase):
    def test_missing_key_returns_fallback(self):
        translater = Translater({}, "zh-cn")
        self.assertEqual(translater.gt("no.such.key", "fallback"), "fallback")
        self.assertIn("no.such.key", translater.missing_keys)

    def test_missing_language_falls_back_to_en_us(self):
        translater = Translater({"k": {"en-us": "Hello"}}, "zh-cn")
        self.assertEqual(translater.gt("k", "fallback"), "Hello")

    def test_placeholders_are_filled(self):
        translater = Translater({"k": {"zh-cn": "加载 {id}"}}, "zh-cn")
        self.assertEqual(translater.gt("k", "", id="lib"), "加载 lib")

    def test_missing_key_is_recorded_once(self):
        translater = Translater({}, "zh-cn")
        translater.gt("dup.key", "a")
        translater.gt("dup.key", "a")
        self.assertEqual(len([k for k in translater.missing_keys if k == "dup.key"]), 1)


class PluginManagerTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        setup_state(self.temp_dir.name)
        self.window = DummyWindow()
        self.manager = PluginManager(self.window)
        self.window.plugin_manager = self.manager

    def tearDown(self):
        for plugin_id, plugin in list(self.manager.plugins.items()):
            if plugin[1] is None:
                self.manager.plugins.pop(plugin_id, None)
                continue
            self.manager.unload(plugin_id)
        self.temp_dir.cleanup()

    def test_unload_cleans_sys_modules(self):
        self.assertTrue(self.manager.load("lib"))
        self.assertTrue(self.manager.init("lib"))
        self.assertIn("plugin_lib", sys.modules)
        self.assertIsNotNone(self.manager.get_plugin("lib")[0])

        self.assertTrue(self.manager.unload("lib"))
        self.assertNotIn("plugin_lib", sys.modules)
        self.assertNotIn("plugin_lib.plugin", sys.modules)
        self.assertIsNone(self.manager.get_plugin("lib"))

    def test_reload_keeps_module_alive(self):
        self.assertTrue(self.manager.load("lib"))
        self.assertTrue(self.manager.init("lib"))
        for _ in range(3):
            self.assertTrue(self.manager.reload("lib"))
            plugin = self.manager.get_plugin("lib")
            self.assertIsNotNone(plugin)
            self.assertIsNotNone(plugin[0])
            self.assertIn("plugin_lib", sys.modules)
            self.assertEqual(plugin[1].modules, ["plugin_lib"])

    def test_unload_without_plugin_returns_false(self):
        self.assertFalse(self.manager.unload("no.such.plugin"))

    def test_run_update_respects_delay(self):
        calls = []
        stub = types.SimpleNamespace(
            api=types.SimpleNamespace(
                update_func=[
                    UpdateFuncItem(
                        func=lambda: calls.append(1), delay=50, last_time=0.0
                    )
                ]
            )
        )
        self.manager.plugins["stub"] = (stub, None)

        self.manager.run_update()
        self.assertEqual(len(calls), 1)

        self.manager.run_update()
        self.assertEqual(len(calls), 1)

        time.sleep(0.06)
        self.manager.run_update()
        self.assertEqual(len(calls), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)

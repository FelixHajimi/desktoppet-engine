from __future__ import annotations

import inspect
import json
import logging
import os
import sys
import tempfile
import time
import types
import unittest
import zipfile

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = os.path.dirname(os.path.abspath(__file__))
if "desktoppet" not in sys.modules:
    package = types.ModuleType("desktoppet")
    package.__path__ = [ROOT]
    package.__package__ = "desktoppet"
    sys.modules["desktoppet"] = package

from desktoppet.api import UpdateFuncItem  # pyright: ignore[reportMissingImports]
from desktoppet.common.dir import DirPath, Image, Pet, Resource  # pyright: ignore[reportMissingImports]
from desktoppet.common.fallback import FALLBACK_MAP  # pyright: ignore[reportMissingImports]
from desktoppet.common.modules import (  # pyright: ignore[reportMissingImports]
    VERSION,
    Logger,
    PetConfig,
    PluginConfig,
    RunningState,
    Setting,
    Translator,
)
from desktoppet.common.state import state  # pyright: ignore[reportMissingImports]
from desktoppet.physics import step  # pyright: ignore[reportMissingImports]
from desktoppet.plugin_manager import PluginManager  # pyright: ignore[reportMissingImports]

ENTER_CODE = """
api.menu_structure = [api.contracts.ElementItem("$", "Demo", lambda: None)]


def destroy():
    pass
"""

SYNCED_MODULES = (
    "desktoppet.api",
    "desktoppet.plugin_manager",
    "desktoppet.physics",
    "desktoppet.common.menu",
)


def sync_translater(T: Translator):
    state.translater = T
    for name in SYNCED_MODULES:
        module = sys.modules.get(name)
        if module is not None:
            module.T = T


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


def make_variable(position=(0, 0), velocity=(0, 0)) -> RunningState:
    return RunningState(
        press_pos=None,
        position=list(position),
        velocity=list(velocity),
        physics_enabled=True,
        animation_enabled=True,
        last_pos=None,
    )


def make_plugin_zip(
    path: str,
    plugin_id: str,
    enter: str | None = None,
    allow_load: list[str] | None = None,
    version: list[str] | None = None,
    code: str | None = None,
):
    config = PluginConfig(
        id=plugin_id,
        name={"zh-cn": f"{plugin_id} 中文", "en-us": plugin_id.title()},
        description={"zh-cn": "测试插件", "en-us": "Test plugin"},
        author="test",
        version=list(version or [VERSION]),
        allow_load=list(allow_load or ["*"]),
        enter=enter or "enter",
    )
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as f:
        f.writestr("config.json", json.dumps(config.__dict__, ensure_ascii=False))
        if code is not None:
            f.writestr(f"{config.enter}.py", code)


def setup_state(pet_root: str, plugin_dir: str, plugin_files: list[str]):
    sync_translater(Translator({}, FALLBACK_MAP, "zh-cn"))
    state.setting = Setting(load_pet="test", language="zh-cn")
    state.pet_config = make_pet_config()
    state.dir_path = DirPath(
        log=os.path.join(pet_root, "log"),
        pet=(
            pet_root,
            Pet(
                plugin=("", []),
                resource=("", Resource(image=("", Image(icon={}, movie={})))),
                config=os.path.join(pet_root, "config.json"),
            ),
        ),
        plugin=(plugin_dir, plugin_files),
        resource=("", Resource(image=("", Image(icon={}, movie={})))),
        language="",
        setting="",
    )
    state.logger = logging.getLogger("test")
    state.left_edge = 0
    state.right_edge = 100
    state.top_edge = 0
    state.bottom_edge = 100


class DummyWindow:
    def __init__(self):
        self.v = make_variable()
        self.plugin_manager = None


def setUpModule():
    logging.getLogger("desktoppet").addHandler(logging.NullHandler())


class CaptureHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.records: list[logging.LogRecord] = []

    def emit(self, record: logging.LogRecord):
        self.records.append(record)


def make_capture_logger(name: str) -> tuple[Logger, CaptureHandler]:
    logger = logging.getLogger(name)
    logger.handlers.clear()
    logger.propagate = False
    logger.setLevel(logging.DEBUG)
    handler = CaptureHandler()
    logger.addHandler(handler)
    return Logger(logger), handler


class PhysicsTest(unittest.TestCase):
    def test_left_boundary_is_clamped(self):
        v = make_variable(position=(0, 0), velocity=(-10, 0))
        step(v, make_pet_config(pet_size=(10, 10)), 0, 100, 0, 100)
        self.assertEqual(v.position, [0, 0])
        self.assertEqual(v.velocity[0], 0)

    def test_right_boundary_is_clamped(self):
        v = make_variable(position=(95, 0), velocity=(10, 0))
        step(v, make_pet_config(pet_size=(10, 10)), 0, 100, 0, 100)
        self.assertEqual(v.position, [90, 0])
        self.assertEqual(v.velocity[0], 0)

    def test_bottom_boundary_is_clamped(self):
        v = make_variable(position=(0, 95), velocity=(0, 10))
        step(v, make_pet_config(pet_size=(10, 10)), 0, 100, 0, 100)
        self.assertEqual(v.position, [0, 90])
        self.assertEqual(v.velocity[1], 0)

    def test_elasticity_decays_motion(self):
        v = make_variable(position=(95, 0), velocity=(10, 0))
        config = make_pet_config(
            pet_size=(10, 10), elasticity={"right": 50, "left": 50}
        )
        step(v, config, 0, 100, 0, 100)
        self.assertEqual(v.velocity[0], -5)
        self.assertEqual(v.position, [85, 0])


class TranslatorTest(unittest.TestCase):
    def test_missing_key_returns_given_fallback(self):
        T = Translator({}, FALLBACK_MAP, "zh-cn")
        self.assertEqual(T.gt("no.such.key", "fallback"), "fallback")
        self.assertIn("no.such.key", T.missing_keys)

    def test_missing_key_uses_fallback_map(self):
        T = Translator({}, FALLBACK_MAP, "zh-cn")
        self.assertEqual(
            T.gt("lg.p.nf", id="demo", count=2),
            FALLBACK_MAP["lg.p.nf"].format(id="demo", count=2),
        )

    def test_unknown_key_without_fallback_is_marked(self):
        T = Translator({}, FALLBACK_MAP, "zh-cn")
        self.assertEqual(T.gt("no.such.key"), "[fallback:no.such.key]")

    def test_missing_language_falls_back_to_en_us(self):
        T = Translator({"k": {"en-us": "Hello"}}, FALLBACK_MAP, "zh-cn")
        self.assertEqual(T.gt("k", "fallback"), "Hello")

    def test_text_map_wins_over_fallback_map(self):
        T = Translator({"lg.p.nf": {"zh-cn": "找不到插件 {id}"}}, FALLBACK_MAP, "zh-cn")
        self.assertEqual(T.gt("lg.p.nf", None, id="demo", count=1), "找不到插件 demo")

    def test_placeholders_are_filled(self):
        T = Translator({"k": {"zh-cn": "加载 {id}"}}, FALLBACK_MAP, "zh-cn")
        self.assertEqual(T.gt("k", "", id="lib"), "加载 lib")

    def test_missing_key_is_recorded_once(self):
        T = Translator({}, FALLBACK_MAP, "zh-cn")
        T.gt("dup.key", "a")
        T.gt("dup.key", "a")
        self.assertEqual(len([key for key in T.missing_keys if key == "dup.key"]), 1)

    def test_configure_swaps_map_and_resets_missing(self):
        T = Translator({}, FALLBACK_MAP, "zh-cn")
        T.gt("no.such.key", "a")
        self.assertTrue(T.missing_keys)
        T.configure({"k": {"zh-cn": "新"}}, FALLBACK_MAP, "zh-cn")
        self.assertEqual(T.missing_keys, set())
        self.assertEqual(T.gt("k"), "新")


class LoggerTest(unittest.TestCase):
    def test_factory_keeps_log_levels(self):
        lg, handler = make_capture_logger("test.logger.level")
        T = Translator({}, FALLBACK_MAP, "zh-cn")
        lg.dx(T, "lg.p.nf", id="demo", count=1)
        lg.ix(T, "lg.p.ld_ok", id="demo", name="演示", enter="enter")
        lg.wx(T, "lg.w.icon_miss", icon="icon.png")
        lg.ex(T, "lg.ph.bad", position=[0, 0], velocity=[1, 1])
        levels = [record.levelno for record in handler.records]
        self.assertEqual(
            levels,
            [logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR],
        )

    def test_wx_translates_message(self):
        lg, handler = make_capture_logger("test.logger.translate")
        T = Translator(
            {"lg.w.icon_miss": {"zh-cn": "找不到图标 {icon}"}}, FALLBACK_MAP, "zh-cn"
        )
        lg.wx(T, "lg.w.icon_miss", icon="icon.png")
        self.assertEqual(handler.records[0].getMessage(), "找不到图标 icon.png")

    def test_explicit_fallback_is_used(self):
        lg, handler = make_capture_logger("test.logger.fallback")
        T = Translator({}, FALLBACK_MAP, "zh-cn")
        lg.wx(T, "no.such.key", "raw {name}", name="value")
        self.assertEqual(handler.records[0].getMessage(), "raw value")

    def test_factory_reports_caller_location(self):
        lg, handler = make_capture_logger("test.logger.where.factory")
        T = Translator({}, FALLBACK_MAP, "zh-cn")
        line = inspect.currentframe().f_lineno + 1
        lg.wx(T, "lg.w.movie_miss", movie="idle.gif")
        record = handler.records[0]
        self.assertEqual(record.lineno, line)
        self.assertEqual(os.path.basename(record.pathname), "test_engine.py")

    def test_direct_call_reports_caller_location(self):
        lg, handler = make_capture_logger("test.logger.where.direct")
        line = inspect.currentframe().f_lineno + 1
        lg.w("plain message")
        record = handler.records[0]
        self.assertEqual(record.lineno, line)
        self.assertEqual(os.path.basename(record.pathname), "test_engine.py")


class PluginManagerTest(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        plugin_dir = os.path.join(self.temp_dir.name, "plugins")
        os.makedirs(plugin_dir, exist_ok=True)
        self.demo_zip = os.path.join(plugin_dir, "Demo.zip")
        self.other_zip = os.path.join(plugin_dir, "Other.zip")
        self.broken_zip = os.path.join(plugin_dir, "Broken.zip")
        self.old_zip = os.path.join(plugin_dir, "Old.zip")
        self.blocked_zip = os.path.join(plugin_dir, "Blocked.zip")
        make_plugin_zip(self.demo_zip, "demo", code=ENTER_CODE)
        make_plugin_zip(self.other_zip, "other", code=ENTER_CODE)
        make_plugin_zip(self.broken_zip, "broken")
        make_plugin_zip(self.old_zip, "old", code=ENTER_CODE, version=["0.0.0"])
        make_plugin_zip(
            self.blocked_zip, "blocked", code=ENTER_CODE, allow_load=["other_pet"]
        )
        setup_state(
            self.temp_dir.name,
            plugin_dir,
            [self.demo_zip, self.other_zip, self.broken_zip, self.old_zip],
        )
        self.window = DummyWindow()
        self.manager = PluginManager(self.window)
        self.window.plugin_manager = self.manager

    def tearDown(self):
        for plugin_id, plugin in list(self.manager.plugins.items()):
            if plugin[1] is None:
                self.manager.plugins.pop(plugin_id, None)
                continue
            self.manager.unload(plugin_id)
        for name in list(sys.modules):
            if name.startswith("plugin_"):
                sys.modules.pop(name, None)
        self.temp_dir.cleanup()

    def test_load_and_init_builds_menu(self):
        self.assertTrue(self.manager.load("demo"))
        self.assertTrue(self.manager.init("demo"))
        plugin = self.manager.get_plugin("demo")
        self.assertIsNotNone(plugin[0])
        self.assertEqual(plugin[1].modules, ["plugin_demo.enter"])

        structure = []
        self.manager.merge_menu_structure("demo", structure)
        self.assertEqual(len(structure), 2)
        self.assertEqual(structure[1].label, "Demo")

    def test_init_fails_when_entry_missing(self):
        self.assertTrue(self.manager.load("broken"))
        self.assertFalse(self.manager.init("broken"))

    def test_init_fails_when_import_source_missing(self):
        self.assertTrue(self.manager.load("demo"))
        self.assertFalse(self.manager.init("demo", "enter", [("nope", "x")]))

    def test_unload_cleans_sys_modules(self):
        self.assertTrue(self.manager.load("demo"))
        self.assertTrue(self.manager.init("demo"))
        self.assertIn("plugin_demo.enter", sys.modules)

        self.assertTrue(self.manager.unload("demo"))
        self.assertNotIn("plugin_demo.enter", sys.modules)
        self.assertIsNone(self.manager.get_plugin("demo"))

    def test_unload_without_plugin_returns_false(self):
        self.assertFalse(self.manager.unload("no.such.plugin"))

    def test_reload_keeps_module_alive(self):
        self.assertTrue(self.manager.load("demo"))
        self.assertTrue(self.manager.init("demo"))
        for _ in range(3):
            self.assertTrue(self.manager.reload("demo"))
            plugin = self.manager.get_plugin("demo")
            self.assertIsNotNone(plugin)
            self.assertIsNotNone(plugin[0])
            self.assertIn("plugin_demo.enter", sys.modules)
            self.assertEqual(plugin[1].modules, ["plugin_demo.enter"])

    def test_load_rejects_wrong_version(self):
        self.assertFalse(self.manager.load("old"))

    def test_load_rejects_not_allowed_plugin(self):
        self.assertFalse(self.manager.load("blocked"))

    def test_import_to_shares_api(self):
        self.assertTrue(self.manager.load("demo"))
        self.assertTrue(self.manager.init("demo"))
        self.assertTrue(self.manager.load("other"))
        api = self.manager.get_plugin("demo")[1].api
        self.assertTrue(api.import_module("other", "enter"))
        other_api = self.manager.get_plugin("other")[1].api
        self.assertIs(sys.modules["plugin_other.enter"].api, other_api)

    def test_run_update_respects_delay(self):
        calls = []
        stub = types.SimpleNamespace(
            api=types.SimpleNamespace(
                update_func=[
                    UpdateFuncItem(
                        callback=lambda: calls.append(1), delay=50, last_time=0.0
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

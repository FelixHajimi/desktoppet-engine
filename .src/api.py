import json
import logging
import os
import sys
import typing
import zipfile
from dataclasses import dataclass

from qtpy import QtCore

from .common.loader import build_state
from .common.menu import ContainerItem, ContainerItemHeader, ElementItem, MenuStructure
from .common.modules import Logger, Translator
from .common.state import state

if typing.TYPE_CHECKING:
    from .plugin_manager import PluginManager
    from .window import MainWindow

L = Logger(logging.getLogger(__name__))
T = state.translater


def purge_residue(plugin_manager: "PluginManager"):
    for plugin_id in list(plugin_manager.plugins):
        L.wx(T, "lg.a.res_p", id=plugin_id)
        plugin_manager.unload(plugin_id)
    for name in list(sys.modules):
        if name.startswith("plugin_"):
            L.wx(T, "lg.a.res_m", name=name)
            sys.modules.pop(name, None)


def check_resource_paths():
    pet_dir = os.path.normpath(state.dir_path.pet[0])
    pet_resource_dir = os.path.normpath(state.dir_path.pet[1].resource[0])
    global_resource_dir = os.path.normpath(state.dir_path.resource[0])
    try:
        inside_pet = os.path.commonpath([pet_resource_dir, pet_dir]) == pet_dir
        inside_global = (
            os.path.commonpath([pet_resource_dir, global_resource_dir])
            == global_resource_dir
        )
    except ValueError:
        inside_pet = False
        inside_global = False
    if inside_pet and not inside_global:
        return
    L.wx(T, "lg.a.res_mixed", pet=pet_resource_dir, global_dir=global_resource_dir)


@dataclass
class UpdateFuncItem:
    callback: typing.Callable
    delay: int
    last_time: float


@dataclass
class Contracts:
    ElementItem: object = ElementItem
    ContainerItemHeader: object = ContainerItemHeader
    ContainerItem: object = ContainerItem
    MenuStructure: object = MenuStructure
    UpdateFuncItem: object = UpdateFuncItem

    Translator: object = Translator
    Logger: object = Logger


class API:
    menu_structure: MenuStructure

    def __init__(
        self, plugin_id: str, plugin_zipfile: zipfile.ZipFile, main_window: "MainWindow"
    ):
        self.v = main_window.v
        self.plugin_manager = main_window.plugin_manager
        self.update_func: typing.List[UpdateFuncItem] = []

        self.plugin_id: str = plugin_id
        self.pet_config = state.pet_config
        self.setting = state.setting
        self.dir_path = state.dir_path
        self.plugin_data_dir = os.path.join(
            state.dir_path.pet[0], "plugin_data", plugin_id
        )
        os.makedirs(self.plugin_data_dir, exist_ok=True)
        self.left_edge = state.left_edge
        self.right_edge = state.right_edge
        self.top_edge = state.top_edge
        self.bottom_edge = state.bottom_edge

        def get_translater(plugin_zipfile=plugin_zipfile) -> Translator:
            language = (
                json.load(plugin_zipfile.open("language.json"))
                if "language.json" in plugin_zipfile.namelist()
                else {}
            )
            fallback = (
                json.load(plugin_zipfile.open("fallback.json"))
                if "fallback.json" in plugin_zipfile.namelist()
                else {}
            )
            return Translator(language, fallback, state.setting.language)

        self.T = get_translater()

        self.contracts = Contracts()
        self.main_window = main_window

    def import_module(
        self,
        plugin_id: str,
        key: str,
        imports: typing.Optional[typing.List[typing.Tuple[str, str]]] = None,
    ) -> bool:
        to_module_name = f"plugin_{plugin_id}.{key}"
        if to_module_name in sys.modules:
            return True
        if not self.plugin_manager.init(plugin_id, key, imports):
            L.wx(T, "lg.a.imp_to_fail", id=self.plugin_id, to=to_module_name)
            return False
        return True

    def import_to_self(
        self, plugin_id: str, key: str, namespace: typing.Dict[str, typing.Any]
    ) -> bool:
        if plugin_id not in self.plugin_manager.plugins:
            self.plugin_manager.load(plugin_id)
        if not self.import_module(plugin_id, key):
            return False
        module = sys.modules[f"plugin_{plugin_id}.{key}"]
        for name, value in vars(module).items():
            if name.startswith("__") or name == "api":
                continue
            namespace.setdefault(name, value)
        return True

    def restart(self):
        def _exec():
            data_root = os.path.dirname(state.dir_path.setting)
            if not build_state(data_root, T):
                return
            check_resource_paths()
            old_window = self.main_window
            old_window.main_timer.stop()
            old_window.movie.stop()
            for plugin_id in list(old_window.plugin_manager.plugins):
                old_window.plugin_manager.unload(plugin_id)
            purge_residue(old_window.plugin_manager)

            from . import init
            from .window import MainWindow

            try:
                new_window = MainWindow()
            except Exception:
                L.ex(T, "lg.a.rs_win_fail")
                old_window.main_timer.start(20)
                return
            init.main_window = new_window
            self.main_window = new_window
            new_window.show()
            old_window.close()
            old_window.deleteLater()
            L.ix(
                T,
                "lg.a.rs_done",
                pet=state.pet_config.id,
                language=state.setting.language,
            )

        QtCore.QTimer.singleShot(0, _exec)

import json
import logging
import os
import sys
import time
import types
import typing
import zipfile
from dataclasses import dataclass

from .common.menu import ContainerItem, ContainerItemHead, ElementItem, MenuStructure
from .common.modules import VERSION, PluginConfig, PluginData, Translater
from .common.state import state

if typing.TYPE_CHECKING:
    from .window import Window


@dataclass
class UpdateFuncItem:
    func: typing.Callable
    delay: int
    last_time: float


class API:
    @dataclass
    class Classes:
        ElementItem: object = ElementItem
        ContainerItemHead: object = ContainerItemHead
        ContainerItem: object = ContainerItem
        MenuStructure: object = MenuStructure
        UpdateFuncItem: object = UpdateFuncItem

    menu_structure: MenuStructure

    def __init__(
        self, plugin_id: str, plugin_zipfile: zipfile.ZipFile, main_window: "Window"
    ):
        self.v = main_window.v
        self.plugin_manager = main_window.plugin_manager
        self.update_func: typing.List[UpdateFuncItem] = []

        self.plugin_id: str = plugin_id
        self.pet_config = state.pet_config
        self.setting = state.setting
        self.dir_path = state.dir_path
        self.data_dir = os.path.join(
            os.path.dirname(state.dir_path.pet.config), "plugin_data", plugin_id
        )
        os.makedirs(self.data_dir, exist_ok=True)
        self.left_edge = state.left_edge
        self.right_edge = state.right_edge
        self.top_edge = state.top_edge
        self.bottom_edge = state.bottom_edge

        def get_translater(plugin_zipfile=plugin_zipfile):
            return (
                Translater(
                    json.load(plugin_zipfile.open("language.json")),
                    state.setting.language,
                )
                if "language.json" in plugin_zipfile.namelist()
                else None
            )

        self.translater = get_translater()

        self.classes = self.Classes()
        self.main_window = main_window


class PluginModule(types.ModuleType):
    api: API


class PluginManager:
    def __init__(self, main_window: "Window"):
        self.plugins: typing.Dict[str, typing.Tuple[PluginModule, PluginData]] = {}
        self.main_window = main_window
        self.logger = logging.getLogger(__name__)

    def load(self, id: str) -> bool:
        zip_file = None
        for path in state.dir_path.plugin[1]:
            try:
                with zipfile.ZipFile(path) as f:
                    config = PluginConfig(**json.load(f.open("config.json")))
                    if config.id == id:
                        zip_file = zipfile.ZipFile(path)
                        break
            except (zipfile.BadZipFile, OSError):
                self.logger.warning(
                    state.translater.text(
                        "log.plugin.source_failed",
                        "Plugin source {path} can not be opened",
                        path=os.path.basename(path),
                    )
                )
                continue
        if zip_file is None:
            self.logger.debug(
                state.translater.text(
                    "log.plugin.not_found",
                    "Plugin {id} not found after scanning {count} zips",
                    id=id,
                    count=len(state.dir_path.plugin[1]),
                )
            )
            return False
        if not (state.pet_config.id in config.allow_load or "*" in config.allow_load):
            self.logger.debug(
                state.translater.text(
                    "log.plugin.denied",
                    "Plugin {id} refused: allow list {allow}, current pet {pet}",
                    id=id,
                    allow=config.allow_load,
                    pet=state.pet_config.id,
                )
            )
            zip_file.close()
            return False
        if VERSION not in config.version:
            self.logger.warning(
                state.translater.text(
                    "log.plugin.version",
                    "Plugin {id} version mismatch: engine {engine}, supported {supported}",
                    id=id,
                    engine=VERSION,
                    supported=config.version,
                )
            )
            zip_file.close()
            return False
        self.plugins[id] = (
            None,
            PluginData(
                id=id,
                config=PluginConfig(**json.load(zip_file.open("config.json"))),
                zip_file=zip_file,
                modules=[],
            ),
        )
        self.logger.info(
            state.translater.text(
                "log.plugin.loaded",
                "Plugin {id} loaded ({name}, enter {enter})",
                id=id,
                name=config.name[state.setting.language],
                enter=config.enter,
            )
        )
        return True

    def unload(self, id: str) -> bool:
        plugin = self.get_plugin(id)
        if plugin is None:
            return False
        plugin_data = plugin[1]
        plugin_module = plugin[0]

        if plugin_module is not None:
            if hasattr(plugin_module, "destroy"):
                try:
                    plugin_module.destroy()
                except Exception:
                    self.logger.exception(
                        state.translater.text(
                            "log.plugin.destroy_failed",
                            "Plugin {id} destroy failed",
                            id=id,
                        )
                    )
            plugin_module.api.update_func.clear()
        plugin_data.zip_file.close()
        for module in plugin_data.modules:
            sys.modules.pop(module, None)
        self.plugins.pop(id, None)
        self.logger.info(
            state.translater.text(
                "log.plugin.unloaded",
                "Plugin {id} unloaded, {count} modules cleaned",
                id=id,
                count=len(plugin_data.modules),
            )
        )
        return True

    def reload(self, id: str) -> bool:
        for action in (self.unload, self.load, self.init):
            if not action(id):
                self.logger.warning(
                    state.translater.text(
                        "log.plugin.reload_failed",
                        "Plugin {id} reload failed at {step}",
                        id=id,
                        step=action.__name__,
                    )
                )
                return False
        return True

    def get_plugin(
        self, id: str, default: typing.Any = None
    ) -> typing.Union[typing.Tuple[PluginModule, PluginData], None]:
        return self.plugins.get(id, default)

    def init(self, id: str) -> bool:
        plugin = self.get_plugin(id)
        if plugin is None:
            return False
        plugin_data = plugin[1]

        plugin_name = f"plugin_{plugin_data.id}"
        plugin_module: PluginModule = types.ModuleType(plugin_name)
        plugin_module.__package__ = plugin_name
        plugin_module.__path__ = []
        sys.modules[plugin_name] = plugin_module
        self.plugins[id][1].modules.append(plugin_name)
        for name in plugin_data.zip_file.namelist():
            if (
                name.endswith(".py")
                and name != plugin_data.config.enter
                and name != "__init__.py"
                and "/" not in name
            ):
                sub_name = f"{plugin_name}.{name[:-3]}"
                sub = types.ModuleType(sub_name)
                sub.__package__ = plugin_data.id
                sub.__file__ = name
                sys.modules[sub_name] = sub
                self.plugins[id][1].modules.append(sub_name)
                try:
                    exec(plugin_data.zip_file.open(name).read(), sub.__dict__)
                except Exception:
                    self.logger.exception(
                        state.translater.text(
                            "log.plugin.module_failed",
                            "Plugin {id} submodule {module} failed",
                            id=id,
                            module=name,
                        )
                    )
                    for module in plugin_data.modules:
                        sys.modules.pop(module, None)
                    plugin_data.modules = []
                    return False

        def get_api(plugin_data: PluginData = plugin_data) -> API:
            return API(plugin_data.id, plugin_data.zip_file, self.main_window)

        plugin_module.api = get_api()
        try:
            exec(
                plugin_data.zip_file.open(plugin_data.config.enter).read(),
                plugin_module.__dict__,
            )
        except Exception:
            self.logger.exception(
                state.translater.text(
                    "log.plugin.enter_failed",
                    "Plugin {id} entry {enter} failed",
                    id=id,
                    enter=plugin_data.config.enter,
                )
            )
            return False
        self.plugins[id] = (plugin_module, self.plugins[id][1])
        self.logger.info(
            state.translater.text(
                "log.plugin.inited",
                "Plugin {id} initialized with {count} modules",
                id=id,
                count=len(plugin_data.modules),
            )
        )
        return True

    def run_update(self):
        for plugin_id, (plugin, _plugin_data) in list(self.plugins.items()):
            if plugin is None:
                continue
            for item in list(plugin.api.update_func):
                if time.monotonic() * 1000 - item.last_time >= item.delay:
                    item.last_time = time.monotonic() * 1000
                    try:
                        item.func()
                    except Exception:
                        plugin.api.update_func.remove(item)
                        self.logger.exception(
                            state.translater.text(
                                "log.plugin.update_failed",
                                "Plugin {id} update callback failed and was removed",
                                id=plugin_id,
                            )
                        )

    def join_menu_structure(self, id: str, menu_structure: MenuStructure):
        plugin = self.get_plugin(id)
        if plugin is None:
            return
        items = getattr(plugin[0].api, "menu_structure", [])
        if not items:
            self.logger.debug(
                state.translater.text(
                    "log.plugin.menu_missing",
                    "Plugin {id} has no menu_structure",
                    id=id,
                )
            )
            return
        menu_structure.append(ElementItem("-"))
        for item in items:
            menu_structure.append(item)

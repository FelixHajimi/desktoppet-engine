import json
import logging
import os
import sys
import time
import types
import typing
import zipfile

from .api import API, import_files
from .common.menu import ElementItem, MenuStructure
from .common.modules import VERSION, PluginConfig, PluginData
from .common.state import state

if typing.TYPE_CHECKING:
    from .window import Window

logger = logging.getLogger(__name__)


class PluginModule(types.ModuleType):
    api: API


class PluginManager:
    def __init__(self, main_window: "Window"):
        self.plugins: typing.Dict[str, typing.Tuple[PluginModule, PluginData]] = {}
        self.main_window = main_window

    def load(self, plugin_id: str) -> bool:
        zip_file = None
        for path in state.dir_path.pet[1].plugin[1]:
            try:
                with zipfile.ZipFile(path) as f:
                    config = PluginConfig(**json.load(f.open("config.json")))
                    if config.id == plugin_id:
                        zip_file = zipfile.ZipFile(path)
                        break
            except (
                zipfile.BadZipFile,
                OSError,
                KeyError,
                ValueError,
                UnicodeDecodeError,
                TypeError,
            ):
                logger.warning(
                    state.translater.gt(
                        "log.plugin.source_failed",
                        "Plugin source {path} can not be opened",
                        path=os.path.basename(path),
                    )
                )
                continue
        if zip_file is None:
            for path in state.dir_path.plugin[1]:
                try:
                    with zipfile.ZipFile(path) as f:
                        config = PluginConfig(**json.load(f.open("config.json")))
                        if config.id == plugin_id:
                            zip_file = zipfile.ZipFile(path)
                            break
                except (
                    zipfile.BadZipFile,
                    OSError,
                    KeyError,
                    ValueError,
                    UnicodeDecodeError,
                    TypeError,
                ):
                    logger.warning(
                        state.translater.gt(
                            "log.plugin.source_failed",
                            "Plugin source {path} can not be opened",
                            path=os.path.basename(path),
                        )
                    )
                    continue
            if zip_file is None:
                logger.debug(
                    state.translater.gt(
                        "log.plugin.not_found",
                        "Plugin {id} not found after scanning {count} zips",
                        id=plugin_id,
                        count=len(state.dir_path.plugin[1]),
                    )
                )
                return False
        if not (state.pet_config.id in config.allow_load or "*" in config.allow_load):
            logger.debug(
                state.translater.gt(
                    "log.plugin.denied",
                    "Plugin {id} refused: allow list {allow}, current pet {pet}",
                    id=plugin_id,
                    allow=config.allow_load,
                    pet=state.pet_config.id,
                )
            )
            zip_file.close()
            return False
        if VERSION not in config.version:
            logger.warning(
                state.translater.gt(
                    "log.plugin.version",
                    "Plugin {id} version mismatch: engine {engine}, supported {supported}",
                    id=plugin_id,
                    engine=VERSION,
                    supported=config.version,
                )
            )
            zip_file.close()
            return False
        self.plugins[plugin_id] = (
            None,
            PluginData(
                id=plugin_id,
                config=PluginConfig(**json.load(zip_file.open("config.json"))),
                zip_file=zip_file,
                modules=[],
            ),
        )
        logger.info(
            state.translater.gt(
                "log.plugin.loaded",
                "Plugin {id} loaded ({name}, enter {enter})",
                id=plugin_id,
                name=config.name[state.setting.language],
                enter=config.enter,
            )
        )
        return True

    def unload(self, plugin_id: str) -> bool:
        plugin = self.get_plugin(plugin_id)
        if plugin is None:
            logger.debug(
                state.translater.gt(
                    "log.plugin.unload_missing",
                    "Can not unload plugin {id}, not found",
                    id=plugin_id,
                )
            )
            return False
        plugin_module, plugin_data = plugin

        if plugin_module is not None:
            if hasattr(plugin_module, "destroy"):
                try:
                    plugin_module.destroy()
                except Exception:
                    logger.exception(
                        state.translater.gt(
                            "log.plugin.destroy_failed",
                            "Plugin {id} destroy failed",
                            id=plugin_id,
                        )
                    )
            del_list = []
            for key in import_files:
                if key[0] == plugin_id:
                    del_list.append(key)
            for key in del_list:
                del import_files[key]
            plugin_module.api.update_func.clear()
        plugin_data.zip_file.close()
        for module in plugin_data.modules:
            sys.modules.pop(module, None)
        self.plugins.pop(plugin_id, None)
        logger.info(
            state.translater.gt(
                "log.plugin.unloaded",
                "Plugin {id} unloaded, {count} modules cleaned",
                id=plugin_id,
                count=len(plugin_data.modules),
            )
        )
        return True

    def reload(self, plugin_id: str) -> bool:
        for action in (self.unload, self.load, self.init):
            if not action(plugin_id):
                logger.warning(
                    state.translater.gt(
                        "log.plugin.reload_failed",
                        "Plugin {id} reload failed at {step}",
                        id=plugin_id,
                        step=action.__name__,
                    )
                )
                return False
        logger.info(
            state.translater.gt(
                "log.plugin.reload_ok", "Plugin {id} reloaded", id=plugin_id
            )
        )
        return True

    def get_plugin(
        self, plugin_id: str, default: typing.Any = None
    ) -> typing.Union[typing.Tuple[PluginModule, PluginData], None]:
        return self.plugins.get(plugin_id, default)

    def init(self, plugin_id: str, key: typing.Union[str, None] = None) -> bool:
        plugin = self.get_plugin(plugin_id)
        if plugin is None:
            logger.debug(
                state.translater.gt(
                    "log.plugin.init_missing",
                    "Can not init plugin {id}, not found",
                    id=plugin_id,
                )
            )
            return False
        plugin_data = plugin[1]
        if key is None:
            key = plugin_data.config.enter

        plugin_name = f"plugin_{plugin_data.id}{f'.{key}' if key != plugin_data.config.enter else ''}"
        plugin_module: PluginModule = types.ModuleType(plugin_name)
        plugin_module.__package__ = plugin_name
        plugin_module.__path__ = []
        sys.modules[plugin_name] = plugin_module
        self.plugins[plugin_id][1].modules.append(plugin_name)

        def get_api(plugin_data: PluginData = plugin_data) -> API:
            return API(plugin_data.id, plugin_data.zip_file, self.main_window)

        plugin_module.api = get_api()
        file_name = key + ".py"
        try:
            code_object = compile(
                plugin_data.zip_file.open(file_name).read().decode(),
                f"{plugin_data.id}.{key}.py",
                "exec",
            )
            exec(
                code_object,
                plugin_module.__dict__,
            )
        except Exception:
            logger.exception(
                state.translater.gt(
                    "log.plugin.enter_failed",
                    "Plugin {id} entry {enter} failed",
                    id=plugin_id,
                    enter=file_name,
                )
            )
            return False
        self.plugins[plugin_id] = (plugin_module, self.plugins[plugin_id][1])
        logger.info(
            state.translater.gt(
                "log.plugin.inited",
                "Plugin {id} initialized with {count} modules",
                id=plugin_id,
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
                        logger.exception(
                            state.translater.gt(
                                "log.plugin.update_failed",
                                "Plugin {id} update callback failed and was removed",
                                id=plugin_id,
                            )
                        )

    def join_menu_structure(self, plugin_id: str, menu_structure: MenuStructure):
        plugin = self.get_plugin(plugin_id)
        if plugin is None or plugin[0] is None:
            return
        items = getattr(plugin[0].api, "menu_structure", [])
        if not items:
            logger.debug(
                state.translater.gt(
                    "log.plugin.menu_missing",
                    "Plugin {id} has no menu_structure",
                    id=plugin_id,
                )
            )
            return
        menu_structure.append(ElementItem("-"))
        for item in items:
            menu_structure.append(item)

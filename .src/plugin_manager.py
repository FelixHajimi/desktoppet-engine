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
from .common.modules import VERSION, Logger, PluginConfig, PluginData
from .common.state import state

if typing.TYPE_CHECKING:
    from .window import Window

L = Logger(logging.getLogger(__name__))
T = state.translater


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
            ) as error:
                L.w(
                    T.gt(
                        "lg.p.src_fail",
                        path=os.path.basename(path),
                        error=error,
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
                ) as error:
                    L.w(
                        T.gt(
                            "lg.p.src_fail",
                            path=os.path.basename(path),
                            error=error,
                        )
                    )
                    continue
            if zip_file is None:
                L.d(
                    T.gt(
                        "lg.p.nf",
                        id=plugin_id,
                        count=len(state.dir_path.plugin[1]),
                    )
                )
                return False
        if not (state.pet_config.id in config.allow_load or "*" in config.allow_load):
            L.d(
                T.gt(
                    "lg.p.deny",
                    id=plugin_id,
                    allow=config.allow_load,
                    pet=state.pet_config.id,
                )
            )
            zip_file.close()
            return False
        if VERSION not in config.version:
            L.w(
                T.gt(
                    "lg.p.ver",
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
                api=None,
            ),
        )
        L.i(
            T.gt(
                "lg.p.ld_ok",
                id=plugin_id,
                name=config.name[state.setting.language],
                enter=config.enter,
            )
        )
        return True

    def unload(self, plugin_id: str) -> bool:
        plugin = self.get_plugin(plugin_id)
        if plugin is None:
            L.d(T.gt("lg.p.ul_miss", id=plugin_id))
            return False
        plugin_module, plugin_data = plugin

        if plugin_module is not None:
            if hasattr(plugin_module, "destroy"):
                try:
                    plugin_module.destroy()
                except Exception:
                    L.logger.exception(T.gt("lg.p.destroy_fail", id=plugin_id))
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
        L.i(T.gt("lg.p.ul_ok", id=plugin_id, count=len(plugin_data.modules)))
        return True

    def reload(self, plugin_id: str) -> bool:
        for action in (self.unload, self.load, self.init):
            if not action(plugin_id):
                L.w(T.gt("lg.p.rl_fail", id=plugin_id, step=action.__name__))
                return False
        L.i(T.gt("lg.p.rl_ok", id=plugin_id))
        return True

    def get_plugin(
        self, plugin_id: str, default: typing.Any = None
    ) -> typing.Optional[typing.Tuple[PluginModule, PluginData]]:
        return self.plugins.get(plugin_id, default)

    def init(
        self,
        plugin_id: str,
        key: typing.Optional[str] = None,
        import_list: typing.Optional[typing.List[typing.Tuple[str, str]]] = None,
    ) -> bool:
        plugin = self.get_plugin(plugin_id)
        if plugin is None:
            L.d(T.gt("lg.p.init_miss", id=plugin_id))
            return False
        plugin_data = plugin[1]
        if key is None:
            key = plugin_data.config.enter
        if import_list is None:
            import_list = []

        plugin_name = f"plugin_{plugin_data.id}.{key}"
        plugin_module: PluginModule = types.ModuleType(plugin_name)
        self.plugins[plugin_id] = (plugin_module, self.plugins[plugin_id][1])
        sys.modules[plugin_name] = plugin_module
        self.plugins[plugin_id][1].modules.append(plugin_name)

        def get_api(plugin_data: PluginData = plugin_data) -> API:
            return API(plugin_data.id, plugin_data.zip_file, self.main_window)

        if plugin[1].api is None:
            plugin[1].api = get_api()
        plugin_module.api = plugin[1].api
        for module in import_list:
            from_id, from_key = module
            from_module = f"plugin_{from_id}.{from_key}"
            if from_module not in sys.modules:
                if from_id not in self.plugins and not self.load(from_id):
                    L.w(T.gt("lg.p.imp_src_fail", id=plugin_id, src=from_module))
                    return False
                if not self.init(from_id, from_key):
                    L.w(T.gt("lg.p.imp_src_fail", id=plugin_id, src=from_module))
                    return False
            from_plugin: typing.Optional[types.ModuleType] = sys.modules.get(
                from_module
            )
            if from_plugin is None:
                L.w(T.gt("lg.p.imp_src_miss", id=plugin_id, src=from_module))
                return False
            for name, value in from_plugin.__dict__.items():
                if name.startswith("__") or name == "api":
                    continue
                plugin_module.__dict__.setdefault(name, value)
        file_name = key + ".py"
        if file_name not in plugin_data.zip_file.namelist():
            L.w(T.gt("lg.p.enter_miss", id=plugin_id, enter=file_name))
            return False
        try:
            code_object = compile(
                plugin_data.zip_file.open(file_name).read().decode(),
                f"{plugin_data.id}.{key}",
                "exec",
            )
            exec(code_object, plugin_module.__dict__)
        except Exception:
            L.logger.exception(T.gt("lg.p.enter_fail", id=plugin_id, enter=file_name))
            return False
        L.i(T.gt("lg.p.init_ok", id=plugin_id, count=len(plugin_data.modules)))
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
                        L.logger.exception(T.gt("lg.p.upd_fail", id=plugin_id))

    def join_menu_structure(self, plugin_id: str, menu_structure: MenuStructure):
        plugin = self.get_plugin(plugin_id)
        if plugin is None or plugin[0] is None:
            return
        items = getattr(plugin[0].api, "menu_structure", [])
        if not items:
            L.d(T.gt("lg.p.mn_miss", id=plugin_id))
            return
        menu_structure.append(ElementItem("-"))
        for item in items:
            menu_structure.append(item)

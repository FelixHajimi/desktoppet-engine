import json
import logging
import os
import sys
import typing
import zipfile
from dataclasses import dataclass

from qtpy import QtCore

from .common.dir import Image, Pet, Resource
from .common.menu import ContainerItem, ContainerItemHead, ElementItem, MenuStructure
from .common.modules import VERSION, PetConfig, Setting, Translater
from .common.state import state

if typing.TYPE_CHECKING:
    from .plugin_manager import PluginManager
    from .window import Window

import_files: typing.Dict[typing.Tuple[str, str], typing.Dict[str, typing.Any]] = {}
logger = logging.getLogger(__name__)


def purge_residue(plugin_manager: "PluginManager") -> None:
    for plugin_id in list(plugin_manager.plugins):
        logger.warning(
            state.translater.gt(
                "log.api.residue_plugin",
                "Plugin {id} remained after unload, removing it",
                id=plugin_id,
            )
        )
        plugin_manager.unload(plugin_id)
    for name in list(sys.modules):
        if name.startswith("plugin_"):
            logger.warning(
                state.translater.gt(
                    "log.api.residue_module",
                    "Module {name} remained in sys.modules, removing it",
                    name=name,
                )
            )
            sys.modules.pop(name, None)
    for plugin_id, key in list(import_files):
        if plugin_id not in plugin_manager.plugins:
            logger.warning(
                state.translater.gt(
                    "log.api.residue_import",
                    "Import cache of {id}.{lib} remained, removing it",
                    id=plugin_id,
                    lib=key,
                )
            )
            import_files.pop((plugin_id, key), None)


def check_resource_paths() -> None:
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
    logger.warning(
        state.translater.gt(
            "log.api.resource_mixed",
            "Pet resource {pet} overlaps global resource {global_dir}",
            pet=pet_resource_dir,
            global_dir=global_resource_dir,
        )
    )


@dataclass
class UpdateFuncItem:
    func: typing.Callable
    delay: int
    last_time: float


@dataclass
class Classes:
    ElementItem: object = ElementItem
    ContainerItemHead: object = ContainerItemHead
    ContainerItem: object = ContainerItem
    MenuStructure: object = MenuStructure
    UpdateFuncItem: object = UpdateFuncItem


class API:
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
        self.data_dir = os.path.join(state.dir_path.pet[0], "plugin_data", plugin_id)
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
                else Translater({}, state.setting.language)
            )

        self.translater = get_translater()

        self.classes = Classes()
        self.main_window = main_window

    def import_from(
        self, plugin_id: str, key: str, _dict: typing.Dict[str, typing.Any]
    ) -> bool:
        if plugin_id not in self.plugin_manager.plugins and not (
            self.plugin_manager.load(plugin_id)
        ):
            logger.warning(
                state.translater.gt(
                    "log.plugin.import_failed",
                    "Can not import {key} from plugin {id}, plugin is not available",
                    key=key,
                    id=plugin_id,
                )
            )
            return False
        try:
            with self.plugin_manager.plugins[plugin_id][1].zip_file.open(
                f"{key}.py"
            ) as source:
                code = source.read()
        except (KeyError, zipfile.BadZipFile, OSError):
            logger.warning(
                state.translater.gt(
                    "log.plugin.import_missing",
                    "Plugin {id} has no library {key}",
                    key=key,
                    id=plugin_id,
                )
            )
            return False
        if (plugin_id, key) in import_files:
            _dict.update(import_files[(plugin_id, key)])
        else:
            namespace = {}
            code_object = compile(
                code.decode(),
                f"{plugin_id}.{key}.py",
                "exec",
            )
            exec(code_object, namespace)
            import_files[(plugin_id, key)] = namespace
            _dict.update(namespace)
        logger.debug(
            state.translater.gt(
                "log.api.import_ok",
                "Imported {lib} from plugin {id}",
                lib=key,
                id=plugin_id,
            )
        )
        return True

    def restart(self):
        def _exec():
            try:
                with open(state.dir_path.setting, encoding="utf-8") as f:
                    state.setting = Setting(**json.load(f))
            except (OSError, ValueError, TypeError) as error:
                logger.warning(
                    state.translater.gt(
                        "log.api.restart_setting_failed",
                        "Can not read setting {path}: {error}",
                        path=os.path.basename(state.dir_path.setting),
                        error=error,
                    )
                )
                return
            pets_dir = os.path.dirname(state.dir_path.pet[0])
            try:
                pet_folders = os.listdir(pets_dir)
            except OSError as error:
                logger.warning(
                    state.translater.gt(
                        "log.api.restart_pets_failed",
                        "Can not list pets in {path}: {error}",
                        path=pets_dir,
                        error=error,
                    )
                )
                return
            for pet_folder in pet_folders:
                pet_dir = os.path.abspath(os.path.join(pets_dir, pet_folder))
                try:
                    with open(
                        os.path.join(pet_dir, "config.json"),
                        encoding="utf-8",
                    ) as f:
                        content = json.load(f)
                    if content.get("id") != state.setting.load_pet:
                        continue
                    pet_config = PetConfig(**content)
                    if VERSION not in pet_config.version:
                        logger.warning(
                            state.translater.gt(
                                "log.pet.version",
                                "Pet {pet} needs version {supported}, engine is {engine}",
                                pet=pet_config.id,
                                supported=pet_config.version,
                                engine=VERSION,
                            )
                        )
                        continue
                    pet_plugin_dir = os.path.join(pet_dir, "plugin")
                    pet_resource_dir = os.path.join(pet_dir, "resource")
                    pet_image_dir = os.path.join(pet_resource_dir, "image")
                    pet_image = {
                        path: os.path.join(pet_image_dir, path)
                        for path in os.listdir(pet_image_dir)
                    }
                    pet_path = Pet(
                        plugin=(
                            pet_plugin_dir,
                            [
                                os.path.join(pet_plugin_dir, path)
                                for path in os.listdir(pet_plugin_dir)
                                if path.endswith(".zip")
                            ],
                        ),
                        resource=(
                            pet_resource_dir,
                            Resource(
                                image=(
                                    pet_image_dir,
                                    Image(icon=pet_image, movie=pet_image),
                                )
                            ),
                        ),
                        config=os.path.abspath(os.path.join(pet_dir, "config.json")),
                    )
                    state.pet_config = pet_config
                    state.dir_path.pet = (pet_dir, pet_path)
                except (OSError, ValueError, TypeError, KeyError) as error:
                    logger.warning(
                        state.translater.gt(
                            "log.api.restart_pet_failed",
                            "Skip pet {pet}: {error}",
                            pet=pet_folder,
                            error=error,
                        )
                    )
                    continue
                break
            else:
                return
            check_resource_paths()
            try:
                with open(state.dir_path.language, encoding="utf-8") as f:
                    state.translater = Translater(json.load(f), state.setting.language)
            except (OSError, ValueError, TypeError) as error:
                logger.warning(
                    state.translater.gt(
                        "log.api.restart_language_failed",
                        "Can not read language file: {error}",
                        error=error,
                    )
                )
                return

            old_window = self.main_window
            old_window.main_timer.stop()
            old_window.movie.stop()
            for plugin_id in list(old_window.plugin_manager.plugins):
                old_window.plugin_manager.unload(plugin_id)
            purge_residue(old_window.plugin_manager)

            from . import init
            from .window import Window

            try:
                new_window = Window()
            except Exception:
                logger.exception(
                    state.translater.gt(
                        "log.api.restart_window_failed",
                        "Can not build the new window",
                    )
                )
                old_window.main_timer.start(20)
                return
            init.window = new_window
            self.main_window = new_window
            new_window.show()
            old_window.close()
            old_window.deleteLater()
            logger.info(
                state.translater.gt(
                    "log.api.restart_done",
                    "Soft restart done, pet {pet}, language {language}",
                    pet=state.pet_config.id,
                    language=state.setting.language,
                )
            )

        QtCore.QTimer.singleShot(0, _exec)

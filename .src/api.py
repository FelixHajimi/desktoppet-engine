import json
import logging
import os
import typing
import zipfile
from dataclasses import dataclass

from .common.dir import Image, Pet, Resource
from .common.menu import ContainerItem, ContainerItemHead, ElementItem, MenuStructure
from .common.modules import PetConfig, Setting, Translater
from .common.state import state

if typing.TYPE_CHECKING:
    from .window import Window


import_files: typing.Dict[typing.Tuple[str, str], typing.Dict[str, typing.Any]] = {}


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
        self, id: str, key: str, _dict: typing.Dict[str, typing.Any]
    ) -> bool:
        if id not in self.plugin_manager.plugins and not self.plugin_manager.load(id):
            logging.getLogger(__name__).warning(
                state.translater.gt(
                    "log.plugin.import_failed",
                    "Can not import {key} from plugin {id}, plugin is not available",
                    key=key,
                    id=id,
                )
            )
            return False
        try:
            with self.plugin_manager.plugins[id][1].zip_file.open(
                f"{key}.py"
            ) as source:
                code = source.read()
        except (KeyError, zipfile.BadZipFile, OSError):
            logging.getLogger(__name__).warning(
                state.translater.gt(
                    "log.plugin.import_missing",
                    "Plugin {id} has no library {key}",
                    key=key,
                    id=id,
                )
            )
            return False
        if (id, key) in import_files:
            _dict.update(import_files[(id, key)])
        else:
            namespace = {}
            exec(code, namespace)
            import_files[(id, key)] = namespace
            _dict.update(namespace)
        logging.getLogger(__name__).debug(
            state.translater.gt(
                "log.api.import_ok",
                "Imported {lib} from plugin {id}",
                lib=key,
                id=id,
            )
        )
        return True

    def restart(self):
        logger = logging.getLogger(__name__)
        self.main_window.main_timer.stop()
        self.main_window.movie.stop()
        self.main_window.close()
        self.main_window.deleteLater()

        with open(state.dir_path.setting, encoding="utf-8") as f:
            state.setting = Setting(**json.load(f))

        for pet in os.listdir("data/pets"):
            with open(f"data/pets/{pet}/config.json", encoding="utf-8") as f:
                content = json.load(f)
            if content["id"] != state.setting.load_pet:
                continue
            state.pet_config = PetConfig(**content)
            pet_dir = os.path.abspath(f"data/pets/{pet}/")
            pet_plugin_dir = os.path.join(pet_dir, "plugin")
            pet_resource_dir = os.path.join(pet_dir, "resource")
            pet_image_dir = os.path.join(pet_resource_dir, "image")
            pet_image = {
                path: os.path.join(pet_image_dir, path)
                for path in os.listdir(pet_image_dir)
            }
            state.dir_path.pet = (
                pet_dir,
                Pet(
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
                    config=os.path.abspath(f"data/pets/{pet}/config.json"),
                ),
            )
            break

        with open(state.dir_path.language, encoding="utf-8") as f:
            state.translater = Translater(json.load(f), state.setting.language)

        from . import init
        from .window import Window

        init.window = Window()
        init.window.show()
        logger.info(
            state.translater.gt(
                "log.api.restart_done",
                "Soft restart done, pet {pet}, language {language}",
                pet=state.pet_config.id,
                language=state.setting.language,
            )
        )
        
        self.main_window = init.window

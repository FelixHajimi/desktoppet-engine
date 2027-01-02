import json
import logging
import os
import typing

from .dir import DirPath, Image, Pet, Resource
from .fallback import FALLBACK_MAP
from .modules import VERSION, Logger, PetConfig, Setting, Translator
from .state import state

L = Logger(logging.getLogger(__name__))


def find_pet(
    pets_dir: str, load_pet: str, T: Translator
) -> typing.Optional[typing.Tuple[str, PetConfig, Pet]]:
    try:
        pet_folders = os.listdir(pets_dir)
    except OSError:
        L.ex(T, "lg.ld.pets_fail", path=pets_dir)
        return None

    for pet_folder in pet_folders:
        pet_dir = os.path.abspath(os.path.join(pets_dir, pet_folder))
        try:
            with open(os.path.join(pet_dir, "config.json"), encoding="utf-8") as f:
                pet_config = json.load(f)
            if pet_config.get("id") != load_pet:
                continue
            pet_config = PetConfig(**pet_config)
            if VERSION not in pet_config.version:
                L.wx(
                    T,
                    "lg.pet.ver",
                    pet=pet_config.id,
                    supported=", ".join(pet_config.version),
                    engine=VERSION,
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
                        image=(pet_image_dir, Image(icon=pet_image, movie=pet_image))
                    ),
                ),
                config=os.path.join(pet_dir, "config.json"),
            )
        except (OSError, ValueError, TypeError, KeyError):
            L.ex(T, "lg.ld.pet_fail", pet=pet_folder)
            continue
        return pet_dir, pet_config, pet_path

    L.wx(T, "lg.ld.pet_miss", pet=load_pet)
    return None


def build_resource(resource_dir: str, T: Translator) -> typing.Optional[Resource]:
    image_dir = os.path.join(resource_dir, "image")
    try:
        icon = {
            path: os.path.join(image_dir, "icon", path)
            for path in os.listdir(os.path.join(image_dir, "icon"))
        }
        movie = {
            path: os.path.join(image_dir, "movie", path)
            for path in os.listdir(os.path.join(image_dir, "movie"))
        }
    except OSError:
        L.ex(T, "lg.ld.res_fail", path=resource_dir)
        return None
    return Resource(image=(image_dir, Image(icon=icon, movie=movie)))


def build_state(data_dir: str, T: typing.Optional[Translator] = None) -> bool:
    if T is None:
        state.translater = Translator({}, FALLBACK_MAP, "en-us")
        T = state.translater

    setting_path = os.path.join(data_dir, "setting.json")
    try:
        with open(setting_path, encoding="utf-8") as f:
            setting = Setting(**json.load(f))
    except (OSError, ValueError, TypeError):
        L.ex(T, "lg.ld.set_fail", path=os.path.basename(setting_path))
        return False

    language_path = os.path.join(data_dir, "language.json")
    try:
        with open(language_path, encoding="utf-8") as f:
            text_map = json.load(f)
    except (OSError, ValueError, TypeError):
        L.ex(T, "lg.ld.lang_fail", path=os.path.basename(language_path))
        return False

    state.translater.configure(text_map, FALLBACK_MAP, setting.language)
    T = state.translater

    found = find_pet(os.path.join(data_dir, "pets"), setting.load_pet, T)
    if found is None:
        return False
    pet_dir, pet_config, pet_path = found

    plugin_dir = os.path.join(data_dir, "plugin")
    resource_dir = os.path.join(data_dir, "resource")
    try:
        plugin_files = [
            os.path.join(plugin_dir, path)
            for path in os.listdir(plugin_dir)
            if path.endswith(".zip")
        ]
    except OSError:
        L.ex(T, "lg.ld.p_fail", path=plugin_dir)
        return False

    resource = build_resource(resource_dir, T)
    if resource is None:
        return False

    state.setting = setting
    state.pet_config = pet_config
    state.dir_path = DirPath(
        log=os.path.join(data_dir, "log"),
        pet=(pet_dir, pet_path),
        plugin=(plugin_dir, plugin_files),
        resource=(resource_dir, resource),
        language=language_path,
        setting=setting_path,
    )
    return True

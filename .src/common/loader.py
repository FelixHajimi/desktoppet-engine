import json
import logging
import os
import typing

from .dir import DirPath, Image, Pet, Resource
from .fallback import FALLBACK_MAP
from .modules import VERSION, Logger, PetConfig, Setting, Translater
from .state import state

L = Logger(logging.getLogger(__name__))


def find_pet(
    pets_dir: str, load_pet: str, T: Translater
) -> typing.Optional[typing.Tuple[str, PetConfig, Pet]]:
    try:
        pet_folders = os.listdir(pets_dir)
    except OSError as error:
        L.w(T.gt("lg.ld.pets_fail", path=pets_dir, error=error))
        return None

    for pet_folder in pet_folders:
        pet_dir = os.path.abspath(os.path.join(pets_dir, pet_folder))
        try:
            with open(os.path.join(pet_dir, "config.json"), encoding="utf-8") as f:
                content = json.load(f)
            if content.get("id") != load_pet:
                continue
            pet_config = PetConfig(**content)
            if VERSION not in pet_config.version:
                L.w(
                    T.gt(
                        "lg.pet.ver",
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
                        image=(pet_image_dir, Image(icon=pet_image, movie=pet_image))
                    ),
                ),
                config=os.path.join(pet_dir, "config.json"),
            )
        except (OSError, ValueError, TypeError, KeyError) as error:
            L.w(T.gt("lg.ld.pet_fail", pet=pet_folder, error=error))
            continue
        return pet_dir, pet_config, pet_path

    L.w(T.gt("lg.ld.pet_miss", pet=load_pet))
    return None


def build_resource(resource_dir: str, T: Translater) -> typing.Optional[Resource]:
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
    except OSError as error:
        L.w(T.gt("lg.ld.res_fail", path=resource_dir, error=error))
        return None
    return Resource(image=(image_dir, Image(icon=icon, movie=movie)))


def build_state(data_dir: str, T: typing.Optional[Translater] = None) -> bool:
    if T is None:
        state.translater = Translater({}, FALLBACK_MAP, "en-us")
        T = state.translater

    setting_path = os.path.join(data_dir, "setting.json")
    try:
        with open(setting_path, encoding="utf-8") as f:
            setting = Setting(**json.load(f))
    except (OSError, ValueError, TypeError) as error:
        L.w(
            T.gt(
                "lg.ld.set_fail",
                path=os.path.basename(setting_path),
                error=error,
            )
        )
        return False

    language_path = os.path.join(data_dir, "language.json")
    try:
        with open(language_path, encoding="utf-8") as f:
            text_map = json.load(f)
    except (OSError, ValueError, TypeError) as error:
        L.w(
            T.gt(
                "lg.ld.lang_fail",
                path=os.path.basename(language_path),
                error=error,
            )
        )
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
    except OSError as error:
        L.w(T.gt("lg.ld.p_fail", path=plugin_dir, error=error))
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

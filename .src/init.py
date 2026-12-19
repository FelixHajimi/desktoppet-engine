import json
import logging
import os
import pathlib
import sys
import time

from qtpy import QtWidgets

from .common.dir import DirPath, Image, Pet, Resource
from .common.modules import VERSION, PetConfig, Setting, Translater
from .common.state import state
from .window import Window

DATA_DIR = os.path.abspath("data")

logger = logging.getLogger(__name__)


def load() -> bool:
    state.translater = Translater({}, "en-us")

    setting_path = os.path.join(DATA_DIR, "setting.json")
    try:
        with open(setting_path, encoding="utf-8") as f:
            state.setting = Setting(**json.load(f))
    except (OSError, ValueError, TypeError) as error:
        logger.warning(
            state.translater.gt(
                "log.init.setting_failed",
                "Can not read setting {path}: {error}",
                path=os.path.basename(setting_path),
                error=error,
            )
        )
        return False

    language_path = os.path.join(DATA_DIR, "language.json")
    try:
        with open(language_path, encoding="utf-8") as f:
            state.translater = Translater(json.load(f), state.setting.language)
    except (OSError, ValueError, TypeError) as error:
        logger.warning(
            state.translater.gt(
                "log.init.language_failed",
                "Can not read language file {path}: {error}",
                path=os.path.basename(language_path),
                error=error,
            )
        )
        return False

    pets_dir = os.path.join(DATA_DIR, "pets")
    try:
        pet_folders = os.listdir(pets_dir)
    except OSError as error:
        logger.warning(
            state.translater.gt(
                "log.init.pets_failed",
                "Can not list pets in {path}: {error}",
                path=pets_dir,
                error=error,
            )
        )
        return False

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
                        image=(pet_image_dir, Image(icon=pet_image, movie=pet_image))
                    ),
                ),
                config=os.path.join(pet_dir, "config.json"),
            )
            plugin_dir = os.path.join(DATA_DIR, "plugin")
            resource_dir = os.path.join(DATA_DIR, "resource")
            image_dir = os.path.join(resource_dir, "image")
            icon = {
                path: os.path.join(image_dir, "icon", path)
                for path in os.listdir(os.path.join(image_dir, "icon"))
            }
            movie = {
                path: os.path.join(image_dir, "movie", path)
                for path in os.listdir(os.path.join(image_dir, "movie"))
            }
            state.pet_config = pet_config
            state.dir_path = DirPath(
                log=os.path.join(DATA_DIR, "log"),
                pet=(pet_dir, pet_path),
                plugin=(
                    plugin_dir,
                    [
                        os.path.join(plugin_dir, path)
                        for path in os.listdir(plugin_dir)
                        if path.endswith(".zip")
                    ],
                ),
                resource=(
                    resource_dir,
                    Resource(image=(image_dir, Image(icon=icon, movie=movie))),
                ),
                language=language_path,
                setting=setting_path,
            )
        except (OSError, ValueError, TypeError, KeyError) as error:
            logger.warning(
                state.translater.gt(
                    "log.init.pet_failed",
                    "Skip pet {pet}: {error}",
                    pet=pet_folder,
                    error=error,
                )
            )
            continue
        return True

    logger.warning(
        state.translater.gt(
            "log.init.pet_missing",
            "Can not find pet {pet}",
            pet=state.setting.load_pet,
        )
    )
    return False


def setup_logging():
    try:
        log_files = [
            name for name in os.listdir(state.dir_path.log) if name != "last.log"
        ]
    except OSError:
        log_files = []
    log_files = sorted(
        (os.path.join(state.dir_path.log, name) for name in log_files),
        key=lambda path: pathlib.Path(path).stat().st_mtime,
    )
    while len(log_files) > 10:
        os.remove(log_files.pop(0))

    handler_formatter = logging.Formatter(
        "[%(levelname)s]<%(pathname)s>(%(asctime)s)\n%(message)s\n"
    )

    start_time_handler = logging.FileHandler(
        os.path.join(
            state.dir_path.log, f"{time.strftime('%Y-%m-%d-%H', time.localtime())}.log"
        ),
        encoding="utf-8",
    )
    start_time_handler.setFormatter(handler_formatter)
    start_time_handler.setLevel(logging.WARNING)

    last_handler = logging.FileHandler(
        os.path.join(state.dir_path.log, "last.log"), "w", encoding="utf-8"
    )
    last_handler.setFormatter(handler_formatter)
    last_handler.setLevel(logging.DEBUG)

    state.logger = logging.getLogger("desktoppet")
    state.logger.propagate = False

    if sys.stderr is not None:
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setFormatter(handler_formatter)
        console_handler.setLevel(logging.DEBUG)
        state.logger.addHandler(console_handler)

    state.logger.addHandler(start_time_handler)
    state.logger.addHandler(last_handler)
    state.logger.setLevel(logging.DEBUG)
    logging.getLogger().setLevel(logging.WARNING)


if not load():
    sys.exit(1)

setup_logging()

app = QtWidgets.QApplication(sys.argv)
screen = app.primaryScreen().availableGeometry()
state.left_edge = screen.left()
state.right_edge = screen.right() + 1
state.top_edge = screen.top()
state.bottom_edge = screen.bottom() + 1
state.logger.info(
    state.translater.gt(
        "log.startup",
        "Startup: version {version}, pet {pet}, language {language}, edges {left},{top},{right},{bottom}",
        version=VERSION,
        pet=state.pet_config.id,
        language=state.setting.language,
        left=state.left_edge,
        top=state.top_edge,
        right=state.right_edge,
        bottom=state.bottom_edge,
    )
)

window = Window()

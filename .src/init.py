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

with open("data/setting.json", encoding="utf-8") as f:
    state.setting = Setting(**json.load(f))

pet_dir_name = None
state.pet_config = PetConfig(
    id="None",
    name="None",
    description={"en-us": "None"},
    author="None",
    icon="None",
    version=[VERSION],
    pet_size=[128, 128],
    load_plugin=[],
    acceleration=[0, 0],
    elasticity={},
    friction={},
)
for pet in os.listdir("data/pets"):
    with open(f"data/pets/{pet}/config.json", encoding="utf-8") as f:
        content = json.load(f)
        if content["id"] == state.setting.load_pet:
            pet_dir_name = pet
            state.pet_config = PetConfig(**content)
            if VERSION not in state.pet_config.version:
                sys.exit()
            break

if pet_dir_name is None:
    sys.exit()

pet_dir = os.path.abspath(f"data/pets/{pet_dir_name}/")
pet_plugin_dir = os.path.abspath(f"data/pets/{pet_dir_name}/plugin/")
pet_resource_dir = os.path.abspath(f"data/pets/{pet_dir_name}/resource/")
pet_image_dir = os.path.abspath(f"data/pets/{pet_dir_name}/resource/image/")
plugin_dir = os.path.abspath("data/plugin/")
resource_dir = os.path.abspath("data/resource/")
image_dir = os.path.abspath("data/resource/image/")

pet_image = {
    path: os.path.join(pet_image_dir, path) for path in os.listdir(pet_image_dir)
}
icon = {
    path: os.path.join(image_dir, "icon", path)
    for path in os.listdir(os.path.join(image_dir, "icon"))
}
movie = {
    path: os.path.join(image_dir, "movie", path)
    for path in os.listdir(os.path.join(image_dir, "movie"))
}

state.dir_path = DirPath(
    log=os.path.abspath("data/log/"),
    pet=(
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
                Resource(image=(pet_image_dir, Image(icon=pet_image, movie=pet_image))),
            ),
            config=os.path.abspath(f"data/pets/{pet_dir_name}/config.json"),
        ),
    ),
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
    language=os.path.abspath("data/language.json"),
    setting=os.path.abspath("data/setting.json"),
)
with open(state.dir_path.language, encoding="utf-8") as f:
    state.translater = Translater(json.load(f), state.setting.language)

logFiles = os.listdir(state.dir_path.log)
if "last.log" in logFiles:
    logFiles.remove("last.log")
logFiles = sorted(
    [os.path.abspath(state.dir_path.log + "/" + file) for file in logFiles],
    key=lambda file: pathlib.Path(file).stat().st_mtime,
)
while len(logFiles) > 10:
    os.remove(logFiles.pop(0))

handlerFormatter = logging.Formatter(
    "[%(levelname)s]<%(pathname)s>(%(asctime)s)\n%(message)s\n"
)

startTimeHandler = logging.FileHandler(
    f"{state.dir_path.log}/{time.strftime('%Y-%m-%d-%H', time.localtime())}.log",
    encoding="utf-8",
)
startTimeHandler.setFormatter(handlerFormatter)
startTimeHandler.setLevel(logging.WARNING)

lastHandler = logging.FileHandler(
    f"{state.dir_path.log}/last.log", "w", encoding="utf-8"
)
lastHandler.setFormatter(handlerFormatter)
lastHandler.setLevel(logging.DEBUG)

state.logger = logging.getLogger()

if sys.stderr is not None:
    consoleHandler = logging.StreamHandler(sys.stderr)
    consoleHandler.setFormatter(handlerFormatter)
    consoleHandler.setLevel(logging.DEBUG)
    state.logger.addHandler(consoleHandler)

state.logger.addHandler(startTimeHandler)
state.logger.addHandler(lastHandler)
state.logger.setLevel(logging.DEBUG)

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

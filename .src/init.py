import json
import logging
import os
import pathlib
import sys
import time

from qtpy import QtWidgets

from .common.dir import DirPath
from .common.modules import VERSION, PetConfig, Setting, Translater
from .common.state import state
from .window import Window

with open("data/setting.json", encoding="utf-8") as f:
    state.setting = Setting(**json.load(f))

pet_dir = f"NOTFOUND-{state.setting.load_pet}"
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
            pet_dir = pet
            state.pet_config = PetConfig(**content)
            if VERSION not in state.pet_config.version:
                sys.exit()
            break

state.dir_path = DirPath(
    log=os.path.abspath("data/log/"),
    pet=DirPath.Pet(
        plugin=[
            os.path.abspath(f"data/pets/{pet_dir}/plugin/{path}")
            for path in os.listdir(f"data/pets/{pet_dir}/plugin/")
            if path.endswith(".zip")
        ],
        resource=DirPath.Pet.Resource(
            image={
                path: os.path.abspath(f"data/pets/{pet_dir}/resource/image/{path}")
                for path in os.listdir(f"data/pets/{pet_dir}/resource/image/")
            }
        ),
        config=os.path.abspath(f"data/pets/{pet_dir}/config.json"),
    ),
    plugin=[
        os.path.abspath(f"data/plugin/{path}")
        for path in os.listdir("data/plugin/")
        if path.endswith(".zip")
    ],
    resource=DirPath.Resource(
        image=DirPath.Resource.Image(
            icon={
                path: os.path.abspath(f"data/resource/image/icon/{path}")
                for path in os.listdir("data/resource/image/icon/")
            },
            movie={
                path: os.path.abspath(f"data/resource/image/movie/{path}")
                for path in os.listdir("data/resource/image/movie/")
            },
        )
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
    state.translater.text(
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

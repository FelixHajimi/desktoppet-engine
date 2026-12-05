import json
import os
import sys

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

app = QtWidgets.QApplication(sys.argv)
screen = app.primaryScreen().availableGeometry()
state.left_edge = screen.left()
state.right_edge = screen.right()
state.top_edge = screen.top()
state.bottom_edge = screen.bottom()

window = Window()

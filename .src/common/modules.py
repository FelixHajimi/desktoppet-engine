import typing
import zipfile
from dataclasses import dataclass

from qtpy import QtCore

VERSION = "pre-0.0.1"


@dataclass
class Setting:
    load_pet: str
    language: str


@dataclass
class PetConfig:
    id: str
    name: str
    description: typing.Dict[str, str]
    author: str
    icon: str
    version: typing.List[str]
    pet_size: typing.List[int]
    load_plugin: typing.List[str]
    acceleration: typing.List[typing.Union[float, int]]
    elasticity: typing.Dict[str, typing.Union[float, int]]
    friction: typing.Dict[str, typing.Union[float, int]]


@dataclass
class PluginConfig:
    id: str
    name: typing.Dict[str, str]
    description: typing.Dict[str, str]
    author: str
    version: typing.List[str]
    allow_load: typing.List[str]
    enter: str


@dataclass
class PluginData:
    id: str
    config: PluginConfig
    zip_file: zipfile.ZipFile
    modules: typing.List[str]


class Translater:
    def __init__(
        self, map: typing.Dict[str, typing.Dict[str, typing.Any]], language: str
    ):
        self.map = map
        self.language = language

    def exec(self, key: str, fallback: str = "") -> typing.Union[str, typing.Any]:
        return (
            self.map[key].get(self.language, self.map[key].get("en-us", str(fallback)))
            if key in self.map
            else str(fallback)
        )


@dataclass
class Variable:
    press_pos: QtCore.QPoint
    position: typing.List[int]
    motion: typing.List[int]
    physical_sim: bool
    anim_switch: bool
    last_pos: QtCore.QPoint

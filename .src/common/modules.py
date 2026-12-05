import logging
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
        self.missing_keys: typing.Set[str] = set()
        self.map = map
        self.language = language

    def exec(self, key: str, fallback: str = "") -> typing.Union[str, typing.Any]:
        if key not in self.map:
            if key not in self.missing_keys:
                self.missing_keys.add(key)
                logging.getLogger(__name__).debug("Missing translation key: %s", key)
            return str(fallback)
        return self.map[key].get(
            self.language, self.map[key].get("en-us", str(fallback))
        )

    def text(self, key: str, fallback: str = "", **kwargs: typing.Any) -> str:
        text = str(self.exec(key, fallback))
        return text.format(**kwargs) if kwargs else text


@dataclass
class Variable:
    press_pos: QtCore.QPoint
    position: typing.List[float]
    motion: typing.List[float]
    physical_sim: bool
    anim_switch: bool
    last_pos: QtCore.QPoint

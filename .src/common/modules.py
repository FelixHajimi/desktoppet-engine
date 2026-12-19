import logging
import typing
import zipfile
from dataclasses import dataclass

from qtpy import QtCore

VERSION = "pre-0.0"

logger = logging.getLogger(__name__)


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
        self, text_map: typing.Dict[str, typing.Dict[str, typing.Any]], language: str
    ):
        self.missing_keys: typing.Set[str] = set()
        self.text_map = text_map
        self.language = language
        
        self.ffi = self.find_from_item
        self.ffm = self.find_from_map
        self.gt = self.get_text

    def find_from_item(
        self, item: typing.Dict[str, str], fallback: typing.Any = ""
    ) -> typing.Any:
        return item.get(self.language, item.get("en-us", fallback))

    def find_from_map(self, key: str, fallback: typing.Any = "") -> typing.Any:
        if key not in self.text_map:
            if key not in self.missing_keys:
                self.missing_keys.add(key)
                logger.debug(
                    self.get_text(
                        "log.translater.missing",
                        "Missing translation key: {name}",
                        name=key,
                    )
                )
            return fallback
        return self.ffi(self.text_map[key], fallback)

    def get_text(self, key: str, fallback: str = "", **kwargs: typing.Any) -> str:
        text = str(self.ffm(key, fallback))
        return text.format(**kwargs) if kwargs else text


@dataclass
class Variable:
    press_pos: QtCore.QPoint
    position: typing.List[float]
    motion: typing.List[float]
    physical_sim: bool
    anim_switch: bool
    last_pos: QtCore.QPoint

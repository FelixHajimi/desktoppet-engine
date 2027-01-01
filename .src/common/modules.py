import logging
import typing
import zipfile
from dataclasses import dataclass

from qtpy import QtCore

if typing.TYPE_CHECKING:
    from ..api import API

VERSION = "pre-0.0"


class Logger:
    def __init__(self, logger: logging.Logger):
        self.logger = logger
        self.dx = self.factory(self.d)
        self.ix = self.factory(self.i)
        self.wx = self.factory(self.w)
        self.ex = self.factory(self.e)

    def d(self, message: str):
        """debug"""
        self.logger.debug(message)

    def i(self, message: str):
        """info"""
        self.logger.info(message)

    def w(self, message: str):
        """warning"""
        self.logger.warning(message)

    def e(self, message: str):
        """error"""
        self.logger.error(message, stack_info=True)

    def factory(self, kind: typing.Callable):
        def warp(
            translater: "Translater",
            key: str,
            fallback: typing.Optional[str] = None,
            **kwargs,
        ):
            kind(translater.gt(key, fallback=fallback, **kwargs))

        return warp


L = Logger(logging.getLogger(__name__))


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
    api: typing.Optional["API"]


class Translater:
    def __init__(
        self,
        text_map: typing.Dict[str, typing.Dict[str, typing.Any]],
        fallback_map: typing.Dict[str, typing.Any],
        language: str,
    ):
        self.missing_keys: typing.Set[str] = set()
        self.text_map = text_map
        self.fallback_map = fallback_map
        self.language = language

        self.ffi = self.find_from_item
        self.ffm = self.find_from_map
        self.gt = self.get_text

    def configure(
        self,
        text_map: typing.Dict[str, typing.Dict[str, typing.Any]],
        fallback_map: typing.Dict[str, typing.Any],
        language: str,
    ):
        self.missing_keys = set()
        self.text_map = text_map
        self.fallback_map = fallback_map
        self.language = language

    def find_from_item(
        self, item: typing.Dict[str, str], fallback: typing.Any = None
    ) -> typing.Any:
        return item.get(self.language, item.get("en-us", fallback))

    def find_from_map(self, key: str, fallback: typing.Any = None) -> typing.Any:
        if key not in self.text_map:
            if fallback is None:
                try:
                    fallback = self.fallback_map[key]
                except KeyError:
                    L.wx(
                        self,
                        "lg.t.fb_miss",
                        "Fallback text missing for {name}",
                        name=key,
                    )
                    fallback = f"[fallback:{key}]"
            if key not in self.missing_keys:
                self.missing_keys.add(key)
                L.dx(self, "lg.t.miss", "Missing translation key: {name}", name=key)
            return fallback
        return self.ffi(self.text_map[key], f"[fallback:{key}]")

    def get_text(
        self, key: str, fallback: typing.Optional[str] = None, **kwargs: typing.Any
    ) -> str:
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

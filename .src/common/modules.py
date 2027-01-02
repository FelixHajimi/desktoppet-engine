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
        self.dx = self.make_shortcut(self.d)
        self.ix = self.make_shortcut(self.i)
        self.wx = self.make_shortcut(self.w)
        self.ex = self.make_shortcut(self.e)

    def d(self, message: str, stacklevel: int = 1):
        """debug"""
        self.logger.debug(message, stacklevel=stacklevel + 1)

    def i(self, message: str, stacklevel: int = 1):
        """info"""
        self.logger.info(message, stacklevel=stacklevel + 1)

    def w(self, message: str, stacklevel: int = 1):
        """warning"""
        self.logger.warning(message, stacklevel=stacklevel + 1)

    def e(self, message: str, stacklevel: int = 1):
        """error"""
        self.logger.exception(message, stack_info=True, stacklevel=stacklevel + 1)

    def make_shortcut(self, kind: typing.Callable):
        def wrap(
            translater: "Translator",
            text_key: str,
            fallback: typing.Optional[str] = None,
            **kwargs,
        ):
            kind(translater.gt(text_key, fallback=fallback, **kwargs), stacklevel=2)

        return wrap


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


class Translator:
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

    def find_from_map(self, text_key: str, fallback: typing.Any = None) -> typing.Any:
        if text_key not in self.text_map:
            if fallback is None:
                try:
                    fallback = self.fallback_map[text_key]
                except KeyError:
                    L.wx(
                        self,
                        "lg.t.fb_miss",
                        "Fallback text missing for {name}",
                        name=text_key,
                    )
                    fallback = f"[fallback:{text_key}]"
            if text_key not in self.missing_keys:
                self.missing_keys.add(text_key)
                L.dx(
                    self, "lg.t.miss", "Missing translation key: {name}", name=text_key
                )
            return fallback
        return self.ffi(self.text_map[text_key], f"[fallback:{text_key}]")

    def get_text(
        self,
        text_key: str,
        fallback: typing.Optional[str] = None,
        **kwargs: typing.Any,
    ) -> str:
        text = str(self.ffm(text_key, fallback))
        return text.format(**kwargs) if kwargs else text


@dataclass
class RunningState:
    press_pos: QtCore.QPoint
    position: typing.List[float]
    velocity: typing.List[float]
    physics_enabled: bool
    animation_enabled: bool
    last_pos: QtCore.QPoint

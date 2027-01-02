import os
import pathlib
import typing
from dataclasses import dataclass


@dataclass
class Image:
    icon: typing.Dict[str, str]
    movie: typing.Dict[str, str]


@dataclass
class Resource:
    image: typing.Tuple[str, Image]


@dataclass
class Pet:
    plugin: typing.Tuple[str, typing.List[str]]
    resource: typing.Tuple[str, Resource]
    config: str


@dataclass
class DirPath:
    log: str
    pet: typing.Tuple[str, Pet]
    plugin: typing.Tuple[str, typing.List[str]]
    resource: typing.Tuple[str, Resource]
    language: str
    setting: str


DirStructure = typing.Dict[str, typing.Union["DirStructure", str]]


def generate_dir(parent: str, dir_structure: DirStructure):
    for item, value in dir_structure.items():
        path = parent + item
        path_object = pathlib.Path(path)
        if isinstance(value, dict):
            if not path_object.exists():
                os.mkdir(path)
            generate_dir(path + "/", value)
        elif isinstance(value, str) and not path_object.exists():
            with open(path, "w", encoding="utf-8") as f:
                f.write(value)

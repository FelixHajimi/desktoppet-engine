import os
import pathlib
import typing
from dataclasses import dataclass


@dataclass
class DirPath:
    Plugin = typing.List[str]

    @dataclass
    class Pet:
        Plugin = typing.List[str]
        plugin: Plugin

        @dataclass
        class Resource:
            image: typing.Dict[str, str]

        resource: Resource
        config: str

    @dataclass
    class Resource:
        @dataclass
        class Image:
            icon: typing.Dict[str, str]
            movie: typing.Dict[str, str]

        image: Image

    pet: Pet
    plugin: Plugin
    resource: Resource
    language: str
    setting: str


DirStructure = typing.Dict[str, typing.Union["DirStructure", str]]


def dir_generate(master: str, structure: DirStructure):
    for item, value in structure.items():
        path = master + item
        path_object = pathlib.Path(path)
        if isinstance(value, dict):
            if not path_object.exists():
                os.mkdir(path)
            dir_generate(path + "/", value)
        elif isinstance(value, str) and not path_object.exists():
            with open(path, "w", encoding="utf-8") as f:
                f.write(value)

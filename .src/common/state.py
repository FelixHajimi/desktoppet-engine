from dataclasses import dataclass
from logging import Logger

from .dir import DirPath
from .modules import PetConfig, Setting, Translater


@dataclass
class State:
    setting: Setting = None
    pet_config: PetConfig = None
    dir_path: DirPath = None
    translater: Translater = None
    logger: Logger = None
    left_edge: int = 0
    right_edge: int = 0
    top_edge: int = 0
    bottom_edge: int = 0


state = State()

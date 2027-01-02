from dataclasses import dataclass
from logging import Logger

from .dir import DirPath
from .modules import PetConfig, Setting, Translator


@dataclass
class GlobalValue:
    setting: Setting = None
    pet_config: PetConfig = None
    dir_path: DirPath = None
    translater: Translator = None
    logger: Logger = None
    left_edge: int = 0
    right_edge: int = 0
    top_edge: int = 0
    bottom_edge: int = 0


state = GlobalValue()

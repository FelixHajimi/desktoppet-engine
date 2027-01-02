import logging
import types
import typing
import zipfile
from dataclasses import dataclass

from qtpy import QtCore, QtGui, QtWidgets


class Core:
    """
    Store some classes and methods that are frequently used
    """

    class PluginMenuItemTemplate:
        """
        Base class for creating menu items
        """

        def __init__(self):
            _menu_items.append(self)

        def init(self):
            """
            Execute "init" when the context menu is showed
            """

        def trigger(self):
            """
            Execute "trigger" when the menu item is clicked
            """

        def destroy(self):
            """
            Execute "destroy" when destroy the plugin
            """

        def before(self, id: str):
            """
            Some code that needs to be executed before the id operation
            """

        def after(self, id: str):
            """
            Some code that needs to be executed after the id operation
            """

    class Logger:
        """
        Write logs through one logging.Logger, every text is translated first

        The shortcut methods take the translator and the text key, so callers
        never nest gt() inside the logger call themselves
        """

        logger: logging.Logger

        dx: typing.Callable
        ix: typing.Callable
        wx: typing.Callable
        ex: typing.Callable

        def __init__(self, logger: logging.Logger): ...
        def d(self, message: str, stacklevel: int = 1):
            """debug"""

        def i(self, message: str, stacklevel: int = 1):
            """info"""

        def w(self, message: str, stacklevel: int = 1):
            """warning"""

        def e(self, message: str, stacklevel: int = 1):
            """error"""

        def factory(self, kind: typing.Callable):
            """
            Build one shortcut that translates the text key and then writes it
            """

    @dataclass
    class Setting:
        load_pet: str
        language: str

    @dataclass
    class PetConfig:
        """
        Pet config loaded from data/pets/<pet>/config.json
        """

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
        """
        Plugin config loaded from config.json inside the plugin zip
        """

        id: str
        name: typing.Dict[str, str]
        description: typing.Dict[str, str]
        author: str
        version: typing.List[str]
        allow_load: typing.List[str]
        enter: str

    @dataclass
    class PluginData:
        """
        Store some plugin data
        """

        id: str
        config: "Core.PluginConfig"
        zip_file: zipfile.ZipFile
        modules: typing.List[str]
        api: typing.Optional["API"]

    class PluginModule(types.ModuleType):
        """
        Module object of one plugin, the api is injected before it runs
        """

        api: "API"

    class Translater:
        """
        Read one language.json inside the plugin zip, fall back to en-us
        """

        text_map: typing.Dict[str, typing.Dict[str, typing.Any]]
        fallback_map: typing.Dict[str, str]
        language: str
        missing_keys: typing.Set[str]

        def __init__(
            self,
            text_map: typing.Dict[str, typing.Dict[str, typing.Any]],
            fallback_map: typing.Dict[str, str],
            language: str,
        ): ...
        def configure(
            self,
            text_map: typing.Dict[str, typing.Dict[str, typing.Any]],
            fallback_map: typing.Dict[str, str],
            language: str,
        ): ...
        def find_from_item(
            self, item: typing.Dict[str, str], fallback: typing.Any = None
        ) -> typing.Any: ...
        def find_from_map(
            self, text_key: str, fallback: typing.Any = None
        ) -> typing.Any: ...
        def get_text(
            self,
            text_key: str,
            fallback: typing.Optional[str] = None,
            **kwargs: typing.Any,
        ) -> str: ...

        ffi = find_from_item
        ffm = find_from_map
        gt = get_text

    @dataclass
    class Variable:
        """
        Properties used during program execution
        """

        press_pos: QtCore.QPoint
        position: typing.List[float]
        motion: typing.List[float]
        physical_sim: bool
        anim_switch: bool
        last_pos: QtCore.QPoint

    @dataclass
    class Classes:
        """
        Some declarative menu items and the classes the engine hands over
        """

        @dataclass
        class ElementItem:
            """
            Function menu items
            """

            kind: str
            label: str = ""
            callback: typing.Callable = lambda: None

        @dataclass
        class ContainerItemHead:
            """
            Container menu item head
            """

            kind: str
            label: str

        ContainerItem = typing.List[
            typing.Union[ContainerItemHead, "ContainerItem", ElementItem]
        ]
        MenuStructure = typing.List[typing.Union[ContainerItem, ElementItem]]

        @dataclass
        class UpdateFuncItem:
            func: typing.Callable
            delay: int
            last_time: float

        Translater: typing.Type["Core.Translater"]
        Logger: typing.Type["Core.Logger"]

    @dataclass
    class Image:
        icon: typing.Dict[str, str]
        movie: typing.Dict[str, str]

    @dataclass
    class Resource:
        image: typing.Tuple[str, "Core.Image"]

    @dataclass
    class Pet:
        plugin: typing.Tuple[str, typing.List[str]]
        resource: typing.Tuple[str, "Core.Resource"]
        config: str

    @dataclass
    class DirPath:
        log: str
        pet: typing.Tuple[str, "Core.Pet"]
        plugin: typing.Tuple[str, typing.List[str]]
        resource: "Core.Resource"
        language: str
        setting: str

    DirStructure = typing.Dict[str, typing.Union["DirStructure", str]]

    class PluginManager:
        """
        Manage plugins, every plugin is a (module, data) pair
        """

        plugins: typing.Dict[
            str, typing.Tuple[typing.Optional["Core.PluginModule"], "Core.PluginData"]
        ]
        main_window: "Core.MainWindow"

        def __init__(self, main_window: "Core.MainWindow"): ...
        def load(self, plugin_id: str) -> bool:
            """
            Load a plugin by its id, only when allow_load matches the pet and version is supported
            """

        def unload(self, plugin_id: str) -> bool:
            """
            Unload a plugin by its id, destroy the module then close its zip
            """

        def reload(self, plugin_id: str) -> bool:
            """
            Unload, load and init the plugin by its id
            """

        def get_plugin(
            self, plugin_id: str, default: typing.Any = None
        ) -> typing.Union[
            typing.Tuple[typing.Optional["Core.PluginModule"], "Core.PluginData"],
            typing.Any,
        ]:
            """
            Get the (module, data) pair by id, use default if the plugin is missing
            """

        def init(
            self,
            plugin_id: str,
            key: typing.Optional[str] = None,
            import_list: typing.Optional[typing.List[typing.Tuple[str, str]]] = None,
        ) -> bool:
            """
            Initialization the plugin, import_list is (plugin_id, key) pairs merged in before it runs
            """

        def run_update(self):
            """
            Run the update callbacks registered by every plugin, delay is in milliseconds
            """

        def join_menu_structure(
            self, plugin_id: str, menu_structure: "Core.Classes.MenuStructure"
        ):
            """
            Put the plugin menu into the programe menu
            """

    class MainWindow(QtWidgets.QWidget):
        """
        Program main window
        """

        v: "Core.Variable"
        plugin_manager: "Core.PluginManager"
        missing_movies: typing.Set[str]
        pet: QtWidgets.QLabel
        movie: QtGui.QMovie
        main_timer: QtCore.QTimer

        def main_func(self):
            """
            Run once per timer tick: physics, animation and plugin update callbacks
            """

        def load_movie(self, movie_name: str):
            """
            Switch the current animation by file name, only reload when the name changed,
            then play it from the first frame
            """

        def mousePressEvent(self, event: QtGui.QMouseEvent):
            """
            Stop physics and take the grab point when the pet is pressed
            """

        def mouseReleaseEvent(self, event: QtGui.QMouseEvent):
            """
            Resume physics when the pet is released
            """

        def mouseMoveEvent(self, event: QtGui.QMouseEvent):
            """
            Move the pet and keep the dragged motion while the button is held
            """

        def contextMenuEvent(self, event: QtGui.QContextMenuEvent):
            """
            Build the right-click menu, then run it
            """

        def closeEvent(self, event: QtGui.QCloseEvent):
            """
            Log the close, the pet id and the engine version are recorded
            """


class API:
    """
    API object injected into every plugin, the only gateway between a plugin and the engine
    """

    # Need to set
    menu_structure: Core.Classes.MenuStructure

    # Can change
    v: Core.Variable
    plugin_manager: Core.PluginManager
    update_func: typing.List[Core.Classes.UpdateFuncItem]

    # Value
    plugin_id: str
    pet_config: Core.PetConfig
    setting: Core.Setting
    dir_path: Core.DirPath
    data_dir: str
    left_edge: int
    right_edge: int
    top_edge: int
    bottom_edge: int

    # Callable
    T: Core.Translater

    # Classes
    classes: Core.Classes
    main_window: Core.MainWindow

    def import_to(
        self,
        plugin_id: str,
        key: str,
        import_list: typing.Optional[typing.List[typing.Tuple[str, str]]] = None,
    ) -> bool: ...
    def import_to_self(
        self, plugin_id: str, key: str, namespace: typing.Dict[str, typing.Any]
    ) -> bool: ...
    def restart(self): ...


if typing.TYPE_CHECKING:
    api: API = API()


def destroy():
    """
    It is usually used to close the plugin and destroy the plugin's properties and methods
    """
    for item in _menu_items:
        item.destroy()
    _menu_items.clear()
    for func in destroy_funcs:
        func()


def execute_action(id: str, action: typing.Callable):
    for item in _menu_items:
        item.before(id)
    action()
    for item in _menu_items:
        item.after(id)


_menu_items: typing.List["Core.PluginMenuItemTemplate"] = []
"""
Used to destroy menu items
"""

destroy_funcs: typing.List[typing.Callable] = []
"""
Some custom functions can be executed during destruction
"""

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

    class Translater:
        """
        Read one language.json inside the plugin zip, fall back to en-us
        """

        text_map: typing.Dict[str, typing.Dict[str, typing.Any]]
        language: str
        missing_keys: typing.Set[str]

        def __init__(
            self,
            text_map: typing.Dict[str, typing.Dict[str, typing.Any]],
            language: str,
        ): ...
        def find_from_item(
            self, item: typing.Dict[str, str], fallback: typing.Any = ""
        ) -> typing.Any: ...
        def find_from_map(self, key: str, fallback: typing.Any = "") -> typing.Any: ...
        def get_text(
            self, key: str, fallback: str = "", **kwargs: typing.Any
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
        Some declarative menu items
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
            str, typing.Tuple[typing.Optional[types.ModuleType], "Core.PluginData"]
        ]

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
            typing.Tuple[typing.Optional[types.ModuleType], "Core.PluginData"],
            typing.Any,
        ]:
            """
            Get the (module, data) pair by id, use default if the plugin is missing
            """

        def init(self, plugin_id: str, key: typing.Optional[str] = None) -> bool:
            """
            Initialization the plugin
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

        def load_movie(self, movie_name: str):
            """
            Switch the current animation by file name, only reload when the name changed,
            then play it from the first frame
            """

        pet: QtWidgets.QLabel
        movie: QtGui.QMovie
        main_timer: QtCore.QTimer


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

    # Just value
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
        to_plugin_id: str,
        to_key: str,
        import_list: typing.Optional[typing.List[typing.Tuple[str, str]]] = None,
    ) -> bool: ...
    def import_to_self(
        self, plugin_id: str, key: str, namespace: typing.Dict[str, typing.Any]
    ) -> bool: ...
    def restart(self): ...


if typing.TYPE_CHECKING:
    api: API = API()


def destroy(namespace: typing.Optional[typing.Dict[str, typing.Any]] = None):
    """
    It is usually used to close the plugin and destroy the plugin's properties and methods
    """
    if namespace is None:
        namespace = globals()
    for item in _menu_items:
        item.destroy()
    _menu_items.clear()
    if "api" in namespace:
        for widget in QtWidgets.QApplication.topLevelWidgets():
            if widget is not namespace["api"].main_window:
                widget.close()


# Commonly used when destroying
_menu_items: typing.List["Core.PluginMenuItemTemplate"] = []

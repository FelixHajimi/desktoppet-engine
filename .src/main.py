import json
import os
import pathlib
import sys
import types
import typing
import zipfile
from dataclasses import dataclass

from qtpy import QtCore, QtGui, QtWidgets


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


@dataclass
class ElementItem:
    type: str
    label: str = ""
    callback: typing.Callable = lambda: None


@dataclass
class ContainerItemHead:
    type: str
    label: str


ContainerItem = typing.List[
    typing.Union[ContainerItemHead, "ContainerItem", ElementItem]
]
MenuStructure = typing.List[typing.Union[ContainerItem, ElementItem]]

DirStructure = typing.Dict[str, typing.Union["DirStructure", str]]


def menu_generate(master: QtWidgets.QMenu, structure: MenuStructure):
    for item in structure:
        if isinstance(item, ContainerItemHead):
            master.setTitle(item.label)
            continue
        elif isinstance(item, list):
            new_menu = QtWidgets.QMenu(master)
            menu_generate(new_menu, item)
            master.addMenu(new_menu)
        elif isinstance(item, ElementItem):
            if item.type == "$":
                new_action = QtGui.QAction(item.label, master)
                new_action.triggered.connect(item.callback)
                master.addAction(new_action)
            elif item.type == "#":
                new_action = QtGui.QAction(item.label, master)
                new_action.triggered.connect(item.callback.trigger)
                item.callback.init()
                master.addAction(new_action)
            elif item.type == "-":
                master.addSeparator()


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


class PluginManager:
    def __init__(self, main_window: "Window"):
        self.plugins: typing.Dict[str, typing.Tuple[types.ModuleType, PluginData]] = {}
        self.main_window = main_window

    def load(self, id: str) -> bool:
        zip_file = None
        for path in dir_path.plugin:
            with zipfile.ZipFile(path) as f:
                config = PluginConfig(**json.load(f.open("config.json")))
                if config.id == id:
                    zip_file = zipfile.ZipFile(path)
                    break
        if (
            zip_file is not None
            and (pet_config.id in config.allow_load or "*" in config.allow_load)
            and VERSION in config.version
        ):
            self.plugins[id] = (
                None,
                PluginData(
                    id=id,
                    config=PluginConfig(**json.load(zip_file.open("config.json"))),
                    zip_file=zip_file,
                    modules=[],
                ),
            )
            return True
        else:
            return False

    def unload(self, id: str) -> bool:
        plugin = self.get_plugin(id)
        if plugin is None:
            return False
        plugin_data = plugin[1]

        if hasattr(plugin[0], "destroy"):
            plugin[0].destroy()
        plugin_data.zip_file.close()
        for module in plugin_data.modules:
            sys.modules.pop(module, None)
        self.plugins.pop(id, None)
        return True

    def reload(self, id: str) -> bool:
        for action in (self.unload, self.load, self.init):
            if not action(id):
                return False
        return True

    def get_plugin(
        self, id: str, default: typing.Any = None
    ) -> typing.Union[typing.Tuple[types.ModuleType, PluginData], None]:
        return self.plugins.get(id, default)

    def init(self, id: str) -> bool:
        plugin = self.get_plugin(id)
        if not plugin:
            return False
        plugin_data = plugin[1]

        plugin_name = f"plugin_{plugin_data.id}"
        plugin_module = types.ModuleType(plugin_name)
        plugin_module.__package__ = plugin_name
        plugin_module.__path__ = []
        sys.modules[plugin_name] = plugin_module
        self.plugins[id][1].modules.append(plugin_name)
        for name in plugin_data.zip_file.namelist():
            if (
                name.endswith(".py")
                and name != plugin_data.config.enter
                and name != "__init__.py"
                and "/" not in name
            ):
                sub_name = f"{plugin_name}.{name[:-3]}"
                sub = types.ModuleType(sub_name)
                sub.__package__ = plugin_data.id
                sub.__file__ = name
                sys.modules[sub_name] = sub
                self.plugins[id][1].modules.append(sub_name)
                exec(plugin_data.zip_file.open(name).read(), sub.__dict__)

        def get_api(plugin: typing.Tuple[types.ModuleType, PluginData] = plugin) -> API:
            plugin_data = plugin[1]
            return API(plugin_data.id, plugin_data.zip_file, self.main_window)

        plugin_module.api = get_api()
        exec(
            plugin_data.zip_file.open(plugin_data.config.enter).read(),
            plugin_module.__dict__,
        )
        self.plugins[id] = (plugin_module, self.plugins[id][1])
        return True

    def join_menu_structure(self, id: str, menu_structure: MenuStructure):
        plugin = self.get_plugin(id)
        if plugin is not None:
            menu_structure.append(ElementItem("-"))
            for item in getattr(plugin[0].api, "menu_structure", []):
                menu_structure.append(item)


class API:
    @dataclass
    class Classes:
        ElementItem: object = ElementItem
        ContainerItemHead: object = ContainerItemHead
        ContainerItem: object = ContainerItem
        MenuStructure: object = MenuStructure

    menu_structure: MenuStructure

    def __init__(
        self, plugin_id: str, plugin_zipfile: zipfile.ZipFile, main_window: "Window"
    ):
        self.plugin_id: str = plugin_id
        self.classes = self.Classes()
        self.v = main_window.v
        self.main_window = main_window
        self.translater = lambda plugin_zipfile=plugin_zipfile: (
            Translater(
                json.load(plugin_zipfile.open("language.json")),
                setting.language,
            )
            if "language.json" in plugin_zipfile.namelist()
            else None
        )

        self.left_edge = left_edge
        self.right_edge = right_edge
        self.top_edge = top_edge
        self.bottom_edge = bottom_edge


class Translater:
    def __init__(
        self, map: typing.Dict[str, typing.Dict[str, typing.Any]], language: str
    ):
        self.map = map
        self.language = language

    def exec(self, key: str, fallback: str = "") -> typing.Union[str, typing.Any]:
        return (
            self.map[key].get(self.language, self.map[key].get("en-us", str(fallback)))
            if key in self.map
            else str(fallback)
        )


class Window(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        @dataclass
        class Variable:
            press_pos: QtCore.QPoint
            position: typing.List[int]
            motion: typing.List[int]
            physical_sim: bool
            anim_switch: bool
            last_pos: QtCore.QPoint

        self.v = Variable(
            press_pos=QtCore.QPoint(),
            position=[0, 0],
            motion=[0, 0],
            physical_sim=True,
            anim_switch=True,
            last_pos=QtCore.QPoint(),
        )
        self.v.position = [
            (right_edge - pet_config.pet_size[0]) / 2,
            bottom_edge - pet_config.pet_size[1],
        ]

        self.plugin_manager = PluginManager(self)
        for id in pet_config.load_plugin:
            self.plugin_manager.load(id)
            self.plugin_manager.init(id)

        self.setWindowFlags(
            QtCore.Qt.WindowType.WindowStaysOnTopHint
            | QtCore.Qt.WindowType.FramelessWindowHint
        )
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowIcon(
            QtGui.QIcon(
                dir_path.pet.resource.image.get(pet_config.icon)
                if pet_config.icon in dir_path.pet.resource.image
                else dir_path.resource.image.icon.get(
                    pet_config.icon,
                    dir_path.resource.image.icon.get("default.gif"),
                )
            )
        )
        self.setWindowTitle(pet_config.name)

        self.pet = QtWidgets.QLabel(self)
        self.pet.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.OpenHandCursor))
        self.pet.setGeometry(0, 0, *pet_config.pet_size)

        self.movie = QtGui.QMovie()
        self.movie.setScaledSize(QtCore.QSize(*pet_config.pet_size))
        self.pet.setMovie(self.movie)

        self.main_timer = QtCore.QTimer()
        self.main_timer.timeout.connect(self.main_func)
        self.main_timer.start(20)

    def load_movie(self, id: str):
        true_path = (
            dir_path.pet.resource.image.get(id)
            if id in dir_path.pet.resource.image
            else dir_path.resource.image.movie.get(
                id,
                dir_path.resource.image.movie.get("default.gif"),
            )
        )
        if self.movie.fileName() != true_path:
            self.movie.setFileName(true_path)
            self.movie.jumpToFrame(0)
        self.movie.start()

    def main_func(self):
        if self.v.physical_sim:
            for _dict in (pet_config.elasticity, pet_config.friction):
                for key in ("top", "bottom", "left", "right"):
                    _dict[key] = _dict.get(key, 0)

            self.v.motion[0] += pet_config.acceleration[0]
            self.v.motion[1] += pet_config.acceleration[1]

            if -self.v.motion[0] > self.v.position[0] - left_edge:
                self.v.motion[0] = (-self.v.motion[0]) * (
                    pet_config.elasticity["left"] / 100
                )
                self.v.position[0] = left_edge
            elif self.v.motion[0] > right_edge - (
                self.v.position[0] + pet_config.pet_size[0]
            ):
                self.v.motion[0] = (-self.v.motion[0]) * (
                    pet_config.elasticity["right"] / 100
                )
                self.v.position[0] = right_edge - pet_config.pet_size[0]
            elif -self.v.motion[1] > self.v.position[1] - top_edge:
                self.v.motion[1] = (-self.v.motion[1]) * (
                    pet_config.elasticity["top"] / 100
                )
                self.v.position[1] = top_edge
            elif self.v.motion[1] > bottom_edge - (
                self.v.position[1] + pet_config.pet_size[1]
            ):
                self.v.motion[1] = (-self.v.motion[1]) * (
                    pet_config.elasticity["bottom"] / 100
                )
                self.v.position[1] = bottom_edge - pet_config.pet_size[1]

            if self.v.position[0] == left_edge:
                if abs(self.v.motion[1]) < pet_config.friction["left"]:
                    self.v.motion[1] = 0
                else:
                    self.v.motion[1] += pet_config.friction["left"] * (
                        (-1) ** (self.v.motion[1] > 0)
                    )
            elif self.v.position[0] == right_edge - pet_config.pet_size[0]:
                if abs(self.v.motion[1]) < pet_config.friction["right"]:
                    self.v.motion[1] = 0
                else:
                    self.v.motion[1] += pet_config.friction["right"] * (
                        (-1) ** (self.v.motion[1] > 0)
                    )
            if self.v.position[1] == top_edge:
                if abs(self.v.motion[0]) < pet_config.friction["top"]:
                    self.v.motion[0] = 0
                else:
                    self.v.motion[0] += pet_config.friction["top"] * (
                        (-1) ** (self.v.motion[0] > 0)
                    )
            elif self.v.position[1] == bottom_edge - pet_config.pet_size[1]:
                if abs(self.v.motion[0]) < pet_config.friction["bottom"]:
                    self.v.motion[0] = 0
                else:
                    self.v.motion[0] += pet_config.friction["bottom"] * (
                        (-1) ** (self.v.motion[0] > 0)
                    )

            self.v.motion = [round(num, 3) for num in self.v.motion]
            self.v.position[0] += self.v.motion[0]
            self.v.position[1] += self.v.motion[1]

        self.move(*self.v.position)
        if self.v.anim_switch:
            if self.v.motion[0] >= 0.001 or self.v.motion[1] >= 0.001:
                self.load_movie("moving.gif")
            else:
                self.load_movie("idle.gif")

    def mousePressEvent(self, event: QtGui.QMouseEvent):
        super().mousePressEvent(event)
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self.pet.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.ClosedHandCursor))
            self.v.press_pos = event.pos()
            self.v.motion = [0, 0]
            self.v.physical_sim = False

    def mouseReleaseEvent(self, event: QtGui.QMouseEvent):
        super().mouseReleaseEvent(event)
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self.pet.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.OpenHandCursor))
            self.v.physical_sim = True

    def mouseMoveEvent(self, event: QtGui.QMouseEvent):
        super().mouseMoveEvent(event)
        if event.buttons() == QtCore.Qt.MouseButton.LeftButton:
            moved_pos = event.globalPos() - self.v.press_pos
            self.v.position = list(moved_pos.toTuple())
            now_pos = event.globalPos()
            self.v.motion = list((now_pos - self.v.last_pos).toTuple())
            self.v.last_pos = now_pos

    def contextMenuEvent(self, event):
        super().contextMenuEvent(event)
        menu_structure: MenuStructure = [
            ElementItem("$", translater.exec("menu.exit", "Exit"), self.close),
            ElementItem(
                "$",
                translater.exec("menu.about", "About"),
                lambda: QtWidgets.QMessageBox.about(
                    self,
                    f"{translater.exec('about.title', 'About')} {pet_config.name}",
                    f"""
{translater.exec("about.id", "ID")}: {pet_config.id}
{translater.exec("about.name", "Name")}: {pet_config.name}
{translater.exec("about.description", "Description")}: {pet_config.description.get(setting.language) or pet_config.description.get("en-us", "")}
{translater.exec("about.author", "Author")}: {pet_config.author}
{translater.exec("about.icon", "Icon")}: {pet_config.icon}
{translater.exec("about.version", "Version")}: {pet_config.version}
{translater.exec("about.pet_size", "Pet Size")}: {pet_config.pet_size}
{translater.exec("about.load_plugin", "Load Plugin")}: {",".join(pet_config.load_plugin)}
{translater.exec("about.acceleration", "Acceleration")}: x:{pet_config.acceleration[0]} y:{pet_config.acceleration[1]}
{translater.exec("about.elasticity", "Elasticity")}: {translater.exec("direction.top", "top")}:{pet_config.elasticity["top"]} {translater.exec("direction.bottom", "bottom")}:{pet_config.elasticity["bottom"]} {translater.exec("direction.left", "left")}:{pet_config.elasticity["left"]} {translater.exec("direction.right", "right")}:{pet_config.elasticity["right"]}
{translater.exec("about.friction", "Friction")}: {translater.exec("direction.top", "top")}:{pet_config.friction["top"]} {translater.exec("direction.bottom", "bottom")}:{pet_config.friction["bottom"]} {translater.exec("direction.left", "left")}:{pet_config.friction["left"]} {translater.exec("direction.right", "right")}:{pet_config.friction["right"]}
""",
                ),
            ),
        ]
        for id in pet_config.load_plugin:
            self.plugin_manager.join_menu_structure(id, menu_structure)
        menu = QtWidgets.QMenu()
        menu_generate(menu, menu_structure)
        menu.exec_(event.globalPos())


dir_generate(
    "./",
    {
        "data": {
            "pets": {},
            "plugin": {},
            "resource": {"image": {"icon": {}, "movie": {}}},
            "language.json": "{}",
            "setting.json": '{"load_pet": "test", "language": "en-us"}',
        },
    },
)


with open("data/setting.json", encoding="utf-8") as f:
    setting = Setting(**json.load(f))
    pet_dir = f"NOTFOUND-{setting.load_pet}"
    pet_config = PetConfig(
        id="None",
        name="None",
        description={"en-us": "None"},
        author="None",
        icon="None",
        version=[VERSION],
        pet_size=[128, 128],
        load_plugin=[],
        acceleration=[0, 0],
        elasticity={},
        friction={},
    )
    for pet in os.listdir("data/pets"):
        with open(f"data/pets/{pet}/config.json", encoding="utf-8") as f:
            content = json.load(f)
            if content["id"] == setting.load_pet:
                pet_dir = pet
                pet_config = PetConfig(**content)
                if VERSION not in pet_config.version:
                    sys.exit()
                break

dir_path = DirPath(
    pet=DirPath.Pet(
        plugin=[
            os.path.abspath(f"data/pets/{pet_dir}/plugin/{path}")
            for path in os.listdir(f"data/pets/{pet_dir}/plugin/")
            if path.endswith(".zip")
        ],
        resource=DirPath.Pet.Resource(
            image={
                path: os.path.abspath(f"data/pets/{pet_dir}/resource/image/{path}")
                for path in os.listdir(f"data/pets/{pet_dir}/resource/image/")
            }
        ),
        config=os.path.abspath(f"data/pets/{pet_dir}/config.json"),
    ),
    plugin=[
        os.path.abspath(f"data/plugin/{path}")
        for path in os.listdir("data/plugin/")
        if path.endswith(".zip")
    ],
    resource=DirPath.Resource(
        image=DirPath.Resource.Image(
            icon={
                path: os.path.abspath(f"data/resource/image/icon/{path}")
                for path in os.listdir("data/resource/image/icon/")
            },
            movie={
                path: os.path.abspath(f"data/resource/image/movie/{path}")
                for path in os.listdir("data/resource/image/movie/")
            },
        )
    ),
    language=os.path.abspath("data/language.json"),
    setting=os.path.abspath("data/setting.json"),
)
with open(dir_path.language, encoding="utf-8") as f:
    translater = Translater(json.load(f), setting.language)

app = QtWidgets.QApplication(sys.argv)
screen = app.primaryScreen().availableGeometry()
left_edge, right_edge, top_edge, bottom_edge = (
    screen.left(),
    screen.right(),
    screen.top(),
    screen.bottom(),
)
window = Window()
window.show()
sys.exit(app.exec())

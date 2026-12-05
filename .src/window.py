from qtpy import QtCore, QtGui, QtWidgets

from .common.menu import ElementItem, MenuStructure, menu_generate
from .common.modules import Variable
from .common.state import state
from .physics import step
from .plugin_manager import PluginManager


class Window(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.v = Variable(
            press_pos=QtCore.QPoint(),
            position=[0, 0],
            motion=[0, 0],
            physical_sim=True,
            anim_switch=True,
            last_pos=QtCore.QPoint(),
        )
        self.v.position = [
            (state.right_edge - state.pet_config.pet_size[0]) / 2,
            state.bottom_edge - state.pet_config.pet_size[1],
        ]

        self.plugin_manager = PluginManager(self)
        for id in state.pet_config.load_plugin:
            self.plugin_manager.load(id)
            self.plugin_manager.init(id)

        self.setWindowFlags(
            QtCore.Qt.WindowType.WindowStaysOnTopHint
            | QtCore.Qt.WindowType.FramelessWindowHint
        )
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowIcon(
            QtGui.QIcon(
                state.dir_path.pet.resource.image.get(state.pet_config.icon)
                if state.pet_config.icon in state.dir_path.pet.resource.image
                else state.dir_path.resource.image.icon.get(
                    state.pet_config.icon,
                    state.dir_path.resource.image.icon.get("default.gif"),
                )
            )
        )
        self.setWindowTitle(state.pet_config.name)

        self.pet = QtWidgets.QLabel(self)
        self.pet.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.OpenHandCursor))
        self.pet.setGeometry(0, 0, *state.pet_config.pet_size)

        self.movie = QtGui.QMovie()
        self.movie.setScaledSize(QtCore.QSize(*state.pet_config.pet_size))
        self.pet.setMovie(self.movie)

        self.main_timer = QtCore.QTimer()
        self.main_timer.timeout.connect(self.main_func)
        self.main_timer.start(20)

        warm_up_menu = QtWidgets.QMenu(self)

        warm_up_menu.addAction("warm up")
        warm_up_menu.addSeparator()
        warm_up_menu.addMenu(QtWidgets.QMenu(warm_up_menu))

        warm_up_menu.ensurePolished()
        warm_up_menu.sizeHint()
        warm_up_menu.grab()
        
        warm_up_menu.deleteLater()

    def load_movie(self, id: str):
        true_path = (
            state.dir_path.pet.resource.image.get(id)
            if id in state.dir_path.pet.resource.image
            else state.dir_path.resource.image.movie.get(
                id,
                state.dir_path.resource.image.movie.get("default.gif"),
            )
        )
        if self.movie.fileName() != true_path:
            self.movie.setFileName(true_path)
            self.movie.jumpToFrame(0)
        self.movie.start()

    def main_func(self):
        if self.v.physical_sim:
            step(
                self.v,
                state.pet_config,
                state.left_edge,
                state.right_edge,
                state.top_edge,
                state.bottom_edge,
            )

        self.move(*self.v.position)
        if self.v.anim_switch:
            if self.v.motion[0] >= 0.001 or self.v.motion[1] >= 0.001:
                self.load_movie("moving.gif")
            else:
                self.load_movie("idle.gif")

        self.plugin_manager.run_update()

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
        pet_config = state.pet_config
        translater = state.translater
        setting = state.setting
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

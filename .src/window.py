import logging
import os
import time

from qtpy import QtCore, QtGui, QtWidgets

from .common.menu import ElementItem, MenuStructure, menu_generate
from .common.modules import Variable
from .common.state import state
from .physics import step
from .plugin_manager import PluginManager


class Window(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger(__name__)
        self.missing_movies = set()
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
        for plugin_id in state.pet_config.load_plugin:
            for action in (self.plugin_manager.load, self.plugin_manager.init):
                if not action(plugin_id):
                    self.logger.warning(
                        state.translater.gt(
                            "log.window.plugin_failed",
                            "Plugin {id} failed to load or init",
                            id=plugin_id,
                        )
                    )
                    self.plugin_manager.unload(plugin_id)
                    break

        self.setWindowFlags(
            QtCore.Qt.WindowType.WindowStaysOnTopHint
            | QtCore.Qt.WindowType.FramelessWindowHint
        )
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_TranslucentBackground)
        pet_image = state.dir_path.pet[1].resource[1].image[1]
        global_icon = state.dir_path.resource[1].image[1].icon
        icon_path = (
            pet_image.icon.get(state.pet_config.icon)
            if state.pet_config.icon in pet_image.icon
            else global_icon.get(
                state.pet_config.icon,
                global_icon.get("default.gif"),
            )
        )
        if not icon_path:
            self.logger.warning(
                state.translater.gt(
                    "log.window.icon_missing",
                    "Icon {icon} not found, and no default.gif",
                    icon=state.pet_config.icon,
                )
            )
        self.setWindowIcon(QtGui.QIcon(icon_path))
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

        start = time.perf_counter()
        warm_up_menu.ensurePolished()
        polished = time.perf_counter()
        warm_up_menu.sizeHint()
        hinted = time.perf_counter()
        warm_up_menu.grab()
        grabbed = time.perf_counter()

        self.logger.debug(
            state.translater.gt(
                "log.window.warmup",
                "Menu warm up: polish {polish}ms, sizeHint {size}ms, grab {grab}ms",
                polish=round((polished - start) * 1000, 2),
                size=round((hinted - polished) * 1000, 2),
                grab=round((grabbed - hinted) * 1000, 2),
            )
        )

        warm_up_menu.deleteLater()

    def load_movie(self, movie_name: str):
        pet_image = state.dir_path.pet[1].resource[1].image[1]
        global_movie = state.dir_path.resource[1].image[1].movie
        true_path = (
            pet_image.movie.get(movie_name)
            if movie_name in pet_image.movie
            else global_movie.get(
                movie_name,
                global_movie.get("default.gif"),
            )
        )
        if not true_path or not os.path.exists(true_path):
            if movie_name not in self.missing_movies:
                self.missing_movies.add(movie_name)
                self.logger.warning(
                    state.translater.gt(
                        "log.window.movie_missing",
                        "Movie {movie} not found",
                        movie=movie_name,
                    )
                )
            return
        if self.movie.fileName() != true_path:
            self.movie.setFileName(true_path)
            self.movie.jumpToFrame(0)
        self.movie.start()

    def main_func(self):
        try:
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
        except Exception:
            self.main_timer.stop()
            self.logger.exception(
                state.translater.gt(
                    "log.window.crash", "Main loop failed, timer stopped"
                )
            )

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
            ElementItem("$", translater.gt("menu.exit", "Exit"), self.close),
            ElementItem(
                "$",
                translater.gt("menu.about", "About"),
                lambda: QtWidgets.QMessageBox.about(
                    self,
                    f"{translater.gt('about.title', 'About')} {pet_config.name}",
                    f"""
{translater.gt("about.id", "ID")}: {pet_config.id}
{translater.gt("about.name", "Name")}: {pet_config.name}
{translater.gt("about.description", "Description")}: {pet_config.description.get(setting.language) or pet_config.description.get("en-us", "")}
{translater.gt("about.author", "Author")}: {pet_config.author}
{translater.gt("about.icon", "Icon")}: {pet_config.icon}
{translater.gt("about.version", "Version")}: {pet_config.version}
{translater.gt("about.pet_size", "Pet Size")}: {pet_config.pet_size}
{translater.gt("about.load_plugin", "Load Plugin")}: {",".join(pet_config.load_plugin)}
{translater.gt("about.acceleration", "Acceleration")}: x:{pet_config.acceleration[0]} y:{pet_config.acceleration[1]}
{translater.gt("about.elasticity", "Elasticity")}: {translater.gt("direction.top", "top")}:{pet_config.elasticity["top"]} {translater.gt("direction.bottom", "bottom")}:{pet_config.elasticity["bottom"]} {translater.gt("direction.left", "left")}:{pet_config.elasticity["left"]} {translater.gt("direction.right", "right")}:{pet_config.elasticity["right"]}
{translater.gt("about.friction", "Friction")}: {translater.gt("direction.top", "top")}:{pet_config.friction["top"]} {translater.gt("direction.bottom", "bottom")}:{pet_config.friction["bottom"]} {translater.gt("direction.left", "left")}:{pet_config.friction["left"]} {translater.gt("direction.right", "right")}:{pet_config.friction["right"]}
""",
                ),
            ),
        ]
        for plugin_id in self.plugin_manager.plugins:
            self.plugin_manager.join_menu_structure(plugin_id, menu_structure)
        start = time.perf_counter()
        menu = QtWidgets.QMenu()
        menu_generate(menu, menu_structure)
        elapsed = (time.perf_counter() - start) * 1000
        if elapsed > 100:
            self.logger.warning(
                state.translater.gt(
                    "log.window.menu_slow",
                    "Menu built in {ms}ms with {count} plugins",
                    ms=round(elapsed, 2),
                    count=len(pet_config.load_plugin),
                )
            )
        try:
            self.logger.debug(
                state.translater.gt(
                    "log.window.menu_open",
                    "Menu opened with {count} items",
                    count=len(menu.actions()),
                )
            )
            menu.exec_(event.globalPos())
        except Exception:
            self.logger.exception(
                state.translater.gt("log.window.menu_failed", "Menu failed to show")
            )

    def closeEvent(self, event: QtGui.QCloseEvent):
        super().closeEvent(event)
        self.logger.info(
            state.translater.gt(
                "log.window.close",
                "Window closed, pet {pet}",
                pet=state.pet_config.id,
            )
        )

import logging
import os
import time

from qtpy import QtCore, QtGui, QtWidgets

from .common.menu import ElementItem, MenuStructure, generate_menu
from .common.modules import VERSION, Logger, RunningState
from .common.state import state
from .physics import step
from .plugin_manager import PluginManager

L = Logger(logging.getLogger(__name__))
T = state.translater


class MainWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.missing_movies = set()
        self.v = RunningState(
            press_pos=QtCore.QPoint(),
            position=[0, 0],
            velocity=[0, 0],
            physics_enabled=True,
            animation_enabled=True,
            last_pos=QtCore.QPoint(),
        )
        self.v.position = [
            (state.right_edge - state.pet_config.pet_size[0]) / 2,
            state.bottom_edge - state.pet_config.pet_size[1],
        ]

        self.plugin_manager = PluginManager(self)
        for plugin_id in state.pet_config.load_plugin:
            for step_func in (self.plugin_manager.load, self.plugin_manager.init):
                if not step_func(plugin_id):
                    L.wx(T, "lg.w.p_fail", id=plugin_id, step=step_func.__name__)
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
            else global_icon.get(state.pet_config.icon, global_icon.get("default.gif"))
        )
        if not icon_path:
            L.wx(T, "lg.w.icon_miss", icon=state.pet_config.icon)
        self.setWindowIcon(QtGui.QIcon(icon_path))
        self.setWindowTitle(state.pet_config.name)

        self.pet = QtWidgets.QLabel(self)
        self.pet.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.OpenHandCursor))
        self.pet.setGeometry(0, 0, *state.pet_config.pet_size)

        self.movie = QtGui.QMovie()
        self.movie.setScaledSize(QtCore.QSize(*state.pet_config.pet_size))
        self.pet.setMovie(self.movie)

        self.main_timer = QtCore.QTimer()
        self.main_timer.timeout.connect(self.tick)
        self.main_timer.start(20)

        warm_up_menu = QtWidgets.QMenu(self)

        warm_up_menu.addAction("warm up")
        warm_up_menu.addSeparator()
        warm_up_menu.addMenu(QtWidgets.QMenu(warm_up_menu))

        started_at = time.perf_counter()
        warm_up_menu.ensurePolished()
        polished_at = time.perf_counter()
        warm_up_menu.sizeHint()
        hinted_at = time.perf_counter()
        warm_up_menu.grab()
        grabbed_at = time.perf_counter()

        L.dx(
            T,
            "lg.w.warm",
            polish=round((polished_at - started_at) * 1000, 2),
            size=round((hinted_at - polished_at) * 1000, 2),
            grab=round((grabbed_at - hinted_at) * 1000, 2),
        )

        warm_up_menu.deleteLater()

    def load_movie(self, movie_name: str):
        pet_image = state.dir_path.pet[1].resource[1].image[1]
        global_movie = state.dir_path.resource[1].image[1].movie
        movie_path = (
            pet_image.movie.get(movie_name)
            if movie_name in pet_image.movie
            else global_movie.get(movie_name, global_movie.get("default.gif"))
        )
        if not movie_path or not os.path.exists(movie_path):
            if movie_name not in self.missing_movies:
                self.missing_movies.add(movie_name)
                L.wx(T, "lg.w.movie_miss", movie=movie_name)
            return
        if self.movie.fileName() != movie_path:
            self.movie.setFileName(movie_path)
            self.movie.jumpToFrame(0)
        self.movie.start()

    def tick(self):
        try:
            if self.v.physics_enabled:
                step(
                    self.v,
                    state.pet_config,
                    state.left_edge,
                    state.right_edge,
                    state.top_edge,
                    state.bottom_edge,
                )

            self.move(*self.v.position)
            if self.v.animation_enabled:
                if self.v.velocity[0] >= 0.001 or self.v.velocity[1] >= 0.001:
                    self.load_movie("moving.gif")
                else:
                    self.load_movie("idle.gif")

            self.plugin_manager.run_update()
        except Exception:
            self.main_timer.stop()
            L.ex(T, "lg.w.crash")

    def mousePressEvent(self, event: QtGui.QMouseEvent):
        super().mousePressEvent(event)
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self.pet.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.ClosedHandCursor))
            self.v.press_pos = event.pos()
            self.v.velocity = [0, 0]
            self.v.physics_enabled = False

    def mouseReleaseEvent(self, event: QtGui.QMouseEvent):
        super().mouseReleaseEvent(event)
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self.pet.setCursor(QtGui.QCursor(QtCore.Qt.CursorShape.OpenHandCursor))
            self.v.physics_enabled = True

    def mouseMoveEvent(self, event: QtGui.QMouseEvent):
        super().mouseMoveEvent(event)
        if event.buttons() == QtCore.Qt.MouseButton.LeftButton:
            moved_pos = event.globalPos() - self.v.press_pos
            self.v.position = list(moved_pos.toTuple())
            self.v.position[0] = max(
                state.left_edge,
                min(
                    self.v.position[0],
                    state.right_edge - state.pet_config.pet_size[0],
                ),
            )
            self.v.position[1] = max(
                state.top_edge,
                min(
                    self.v.position[1],
                    state.bottom_edge - state.pet_config.pet_size[1],
                ),
            )
            now_pos = event.globalPos()
            self.v.velocity = list((now_pos - self.v.last_pos).toTuple())
            self.v.last_pos = now_pos

    def contextMenuEvent(self, event):
        super().contextMenuEvent(event)
        pet_config = state.pet_config
        setting = state.setting
        menu_structure: MenuStructure = [
            ElementItem("$", T.gt("mn.exit"), self.close),
            ElementItem(
                "$",
                T.gt("mn.about"),
                lambda: QtWidgets.QMessageBox.about(
                    self,
                    f"{T.gt('ab.title')} {pet_config.name}",
                    T.gt(
                        "ab.text",
                        id=pet_config.id,
                        name=pet_config.name,
                        desc=pet_config.description.get(setting.language)
                        or pet_config.description.get("en-us", ""),
                        author=pet_config.author,
                        icon=pet_config.icon,
                        ver=pet_config.version,
                        size=pet_config.pet_size,
                        plug=",".join(pet_config.load_plugin),
                        acc_x=pet_config.acceleration[0],
                        acc_y=pet_config.acceleration[1],
                        ela_t=pet_config.elasticity["top"],
                        ela_b=pet_config.elasticity["bottom"],
                        ela_l=pet_config.elasticity["left"],
                        ela_r=pet_config.elasticity["right"],
                        fri_t=pet_config.friction["top"],
                        fri_b=pet_config.friction["bottom"],
                        fri_l=pet_config.friction["left"],
                        fri_r=pet_config.friction["right"],
                    ),
                ),
            ),
        ]
        for plugin_id in self.plugin_manager.plugins:
            self.plugin_manager.merge_menu_structure(plugin_id, menu_structure)
        started_at = time.perf_counter()
        menu = QtWidgets.QMenu()
        generate_menu(menu, menu_structure)
        build_ms = (time.perf_counter() - started_at) * 1000
        if build_ms > 100:
            L.wx(
                T,
                "lg.w.mn_slow",
                ms=round(build_ms, 2),
                count=len(pet_config.load_plugin),
            )
        try:
            L.dx(T, "lg.w.mn_open", count=len(menu.actions()))
            menu.exec_(event.globalPos())
        except Exception:
            L.ex(T, "lg.w.mn_fail")

    def closeEvent(self, event: QtGui.QCloseEvent):
        super().closeEvent(event)
        L.ix(T, "lg.w.close", pet=state.pet_config.id, version=VERSION)

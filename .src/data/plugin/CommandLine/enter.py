import sys

from .plugin import *

translator = api.translater()


def text(key: str, fallback: str) -> str:
    return translator.exec(key, fallback) if translator is not None else fallback


def engine_state():
    holder = sys.modules.get("desktoppet.common.state")
    return getattr(holder, "state", None) if holder is not None else None


def pet_config():
    current = engine_state()
    if current is not None and getattr(current, "pet_config", None) is not None:
        return current.pet_config
    for owner in (getattr(api, "v", None), api.main_window, sys.modules.get("__main__")):
        config = getattr(owner, "pet_config", None)
        if config is not None:
            return config
    return None


class CommandLine(Core.PluginMenuItemTemplate):
    class Commands:
        def __init__(self, main_window: Core.MainWindow):
            self._main_window = main_window

        def _parse_arg(
            self,
            args: typing.Union[typing.List[str], str],
            index: int = 0,
            result: str = "num",
        ):
            value_map: typing.Dict[str, typing.Tuple[typing.Any, str]] = {
                "$pos": (api.v.position, "list"),
                "$pos.0": (api.v.position[0], "num"),
                "$pos.1": (api.v.position[1], "num"),
                "$motion": (api.v.motion, "list"),
                "$motion.0": (api.v.motion[0], "num"),
                "$motion.1": (api.v.motion[1], "num"),
                "$phy_sim": (api.v.physical_sim, "bool"),
            }
            value_map = {
                key: value_map[key]
                for key in sorted(value_map, key=lambda key: len(key), reverse=True)
            }
            if result == "string":
                arg = args
            elif index <= len(args) - 1:
                arg = args[index]
            else:
                arg = "0"
            try:
                for key, value in value_map.items():
                    if value[1] == result or result == "string":
                        arg = arg.replace(key, str(value[0]))
                    else:
                        arg = arg.replace(
                            key, {"num": "0", "list": "[]", "bool": "False"}[result]
                        )
                if result != "string":
                    return eval(arg)
                else:
                    return arg
            except Exception:
                return {"num": 0, "list": [], "bool": False}[result]

        def pos(self, *args: str):
            api.v.position = [self._parse_arg(args, 0), self._parse_arg(args, 1)]

        def motion(self, *args: str):
            api.v.motion = [self._parse_arg(args, 0), self._parse_arg(args, 1)]

        def phy_sim(self, *args: str):
            api.v.physical_sim = bool(self._parse_arg(args, 0))

        def log(self, *args: str):
            print(self._parse_arg("".join(args), result="string"))

        def acc(self, *args: str):
            config = pet_config()
            if config is None:
                return
            config.acceleration = [
                self._parse_arg(args, 0),
                self._parse_arg(args, 1),
            ]

        def ela(self, *args: str):
            config = pet_config()
            if config is None:
                return
            config.elasticity = {
                "top": self._parse_arg(args, 0),
                "bottom": self._parse_arg(args, 1),
                "left": self._parse_arg(args, 2),
                "right": self._parse_arg(args, 3),
            }

        def fri(self, *args: str):
            config = pet_config()
            if config is None:
                return
            config.friction = {
                "top": self._parse_arg(args, 0),
                "bottom": self._parse_arg(args, 1),
                "left": self._parse_arg(args, 2),
                "right": self._parse_arg(args, 3),
            }

        def size(self, *args: str):
            size = QtCore.QSize(self._parse_arg(args, 0), self._parse_arg(args, 1))
            self._main_window.resize(size)
            self._main_window.movie.setScaledSize(size)
            self._main_window.pet.setGeometry(0, 0, *size.toTuple())
            config = pet_config()
            if config is not None:
                config.pet_size = list(size.toTuple())

        def reset(self, *args: str):
            config = pet_config()
            pet_size = config.pet_size if config is not None else [128, 128]
            api.v.press_pos = QtCore.QPoint()
            api.v.position = [
                (api.right_edge - pet_size[0]) / 2,
                api.bottom_edge - pet_size[1],
            ]
            api.v.motion = [0, 0]
            api.v.physical_sim = True
            api.v.last_pos = QtCore.QPoint()

        def anim(self, *args: str):
            self._main_window.load_movie(
                self._parse_arg("".join(args), result="string")
            )

        def movie(self, *args: str):
            path = self._parse_arg("".join(args), result="string")
            if path != self._main_window.movie.fileName():
                self._main_window.movie.setFileName(path)
                self._main_window.movie.jumpToFrame(0)
            self._main_window.movie.start()

        def frame(self, *args: str):
            self._main_window.movie.jumpToFrame(int(self._parse_arg(args)))

        def pause(self, *args: str):
            self._main_window.movie.setPaused(bool(self._parse_arg(args)))

        def anim_switch(self, *args: str):
            api.v.anim_switch = bool(self._parse_arg(args))

        def hide(self, *args: str):
            self._main_window.setHidden(bool(self._parse_arg(args)))

        def state(self, *args: str):
            config = pet_config()
            print(f"""
Window:
    PressPos: {api.v.press_pos}
    Position: {api.v.position}
    Motion: {api.v.motion}
    PhysicalSim: {api.v.physical_sim}
    LastPos: {api.v.last_pos}

    PetConfig:
        Id: {getattr(config, "id", None)}
        Name: {getattr(config, "name", None)}
        Description: {getattr(config, "description", None)}
        Author: {getattr(config, "author", None)}
        Icon: {getattr(config, "icon", None)}
        Version: {getattr(config, "version", None)}
        PetSize: {getattr(config, "pet_size", None)}
        LoadPlugin: {getattr(config, "load_plugin", None)}
        Acceleration: {getattr(config, "acceleration", None)}
        Elasticity: {getattr(config, "elasticity", None)}
        Friction: {getattr(config, "friction", None)}
""")

    def __init__(self):
        super().__init__()
        self.command = self.Commands(api.main_window)
        self.runner = None

        self.window = QtWidgets.QWidget()
        self.window.setWindowFlags(QtCore.Qt.Tool)
        self.window.resize(300, 300)
        main_layout = QtWidgets.QVBoxLayout(self.window)

        self.text_edit = QtWidgets.QTextEdit(self.window)
        self.text_edit.setPlaceholderText(text("command_line.placeholder", "Command"))
        self.text_edit.setGeometry(0, 0, 200, 200)
        main_layout.addWidget(self.text_edit)

        exec_button = QtWidgets.QPushButton(self.window)
        exec_button.setText(text("command_line.execute", "Execute"))
        exec_button.clicked.connect(self.exec_func)
        exec_button.setGeometry(0, 200, 200, 30)
        main_layout.addWidget(exec_button)

    def trigger(self):
        super().trigger()
        self.window.close()
        self.window.show()

    def exec_func(self):
        if self.text_edit is None:
            return
        script = self.parse(self.text_edit.toPlainText())
        self.runner = self.run(script)
        self.pump(self.runner)

    def parse(self, command: str):
        result: typing.List[typing.List[str]] = []
        for line in command.split("\n"):
            result.append([])
            for char in line.split(" "):
                result[-1].append(char)
        return result

    def run(self, script: typing.List[typing.List[str]]):
        for command in script:
            if not command:
                continue
            if command[0] == "wait":
                delay = self.command._parse_arg(command, 1)
                if delay > 0:
                    yield delay
                continue
            if command[0] in [
                item for item in dir(self.command) if not item.startswith("_")
            ]:
                getattr(self.command, command[0], lambda *args: None)(*command[1:])

    def pump(self, runner: typing.Generator):
        if runner is not self.runner or not self.window.isVisible():
            return
        try:
            delay = int(next(runner))
            QtCore.QTimer.singleShot(delay, lambda: self.pump(runner))
        except StopIteration:
            return

    def close(self):
        self.runner = None
        self.window.close()


command_line = CommandLine()


def destroy():
    command_line.close()


api.menu_structure = [
    api.classes.ElementItem(
        "#",
        text("command_line.menu", "Command Line"),
        command_line,
    ),
]
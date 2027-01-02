import logging
import typing

if typing.TYPE_CHECKING:
    from Lib.plugin import *

api.import_to_self("lib", "plugin", globals())

L = api.contracts.Logger(logging.getLogger(__name__))
T = api.T


class CommandExecutor:
    def __init__(
        self,
        main_window: Core.MainWindow,
        output: typing.Callable[[str], None],
    ):
        self._main_window = main_window
        self._output = output

    def _parse_arg(
        self,
        args: typing.Union[typing.List[str], str],
        index: int = 0,
        result_type: str = "num",
    ) -> typing.Any:
        value_map: typing.Dict[str, typing.Tuple[typing.Any, str]] = {
            "$pos": (api.v.position, "list"),
            "$pos.0": (api.v.position[0], "num"),
            "$pos.1": (api.v.position[1], "num"),
            "$motion": (api.v.velocity, "list"),
            "$motion.0": (api.v.velocity[0], "num"),
            "$motion.1": (api.v.velocity[1], "num"),
            "$phy_sim": (api.v.physics_enabled, "bool"),
        }
        value_map = {
            key: value_map[key]
            for key in sorted(value_map, key=lambda key: len(key), reverse=True)
        }
        if result_type == "string":
            arg = args
        elif index <= len(args) - 1:
            arg = args[index]
        else:
            arg = "0"
        try:
            for key, value in value_map.items():
                if value[1] == result_type or result_type == "string":
                    arg = arg.replace(key, str(value[0]))
                else:
                    arg = arg.replace(
                        key,
                        {"num": "0", "list": "[]", "bool": "False"}[result_type],
                    )
            if result_type != "string":
                return eval(arg)
            return arg
        except Exception:
            return {"num": 0, "list": [], "bool": False}[result_type]

    def pos(self, *args: str):
        api.v.position = [self._parse_arg(args, 0), self._parse_arg(args, 1)]

    def motion(self, *args: str):
        api.v.velocity = [self._parse_arg(args, 0), self._parse_arg(args, 1)]

    def physical_sim(self, *args: str):
        api.v.physics_enabled = bool(self._parse_arg(args, 0))

    def log(self, *args: str):
        self._output(self._parse_arg("".join(args), result_type="string"))

    def acc(self, *args: str):
        config = api.pet_config
        if config is None:
            return
        config.acceleration = [
            self._parse_arg(args, 0),
            self._parse_arg(args, 1),
        ]

    def ela(self, *args: str):
        config = api.pet_config
        if config is None:
            return
        config.elasticity = {
            "top": self._parse_arg(args, 0),
            "bottom": self._parse_arg(args, 1),
            "left": self._parse_arg(args, 2),
            "right": self._parse_arg(args, 3),
        }

    def fri(self, *args: str):
        config = api.pet_config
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
        config = api.pet_config
        if config is not None:
            config.pet_size = list(size.toTuple())

    def reset(self, *args: str):
        config = api.pet_config
        pet_size = config.pet_size if config is not None else [128, 128]
        api.v.press_pos = QtCore.QPoint()
        api.v.position = [
            (api.right_edge - pet_size[0]) / 2,
            api.bottom_edge - pet_size[1],
        ]
        api.v.velocity = [0, 0]
        api.v.physics_enabled = True
        api.v.last_pos = QtCore.QPoint()

    def anim(self, *args: str):
        self._main_window.load_movie(
            self._parse_arg("".join(args), result_type="string")
        )

    def movie(self, *args: str):
        path = self._parse_arg("".join(args), result_type="string")
        if path != self._main_window.movie.fileName():
            self._main_window.movie.setFileName(path)
            self._main_window.movie.jumpToFrame(0)
        self._main_window.movie.start()

    def frame(self, *args: str):
        self._main_window.movie.jumpToFrame(int(self._parse_arg(args)))

    def pause(self, *args: str):
        self._main_window.movie.setPaused(bool(self._parse_arg(args)))

    def anim_switch(self, *args: str):
        api.v.animation_enabled = bool(self._parse_arg(args))

    def hide(self, *args: str):
        self._main_window.setHidden(bool(self._parse_arg(args)))

    def state(self, *args: str):
        config = api.pet_config
        self._output(
            f"""
Window:
    PressPos: {api.v.press_pos}
    Position: {api.v.position}
    Motion: {api.v.velocity}
    PhysicalSim: {api.v.physics_enabled}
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
"""
        )


class CommandLinePage(QtWidgets.QWidget):
    main_layout: QtWidgets.QVBoxLayout
    input_edit: QtWidgets.QTextEdit
    output_edit: QtWidgets.QTextEdit
    button_layout: QtWidgets.QHBoxLayout
    execute_button: QtWidgets.QPushButton
    clear_button: QtWidgets.QPushButton
    executor: CommandExecutor
    runner: typing.Optional[typing.Generator[float, None, None]]

    def __init__(self):
        super().__init__()
        self.main_layout = QtWidgets.QVBoxLayout(self)

        self.input_edit = QtWidgets.QTextEdit()
        self.input_edit.setPlaceholderText(T.gt("pt.cl.placeholder"))
        self.input_edit.setMinimumHeight(140)
        self.main_layout.addWidget(self.input_edit, 2)

        self.button_layout = QtWidgets.QHBoxLayout()
        self.button_layout.addStretch()

        self.clear_button = QtWidgets.QPushButton()
        self.clear_button.setText(T.gt("pt.cl.clear_output"))
        self.clear_button.clicked.connect(self.clear_output)
        self.button_layout.addWidget(self.clear_button)

        self.execute_button = QtWidgets.QPushButton()
        self.execute_button.setText(T.gt("pt.cl.execute"))
        self.execute_button.clicked.connect(self.execute_func)
        self.button_layout.addWidget(self.execute_button)

        self.main_layout.addLayout(self.button_layout)

        self.output_edit = QtWidgets.QTextEdit()
        self.output_edit.setReadOnly(True)
        self.output_edit.setPlaceholderText(T.gt("pt.cl.output"))
        self.main_layout.addWidget(self.output_edit, 3)

        self.executor = CommandExecutor(api.main_window, self.append_output)
        self.runner = None
        self.destroyed.connect(self.cancel_runner)

    def append_output(self, text: str):
        self.output_edit.append(text)

    def clear_output(self):
        self.output_edit.clear()

    def cancel_runner(self):
        self.runner = None

    def execute_func(self):
        script = self.parse(self.input_edit.toPlainText())
        L.dx(T, "pt.cl.log.script", count=len(script))
        self.append_output(T.gt("pt.cl.log.script", count=len(script)))
        try:
            self.runner = self.run(script)
            self.pump(self.runner)
        except Exception as error:
            L.ex(T, "pt.cl.log.exception")
            self.append_output(T.gt("pt.cl.log.failed", error=error))

    def parse(self, command: str) -> typing.List[typing.List[str]]:
        result_type: typing.List[typing.List[str]] = []
        for line in command.splitlines():
            parts = line.split()
            if parts:
                result_type.append(parts)
        return result_type

    def run(
        self, script: typing.List[typing.List[str]]
    ) -> typing.Generator[float, None, None]:
        for command in script:
            if not command:
                continue
            if command[0] == "wait":
                delay = self.executor._parse_arg(command, 1)
                if delay > 0:
                    yield delay
                continue

            command_name = command[0]
            if command_name in [
                item for item in dir(self.executor) if not item.startswith("_")
            ]:
                L.dx(T, "pt.cl.log.execute", command=" ".join(command))
                self.append_output(T.gt("pt.cl.log.execute", command=" ".join(command)))
                getattr(self.executor, command_name)(*command[1:])
            else:
                L.wx(T, "pt.cl.log.unknown", command=" ".join(command))
                self.append_output(T.gt("pt.cl.log.unknown", command=" ".join(command)))

    def pump(self, runner: typing.Generator[float, None, None]):
        if runner is not self.runner:
            return
        try:
            delay = int(next(runner))
        except StopIteration:
            self.runner = None
            return
        except Exception as error:
            L.ex(T, "pt.cl.log.exception")
            self.append_output(T.gt("pt.cl.log.failed", error=error))
            self.runner = None
            return
        QtCore.QTimer.singleShot(delay, lambda: self.pump(runner))

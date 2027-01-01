import logging
import os
import pathlib
import sys
import time

from qtpy import QtWidgets

from .common.loader import build_state
from .common.modules import VERSION, Logger
from .common.state import state

DATA_DIR = os.path.abspath("data")

L = Logger(logging.getLogger(__name__))


def build_logging():
    try:
        log_files = [
            name for name in os.listdir(state.dir_path.log) if name != "last.log"
        ]
    except OSError:
        log_files = []
    log_files = sorted(
        (os.path.join(state.dir_path.log, name) for name in log_files),
        key=lambda path: pathlib.Path(path).stat().st_mtime,
    )
    while len(log_files) > 10:
        os.remove(log_files.pop(0))

    handler_formatter = logging.Formatter(
        "[%(levelname)s]<%(pathname)s:%(lineno)d>(%(asctime)s)\n%(message)s\n"
    )

    hour_handler = logging.FileHandler(
        os.path.join(
            state.dir_path.log, f"{time.strftime('%Y-%m-%d-%H', time.localtime())}.log"
        ),
        encoding="utf-8",
    )
    hour_handler.setFormatter(handler_formatter)
    hour_handler.setLevel(logging.WARNING)

    last_handler = logging.FileHandler(
        os.path.join(state.dir_path.log, "last.log"), "w", encoding="utf-8"
    )
    last_handler.setFormatter(handler_formatter)
    last_handler.setLevel(logging.DEBUG)

    state.logger = logging.getLogger("desktoppet")
    state.logger.propagate = False

    if sys.stderr is not None:
        console_handler = logging.StreamHandler(sys.stderr)
        console_handler.setFormatter(handler_formatter)
        console_handler.setLevel(logging.DEBUG)
        state.logger.addHandler(console_handler)

    state.logger.addHandler(hour_handler)
    state.logger.addHandler(last_handler)
    state.logger.setLevel(logging.DEBUG)
    logging.getLogger().setLevel(logging.WARNING)


if not build_state(DATA_DIR):
    sys.exit(1)
T = state.translater
from .window import Window

build_logging()


app = QtWidgets.QApplication(sys.argv)
screen = app.primaryScreen().availableGeometry()
state.left_edge = screen.left()
state.right_edge = screen.right() + 1
state.top_edge = screen.top()
state.bottom_edge = screen.bottom() + 1
state.logger.info(
    T.gt(
        "lg.boot",
        version=VERSION,
        pet=state.pet_config.id,
        language=state.setting.language,
        left=state.left_edge,
        top=state.top_edge,
        right=state.right_edge,
        bottom=state.bottom_edge,
    )
)
main_window = Window()

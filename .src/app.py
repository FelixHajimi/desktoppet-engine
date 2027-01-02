import logging
import sys

from .common.dir import dir_generate

dir_generate(
    "./",
    {
        "data": {
            "log": {},
            "pets": {},
            "plugin": {},
            "resource": {"image": {"icon": {}, "movie": {}}},
            "language.json": "{}",
            "setting.json": '{"load_pet": "test", "language": "en-us"}',
        }
    },
)
from .common.modules import Logger
from .common.state import state
from .init import app, main_window

L = Logger(logging.getLogger(__name__))
T = state.translater

main_window.show()
try:
    exit_code = app.exec()
except Exception:
    L.ex(T, "lg.app.crash")
    raise
L.ix(T, "lg.app.exit", code=exit_code)
sys.exit(exit_code)

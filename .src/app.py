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
from .common.state import state
from .init import app, main_window

T = state.translater

main_window.show()
try:
    exit_code = app.exec()
except Exception as error:
    state.logger.exception(T.gt("lg.app.crash", error=error))
    raise
state.logger.info(T.gt("lg.app.exit", code=exit_code))
sys.exit(exit_code)

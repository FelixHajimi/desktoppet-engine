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
        },
    },
)
from .common.state import state
from .init import app, window

window.show()
state.logger.info(state.translater.text("log.app.running", "Entering the event loop"))
try:
    code = app.exec()
except Exception:
    state.logger.exception(state.translater.text("log.app.crash", "Uncaught exception"))
    raise
state.logger.info(
    state.translater.text("log.app.exit", "Exited with code {code}", code=code)
)
sys.exit(code)

import sys

from .common.dir import dir_generate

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
from .init import app, window

window.show()
sys.exit(app.exec())

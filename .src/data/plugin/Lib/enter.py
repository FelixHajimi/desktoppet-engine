import typing

if typing.TYPE_CHECKING:
    from .plugin import *
if not api.import_from("lib", "plugin", globals()):
    raise RuntimeError("Lib is not available")

import typing

if typing.TYPE_CHECKING:
    from .about import *
    from .plugin import *

if not api.import_to_self("lib", "plugin", globals()):
    raise RuntimeError("Lib is not available")

api.import_to_self("lib", "about", globals())

warm_up()

api.menu_structure = [
    api.contracts.ElementItem("$", api.T.gt("lib.menu.about"), show_about)
]

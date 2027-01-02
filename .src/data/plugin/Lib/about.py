import logging
import typing

from qtpy import QtCore, QtWidgets

if typing.TYPE_CHECKING:
    from .help import *
    from .plugin import *

api.import_to_self("lib", "plugin", globals())
api.import_to_self("lib", "help", globals())

L = api.contracts.Logger(logging.getLogger(__name__))
T = api.T


def show_about():
    """
    Show a small overview of Lib, with a link that opens the help page
    """

    dialog = QtWidgets.QWidget(None)
    dialog.setWindowTitle(api.T.gt("lib.about.title"))
    dialog.setWindowFlags(
        QtCore.Qt.WindowType.Tool
        | QtCore.Qt.WindowType.WindowTitleHint
        | QtCore.Qt.WindowType.WindowCloseButtonHint
    )
    dialog.setMinimumWidth(420)
    layout = QtWidgets.QVBoxLayout(dialog)

    overview_label = QtWidgets.QLabel()
    overview_label.setText(api.T.gt("lib.about.over"))
    overview_label.setWordWrap(True)
    overview_label.setTextInteractionFlags(
        QtCore.Qt.TextInteractionFlag.TextSelectableByMouse
    )
    layout.addWidget(overview_label)

    more_label = QtWidgets.QLabel()
    more_label.setText(f'<a href="docs">{api.T.gt("lib.about.more")}</a>')
    more_label.setOpenExternalLinks(False)
    layout.addWidget(more_label)

    def open_docs(_: str):
        window = docs_window()
        window.show()
        window.raise_()
        window.activateWindow()
        dialog.close()
        L.dx(T, "lib.about.open")

    more_label.linkActivated.connect(open_docs)
    L.dx(T, "lib.about.show")
    dialog.show()

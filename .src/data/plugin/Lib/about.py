import logging
import typing

from qtpy import QtCore, QtWidgets

if typing.TYPE_CHECKING:
    from .help import *
    from .plugin import *

api.import_to_self("lib", "plugin", globals())
api.import_to_self("lib", "help", globals())

logger = logging.getLogger(__name__)


def about():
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

    overview = QtWidgets.QLabel()
    overview.setText(api.T.gt("lib.about.over"))
    overview.setWordWrap(True)
    overview.setTextInteractionFlags(
        QtCore.Qt.TextInteractionFlag.TextSelectableByMouse
    )
    layout.addWidget(overview)

    more = QtWidgets.QLabel()
    more.setText(f'<a href="docs">{api.T.gt("lib.about.more")}</a>')
    more.setOpenExternalLinks(False)
    layout.addWidget(more)

    def open_docs(_link: str):
        window = docs_window()
        window.show()
        window.raise_()
        window.activateWindow()
        dialog.close()
        logger.debug(api.T.gt("lib.about.open"))

    more.linkActivated.connect(open_docs)
    logger.debug(api.T.gt("lib.about.show"))
    dialog.show()

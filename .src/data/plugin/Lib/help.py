import logging
import os
import typing

from qtpy import QtCore, QtWidgets

if typing.TYPE_CHECKING:
    from .markdown import *
    from .plugin import *
    from .tree import *

api.import_to_self("lib", "plugin", globals())
api.import_to_self("lib", "markdown", globals())
api.import_to_self("lib", "tree", globals())

logger = logging.getLogger(__name__)

DOC_INDEX = "docs/index.json"
DOC_DIR = "docs"
DEFAULT_LANGUAGE = "en-us"


def read_doc(path: str) -> typing.Optional[str]:
    """
    Read one file out of the plugin zip, the documents live next to the code
    """

    plugin = api.plugin_manager.get_plugin(api.plugin_id)
    if plugin is None:
        logger.warning(api.T.gt("lib.doc.p_miss", id=api.plugin_id))
        return None
    try:
        return plugin[1].zip_file.read(path).decode("utf-8")
    except (KeyError, OSError, UnicodeDecodeError) as error:
        logger.warning(api.T.gt("lib.doc.read_fail", path=path, error=error))
        return None


def load_index() -> typing.Dict[str, typing.Any]:
    """
    Read the top level index, which holds one document tree per language
    """

    text = read_doc(DOC_INDEX)
    if text is None:
        return {}
    index = parse_index(text)
    return index if isinstance(index, dict) else {}


def select_language(index: typing.Dict[str, typing.Any]) -> str:
    """
    Pick the index tree matching the current language, fall back to en-us
    """

    language = getattr(api.T, "language", "") or ""
    if language in index:
        return language
    if DEFAULT_LANGUAGE in index:
        return DEFAULT_LANGUAGE
    return next(iter(index), DEFAULT_LANGUAGE)


def translate(
    node: typing.Dict[str, typing.Any], language: str
) -> typing.Dict[str, typing.Any]:
    """
    Swap the translation key of one index entry for the text of the moment
    and prefix its file with the language directory
    """

    children = [translate(child, language) for child in node.get("children") or []]
    file_name = node.get("file")
    file_path = f"{DOC_DIR}/{language}/{file_name}" if file_name else None
    return {
        "label": api.T.gt(node["key"]),
        "file": file_path,
        "children": children,
    }


def load_nodes(
    index: typing.Optional[typing.Dict[str, typing.Any]] = None,
    language: typing.Optional[str] = None,
) -> typing.List[typing.Dict[str, typing.Any]]:
    """
    Read the index in the zip and translate every label along the way
    """

    if index is None:
        index = load_index()
    if not index:
        return []
    if language is None:
        language = select_language(index)
    nodes = index.get(language)
    if not isinstance(nodes, list):
        return []
    return [translate(node, language) for node in nodes]


class HelpPage(QtWidgets.QWidget):
    """
    The help page itself: the tree on the left, the Markdown page on the right
    """

    tree: Tree
    view: Markdown
    current_dir: str
    language: str

    def __init__(self, parent: typing.Optional[QtWidgets.QWidget] = None):
        super().__init__(parent)
        index = load_index()
        self.language = select_language(index)
        self.current_dir = f"{DOC_DIR}/{self.language}"

        layout = QtWidgets.QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        splitter = QtWidgets.QSplitter()
        self.tree = Tree()
        self.view = Markdown()
        splitter.addWidget(self.tree)
        splitter.addWidget(self.view)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([200, 740])
        layout.addWidget(splitter)

        self.tree.chosen.connect(self.show_doc)
        self.view.anchorClicked.connect(self.follow_link)
        self.tree.set_nodes(load_nodes(index, self.language))
        logger.debug(api.T.gt("lib.doc.built", count=self.tree.topLevelItemCount()))

    def show_doc(self, path: str):
        text = read_doc(path)
        if text is None:
            self.view.set_markdown(api.T.gt("lib.doc.read_fail", path=path, error=""))
            return
        self.current_dir = os.path.dirname(path)
        self.view.set_markdown(text)

    def follow_link(self, url: QtCore.QUrl):
        link = url.toString()
        if not link.endswith(".md"):
            logger.debug(api.T.gt("lib.doc.link_out", link=link))
            return
        path = os.path.normpath(os.path.join(self.current_dir, link))
        self.show_doc(path.replace(os.sep, "/"))


class HelpWindow(HelpPage):
    """
    The help page inside its own tool window
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle(api.T.gt("lib.doc.win"))
        self.setWindowFlags(
            QtCore.Qt.WindowType.Tool
            | QtCore.Qt.WindowType.WindowTitleHint
            | QtCore.Qt.WindowType.WindowCloseButtonHint
        )
        self.resize(940, 640)


_docs_window: typing.Optional[HelpWindow] = None


def docs_window() -> HelpWindow:
    global _docs_window
    if _docs_window is None:
        _docs_window = HelpWindow()
    return _docs_window

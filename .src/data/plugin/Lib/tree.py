import json
import typing

from qtpy import QtCore, QtWidgets


def parse_index(text: str) -> typing.List[typing.Dict[str, typing.Any]]:
    """
    Turn the index text into a node list, an empty list when the text is broken
    """

    try:
        return json.loads(text)
    except ValueError:
        return []


class Tree(QtWidgets.QTreeWidget):
    """
    The document hierarchy, one node per index entry

    Labels arrive already translated, the tree only knows how to show them
    """

    chosen = QtCore.Signal(str)

    def __init__(self, parent: typing.Optional[QtWidgets.QWidget] = None):
        super().__init__(parent)
        self.setHeaderHidden(True)
        self.setMinimumWidth(180)
        self.itemClicked.connect(self.on_click)

    def set_nodes(self, nodes: typing.List[typing.Dict[str, typing.Any]]):
        self.clear()
        self.fill(nodes, self.invisibleRootItem())

    def fill(
        self,
        nodes: typing.List[typing.Dict[str, typing.Any]],
        parent: QtWidgets.QTreeWidgetItem,
    ):
        for node in nodes:
            item = QtWidgets.QTreeWidgetItem(parent)
            item.setText(0, node["label"])
            item.setData(0, QtCore.Qt.ItemDataRole.UserRole, node.get("file"))
            children = node.get("children") or []
            if children:
                self.fill(children, item)
                item.setExpanded(False)

    def on_click(self, item: QtWidgets.QTreeWidgetItem, column: int):
        path = item.data(0, QtCore.Qt.ItemDataRole.UserRole)
        if not path:
            item.setExpanded(not item.isExpanded())
            return
        self.chosen.emit(path)

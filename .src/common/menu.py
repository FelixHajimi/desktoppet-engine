import logging
import typing
from dataclasses import dataclass

from qtpy import QtGui, QtWidgets

from .modules import Logger
from .state import state

L = Logger(logging.getLogger(__name__))
T = state.translater


@dataclass
class ElementItem:
    kind: str
    label: str = ""
    callback: typing.Callable = lambda: None


@dataclass
class ContainerItemHeader:
    kind: str
    label: str


ContainerItem = typing.List[
    typing.Union[ContainerItemHeader, "ContainerItem", ElementItem]
]
MenuStructure = typing.List[typing.Union[ContainerItem, ElementItem]]


def generate_menu(parent: QtWidgets.QMenu, menu_structure: MenuStructure):
    for item in menu_structure:
        if isinstance(item, ContainerItemHeader):
            parent.setTitle(item.label)
            continue
        elif isinstance(item, list):
            new_menu = QtWidgets.QMenu(parent)
            generate_menu(new_menu, item)
            parent.addMenu(new_menu)
        elif isinstance(item, ElementItem):
            if item.kind == "$":
                new_action = QtGui.QAction(item.label, parent)
                new_action.triggered.connect(item.callback)
                parent.addAction(new_action)
            elif item.kind == "#":
                new_action = QtGui.QAction(item.label, parent)
                new_action.triggered.connect(item.callback.trigger)
                parent.addAction(new_action)
            elif item.kind == "-":
                parent.addSeparator()
            else:
                L.wx(T, "lg.mn.unk", item=item.kind)
        else:
            L.wx(T, "lg.mn.unk", item=item)

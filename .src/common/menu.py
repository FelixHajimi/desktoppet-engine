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
class ContainerItemHead:
    kind: str
    label: str


ContainerItem = typing.List[
    typing.Union[ContainerItemHead, "ContainerItem", ElementItem]
]
MenuStructure = typing.List[typing.Union[ContainerItem, ElementItem]]


def menu_generate(master: QtWidgets.QMenu, structure: MenuStructure):
    for item in structure:
        if isinstance(item, ContainerItemHead):
            master.setTitle(item.label)
            continue
        elif isinstance(item, list):
            new_menu = QtWidgets.QMenu(master)
            menu_generate(new_menu, item)
            master.addMenu(new_menu)
        elif isinstance(item, ElementItem):
            if item.kind == "$":
                new_action = QtGui.QAction(item.label, master)
                new_action.triggered.connect(item.callback)
                master.addAction(new_action)
            elif item.kind == "#":
                new_action = QtGui.QAction(item.label, master)
                new_action.triggered.connect(item.callback.trigger)
                master.addAction(new_action)
            elif item.kind == "-":
                master.addSeparator()
            else:
                L.w(T.gt("lg.mn.unk", item=item.kind))
        else:
            L.w(T.gt("lg.mn.unk", item=item))

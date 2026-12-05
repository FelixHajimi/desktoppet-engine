import logging
import typing
from dataclasses import dataclass

from qtpy import QtGui, QtWidgets

from .state import state


@dataclass
class ElementItem:
    type: str
    label: str = ""
    callback: typing.Callable = lambda: None


@dataclass
class ContainerItemHead:
    type: str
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
            if item.type == "$":
                new_action = QtGui.QAction(item.label, master)
                new_action.triggered.connect(item.callback)
                master.addAction(new_action)
            elif item.type == "#":
                new_action = QtGui.QAction(item.label, master)
                new_action.triggered.connect(item.callback.trigger)
                master.addAction(new_action)
            elif item.type == "-":
                master.addSeparator()
            else:
                logging.getLogger(__name__).warning(
                    state.translater.text(
                        "log.menu.unknown",
                        "Unrecognized item in menu structure: {item}",
                        item=item.type,
                    )
                )
        else:
            logging.getLogger(__name__).warning(
                state.translater.text(
                    "log.menu.unknown",
                    "Unrecognized item in menu structure: {item}",
                    item=item,
                )
            )

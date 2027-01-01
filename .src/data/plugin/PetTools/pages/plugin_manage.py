import json
import logging
import os
import typing
import zipfile

if typing.TYPE_CHECKING:
    from Lib.plugin import *

api.import_to_self("lib", "plugin", globals())
logger = logging.getLogger(__name__)


class PluginManage(QtWidgets.QWidget):
    plugin_table: QtWidgets.QTableWidget
    message_view: QtWidgets.QTextEdit
    action_area: QtWidgets.QFrame
    action_area_layout: QtWidgets.QGridLayout
    load_button: QtWidgets.QPushButton
    unload_button: QtWidgets.QPushButton
    reload_button: QtWidgets.QPushButton
    init_button: QtWidgets.QPushButton
    refresh_button: QtWidgets.QPushButton

    def __init__(self):
        super().__init__()
        self.mainLayout = QtWidgets.QGridLayout(self)

        self.plugin_table = QtWidgets.QTableWidget()
        self.plugin_table.setRowCount(
            len(api.dir_path.pet[1].plugin[1]) + len(api.dir_path.plugin[1])
        )
        self.plugin_table.setColumnCount(3)

        self.plugin_table.verticalHeader().setVisible(False)
        self.plugin_table.setEditTriggers(
            QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.plugin_table.setSelectionBehavior(
            QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.plugin_table.horizontalHeader().setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeMode.Stretch
        )
        self.refresh_func()
        self.mainLayout.addWidget(self.plugin_table, 0, 0, 2, 1)

        self.message_view = QtWidgets.QTextEdit()
        self.message_view.setReadOnly(True)

        def show_message(
            selected: QtCore.QItemSelection, deselected: QtCore.QItemSelection
        ):
            _(selected, deselected)
            if len(self.plugin_table.selectedItems()) > 0:
                selectPath: QtWidgets.QTableWidgetItem = (
                    self.plugin_table.selectedItems()
                )[0].data(QtCore.Qt.ItemDataRole.UserRole)
                try:
                    with zipfile.ZipFile(selectPath).open("config.json") as f:
                        config = Core.PluginConfig(**json.loads(f.read()))
                except (
                    OSError,
                    zipfile.BadZipFile,
                    KeyError,
                    ValueError,
                    UnicodeDecodeError,
                    TypeError,
                ) as error:
                    logger.warning(
                        api.T.gt(
                            "pt.lg.read_fail",
                            path=os.path.basename(selectPath),
                            error=error,
                        )
                    )
                    self.message_view.setText(api.T.gt("pt.msg.broken", error=error))
                    return
                self.message_view.setText(f"""{api.T.gt("pt.msg.path")}: {selectPath}
{api.T.gt("pt.msg.id")}: {config.id}
{api.T.gt("pt.msg.name")}: {api.T.ffi(config.name)}
{api.T.gt("pt.msg.desc")}: {api.T.ffi(config.description)}
{api.T.gt("pt.msg.author")}: {config.author}
{api.T.gt("pt.msg.allow")}: {" ".join(config.allow_load)}
{api.T.gt("pt.msg.ver")}: {" ".join(config.version)}
{api.T.gt("pt.msg.enter")}: {config.enter}""")

        _ = self.plugin_table.selectionChanged
        self.plugin_table.selectionChanged = show_message
        self.mainLayout.addWidget(self.message_view, 0, 1, 1, 1)

        self.action_area = QtWidgets.QFrame()
        self.action_area_layout = QtWidgets.QGridLayout(self.action_area)
        self.action_area_layout.setContentsMargins(0, 0, 0, 0)

        self.load_button = self.build_button("load", api.plugin_manager.load, 0, 0)
        self.unload_button = self.build_button(
            "unload", api.plugin_manager.unload, 0, 1
        )
        self.reload_button = self.build_button(
            "reload", api.plugin_manager.reload, 1, 0
        )
        self.init_button = self.build_button("init", api.plugin_manager.init, 1, 1)

        self.refresh_button = QtWidgets.QPushButton()
        self.refresh_button.setText(api.T.gt("pt.btn.ref"))
        self.refresh_button.clicked.connect(self.refresh_func)
        self.action_area_layout.addWidget(self.refresh_button, 2, 0)

        self.mainLayout.addWidget(self.action_area, 1, 1, 1, 1)

    def build_button(
        self, key: str, func: typing.Callable[[str], bool], row: int, column: int
    ) -> QtWidgets.QPushButton:
        button = QtWidgets.QPushButton()
        button.setText(api.T.gt(f"pt.btn.{key}"))
        button.clicked.connect(lambda: self.action_func(func))
        self.action_area_layout.addWidget(button, row, column)
        return button

    def action_func(self, func: typing.Callable[[str], bool]):
        paths = []
        for item in self.plugin_table.selectedItems():
            if item.data(QtCore.Qt.ItemDataRole.UserRole):
                paths.append(item.data(QtCore.Qt.ItemDataRole.UserRole))
        logger.debug(
            api.T.gt("pt.lg.act_begin", action=func.__name__, count=len(paths))
        )
        for path in paths:
            try:
                with zipfile.ZipFile(path).open("config.json") as f:
                    config = Core.PluginConfig(**json.loads(f.read()))
            except (
                OSError,
                zipfile.BadZipFile,
                KeyError,
                ValueError,
                UnicodeDecodeError,
                TypeError,
            ) as error:
                logger.warning(
                    api.T.gt(
                        "pt.lg.read_fail",
                        path=os.path.basename(path),
                        error=error,
                    )
                )
                continue
            try:
                result = func(config.id)
            except Exception as error:
                logger.exception(
                    api.T.gt(
                        "pt.lg.act_exc",
                        action=func.__name__,
                        id=config.id,
                        error=error,
                    )
                )
                continue
            if not result:
                logger.warning(
                    api.T.gt(
                        "pt.lg.act_fail",
                        action=func.__name__,
                        id=config.id,
                    )
                )
        self.refresh_func()

    def refresh_func(self):
        select_items = self.plugin_table.selectedIndexes()
        self.plugin_table.clear()
        self.plugin_table.setHorizontalHeaderLabels(
            [
                api.T.gt("pt.tbl.id"),
                api.T.gt("pt.tbl.name"),
                api.T.gt("pt.tbl.state"),
            ]
        )
        index = 0
        for plugin_dir in (api.dir_path.pet[1].plugin[1], api.dir_path.plugin[1]):
            for path in plugin_dir:
                try:
                    with zipfile.ZipFile(path).open("config.json") as f:
                        config = Core.PluginConfig(**json.loads(f.read()))
                except (
                    OSError,
                    zipfile.BadZipFile,
                    KeyError,
                    ValueError,
                    UnicodeDecodeError,
                    TypeError,
                ) as error:
                    logger.warning(
                        api.T.gt(
                            "pt.lg.read_fail",
                            path=os.path.basename(path),
                            error=error,
                        )
                    )
                    continue
                id_item = QtWidgets.QTableWidgetItem()
                id_item.setText(config.id)
                name_item = QtWidgets.QTableWidgetItem()
                name_item.setText(api.T.ffi(config.name))
                state_item = QtWidgets.QTableWidgetItem()
                state_item.setText(
                    api.T.gt("pt.st.run")
                    if config.id in api.plugin_manager.plugins
                    and api.plugin_manager.plugins[config.id][0] is not None
                    else (
                        api.T.gt("pt.st.loaded")
                        if config.id in api.plugin_manager.plugins
                        else api.T.gt("pt.st.idle")
                    )
                )
                id_item.setData(QtCore.Qt.ItemDataRole.UserRole, path)
                color = QtGui.QColor(
                    "#a8ffa8"
                    if (
                        config.id in api.plugin_manager.plugins
                        and api.plugin_manager.plugins[config.id][0] is not None
                    )
                    else (
                        "#ffe5ac"
                        if config.id in api.plugin_manager.plugins
                        else "#C0C0C0"
                    )
                )
                id_item.setBackground(color)
                name_item.setBackground(color)
                state_item.setBackground(color)
                self.plugin_table.setItem(index, 0, id_item)
                self.plugin_table.setItem(index, 1, name_item)
                self.plugin_table.setItem(index, 2, state_item)
                logger.debug(
                    api.T.gt(
                        "pt.lg.read_p",
                        id=config.id,
                        state=state_item.text(),
                        path=os.path.basename(path),
                    )
                )
                index += 1
        model = self.plugin_table.selectionModel()
        model.clearSelection()
        flags = QtCore.QItemSelectionModel.SelectionFlag.Select
        for item in select_items:
            model.select(item, flags)
        logger.debug(api.T.gt("pt.lg.ref_done", count=index))

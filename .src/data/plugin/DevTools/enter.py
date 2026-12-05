import dataclasses
import json
import os
import sys
import zipfile

from .plugin import *

translator = api.translater()


def text(key: str, fallback: str) -> str:
    return translator.exec(key, fallback) if translator is not None else fallback


def engine_state():
    holder = sys.modules.get("desktoppet.common.state")
    return getattr(holder, "state", None) if holder is not None else None


def pet_config():
    current = engine_state()
    if current is not None and getattr(current, "pet_config", None) is not None:
        return current.pet_config
    for owner in (getattr(api, "v", None), api.main_window, sys.modules.get("__main__")):
        config = getattr(owner, "pet_config", None)
        if config is not None:
            return config
    return None


def plugin_zips():
    current = engine_state()
    if current is not None and getattr(current, "dir_path", None) is not None:
        return list(current.dir_path.plugin)
    root = os.path.join("data", "plugin")
    if not os.path.isdir(root):
        return []
    return [
        os.path.join(root, name) for name in os.listdir(root) if name.endswith(".zip")
    ]


class Item(Core.PluginMenuItemTemplate):
    def __init__(self, callback=None):
        super().__init__()
        self.callback = callback

    def trigger(self):
        if callable(self.callback):
            self.callback()


class Panel(QtWidgets.QWidget):
    def __init__(self, owner):
        super().__init__(api.main_window)
        self.owner = owner
        self.ids = []
        self.setWindowFlags(QtCore.Qt.Tool)
        self.setWindowTitle(text("devtools.menu", "DevTools"))
        self.resize(720, 440)
        self.table = QtWidgets.QTableWidget(self)
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(
            [
                text("devtools.table.id", "Id"),
                text("devtools.table.name", "Name"),
                text("devtools.table.loaded", "Loaded"),
            ]
        )
        self.table.setSelectionBehavior(
            QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QtWidgets.QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.table.cellDoubleClicked.connect(self.show_config)
        self.detail = QtWidgets.QPlainTextEdit(self)
        self.detail.setReadOnly(True)
        self.load_button = QtWidgets.QPushButton(
            text("devtools.button.load", "Load"), self
        )
        self.unload_button = QtWidgets.QPushButton(
            text("devtools.button.unload", "Unload"), self
        )
        self.reload_button = QtWidgets.QPushButton(
            text("devtools.button.reload", "Reload"), self
        )
        self.refresh_button = QtWidgets.QPushButton(
            text("devtools.button.refresh", "Refresh"), self
        )
        self.all_box = QtWidgets.QCheckBox(
            text("devtools.option.all", "All plugins"), self
        )
        self.editor = QtWidgets.QPlainTextEdit(self)
        self.editor.setReadOnly(True)
        top = QtWidgets.QHBoxLayout()
        top.addWidget(self.table, 3)
        top.addWidget(self.detail, 2)
        row = QtWidgets.QHBoxLayout()
        row.addWidget(self.load_button)
        row.addWidget(self.unload_button)
        row.addWidget(self.reload_button)
        row.addWidget(self.refresh_button)
        row.addWidget(self.all_box)
        layout = QtWidgets.QVBoxLayout()
        layout.addLayout(top)
        layout.addLayout(row)
        layout.addWidget(self.editor, 1)
        self.setLayout(layout)
        self.load_button.clicked.connect(
            lambda: self.owner.request("load", self.target())
        )
        self.unload_button.clicked.connect(
            lambda: self.owner.request("unload", self.target())
        )
        self.reload_button.clicked.connect(
            lambda: self.owner.request("reload", self.target())
        )
        self.refresh_button.clicked.connect(self.refresh)
        self.refresh()

    def selected(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self.ids):
            return None
        return self.ids[row]

    def target(self):
        if self.all_box.isChecked():
            return "all"
        return self.selected()

    def refresh(self):
        chosen = self.selected()
        self.ids = self.owner.candidates()
        yes = text("devtools.table.yes", "yes")
        self.table.setRowCount(len(self.ids))
        for row, pid in enumerate(self.ids):
            cells = [pid, self.owner.name(pid), yes if self.owner.loaded(pid) else ""]
            for column, cell in enumerate(cells):
                self.table.setItem(row, column, QtWidgets.QTableWidgetItem(cell))
        if chosen in self.ids:
            self.table.selectRow(self.ids.index(chosen))

    def show_config(self, row, column):
        if row < 0 or row >= len(self.ids):
            return
        pid = self.ids[row]
        data = self.owner.config_data(pid)
        if data is None:
            self.detail.setPlainText(
                f"{pid}: {text('devtools.config.missing', 'config not found')}"
            )
            return
        self.detail.setPlainText(json.dumps(data, indent=2, ensure_ascii=False))

    def write(self, line: str):
        self.editor.appendPlainText(line)

    def closeEvent(self, event):
        self.owner.window = None
        super().closeEvent(event)


class DevTools:
    def __init__(self):
        self.window = None

    def manager(self) -> Core.PluginManager:
        return api.main_window.plugin_manager

    def zip_configs(self):
        found = {}
        for path in plugin_zips():
            try:
                with zipfile.ZipFile(path) as archive:
                    config = json.load(archive.open("config.json"))
                found[config["id"]] = config
            except Exception:
                continue
        return found

    def candidates(self):
        ids = list(self.manager().plugins)
        for pid in self.zip_configs():
            if pid not in ids:
                ids.append(pid)
        return ids

    def loaded(self, pid: str) -> bool:
        plugin = self.manager().get_plugin(pid)
        return plugin is not None and plugin[0] is not None

    def name(self, pid: str) -> str:
        plugin = self.manager().get_plugin(pid)
        if plugin is not None:
            return plugin[1].config.name.get("en-us", pid)
        config = self.zip_configs().get(pid, {})
        return config.get("name", {}).get("en-us", pid)

    def config_data(self, pid: str):
        plugin = self.manager().get_plugin(pid)
        if plugin is not None:
            return dataclasses.asdict(plugin[1].config)
        return self.zip_configs().get(pid)

    def load_plugin(self, pid: str) -> str:
        manager = self.manager()
        if self.loaded(pid):
            return f"{pid}: already loaded"
        try:
            accepted = manager.load(pid)
        except Exception as error:
            return f"{pid}: load error, {error}"
        if not accepted:
            return f"{pid}: load refused"
        manager.init(pid)
        config = pet_config()
        if config is not None and pid not in config.load_plugin:
            config.load_plugin.append(pid)
        return f"{pid}: loaded"

    def unload_plugin(self, pid: str) -> str:
        manager = self.manager()
        config = pet_config()
        if config is not None:
            while pid in config.load_plugin:
                config.load_plugin.remove(pid)
        if manager.get_plugin(pid) is None:
            return f"{pid}: not loaded"
        manager.unload(pid)
        return f"{pid}: unloaded"

    def reload_plugin(self, pid: str) -> str:
        manager = self.manager()
        if manager.get_plugin(pid) is None:
            return self.load_plugin(pid)
        try:
            accepted = manager.reload(pid)
        except Exception as error:
            accepted = False
            self.write(f"{pid}: reload error, {error}")
        if not accepted:
            config = pet_config()
            if config is not None:
                while pid in config.load_plugin:
                    config.load_plugin.remove(pid)
            return f"{pid}: reload failed, dropped from load_plugin"
        return f"{pid}: reloaded"

    def request(self, action: str, pid):
        if pid is None:
            self.write("nothing selected")
            return
        if pid == "all":
            targets = [item for item in self.candidates() if item != api.plugin_id]
        elif pid == api.plugin_id:
            self.write(f"{pid}: refusing to operate on self")
            return
        else:
            targets = [pid]
        operation = {
            "load": self.load_plugin,
            "unload": self.unload_plugin,
            "reload": self.reload_plugin,
        }[action]
        for target in targets:
            self.write(operation(target))
        if self.window is not None:
            self.window.refresh()

    def write(self, line: str):
        if self.window is not None:
            self.window.write(line)

    def open_panel(self):
        if self.window is None:
            self.window = Panel(self)
        self.window.refresh()
        self.window.show()
        self.window.raise_()

    def close(self):
        if self.window is not None:
            window = self.window
            self.window = None
            window.close()


devtools = DevTools()


def destroy():
    devtools.close()


api.menu_structure = [
    api.classes.ElementItem(
        "#", text("devtools.menu", "DevTools"), Item(devtools.open_panel)
    ),
]
import dataclasses
import json
import os
import sys
import zipfile

from .plugin import *

translator = api.translater()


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
        self.setWindowTitle(translator.exec("devtools.menu", "DevTools"))
        self.resize(720, 440)
        self.table = QtWidgets.QTableWidget(self)
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(
            [
                translator.exec("devtools.table.id", "Id"),
                translator.exec("devtools.table.name", "Name"),
                translator.exec("devtools.table.loaded", "Loaded"),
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
            translator.exec("devtools.button.load", "Load"), self
        )
        self.unload_button = QtWidgets.QPushButton(
            translator.exec("devtools.button.unload", "Unload"), self
        )
        self.reload_button = QtWidgets.QPushButton(
            translator.exec("devtools.button.reload", "Reload"), self
        )
        self.refresh_button = QtWidgets.QPushButton(
            translator.exec("devtools.button.refresh", "Refresh"), self
        )
        self.all_box = QtWidgets.QCheckBox(
            translator.exec("devtools.option.all", "All plugins"), self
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
        self.table.setRowCount(len(self.ids))
        for row, pid in enumerate(self.ids):
            cells = [pid, self.owner.name(pid), "yes" if self.owner.loaded(pid) else ""]
            for column, text in enumerate(cells):
                self.table.setItem(row, column, QtWidgets.QTableWidgetItem(text))
        if chosen in self.ids:
            self.table.selectRow(self.ids.index(chosen))

    def show_config(self, row, column):
        if row < 0 or row >= len(self.ids):
            return
        pid = self.ids[row]
        data = self.owner.config_data(pid)
        if data is None:
            self.detail.setPlainText(
                f"{pid}: {translator.exec('devtools.config.missing', 'config not found')}"
            )
            return
        self.detail.setPlainText(json.dumps(data, indent=2, ensure_ascii=False))

    def write(self, text):
        self.editor.appendPlainText(text)

    def closeEvent(self, event):
        self.owner.window = None
        super().closeEvent(event)


class DevTools:
    def __init__(self):
        self.window = None

    def manager(self):
        return api.main_window.plugin_manager

    def zip_configs(self):
        found = {}
        roots = [os.path.join("data", "plugin")]
        pets = os.path.join("data", "pets")
        if os.path.isdir(pets):
            for name in os.listdir(pets):
                roots.append(os.path.join(pets, name, "plugin"))
        for root in roots:
            if not os.path.isdir(root):
                continue
            for name in os.listdir(root):
                if not name.endswith(".zip"):
                    continue
                try:
                    with zipfile.ZipFile(os.path.join(root, name)) as archive:
                        config = json.load(archive.open("config.json"))
                    found[config["id"]] = config
                except Exception:
                    continue
        return found

    def candidates(self):
        ids = [data.id for data in self.manager().plugin_data]
        for pid in self.zip_configs():
            if pid not in ids:
                ids.append(pid)
        return ids

    def loaded(self, pid):
        return self.manager().get_plugin_data(pid) is not None

    def name(self, pid):
        data = self.manager().get_plugin_data(pid)
        if data is not None:
            return data.config.name.get("en-us", pid)
        config = self.zip_configs().get(pid, {})
        return config.get("name", {}).get("en-us", pid)

    def config_data(self, pid):
        data = self.manager().get_plugin_data(pid)
        if data is not None:
            return dataclasses.asdict(data.config)
        return self.zip_configs().get(pid)

    def load_plugin(self, pid):
        manager = self.manager()
        if manager.get_plugin_data(pid) is not None:
            return f"{pid}: already loaded"
        if not manager.load(pid):
            return f"{pid}: zip not found"
        manager.init(pid)
        loads = api.main_window.v.pet_config.load_plugin
        if pid not in loads:
            loads.append(pid)
        return f"{pid}: loaded"

    def unload_plugin(self, pid):
        manager = self.manager()
        loads = api.main_window.v.pet_config.load_plugin
        while pid in loads:
            loads.remove(pid)
        if manager.get_plugin_data(pid) is None:
            return f"{pid}: not loaded"
        manager.unload(pid)
        manager.plugins.pop(pid, None)
        for name in list(sys.modules):
            if name == f"plugin_{pid}" or name.startswith(f"plugin_{pid}."):
                del sys.modules[name]
        return f"{pid}: unloaded"

    def reload_plugin(self, pid):
        manager = self.manager()
        if manager.get_plugin_data(pid) is None:
            return self.load_plugin(pid)
        manager.reload(pid)
        if manager.get_plugin_data(pid) is None:
            loads = api.main_window.v.pet_config.load_plugin
            while pid in loads:
                loads.remove(pid)
            return f"{pid}: reload failed, dropped from load_plugin"
        manager.init(pid)
        return f"{pid}: reloaded"

    def request(self, action, pid):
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

    def write(self, text):
        if self.window is not None:
            self.window.write(text)

    def open_panel(self):
        if self.window is None:
            self.window = Panel(self)
        self.window.refresh()
        self.window.show()
        self.window.raise_()


devtools = DevTools()

api.menu_structure = [
    api.classes.ElementItem(
        "#", translator.exec("devtools.menu", "DevTools"), Item(devtools.open_panel)
    ),
]

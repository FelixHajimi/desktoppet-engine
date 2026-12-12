import json
import logging
import os
import typing
import zipfile

if typing.TYPE_CHECKING:
    from ..Lib.plugin import *

logger = logging.getLogger(__name__)

if not api.import_from("lib", "plugin", globals()):
    logger.error(
        api.translater.gt(
            "pet_tools.log.lib_missing",
            "Can not import the library from Lib, Pet Tools is unavailable",
        )
    )
    raise RuntimeError(
        api.translater.gt(
            "pet_tools.log.lib_missing",
            "Can not import the library from Lib, Pet Tools is unavailable",
        )
    )


class PluginManage(QtWidgets.QWidget):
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
            selected: QtCore.QItemSelection,
            deselected: QtCore.QItemSelection,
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
                        api.translater.gt(
                            "pet_tools.log.read_failed",
                            "Can not read config.json from {path}: {error}",
                            path=os.path.basename(selectPath),
                            error=error,
                        )
                    )
                    self.message_view.setText(
                        api.translater.gt(
                            "pet_tools.message.broken",
                            "Can not read this plugin: {error}",
                            error=error,
                        )
                    )
                    return
                self.message_view.setText(f"""{api.translater.gt("pet_tools.message.path", "Path")}: {selectPath}
{api.translater.gt("pet_tools.message.id", "Id")}: {config.id}
{api.translater.gt("pet_tools.message.name", "Name")}: {api.translater.ffi(config.name)}
{api.translater.gt("pet_tools.message.description", "Description")}: {api.translater.ffi(config.description)}
{api.translater.gt("pet_tools.message.author", "Author")}: {config.author}
{api.translater.gt("pet_tools.message.allow_load", "Allow Load")}: {" ".join(config.allow_load)}
{api.translater.gt("pet_tools.message.version", "Version")}: {" ".join(config.version)}
{api.translater.gt("pet_tools.message.enter", "Enter")}: {config.enter}""")

        _ = self.plugin_table.selectionChanged
        self.plugin_table.selectionChanged = show_message
        self.mainLayout.addWidget(self.message_view, 0, 1, 1, 1)

        self.action_area = QtWidgets.QFrame()
        self.action_area_layout = QtWidgets.QGridLayout(self.action_area)
        self.action_area_layout.setContentsMargins(0, 0, 0, 0)

        self.load_button = self.build_button(
            "button.load", "Load", api.plugin_manager.load, 0, 0
        )
        self.unload_button = self.build_button(
            "button.unload", "Unload", api.plugin_manager.unload, 0, 1
        )
        self.reload_button = self.build_button(
            "button.reload", "Reload", api.plugin_manager.reload, 1, 0
        )
        self.init_button = self.build_button(
            "button.init", "Init", api.plugin_manager.init, 1, 1
        )

        self.refresh_button = QtWidgets.QPushButton()
        self.refresh_button.setText(
            api.translater.gt("pet_tools.button.refresh", "Refresh")
        )
        self.refresh_button.clicked.connect(self.refresh_func)
        self.action_area_layout.addWidget(self.refresh_button, 2, 0)

        self.mainLayout.addWidget(self.action_area, 1, 1, 1, 1)

    def build_button(
        self,
        key: str,
        fallback: str,
        func: typing.Callable,
        row: int,
        column: int,
    ) -> QtWidgets.QPushButton:
        button = QtWidgets.QPushButton()
        button.setText(api.translater.gt(f"pet_tools.{key}", fallback))
        button.clicked.connect(lambda: self.action_func(func))
        self.action_area_layout.addWidget(button, row, column)
        return button

    def action_func(self, func: typing.Callable):
        paths = []
        for item in self.plugin_table.selectedItems():
            if item.data(QtCore.Qt.ItemDataRole.UserRole):
                paths.append(item.data(QtCore.Qt.ItemDataRole.UserRole))
        logger.debug(
            api.translater.gt(
                "pet_tools.log.action_begin",
                "Action {action} on {count} selected plugins",
                action=func.__name__,
                count=len(paths),
            )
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
                    api.translater.gt(
                        "pet_tools.log.read_failed",
                        "Can not read config.json from {path}: {error}",
                        path=os.path.basename(path),
                        error=error,
                    )
                )
                continue
            try:
                result = func(config.id)
            except Exception:
                logger.exception(
                    api.translater.gt(
                        "pet_tools.log.action_exception",
                        "{action} on plugin {id} raised",
                        action=func.__name__,
                        id=config.id,
                    )
                )
                continue
            if not result:
                logger.warning(
                    api.translater.gt(
                        "pet_tools.log.action_failed",
                        "{action} on plugin {id} returned False",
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
                api.translater.gt("pet_tools.table.id", "Id"),
                api.translater.gt("pet_tools.table.name", "Name"),
                api.translater.gt("pet_tools.table.state", "State"),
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
                        api.translater.gt(
                            "pet_tools.log.read_failed",
                            "Can not read config.json from {path}: {error}",
                            path=os.path.basename(path),
                            error=error,
                        )
                    )
                    continue
                id_item = QtWidgets.QTableWidgetItem()
                id_item.setText(config.id)
                name_item = QtWidgets.QTableWidgetItem()
                name_item.setText(api.translater.ffi(config.name))
                state_item = QtWidgets.QTableWidgetItem()
                state_item.setText(
                    api.translater.gt("pet_tools.state.running", "Running")
                    if config.id in api.plugin_manager.plugins
                    and api.plugin_manager.plugins[config.id][0] is not None
                    else (
                        api.translater.gt("pet_tools.state.loaded", "Loaded")
                        if config.id in api.plugin_manager.plugins
                        else api.translater.gt("pet_tools.state.idle", "Idle")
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
                    api.translater.gt(
                        "pet_tools.log.read_plugin",
                        "Plugin row {id}, state {state}, path {path}",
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
        logger.debug(
            api.translater.gt(
                "pet_tools.log.refresh_done",
                "Plugin table refreshed with {count} rows",
                count=index,
            )
        )


class SettingPage(QtWidgets.QWidget):
    class EnginePage(QtWidgets.QWidget):
        def __init__(self):
            super().__init__()
            self.main_layout = QtWidgets.QVBoxLayout(self)
            self.form_layout = QtWidgets.QFormLayout()
            self.main_layout.addLayout(self.form_layout)
            self.main_layout.addStretch()
            self.page_structure = {
                "load_pet": {
                    "_type": "item",
                    "_valueType": "lineedit",
                    "_id": "load_pet",
                    "_label": {"zh-cn": "加载宠物", "en-us": "Load Pet"},
                    "_placeholder": {"zh-cn": "宠物 id", "en-us": "Pet id"},
                    "_default": {
                        "zh-cn": api.setting.load_pet,
                        "en-us": api.setting.load_pet,
                    },
                },
                "language": {
                    "_type": "item",
                    "_valueType": "language",
                    "_id": "language",
                    "_label": {"zh-cn": "语言", "en-us": "Language"},
                    "_valueList": ["zh-cn", "en-us"],
                    "_default": api.setting.language,
                },
            }
            SettingPage.create_settings(
                self, self.form_layout, self.page_structure, api.translater.language
            )

        def collect_data(self):
            load_pet = self.findChild(QtWidgets.QLineEdit, "load_pet")
            language = self.findChild(QtWidgets.QComboBox, "language")
            return {
                "load_pet": load_pet.text(),
                "language": language.currentText(),
            }

    class PetPage(QtWidgets.QWidget):
        def __init__(self):
            super().__init__()
            config = api.pet_config
            self.main_layout = QtWidgets.QVBoxLayout(self)
            self.form_layout = QtWidgets.QFormLayout()
            self.main_layout.addLayout(self.form_layout)
            self.main_layout.addStretch()
            self.page_structure = {
                "id": {
                    "_type": "item",
                    "_valueType": "lineedit",
                    "_id": "id",
                    "_label": {"zh-cn": "id", "en-us": "id"},
                    "_placeholder": {"zh-cn": "宠物 id", "en-us": "Pet id"},
                    "_default": {"zh-cn": config.id, "en-us": config.id},
                },
                "name": {
                    "_type": "item",
                    "_valueType": "lineedit",
                    "_id": "name",
                    "_label": {"zh-cn": "名称", "en-us": "Name"},
                    "_placeholder": {"zh-cn": "宠物名称", "en-us": "Pet name"},
                    "_default": {
                        "zh-cn": config.name,
                        "en-us": config.name,
                    },
                },
                "description": {
                    "_type": "item",
                    "_valueType": "lineedit",
                    "_id": "description",
                    "_label": {"zh-cn": "描述", "en-us": "Description"},
                    "_placeholder": {"zh-cn": "宠物描述", "en-us": "Pet description"},
                    "_default": {
                        "zh-cn": config.description.get("zh-cn", ""),
                        "en-us": config.description.get("en-us", ""),
                    },
                },
                "author": {
                    "_type": "item",
                    "_valueType": "lineedit",
                    "_id": "author",
                    "_label": {"zh-cn": "作者", "en-us": "Author"},
                    "_placeholder": {"zh-cn": "作者", "en-us": "Author"},
                    "_default": {"zh-cn": config.author, "en-us": config.author},
                },
                "icon": {
                    "_type": "item",
                    "_valueType": "lineedit",
                    "_id": "icon",
                    "_label": {"zh-cn": "图标", "en-us": "Icon"},
                    "_placeholder": {"zh-cn": "图标路径", "en-us": "Icon path"},
                    "_default": {"zh-cn": config.icon, "en-us": config.icon},
                },
                "version": {
                    "_type": "item",
                    "_valueType": "lineedit",
                    "_id": "version",
                    "_label": {"zh-cn": "支持版本", "en-us": "Version"},
                    "_placeholder": {"zh-cn": "空格分隔", "en-us": "Space separated"},
                    "_default": {
                        "zh-cn": " ".join(config.version),
                        "en-us": " ".join(config.version),
                    },
                },
                "pet_size": {
                    "_type": "group",
                    "_label": {"zh-cn": "桌宠大小", "en-us": "Pet Size"},
                    "width": {
                        "_type": "item",
                        "_valueType": "spinbox",
                        "_id": "pet_size.width",
                        "_label": {"zh-cn": "宽", "en-us": "Width"},
                        "_min": 1,
                        "_max": 4096,
                        "_default": config.pet_size[0],
                        "_prefix": {"zh-cn": "", "en-us": ""},
                        "_suffix": {"zh-cn": " px", "en-us": " px"},
                    },
                    "height": {
                        "_type": "item",
                        "_valueType": "spinbox",
                        "_id": "pet_size.height",
                        "_label": {"zh-cn": "高", "en-us": "Height"},
                        "_min": 1,
                        "_max": 4096,
                        "_default": config.pet_size[1],
                        "_prefix": {"zh-cn": "", "en-us": ""},
                        "_suffix": {"zh-cn": " px", "en-us": " px"},
                    },
                },
                "load_plugin": {
                    "_type": "item",
                    "_valueType": "lineedit",
                    "_id": "load_plugin",
                    "_label": {"zh-cn": "加载插件", "en-us": "Load Plugin"},
                    "_placeholder": {
                        "zh-cn": "空格分隔的插件 id",
                        "en-us": "Space separated plugin ids",
                    },
                    "_default": {
                        "zh-cn": " ".join(config.load_plugin),
                        "en-us": " ".join(config.load_plugin),
                    },
                },
                "acceleration": {
                    "_type": "item",
                    "_valueType": "lineedit",
                    "_id": "acceleration",
                    "_label": {"zh-cn": "加速度", "en-us": "Acceleration"},
                    "_placeholder": {"zh-cn": "逗号分隔", "en-us": "Comma separated"},
                    "_default": {
                        "zh-cn": ", ".join(str(v) for v in config.acceleration),
                        "en-us": ", ".join(str(v) for v in config.acceleration),
                    },
                },
                "elasticity": {
                    "_type": "group",
                    "_label": {"zh-cn": "弹性", "en-us": "Elasticity"},
                    "left": {
                        "_type": "item",
                        "_valueType": "spinbox",
                        "_id": "elasticity.left",
                        "_label": {"zh-cn": "左", "en-us": "Left"},
                        "_min": 0,
                        "_max": 9999,
                        "_default": config.elasticity.get("left", 0),
                        "_prefix": {"zh-cn": "", "en-us": ""},
                        "_suffix": {"zh-cn": " %", "en-us": " %"},
                    },
                    "right": {
                        "_type": "item",
                        "_valueType": "spinbox",
                        "_id": "elasticity.right",
                        "_label": {"zh-cn": "右", "en-us": "Right"},
                        "_min": 0,
                        "_max": 9999,
                        "_default": config.elasticity.get("right", 0),
                        "_prefix": {"zh-cn": "", "en-us": ""},
                        "_suffix": {"zh-cn": " %", "en-us": " %"},
                    },
                    "top": {
                        "_type": "item",
                        "_valueType": "spinbox",
                        "_id": "elasticity.top",
                        "_label": {"zh-cn": "上", "en-us": "Top"},
                        "_min": 0,
                        "_max": 9999,
                        "_default": config.elasticity.get("top", 0),
                        "_prefix": {"zh-cn": "", "en-us": ""},
                        "_suffix": {"zh-cn": " %", "en-us": " %"},
                    },
                    "bottom": {
                        "_type": "item",
                        "_valueType": "spinbox",
                        "_id": "elasticity.bottom",
                        "_label": {"zh-cn": "下", "en-us": "Bottom"},
                        "_min": 0,
                        "_max": 9999,
                        "_default": config.elasticity.get("bottom", 0),
                        "_prefix": {"zh-cn": "", "en-us": ""},
                        "_suffix": {"zh-cn": " %", "en-us": " %"},
                    },
                },
                "friction": {
                    "_type": "group",
                    "_label": {"zh-cn": "摩擦力", "en-us": "Friction"},
                    "left": {
                        "_type": "item",
                        "_valueType": "spinbox",
                        "_id": "friction.left",
                        "_label": {"zh-cn": "左", "en-us": "Left"},
                        "_min": 0,
                        "_max": 9999,
                        "_default": config.friction.get("left", 0),
                        "_prefix": {"zh-cn": "", "en-us": ""},
                        "_suffix": {"zh-cn": " px", "en-us": " px"},
                    },
                    "right": {
                        "_type": "item",
                        "_valueType": "spinbox",
                        "_id": "friction.right",
                        "_label": {"zh-cn": "右", "en-us": "Right"},
                        "_min": 0,
                        "_max": 9999,
                        "_default": config.friction.get("right", 0),
                        "_prefix": {"zh-cn": "", "en-us": ""},
                        "_suffix": {"zh-cn": " px", "en-us": " px"},
                    },
                    "top": {
                        "_type": "item",
                        "_valueType": "spinbox",
                        "_id": "friction.top",
                        "_label": {"zh-cn": "上", "en-us": "Top"},
                        "_min": 0,
                        "_max": 9999,
                        "_default": config.friction.get("top", 0),
                        "_prefix": {"zh-cn": "", "en-us": ""},
                        "_suffix": {"zh-cn": " px", "en-us": " px"},
                    },
                    "bottom": {
                        "_type": "item",
                        "_valueType": "spinbox",
                        "_id": "friction.bottom",
                        "_label": {"zh-cn": "下", "en-us": "Bottom"},
                        "_min": 0,
                        "_max": 9999,
                        "_default": config.friction.get("bottom", 0),
                        "_prefix": {"zh-cn": "", "en-us": ""},
                        "_suffix": {"zh-cn": " px", "en-us": " px"},
                    },
                },
            }
            SettingPage.create_settings(
                self, self.form_layout, self.page_structure, api.translater.language
            )

        def collect_data(self):
            text = {}
            for key in ("id", "name", "description", "author", "icon"):
                text[key] = self.findChild(QtWidgets.QLineEdit, key).text()
            version = self.findChild(QtWidgets.QLineEdit, "version").text()
            load_plugin = self.findChild(QtWidgets.QLineEdit, "load_plugin").text()
            acceleration = self.findChild(QtWidgets.QLineEdit, "acceleration").text()
            description = dict(api.pet_config.description)
            description[api.translater.language] = text["description"]
            return {
                "id": text["id"],
                "name": text["name"],
                "description": description,
                "author": text["author"],
                "icon": text["icon"],
                "version": version.split(),
                "pet_size": [
                    self.findChild(QtWidgets.QSpinBox, "pet_size.width").value(),
                    self.findChild(QtWidgets.QSpinBox, "pet_size.height").value(),
                ],
                "load_plugin": load_plugin.split(),
                "acceleration": [
                    float(item) if "." in item else int(item)
                    for item in acceleration.replace(",", " ").split()
                ],
                "elasticity": {
                    side: self.findChild(
                        QtWidgets.QSpinBox, f"elasticity.{side}"
                    ).value()
                    for side in ("left", "right", "top", "bottom")
                },
                "friction": {
                    side: self.findChild(QtWidgets.QSpinBox, f"friction.{side}").value()
                    for side in ("left", "right", "top", "bottom")
                },
            }

    def __init__(self):
        super().__init__()
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.tab = QtWidgets.QTabWidget()
        self.main_layout.addWidget(self.tab)

        self.engine_page = self.EnginePage()
        self.tab.addTab(
            self.wrap_scroll(self.engine_page),
            api.translater.gt("setting.page.engine", "Engine"),
        )
        self.pet_page = self.PetPage()
        self.tab.addTab(
            self.wrap_scroll(self.pet_page),
            api.translater.gt("setting.page.pet", "Pet"),
        )
        logger.debug(
            api.translater.gt(
                "pet_tools.log.setting_built",
                "Setting page built with {count} tabs",
                count=self.tab.count(),
            )
        )

        self.button_area = QtWidgets.QWidget()
        self.button_layout = QtWidgets.QHBoxLayout(self.button_area)
        self.button_layout.addStretch()

        self.save_button = QtWidgets.QPushButton()
        self.save_button.setText(api.translater.gt("pet_tools.button.save", "Save"))

        def save_func():
            try:
                setting_config = self.engine_page.collect_data()
                with open(api.dir_path.setting, "w", encoding="utf-8") as f:
                    json.dump(setting_config, f, ensure_ascii=False)
                pet_config = self.pet_page.collect_data()
                with open(api.dir_path.pet[1].config, "w", encoding="utf-8") as f:
                    json.dump(pet_config, f, ensure_ascii=False, indent=4)
            except Exception:
                logger.exception(
                    api.translater.gt(
                        "pet_tools.log.setting_save_failed",
                        "Save setting failed",
                    )
                )
                return
            logger.info(
                api.translater.gt(
                    "pet_tools.log.setting_saved",
                    "Setting saved to {setting}, pet config saved to {pet}",
                    setting=api.dir_path.setting,
                    pet=api.dir_path.pet[1].config,
                )
            )

        self.save_button.clicked.connect(save_func)
        self.button_layout.addWidget(self.save_button)

        self.restart_button = QtWidgets.QPushButton()
        self.restart_button.setText(
            api.translater.gt("pet_tools.button.restart", "Restart")
        )
        self.restart_button.clicked.connect(api.restart)
        self.button_layout.addWidget(self.restart_button)

        self.main_layout.addWidget(self.button_area)

    def wrap_scroll(self, page: QtWidgets.QWidget) -> QtWidgets.QScrollArea:
        scroll_area = QtWidgets.QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(page)
        return scroll_area

    def create_settings(
        self,
        layout: QtWidgets.QFormLayout,
        data: typing.Dict[str, typing.Any],
        language: str,
    ):
        for key, item in data.items():
            if key.startswith("_"):
                continue
            if item["_type"] == "item":
                new_item_layout = QtWidgets.QHBoxLayout()
                new_item = QtWidgets.QWidget()
                new_item.setLayout(new_item_layout)
                if item["_valueType"] == "language":
                    new_widget = QtWidgets.QComboBox()
                    new_widget.setObjectName(item["_id"])
                    new_widget.addItems(item["_valueList"])
                    new_widget.setCurrentText(item["_default"])
                    new_item_layout.addWidget(new_widget)
                elif item["_valueType"] == "combobox":
                    new_widget = QtWidgets.QComboBox()
                    new_widget.setObjectName(item["_id"])
                    new_widget.addItems(item["_valueList"][language])
                    new_widget.setCurrentText(item["_default"][language])
                    new_item_layout.addWidget(new_widget)
                elif item["_valueType"] == "checkbox":
                    new_widget = QtWidgets.QCheckBox()
                    new_widget.setObjectName(item["_id"])
                    new_widget.setChecked(item["_default"][language])
                    new_item_layout.addWidget(new_widget)
                elif item["_valueType"] == "slider":
                    new_widget = QtWidgets.QSlider()
                    new_widget.setObjectName(item["_id"])
                    new_widget.setOrientation(QtCore.Qt.Orientation.Horizontal)
                    new_widget.setMinimum(item["_min"])
                    new_widget.setMaximum(item["_max"])
                    new_widget.setValue(item["_default"])
                    new_item_layout.addWidget(new_widget)
                    new_sub_widget = QtWidgets.QLabel()
                    new_sub_widget.setText(
                        item["_prefix"][language]
                        + str(new_widget.value())
                        + item["_suffix"][language]
                        + f"({item['_min']}-{item['_max']})"
                    )
                    new_widget.valueChanged.connect(
                        lambda _, item=item, new_widget=new_widget, newWidgetLabel=new_sub_widget: (
                            newWidgetLabel.setText(
                                item["_prefix"][language]
                                + str(new_widget.value())
                                + item["_suffix"][language]
                                + f"({item['_min']}-{item['_max']})"
                            )
                        )
                    )
                    new_item_layout.addWidget(new_sub_widget)
                elif item["_valueType"] == "spinbox":
                    new_widget = QtWidgets.QSpinBox()
                    new_widget.setObjectName(item["_id"])
                    new_widget.setMinimum(item["_min"])
                    new_widget.setMaximum(item["_max"])
                    new_widget.setValue(item["_default"])
                    new_item_layout.addWidget(new_widget)
                    new_sub_widget = QtWidgets.QLabel()
                    new_sub_widget.setText(
                        item["_prefix"][language]
                        + str(new_widget.value())
                        + item["_suffix"][language]
                        + f"({item['_min']}-{item['_max']})"
                    )
                    new_widget.valueChanged.connect(
                        lambda _, item=item, new_widget=new_widget, newWidgetLabel=new_sub_widget: (
                            newWidgetLabel.setText(
                                item["_prefix"][language]
                                + str(new_widget.value())
                                + item["_suffix"][language]
                                + f"({item['_min']}-{item['_max']})"
                            )
                        )
                    )
                    new_item_layout.addWidget(new_sub_widget)
                elif item["_valueType"] == "lineedit":
                    new_widget = QtWidgets.QLineEdit()
                    new_widget.setObjectName(item["_id"])
                    new_widget.setPlaceholderText(item["_placeholder"][language])
                    new_widget.setText(item["_default"][language])
                    new_item_layout.addWidget(new_widget)
                elif item["_valueType"] == "filepicker":
                    new_widget = QtWidgets.QLineEdit()
                    new_widget.setObjectName(item["_id"])
                    new_widget.setText(item["_default"])
                    new_item_layout.addWidget(new_widget)
                    new_sub_widget = QtWidgets.QPushButton()
                    new_sub_widget.setText("...")

                    def open_dialog(_, item=item, new_widget=new_widget):
                        dialog = QtWidgets.QFileDialog(
                            parent=None, caption=item["_label"][language]
                        )
                        dialog.setNameFilter(item["_filter"][language])
                        if dialog.exec():
                            new_widget.setText(dialog.selectedFiles()[0])

                    new_sub_widget.clicked.connect(open_dialog)
                    new_item_layout.addWidget(new_sub_widget)
                elif item["_valueType"] == "colorpicker":
                    new_widget = QtWidgets.QLineEdit()
                    new_widget.setObjectName(item["_id"])
                    new_widget.setText(item["_default"])
                    new_item_layout.addWidget(new_widget)
                    new_sub_widget = QtWidgets.QPushButton()
                    new_sub_widget.setStyleSheet(
                        f"border: 1px solid black;background-color: {item['_default']};"
                    )
                    new_widget.textChanged.connect(
                        lambda _, new_sub_widget=new_sub_widget, new_widget=new_widget: (
                            new_sub_widget.setStyleSheet(
                                f"border: 1px solid black;background-color: {new_widget.text()};"
                            )
                            if QtGui.QColor(new_widget.text()).isValid()
                            else 0
                        )
                    )

                    def open_dialog(
                        _, new_sub_widget=new_sub_widget, new_widget=new_widget
                    ):
                        dialog = QtWidgets.QColorDialog(None)
                        dialog.setCurrentColor(new_widget.text())
                        if dialog.exec():
                            new_widget.setText(dialog.selectedColor().name())
                            new_sub_widget.setStyleSheet(
                                f"border: 1px solid black;background-color:{dialog.selectedColor().name()};"
                            )

                    new_sub_widget.clicked.connect(open_dialog)
                    new_item_layout.addWidget(new_sub_widget)
                layout.addRow(f"{item['_label'][language]}: ", new_item)
            elif item["_type"] == "group":
                new_group_layout = QtWidgets.QFormLayout()
                new_group = QtWidgets.QGroupBox()
                new_group.setLayout(new_group_layout)
                new_group.setTitle(item["_label"][language])
                SettingPage.create_settings(self, new_group_layout, item, language)
                layout.addWidget(new_group)


class MainWindow(Core.PluginMenuItemTemplate):
    def __init__(self):
        super().__init__()
        self.window = QtWidgets.QTabWidget()
        self.window.setWindowTitle(api.translater.gt("pet_tools", "Pet Tools"))
        self.window.setWindowFlags(QtCore.Qt.WindowType.Tool)
        self.window.resize(800, 500)

        self.plugin_manage = PluginManage()
        self.window.addTab(
            self.plugin_manage,
            api.translater.gt("plugin_manage", "Plugin Manage"),
        )
        self.setting = SettingPage()
        self.window.addTab(
            self.setting,
            api.translater.gt("setting.page.setting", "Setting"),
        )

    def trigger(self):
        super().trigger()
        self.window.close()
        self.window.show()
        self.plugin_manage.refresh_func()


api.menu_structure = [
    api.classes.ElementItem(
        "#", api.translater.gt("pet_tools", "Pet Tools"), MainWindow()
    )
]

import typing

if typing.TYPE_CHECKING:
    from Lib.plugin import *

    from .builder import *

api.import_to_self("lib", "plugin", globals())
api.import_to_self(api.plugin_id, "pages/setting_/builder", globals())


class PetPage(QtWidgets.QWidget):
    main_layout: QtWidgets.QVBoxLayout
    form_layout: QtWidgets.QFormLayout

    def __init__(self):
        super().__init__()
        config = api.pet_config
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.form_layout = QtWidgets.QFormLayout()
        self.main_layout.addLayout(self.form_layout)
        self.main_layout.addStretch()
        self.page_structure: typing.Dict[str, typing.Any] = {
            "id": {
                "_type": "item",
                "_value_type": "lineedit",
                "_id": "id",
                "_label": {"zh-cn": "id", "en-us": "id"},
                "_placeholder": {"zh-cn": "宠物 id", "en-us": "Pet id"},
                "_default": {"zh-cn": config.id, "en-us": config.id},
            },
            "name": {
                "_type": "item",
                "_value_type": "lineedit",
                "_id": "name",
                "_label": {"zh-cn": "名称", "en-us": "Name"},
                "_placeholder": {"zh-cn": "宠物名称", "en-us": "Pet name"},
                "_default": {"zh-cn": config.name, "en-us": config.name},
            },
            "description": {
                "_type": "item",
                "_value_type": "lineedit",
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
                "_value_type": "lineedit",
                "_id": "author",
                "_label": {"zh-cn": "作者", "en-us": "Author"},
                "_placeholder": {"zh-cn": "作者", "en-us": "Author"},
                "_default": {"zh-cn": config.author, "en-us": config.author},
            },
            "icon": {
                "_type": "item",
                "_value_type": "lineedit",
                "_id": "icon",
                "_label": {"zh-cn": "图标", "en-us": "Icon"},
                "_placeholder": {"zh-cn": "图标路径", "en-us": "Icon path"},
                "_default": {"zh-cn": config.icon, "en-us": config.icon},
            },
            "version": {
                "_type": "item",
                "_value_type": "lineedit",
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
                    "_value_type": "spinbox",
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
                    "_value_type": "spinbox",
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
                "_value_type": "lineedit",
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
                "_value_type": "lineedit",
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
                    "_value_type": "spinbox",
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
                    "_value_type": "spinbox",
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
                    "_value_type": "spinbox",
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
                    "_value_type": "spinbox",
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
                    "_value_type": "spinbox",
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
                    "_value_type": "spinbox",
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
                    "_value_type": "spinbox",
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
                    "_value_type": "spinbox",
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
        create_settings(self.form_layout, self.page_structure, api.T.language)

    def collect_data(self) -> typing.Dict[str, typing.Any]:
        text = {}
        for key in ("id", "name", "description", "author", "icon"):
            text[key] = self.findChild(QtWidgets.QLineEdit, key).text()
        version = self.findChild(QtWidgets.QLineEdit, "version").text()
        load_plugin = self.findChild(QtWidgets.QLineEdit, "load_plugin").text()
        acceleration = self.findChild(QtWidgets.QLineEdit, "acceleration").text()
        description = dict(api.pet_config.description)
        description[api.T.language] = text["description"]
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
                side: self.findChild(QtWidgets.QSpinBox, f"elasticity.{side}").value()
                for side in ("left", "right", "top", "bottom")
            },
            "friction": {
                side: self.findChild(QtWidgets.QSpinBox, f"friction.{side}").value()
                for side in ("left", "right", "top", "bottom")
            },
        }

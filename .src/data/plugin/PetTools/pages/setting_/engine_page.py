import typing

if typing.TYPE_CHECKING:
    from Lib.plugin import *
    
    from .builder import *

api.import_to_self("lib", "plugin", globals())
api.import_to_self(api.plugin_id, "pages/setting_/builder", globals())


class EnginePage(QtWidgets.QWidget):
    main_layout: QtWidgets.QVBoxLayout
    form_layout: QtWidgets.QFormLayout

    def __init__(self):
        super().__init__()
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.form_layout = QtWidgets.QFormLayout()
        self.main_layout.addLayout(self.form_layout)
        self.main_layout.addStretch()
        self.page_structure: typing.Dict[str, typing.Any] = {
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
        create_settings(self.form_layout, self.page_structure, api.T.language)

    def collect_data(self) -> typing.Dict[str, typing.Any]:
        load_pet = self.findChild(QtWidgets.QLineEdit, "load_pet")
        language = self.findChild(QtWidgets.QComboBox, "language")
        return {"load_pet": load_pet.text(), "language": language.currentText()}

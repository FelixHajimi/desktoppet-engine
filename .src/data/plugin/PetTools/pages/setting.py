import json
import logging
import typing

if typing.TYPE_CHECKING:
    from Lib.plugin import *

    from .setting_.builder import *
    from .setting_.engine_page import *
    from .setting_.pet_page import *

api.import_to_self("lib", "plugin", globals())
api.import_to_self(api.plugin_id, "pages/setting_/builder", globals())
api.import_to_self(api.plugin_id, "pages/setting_/engine_page", globals())
api.import_to_self(api.plugin_id, "pages/setting_/pet_page", globals())
logger = logging.getLogger(__name__)


class SettingPage(QtWidgets.QWidget):
    main_layout: QtWidgets.QVBoxLayout
    tab: QtWidgets.QTabWidget
    engine_page: EnginePage
    pet_page: PetPage
    button_area: QtWidgets.QWidget
    button_layout: QtWidgets.QHBoxLayout
    save_button: QtWidgets.QPushButton
    restart_button: QtWidgets.QPushButton

    def __init__(self):
        super().__init__()
        self.main_layout = QtWidgets.QVBoxLayout(self)
        self.tab = QtWidgets.QTabWidget()
        self.main_layout.addWidget(self.tab)

        self.engine_page = EnginePage()
        self.tab.addTab(wrap_scroll(self.engine_page), api.T.gt("st.pg.engine"))
        self.pet_page = PetPage()
        self.tab.addTab(wrap_scroll(self.pet_page), api.T.gt("st.pg.pet"))
        logger.debug(api.T.gt("pt.lg.set_built", count=self.tab.count()))

        self.button_area = QtWidgets.QWidget()
        self.button_layout = QtWidgets.QHBoxLayout(self.button_area)
        self.button_layout.addStretch()

        self.save_button = QtWidgets.QPushButton()
        self.save_button.setText(api.T.gt("pt.btn.save"))
        self.save_button.clicked.connect(self.save_func)
        self.button_layout.addWidget(self.save_button)

        self.restart_button = QtWidgets.QPushButton()
        self.restart_button.setText(api.T.gt("pt.btn.restart"))
        self.restart_button.clicked.connect(api.restart)
        self.button_layout.addWidget(self.restart_button)

        self.main_layout.addWidget(self.button_area)

    def save_func(self):
        try:
            setting_config = self.engine_page.collect_data()
            with open(api.dir_path.setting, "w", encoding="utf-8") as f:
                json.dump(setting_config, f, ensure_ascii=False)
            pet_config = self.pet_page.collect_data()
            with open(api.dir_path.pet[1].config, "w", encoding="utf-8") as f:
                json.dump(pet_config, f, ensure_ascii=False, indent=4)
        except Exception as error:
            logger.exception(api.T.gt("pt.lg.set_save_fail", error=error))
            return
        logger.info(
            api.T.gt(
                "pt.lg.set_saved",
                setting=api.dir_path.setting,
                pet=api.dir_path.pet[1].config,
            )
        )

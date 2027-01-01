import logging
import typing

if typing.TYPE_CHECKING:
    from Lib.plugin import *

    from .pages.command_line import *
    from .pages.plugin_manage import *
    from .pages.setting import *

logger = logging.getLogger(__name__)
api.import_to_self("lib", "plugin", globals())
api.import_to_self(api.plugin_id, "pages/command_line", globals())
api.import_to_self(api.plugin_id, "pages/plugin_manage", globals())
api.import_to_self(api.plugin_id, "pages/setting", globals())


class MainWindow(Core.PluginMenuItemTemplate):
    window: QtWidgets.QTabWidget
    plugin_manage: "PluginManage"
    setting: "SettingPage"
    command_line: "CommandLinePage"

    def __init__(self):
        super().__init__()
        self.window = QtWidgets.QTabWidget()
        self.window.setWindowTitle(api.T.gt("pt"))
        self.window.setWindowFlags(QtCore.Qt.WindowType.Tool)
        self.window.resize(800, 500)

        self.plugin_manage = PluginManage()
        self.window.addTab(self.plugin_manage, api.T.gt("pm"))
        self.setting = SettingPage()
        self.window.addTab(self.setting, api.T.gt("st.pg.setting"))
        self.command_line = CommandLinePage()
        self.window.addTab(self.command_line, api.T.gt("pt.cl.tab"))

    def trigger(self):
        super().trigger()
        self.window.hide()
        self.window.show()
        self.plugin_manage.refresh_func()

    def destroy(self):
        super().destroy()
        self.window.deleteLater()


main_window = MainWindow()
api.menu_structure = [api.classes.ElementItem("#", api.T.gt("pt"), main_window)]

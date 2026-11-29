from .plugin import *

translator = api.translater()


class HelloWorld(Core.PluginMenuItemTemplate):
    def trigger(self):
        super().trigger()
        print(translator.exec("template.message", "Hello world!"))


api.menu_structure = [
    api.classes.ElementItem(
        "#",
        translator.exec("template.menu", "Hello world!"),
        HelloWorld(),
    ),
]

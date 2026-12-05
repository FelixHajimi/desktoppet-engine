from .plugin import *


class HelloWorld(Core.PluginMenuItemTemplate):
    def trigger(self):
        super().trigger()
        print(api.translater.exec("template.message", "Hello world!"))


api.menu_structure = [
    api.classes.ElementItem(
        "#",
        api.translater.exec("template.menu", "Hello world!"),
        HelloWorld(),
    ),
]
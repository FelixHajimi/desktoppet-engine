from .plugin import *

translator = api.translater()


def text(key: str, fallback: str) -> str:
    return translator.exec(key, fallback) if translator is not None else fallback


class HelloWorld(Core.PluginMenuItemTemplate):
    def trigger(self):
        super().trigger()
        print(text("template.message", "Hello world!"))


api.menu_structure = [
    api.classes.ElementItem(
        "#",
        text("template.menu", "Hello world!"),
        HelloWorld(),
    ),
]
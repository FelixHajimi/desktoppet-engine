# Plugins

A plugin is a Python package zipped into a `.zip` under `data/plugin/`. The engine reads the archive in place, never extracting it to disk, assembles the modules in memory and executes the entry file.

## Package layout

```
data/plugin/Example/
├─ config.json      required, plugin metadata
├─ enter.py         required, executed once at load time
├─ plugin.py        optional, type stubs for editor completion
├─ language.json    optional, strings of this plugin
└─ __init__.py      optional, empty
```

`plugin.py` only contains class and method signatures (`def trigger(self): ...`). Its purpose is to make `Core`, `API`, `api`, `QtWidgets` and friends resolvable after `from .plugin import *`. It is not required at runtime; the engine injects its own objects.

## config.json

```json
{
    "id": "template",
    "allow_load": ["*"],
    "version": ["pre-0.0.1"],
    "description": {
        "zh-cn": "插件模板",
        "en-us": "Plugin template"
    },
    "author": "FelixHajimi",
    "name": {
        "zh-cn": "模板",
        "en-us": "Template"
    },
    "enter": "enter.py"
}
```

| Key | Description |
|---|---|
| `id` | Unique id used in the pet's `load_plugin` and by DevTools |
| `allow_load` | Pet ids allowed to load this plugin, `["*"]` meaning any. **`load()` enforces it**: when the current pet's `id` is not listed, the plugin is not loaded |
| `version` | Engine versions this plugin supports. Must contain the engine's `VERSION` (`pre-0.0.1`), otherwise `load()` returns `False` |
| `name` | Localized plugin name, used in menus and tool panels |
| `description` | Localized description for tooling |
| `author` | Author |
| `enter` | Entry file name inside the zip, executed at load |

## Minimal entry file

```python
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
```

Points to keep in mind:

- `from .plugin import *` brings in `Core`, `API`, the Qt names, and the injected `api`.
- Assigning `api.menu_structure` publishes the menu; the engine reads it on every right-click.
- The entry file runs exactly once, so module-level state is safe to keep there.

## Load flow

The engine runs two steps per id:

1. **`load(id)`**: walks the zips under `data/plugin/`, reads each `config.json` and compares `id`; on a hit it then checks `allow_load` (the current pet id) and `version` (engine `VERSION`), and only keeps the zip handle when all three match. Any mismatch returns `False`.
2. **`init(id)`**: creates a module package named `plugin_[id]` and registers it in `sys.modules`; loads every `.py` in the zip root except the entry file and `__init__.py` as a submodule; builds the `api` object; finally executes the entry file. Every registered name is recorded in `PluginData.modules`.

At startup `Window` runs both steps for every id in `pet_config.load_plugin`. Manual loading, for example through DevTools, must also perform both.

`unload(id)` calls the plugin module's `destroy()` when it exists, closes the zip handle, drops every module listed in `PluginData.modules` from `sys.modules`, and finally removes the engine's record. `reload(id)` runs `unload`, `load` and `init` in order and returns `False` as soon as one fails, so a half-assembled plugin is never left behind.

`load` only searches `data/plugin/`; the per-pet `plugin/` directory is created but not loaded in the current version.

## Precedence

Only the global zips under `data/plugin/` are searched. When the same id appears in several zips, the first match in directory order wins; the rest are neither loaded nor reported.

## Menu merging

On every right-click the engine emits Exit and About, then calls `join_menu_structure` for each id in `load_plugin`: it inserts a separator and appends that plugin's `api.menu_structure` items. As a result:

- the menu is rebuilt on every right-click, so edits to `api.menu_structure` take effect immediately;
- plugins never share a submenu; each occupies its own group, so titles cannot collide;
- `#` items have their `init()` called here, which means once per right-click.

Item types are documented in [Plugin API](plugin-api.md).

## Limits

- Only `.py` files in the zip **root** are loaded; modules in subdirectories are ignored and cannot be imported by the entry file.
- There is no dependency isolation. Every plugin shares one process and one `api.main_window` and can reach into the others.
- Entry files and submodules are executed with `exec` and there is no sandbox, so **install only plugins you trust**.

## Packaging

Plugins are read only from zips, so changes to the sources must be repackaged:

- Archive contents must sit in the **root**: `config.json` and `enter.py` directly inside `Test.zip`, not nested under a `Test/` folder.
- Naming the archive after the folder is a convention. The engine identifies plugins by the `id` in their `config.json`; the archive name does not matter.
- Folders starting with `_` are templates and are not meant for distribution.

The working copy ships a one-command helper, `.src/package.py`: run `python package.py` from `.src` and it deletes all existing zips under `data/plugin/`, then repacks every folder not starting with `_` into a zip of the same name. It is committed, so a fresh clone has it. Pet-scoped plugins under `data/pets/[pet]/plugin/` are not covered.

## Next steps

- Menus, state and translator: [Plugin API](plugin-api.md)
- Copy a shipped plugin: [Bundled Plugins](bundled-plugins.md)
- Text: [Localization](localization.md)

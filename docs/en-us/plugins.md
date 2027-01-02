[← Back to the index](index.md)

# Plugins

A plugin is a Python package zipped into a `.zip` under `data/plugin/`, or under a pet's own `plugin/`. The engine reads the archive in place, never extracting it to disk, assembles the modules in memory and executes the entry file.

## Package layout

```tree
data/plugin/Example/
├─ config.json      required, plugin metadata
├─ enter.py         required, executed once at load time
├─ plugin.py        optional, type stubs for editor completion
└─ language.json    optional, strings of this plugin
```

`plugin.py` only contains class and method signatures (`def trigger(self): ...`). Its purpose is to make `Core`, `API`, `api`, `QtWidgets` and friends resolvable after `from .plugin import *`. It is not required at runtime; the engine injects its own objects.

## config.json

```json
{
    "id": "example",
    "allow_load": ["*"],
    "version": ["pre-0.0"],
    "description": {
        "zh-cn": "示例插件",
        "en-us": "Example plugin"
    },
    "author": "FelixHajimi",
    "name": {
        "zh-cn": "示例",
        "en-us": "Example"
    },
    "enter": "enter"
}
```

| Key           | Description                                                                                                                                             |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `id`          | Unique id used in the pet's `load_plugin`, and by `PluginManager` when loading manually                                                                 |
| `allow_load`  | Pet ids allowed to load this plugin, `["*"]` meaning any. **`load()` enforces it**: when the current pet's `id` is not listed, the plugin is not loaded |
| `version`     | Engine versions this plugin supports. Must contain the engine's `VERSION` (`pre-0.0`), otherwise `load()` returns `False`                               |
| `name`        | Localized plugin name, used in menus and tool panels                                                                                                    |
| `description` | Localized description for tooling                                                                                                                       |
| `author`      | Author                                                                                                                                                  |
| `enter`       | **Module name of the entry, without `.py`** (e.g. `enter`); the engine appends `.py` and reads it from the zip                          |

## Minimal entry file

```python
import typing

if typing.TYPE_CHECKING:
    from .plugin import *

if not api.import_from("lib", "plugin", globals()):
    raise RuntimeError("Lib is not available")

translator = api.translater


class HelloWorld(Core.PluginMenuItemTemplate):
    def trigger(self):
        super().trigger()
        print(translator.gt("example.message", "Hello world!"))


api.menu_structure = [
    api.classes.ElementItem(
        "#",
        translator.gt("example.menu", "Hello world!"),
        HelloWorld(),
    ),
]
```

Points to keep in mind:

- The engine never loads `plugin.py` on its own; at runtime `api.import_from("lib", "plugin", globals())` brings in `Core`, `API` and friends, while `from .plugin import *` under `typing.TYPE_CHECKING` only serves the editor.
- `api.translater` is an attribute, not a call; without `language.json` in the zip it is an empty-map translator whose lookups always fall back, see [Plugin API](plugin-api.md).
- Assigning `api.menu_structure` publishes the menu; on every right-click the engine reads that list from every loaded plugin.
- The entry file runs exactly once, so module-level state is safe to keep there.

## Logging

The engine configures the root logger at startup, so a plugin never needs its own `FileHandler`; plain standard library calls are enough:

```python
import logging

logger = logging.getLogger(f"plugin_{api.plugin_id}")
logger.info("loaded")
```

Records bubble up the logger tree into the same files the engine writes. Prefixing the name with the plugin id is what makes `%(name)s` readable; the logger stays registered after the plugin unloads, so a reload reuses the same object.

Where the files land and at which level is covered under Logging in [Getting Started](getting-started.md). Do not call `logging.basicConfig()` from a plugin: it adds a second handler to the root and every record is written twice.

## Load flow

The engine runs two steps per id:

1. **`load(id)`**: scans the pet's `plugin/` first, then `data/plugin/`, reads each `config.json` and compares `id`; on a hit it then checks `allow_load` (the current pet id) and `version` (engine `VERSION`), and only keeps the zip handle when all three match. Any mismatch returns `False`. A zip that cannot be opened — broken archive, missing `config.json`, bad JSON, encoding error or a field of the wrong type — is logged as a `log.plugin.source_failed` warning and skipped, so the scan continues.
2. **`init(id, key=None)`**: creates a module package named `plugin_[id]` and registers it in `sys.modules`; builds the `api` object; finally executes the entry. `key` defaults to the `enter` value from `config.json`; passing another name loads a second entry from the same zip as `plugin_[id].[key]`. Other `.py` files are not loaded automatically; use `api.import_from` when you need them.

At startup `Window` runs both steps for every id in `pet_config.load_plugin`, and calls `unload(id)` as soon as one of them fails, so no half-assembled plugin is left behind. Manual loading must also do both: `api.plugin_manager.load(id)` followed by `init(id)`.

`unload(id)` calls the plugin module's `destroy()` when it exists, drops the names cached for this plugin by `import_from`, closes the zip handle, drops every module listed in `PluginData.modules` from `sys.modules`, and finally removes the engine's record. `reload(id)` runs `unload`, `load` and `init` in order and returns `False` as soon as one fails.

## Reusing the `Lib` classes

The engine never imports `Lib` on a plugin's behalf. To get `Core`, `API` and friends into your own package, call `api.import_from`:

```python
__dict__ = {}
api.import_from("lib", "plugin", __dict__)
```

It reads `plugin.py` from the zip root of `lib`, executes it once and injects the names into the dict you pass; later calls reuse the cache. If `lib` is not loaded yet it is loaded on demand. A missing library or an unavailable plugin is logged as a warning and returns `False`.

`run_update()` is called once per frame by the main loop: it walks every initialized plugin, compares each `UpdateFuncItem` in `api.update_func` against its `delay` in milliseconds, runs `func()` when due and moves `last_time` to now. A callback that raises is dropped from the list and logged as `log.plugin.update_failed`, while the remaining callbacks keep running.

## Precedence

A pet's own `plugin/` wins; only when nothing matches there does the engine fall back to `data/plugin/`. When the same id appears in several zips, the first match in scan order wins; the rest are neither loaded nor reported. A pet-scoped plugin can therefore override a global one, and its `plugin_data/` goes away with the pet.

## Menu merging

On every right-click the engine emits Exit and About, then calls `join_menu_structure` for **every loaded plugin** (`plugin_manager.plugins`, not only the ids in `load_plugin`): it inserts a separator and appends that plugin's `api.menu_structure` items. As a result:

- the menu is rebuilt on every right-click, so edits to `api.menu_structure` take effect immediately;
- plugins never share a submenu; each occupies its own group, so titles cannot collide;
- `#` items have their `init()` called here, which means once per right-click.

Item types are documented in [Plugin API](plugin-api.md).

## Limits

- Only `.py` files in the zip **root** can be fetched through `api.import_from`; modules in subdirectories are unreachable and cannot be imported by the entry file.
- There is no dependency isolation. Every plugin shares one process and one `api.main_window` and can reach into the others.
- The entry file and library files are executed with `exec` and there is no sandbox, so **install only plugins you trust**.

## Packaging

Plugins are read only from zips, so changes to the sources must be repackaged:

- Archive contents must sit in the **root**: `config.json` and `enter.py` directly inside `Test.zip`, not nested under a `Test/` folder.
- Naming the archive after the folder is a convention. The engine identifies plugins by the `id` in their `config.json`; the archive name does not matter.
- Folders starting with `_` are templates and are not meant for distribution.

The working copy ships a one-command helper, `.src/package.py`: run `python package.py` from `.src` and it deletes all existing zips under `data/plugin/`, then repacks every folder not starting with `_` into a zip of the same name. It is committed, so a fresh clone has it. Pet-scoped plugins under `data/pets/[pet]/plugin/` are not covered.

## Next steps

- Menus, state and translator: [Plugin API](plugin-api.md)
- Copy the type base: [Bundled Plugins](bundled-plugins.md)
- Text: [Localization](localization.md)

# Bundled Plugins

The repository ships a single plugin under `data/plugin/`: `Lib`, with its source folder and its built `Lib.zip` side by side. The sample pet `Test` lists `["lib"]` in `load_plugin`, so `Lib` is loaded at startup.

| Folder | Id | Purpose |
|---|---|---|
| `Lib` | `lib` | The built-in library for plugin development: shared classes, menu templates and the `API` definition |

`Lib` adds nothing to the context menu and cannot be found there. Its job is to give plugin development a ready-made type base.

## What is inside

```
data/plugin/Lib/
├─ config.json     id "lib", allow_load ["*"]
├─ enter.py        a single from .plugin import *
├─ plugin.py       everything lives here
└─ __init__.py     empty
```

The whole entry file is one import, which shows there is no menu and no init logic:

```python
from .plugin import *
```

The contents of `plugin.py` fall into three groups.

**Menus**: `Core.PluginMenuItemTemplate` is the base class for template items, with empty `init()`, `trigger()` and `destroy()`; its constructor appends `self` to the module-level `_menu_items`, and `destroy()` clears that list. `Core.Classes` next to it holds the declarative menu pieces: `ElementItem`, `ContainerItemHead`, `ContainerItem`, `MenuStructure` and `UpdateFuncItem`.

**Data**: the dataclasses `Setting`, `PetConfig`, `PluginConfig`, `PluginData`, `Variable` and `DirPath`. Their fields mirror the classes of the same name under the engine's `common/`, so annotating against them gives you completion.

**Type stubs**: `Core.PluginManager`, `Core.MainWindow` and `Core.Translater` carry signatures only, and the long `API` block is a list of attributes. None of them run; the engine injects the real objects.

## Why it is a plugin

When the engine injects `api`, the entry file relies on `from .plugin import *` to bring in `Core`, `API`, `api` and friends, so every runnable plugin must carry its own `plugin.py`. `Lib` is the canonical copy. Packaged as a zip it also gets a stable `id`, a version range and a load rule:

```json
{
    "id": "lib",
    "version": ["re-0.0", "pre-0.0.1"],
    "allow_load": ["*"]
}
```

`allow_load` is `["*"]`, so any pet may load it, and `version` lists both `re-0.0` and `pre-0.0.1` to stay compatible with pets written against the older number.

## Using it for a new plugin

1. Copy `data/plugin/Lib/plugin.py` into your own plugin folder.
2. Keep `from .plugin import *` in your `enter.py`; it now imports your copy.
3. Delete what you do not use, keeping only the `Core` members and `api` fields you need.

The engine never imports `lib` on behalf of another plugin. Once loaded, its module name is `plugin_lib` and it stays in `sys.modules`, so a plugin could in theory `import plugin_lib` to share it, but no shipped plugin does: copying is independent of load order and survives `lib` being unloaded.

## Repack after editing

`Lib` is a plugin like any other, and the engine reads only zips:

```bash
cd .src
python package.py
```

`package.py` deletes every zip under `data/plugin/` first, then repacks each folder not starting with `_` into a zip of the same name, `Lib` included.

The stub now matches the engine: `DirPath.log`, `PluginManager.run_update()`, `Translater.missing_keys` and `Translater.text()` are all there, and `Variable.position`, `Variable.motion` plus `UpdateFuncItem.last_time` are declared as floats, so annotating against the stub no longer trips the editor.

## Next steps

- Write your own: [Plugins](plugins.md), [Plugin API](plugin-api.md)
- Menu text: [Localization](localization.md)
- Plugin missing: [FAQ](faq.md)
[← Back to the index](index.md)

# Bundled Plugins

The repository ships two plugins under `data/plugin/`, each with its source folder and its built zip side by side. The sample pet `Test` lists `["pet-tools"]` in `load_plugin`, so only the pet tools are loaded at startup; `Lib` is fetched on demand through `api.import_from`.

| Folder     | Id          | Purpose                                                               |
| ---------- | ----------- | --------------------------------------------------------------------- |
| `Lib`      | `lib`       | The built-in library for plugin development: shared classes and `API` |
| `PetTools` | `pet-tools` | Pet tools: plugin management and settings tabs                        |

## Lib

`Lib` adds nothing to the context menu and cannot be found there. Its job is to give plugin development a ready-made type base.

### What is inside

```tree
data/plugin/Lib/
├─ config.json     id "lib", allow_load ["*"]
├─ enter.py        pulls plugin.py into the entry namespace
└─ plugin.py       everything lives here
```

`enter.py` has no menu and no init logic; it only fetches its own `plugin.py`:

```python
import typing

if typing.TYPE_CHECKING:
    from .plugin import *

if not api.import_from("lib", "plugin", globals()):
    raise RuntimeError("Lib is not available")
```

At runtime `api.import_from` opens `plugin.py` from the target zip root, executes it once and injects the names into `globals()`. The line under `TYPE_CHECKING` only exists for the editor.

The contents of `plugin.py` fall into three groups.

**Menus**: `Core.PluginMenuItemTemplate` is the base class for template items, with empty `init()`, `trigger()` and `destroy()`; its constructor appends `self` to the module-level `_menu_items`, and `destroy()` clears that list. `Core.Classes` next to it holds the declarative menu pieces: `ElementItem`, `ContainerItemHead`, `ContainerItem`, `MenuStructure` and `UpdateFuncItem`.

**Data**: the dataclasses `Setting`, `PetConfig`, `PluginConfig`, `PluginData`, `Variable` and `DirPath`. Their fields mirror the classes of the same name under the engine's `common/`, so annotating against them gives you completion.

**Type stubs**: `Core.PluginManager`, `Core.MainWindow` and `Core.Translater` carry signatures only, and the long `API` block lists attributes and methods, `import_from` and `restart` included. None of them run; the engine injects the real objects.

### Why it is a plugin

The engine no longer loads other `.py` files from a zip on its own, so a plugin that wants `Core`, `API` and friends has to pull them in through `api.import_from` from a plugin that ships `plugin.py`. `Lib` is the canonical copy. Packaged as a zip it also gets a stable `id`, a version range and a load rule:

```json
{
    "id": "lib",
    "version": ["pre-0.0"],
    "allow_load": ["*"]
}
```

`allow_load` is `["*"]`, so any pet may load it, and `version` lists the current engine version only; a pack written against an older number has to update this field first.

### Using it for a new plugin

1. **Reference it at runtime**: `api.import_from("lib", "plugin", globals())` in the entry, and `Core`, `API` and friends are available. `Lib` is loaded on demand when missing; the cost is a dependency.
2. **Stub for the editor**: keep a `plugin.py` in your own package and import it under `if typing.TYPE_CHECKING: from .plugin import *`. It never runs; skip it and the code still works, just without completion.

`Lib` and `PetTools` both take the first route and keep the second as a stub header.

### Repack after editing

`Lib` is a plugin like any other, and the engine reads only zips:

```bash
cd .src
python package.py
```

`package.py` deletes every zip under `data/plugin/` first, then repacks each folder not starting with `_` into a zip of the same name, `Lib` and `PetTools` included.

## PetTools

Its id is `pet-tools` and `allow_load` is `["*"]`, so any pet may load it; the context menu gains a "Pet Tools" entry that opens a fixed-size tool window:

| Tab               | Contents                                                                                                                                                                               |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Plugin management | A three-column table (ID, name, state); select several rows and Load / Unload / Reload / Init each of them; Refresh rescans the zips; selecting a row shows a readable config on the right |
| Settings          | Engine and Pet pages with widgets for physics, pet and language; Save writes `setting.json` and the pet `config.json`, Restart calls `api.restart()`                                    |

The "readable config" is the `config.json` exploded into labelled fields (path, id, name, description, author, allow_load, version, enter) rather than raw JSON; a package that cannot be parsed shows the error instead.

The console tab is not implemented yet and is still tracked in the task table. The plugin's strings live in its own `language.json`, and the type base comes from `Lib`.

## Next steps

- Write your own: [Plugins](plugins.md), [Plugin API](plugin-api.md)
- Menu text: [Localization](localization.md)
- Plugin missing: [FAQ](faq.md)
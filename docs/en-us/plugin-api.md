[← Back to the index](index.md)

# Plugin API

When a plugin loads, the engine builds one `API` instance and injects it as the module-level name `api`. After `from .plugin import *` the entry file holds it, and all interaction with the engine goes through that object.

## Attributes

| Attribute | Type | Description |
|---|---|---|
| `api.plugin_id` | str | This plugin's id, matching `config.json` |
| `api.menu_structure` | list | Menu items published by this plugin; assigned items take effect immediately and are re-read on every right-click |
| `api.classes` | object | Classes for declaring menus: `ElementItem`, `ContainerItemHead`, `ContainerItem`, `MenuStructure`, `UpdateFuncItem` |
| `api.v` | runtime state | Position, velocity, physics switches and more, listed below |
| `api.main_window` | pet window | Its methods, such as `move()` and `load_movie()` |
| `api.translater` | `Translater` | Translator bound to this plugin's `language.json`; an empty-map translator when the zip has no such file, so lookups always fall back |
| `api.plugin_manager` | plugin manager | The same object as `api.main_window.plugin_manager`; can load, unload and reload other plugins |
| `api.update_func` | list | This plugin's periodic callbacks, `UpdateFuncItem` entries checked by the engine every frame |
| `api.pet_config` | `PetConfig` | The current pet's configuration, described below |
| `api.setting` | `Setting` | Launch settings, the two fields of `setting.json` |
| `api.dir_path` | `DirPath` | The absolute paths the engine collected; `pet` is a `(pet folder, Pet)` pair where `pet[1].config` points at `config.json` |
| `api.data_dir` | str | A data directory for this plugin alone, `data/pets/[pet]/plugin_data/[id]`, created when `api` is built |
| `api.left_edge` / `right_edge` / `top_edge` / `bottom_edge` | int | The four edges of the primary screen's available geometry |
| `api.import_from(id, key, dict)` | method | Executes `<key>.py` from another plugin's zip root once and injects its names into `dict`; returns `True` on success, see below |
| `api.restart()` | method | Soft restart: re-reads the settings and pet config, then swaps in a new window, see below |

`api.classes.ContainerItem` and `api.classes.MenuStructure` are type aliases for annotations and cannot be instantiated.

## Reusing another plugin's library

`api.import_from` fetches the declarations in `Lib` without copying `plugin.py`:

```python
__dict__ = {}
if not api.import_from("lib", "plugin", __dict__):
    raise RuntimeError("Lib is not available")
```

- A target that is not loaded yet is `load(id)`-ed on demand; a failure is logged as `log.plugin.import_failed` and returns `False`.
- A zip without `<key>.py` is logged as `log.plugin.import_missing` and returns `False`.
- Each `(id, key)` pair is executed once and later served from the cache; entries with the same name already in `dict` are overwritten.
- The cache is dropped when the target plugin is unloaded, so a reload executes it again.

## Soft restart

`api.restart()` keeps the process alive and replaces the runtime instead:

1. stop the main loop, stop the movie, close the old window;
2. re-read `data/setting.json` and the `config.json` of the pet named by `setting.load_pet`, rebuilding `state.pet_config` and `state.dir_path.pet`;
3. re-read `data/language.json` into a new `state.translater`;
4. build a fresh `Window` and `show()` it.

The old window's `PluginManager` and every plugin's `api` are discarded with it, so **plugin state is not preserved**; the new window walks `load_plugin` again from scratch. `self.main_window` points at the new window. The Save/Restart buttons on the PetTools settings page write the files and then call this method.

## Menu structure

`api.menu_structure` is a list whose entries are `ElementItem`s or nested lists (submenus):

| Entry | Meaning |
|---|---|
| `ElementItem("$", label, callback)` | Plain action. `callback` is called with no arguments on click |
| `ElementItem("#", label, obj)` | Template item. `obj.init()` runs while the menu is built, `obj.trigger()` on click |
| `ElementItem("-")` | Separator |
| `[ContainerItemHead("/", title), ...]` | Submenu; the head sets its title |
| `[item, ...]` without a head | Untitled submenu |

The `type` string is only a marker; the engine branches on it to decide how to bind the callback.

### Example

```python
class PhysicsItem(Core.PluginMenuItemTemplate):
    def init(self):
        # Runs before the context menu is shown, once per right-click
        self.state = "on" if api.v.physical_sim else "off"

    def trigger(self):
        api.v.physical_sim = not api.v.physical_sim


api.menu_structure = [
    [
        api.classes.ContainerItemHead("/", "Tools"),
        api.classes.ElementItem("$", "Print position", lambda: print(api.v.position)),
        api.classes.ElementItem("-"),
        [
            api.classes.ContainerItemHead("/", "Physics"),
            api.classes.ElementItem("#", "Toggle", PhysicsItem()),
        ],
    ],
    api.classes.ElementItem("#", "Reset", ResetItem()),
]
```

Note that a `#` item's menu text comes from the `label` given to `ElementItem`; `init()` never receives the `QAction`, so changing `self.label` there does not change what is shown. If the text must follow state, rebuild `api.menu_structure` (the menu is regenerated on every right-click), or create your own window and widgets instead.

## Runtime state api.v

| Field | Description |
|---|---|
| `press_pos` | Cursor position inside the window when the button went down, used as the drag offset |
| `position` | `[x, y]` of the window's top-left corner, as floats; the physics loop accumulates velocity into it every frame |
| `motion` | `[x, y]` velocity per frame, as floats; the physics loop reads and writes it, rounded to three decimals |
| `physical_sim` | Whether physics runs. `False` while dragging, `True` again after release |
| `anim_switch` | Whether idle/moving animation switching is enabled |
| `last_pos` | Previous frame's global cursor position, used to derive drag velocity |

The pet configuration lives on `api.pet_config`. The fields mirror `data/pets/[pet]/config.json`: `id`, `name`, `description`, `author`, `icon`, `version`, `pet_size`, `load_plugin`, `acceleration`, `elasticity`, `friction`. Changing it affects the running pet — setting `acceleration` to `[0, 0]` freezes it in place — and nothing is written back to disk.

Physics values are plain containers (`list`, `dict`), so plugins may mutate them in place or replace them outright; both work.

## Pet window api.main_window

Frequently used members:

| Member | Description |
|---|---|
| `move(x, y)` | Move the window; standard Qt method |
| `load_movie(id)` | Switch animation through the asset lookup; skipped when the file name is unchanged |
| `movie` | The current `QMovie`: `setPaused()`, `jumpToFrame()`, `setScaledSize()` |
| `pet` | The `QLabel` showing the animation, sized to `pet_size` |
| `plugin_manager` | Plugin manager; its capabilities are described in [Plugins](plugins.md) |
| `main_timer` | The 20 ms main loop timer; stop it to freeze the simulation |
| `resize(w, h)` | Change the window size; usually pair it with `movie.setScaledSize()` and `pet.setGeometry()` |

## Translator

```python
translator = api.translater
text = translator.gt("myplugin.title", "Title")
```

`api.translater` is an attribute, read once from the plugin zip's `language.json` while `api` is built; it does not refresh itself, so reload the plugin after editing strings. A plugin without `language.json` still gets a translator backed by an empty map, never `None`: every lookup falls back to the string you pass.

`Translater` exposes three lookups:

| Method | Description |
|---|---|
| `ffi(item, fallback="")` | Look a `{language: text}` dict up by the current language, then `en-us`, then `fallback` |
| `ffm(key, fallback="")` | Look a key up in the whole map through `ffi`; a missing key is logged once and `fallback` is returned |
| `gt(key, fallback="", **kwargs)` | `ffm` followed by `str.format`, with `kwargs` filling `{name}` placeholders |

```python
text = api.translater.gt("myplugin.count", "Loaded {count} plugins", count=3)
```

A missing key is logged once, not on every frame. Key naming and fallback rules are in [Localization](localization.md).

## Logging

There is no logger field on `api`; plugins use the standard library:

```python
import logging

logger = logging.getLogger(f"plugin_{api.plugin_id}")
logger.info("menu built")
```

The engine has already configured the root logger, so records land in the same log files; details are under Logging in [Plugins](plugins.md).

## Other contents of the stub

`plugin.py` also defines:

- `Core.PluginMenuItemTemplate`: a base class for template items whose `init()` and `trigger()` are empty; inherit it to skip writing both.
- `Core.Variable` / `Core.MainWindow` / `Core.Translater`: type stubs for annotations only, never instantiate them.
- A module-level `destroy()`: called once whenever the plugin is unloaded (`PluginManager.unload` checks `hasattr(module, "destroy")`). Use it for cleanup such as stopping timers, closing windows or flushing state.

## Next steps

- Working examples: [Bundled Plugins](bundled-plugins.md)
- Writing strings: [Localization](localization.md)
- Loading and packaging details: [Plugins](plugins.md)

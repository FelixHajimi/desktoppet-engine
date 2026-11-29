# Plugin API

When a plugin loads, the engine builds one `API` instance and injects it as the module-level name `api`. After `from .plugin import *` the entry file holds it, and all interaction with the engine goes through that object.

## Attributes

| Attribute | Type | Description |
|---|---|---|
| `api.plugin_id` | str | This plugin's id, matching `config.json` |
| `api.menu_structure` | list | Menu items published by this plugin; assigned items take effect immediately and are re-read on every right-click |
| `api.classes` | object | Classes for declaring menus: `ElementItem`, `ContainerItemHead`, `ContainerItem`, `MenuStructure` |
| `api.v` | runtime state | Position, velocity, physics switches and more, listed below |
| `api.main_window` | pet window | Its methods, such as `move()` and `load_movie()` |
| `api.translater()` | function | Returns a `Translater` bound to this plugin's `language.json`, or `None` when the plugin has no such file |
| `api.left_edge` / `right_edge` / `top_edge` / `bottom_edge` | int | The four edges of the primary screen's available geometry |

`api.classes.ContainerItem` and `api.classes.MenuStructure` are type aliases for annotations and cannot be instantiated.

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
| `position` | `[x, y]` of the window's top-left corner |
| `motion` | `[x, y]` velocity per frame; the physics loop reads and writes it |
| `physical_sim` | Whether physics runs. `False` while dragging, `True` again after release |
| `anim_switch` | Whether idle/moving animation switching is enabled |
| `last_pos` | Previous frame's global cursor position, used to derive drag velocity |

The pet configuration no longer hangs off `api.v`; it is a module-level `pet_config` global. Plugins that need it can read `sys.modules["__main__"].pet_config`, or use the size and edges already exposed by `api.main_window`. The fields mirror `data/pets/[pet]/config.json`: `id`, `name`, `description`, `author`, `icon`, `version`, `pet_size`, `load_plugin`, `acceleration`, `elasticity`, `friction`. Changing it affects the running pet — setting `acceleration` to `[0, 0]` freezes it in place — and nothing is written back to disk.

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
translator = api.translater()
text = translator.exec("myplugin.title", "Title")
```

`api.translater` is a function, not an attribute: each call re-reads `language.json` from the plugin zip, so text follows a hot reload. A plugin without `language.json` gets `None`, and calling `exec` on it raises, so either always ship the file or guard the result. Key naming and fallback rules are in [Localization](localization.md).

## Other contents of the stub

`plugin.py` also defines:

- `Core.PluginMenuItemTemplate`: a base class for template items whose `init()` and `trigger()` are empty; inherit it to skip writing both.
- `Core.Variable` / `Core.MainWindow` / `Core.Translater`: type stubs for annotations only, never instantiate them.
- A module-level `destroy()`: called once whenever the plugin is unloaded (`PluginManager.unload` checks `hasattr(module, "destroy")`). Use it for cleanup such as stopping timers, closing windows or flushing state.

## Next steps

- Working examples: [Bundled Plugins](bundled-plugins.md)
- Writing strings: [Localization](localization.md)
- Loading and packaging details: [Plugins](plugins.md)

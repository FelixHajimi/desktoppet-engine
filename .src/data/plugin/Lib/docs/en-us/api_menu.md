# Menu Items and Timed Callbacks

## PluginMenuItemTemplate: menu item base class

Inherit from it and implement the methods you care about. On instantiation it registers itself into the plugin's menu item table.

- `init` the engine does not call it on its own at the moment; the menu is rebuilt on every right click, so call it yourself at a fitting moment when you want the label adjusted
- `trigger` called when the menu item is clicked
- `destroy` called when the plugin is destroyed; suitable for stopping timers and closing windows
- `before` called before an operation with the given id runs; the parameter is the id being executed
- `after` called after an operation with the given id runs; same parameter as above

`before` / `after` are not hooks for a single menu item; they are spectator hooks around one plugin operation, triggered by `execute_action`.

## Classes: declarative menu items

No inheritance needed; just lay out data. This is `api.classes`.

- `ElementItem` clickable menu item; fields `kind` `label` `callback`
- `ContainerItemHead` submenu title; fields `kind` `label`
- `ContainerItem` submenu: a title plus a list of items
- `MenuStructure` the whole menu: lists of submenus and menu items
- `UpdateFuncItem` timed callback; fields `func` `delay` `last_time`

`kind` decides how the entry hangs into the menu:

- `"$"` a plain clickable item, `callback` is any zero-argument function
- `"#"` a menu item template instance, `callback` takes a `PluginMenuItemTemplate` object and a click calls its `trigger`
- `"-"` a separator, `label` and `callback` are unused

Any other value counts as an unknown item, gets one log line and is skipped.

```python
api.menu_structure = [
    api.classes.ElementItem("$", api.T.gt("demo.menu"), my_func)
]
```

A submenu is simply a list nested inside a list:

```python
api.menu_structure = [
    [
        api.classes.ContainerItemHead("$", "Demo"),
        api.classes.ElementItem("$", "First", func_a),
        api.classes.ElementItem("$", "Second", func_b),
    ]
]
```

The labels in the example are hard-coded English; in real code take text with `api.T.gt`.

## UpdateFuncItem: timed callback

`api.update_func` is a list. Append `UpdateFuncItem(func, delay, last_time)` and the main timer calls `func` every `delay` milliseconds. `last_time` is maintained by the engine itself; pass `0` at construction.

```python
api.update_func.append(api.classes.UpdateFuncItem(refresh, 500, 0))
```

Window-style menu items are usually built like this: create the window in `init`, show it in `trigger`, close it in `destroy`, and keep only parameters in the constructor.

[Back to the overview](overview.md)

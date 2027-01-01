# Plugin Entry

## How the entry runs

The engine first reads `enter` from `config.json`, then execs the same-named `.py`. The module receives its `api` before exec, so the entry file can use `api.` directly without importing anything.

The most important thing to do in the entry is hand over the menu:

```python
api.menu_structure = [api.classes.ElementItem("$", api.T.gt("demo.menu"), run)]
```

`menu_structure` is re-read on every right click. All modules of one plugin share the same `api` object, so assigning it in any module takes effect; putting it in the entry only keeps the assembly in one place, it is not a requirement.

## When files multiply

One file per page, accessed through module keys; the key is the path with `.py` removed:

```python
if typing.TYPE_CHECKING:
    from .pages.setting import *

if not api.import_to_self("demo", "pages/setting", globals()):
    raise RuntimeError("the setting page is missing")
```

Names from `setting.py` are then merged directly into the current namespace, so calls need no module prefix.

The fake import is only for the editor and type checking; at runtime the `import_to_self` call below does the work, so the two module keys must match: forward slashes in the key are written as dots in the fake import.

The entry should only do assembly: pull pages in, lay out the menu, append timed callbacks. Put the actual logic in the page modules.

## Lifecycle

Every module of a plugin is exec'd once, and the top-level code in a module is its initialization. Afterwards:

- `init` the engine does not call it automatically right now; call it yourself when a menu item has to adjust to the current state
- `trigger` when a menu item is clicked
- `destroy` when the plugin unloads; stop what must stop and close what must close
- `before` before one plugin operation
- `after` after one plugin operation

If cleanup does not fit naturally on a menu item, register it in `destroy_funcs`:

```python
destroy_funcs.append(stop_timer)
```

## Timed callbacks

Append `UpdateFuncItem(func, delay, last_time)` to `api.update_func`; the main timer calls `func` every `delay` milliseconds. Pass `0` for `last_time` at construction.

## Localization

Put texts in `language.json` and English fallback texts in `fallback.json`; the keys in the two files must match exactly. In code always go through `api.T.gt("demo.menu")`; do not hard-code Chinese into widgets, otherwise that spot will not change when the language switches.

[Back to the overview](overview.md)

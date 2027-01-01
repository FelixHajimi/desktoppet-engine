# API and Module Level Functions

## API: the facade injected into every plugin

No import is needed inside plugin modules; writing `api.` directly refers to it.

- `menu_structure` this plugin's own menu; assigning here merges it into the program menu
- `v` runtime state
- `plugin_manager` plugin manager
- `update_func` timed callback list
- `plugin_id` current plugin id
- `pet_config` pet config
- `setting` engine settings
- `dir_path` data directories
- `data_dir` data directory path
- `left_edge` left edge
- `right_edge` right edge
- `top_edge` top edge
- `bottom_edge` bottom edge
- `T` this plugin's own translater
- `classes` declarative menu items
- `main_window` main window
- `import_to` initialize another plugin's module and report whether it worked
- `import_to_self` initialize a module and merge it into the current namespace, reporting whether it worked
- `restart` soft restart

## Three common entry points

`import_to_self` is used like an import; it returns a boolean so failure can raise early:

```python
if typing.TYPE_CHECKING:
    from .plugin import *

if not api.import_to_self("lib", "plugin", globals()):
    raise RuntimeError("Lib is not available")
```

The `TYPE_CHECKING` block above is a fake import: it does not run at runtime and only gives the editor completion and type annotations. Names such as `Core` and `QtWidgets` are actually injected into the namespace by `import_to_self`, invisible to static analysis; without the fake import the editor reports undefined names everywhere.

The fake import is written exactly like a real import, with the forward slashes in the module key replaced by dots: `pages/setting` corresponds to `from .pages.setting import *`. Pair each `import_to_self` with one fake import, in the same order.

`import_to` only initializes that module and registers it in `sys.modules`; it puts no names into the current namespace, and it returns whether it worked, not the module object:

```python
if not api.import_to("lib", "about"):
    raise RuntimeError("the about module is missing")
```

When the module is already in `sys.modules` it counts as success and is not run again. To use its names, use `import_to_self`; it merges each name with `setdefault`, so objects already present in the current module are never overwritten.

`restart` is a soft restart: the plugin is unloaded and loaded again, and all in-memory runtime state is lost.

## Module level

- `api` the injected API object
- `_menu_items` already created menu items
- `destroy_funcs` cleanup function list
- `destroy` destroy the menu items registered by the plugin, then run the cleanup functions
- `execute_action` wrap one plugin operation, triggering each menu item's `before` and `after` around it

`destroy_funcs` is for registering cleanup of things that are not menu items, such as a global timer. Append a zero-argument function; it is called when the plugin unloads.

`execute_action` suits time-consuming operations that change state:

```python
execute_action(api.plugin_id, reload_plugin)
```

During execution every menu item runs `before`, then `reload_plugin` runs, then `after`. Menu items can use these two hooks to temporarily grey themselves out or restore their state.

[Back to the overview](overview.md)

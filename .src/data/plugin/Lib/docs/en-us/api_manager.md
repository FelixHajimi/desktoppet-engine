# Plugin Manager and Main Window

## PluginManager

`api.plugin_manager` is it. Every plugin is stored in it as a pair of "module plus data".

- `plugins` loaded plugins, a table from id to `(module, data)`
- `main_window` the main window
- `load` load a plugin by id; only loads plugins allowed for the current pet with a matching version
- `unload` unload a plugin by id; destroy the module first, then close the zip
- `reload` unload, then load and initialize again
- `get_plugin` get the `(module, data)` pair by id; returns `default` when missing
- `init` initialize a module specified inside a plugin
- `run_update` run the timed callbacks registered by every plugin
- `join_menu_structure` merge plugin menus into the program menu

## Initializing another module

The third parameter of `init`, `import_list`, is a list of "plugin id plus module key" pairs; those modules are merged into the current namespace before exec. This is the underlying mechanism of `api.import_to` and `api.import_to_self`:

```python
builder = api.import_to(api.plugin_id, "pages/setting")
api.import_to_self(api.plugin_id, "pages/setting", globals())
```

The first line only brings back the module object; the second merges its names into the current namespace.

A module key is the path inside the zip with `.py` removed, separated by forward slashes, and its casing must match the zip exactly.

## Reading files from the plugin zip

The second item returned by `get_plugin` is `PluginData`; its `zip_file` can read the plugin's own files directly:

```python
module, data = api.plugin_manager.get_plugin(api.plugin_id)
text = data.zip_file.read("docs/overview.md").decode("utf-8")
```

Note that this reads the zip, not the source directory, so after changing source you must repackage to see the effect.

## MainWindow

- `v` runtime state
- `plugin_manager` plugin manager
- `missing_movies` missing animations
- `pet` pet widget
- `movie` current animation
- `main_timer` main timer
- `main_func` runs once per timer tick; physics, animations and plugin callbacks all happen here
- `load_movie` switch the animation by file name; does not reload when the name is unchanged

Plugins usually do not need to touch the main window; when needed, get it through `api.main_window`. Do not create your own.

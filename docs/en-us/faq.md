[← Back to the index](index.md)

# FAQ

## Startup

### Startup fails with `FileNotFoundError` naming a folder that starts with `NOTFOUND-`

`load_pet` in `data/setting.json` matched no pet. The engine builds `NOTFOUND-[value]` as the folder name and then fails to read it.

Check the `id` in `data/pets/[pet]/config.json` and make `load_pet` equal it exactly. The folder name itself is irrelevant.

### `TypeError: __init__() missing ... required positional argument`

The pet `config.json` is missing a field. `id`, `name`, `description`, `author`, `icon`, `pet_size`, `load_plugin`, `acceleration`, `elasticity` and `friction` are all required; only the four edges inside `elasticity` and `friction` may be omitted. Compare against the example in [Pet Packs](pet-packs.md).

### Changing `setting.json` has no effect

Launch settings are read once at startup. The PetTools settings page writes them and offers Restart, which calls `api.restart()`; if you edit the file by hand, run the program again.

## Display and animation

### The pet does not move, or sticks to an edge

Three usual causes:

- `acceleration` is `[0, 0]`, so nothing drives it.
- `friction` is too high, so velocity is eaten every frame while touching an edge. Review all four values; horizontal friction is normally `0`.
- Physics is switched off, for example during a drag, after a `phy_sim 0` command, or by a plugin.

Run `state` in the [Command Line](bundled-plugins.md) to see position, velocity, switches and every parameter at once.

### The animation stays on `idle.gif`, even while flying

- The file names must be `moving.gif` and `idle.gif`; the engine requests them by name, so renaming does not work.
- The switch condition is `motion[0] >= 0.001` or `motion[1] >= 0.001`, which only tests positive values. Movement to the left or upward can therefore still count as idle — this is how the current implementation decides, not an asset problem.
- `anim_switch` was turned off; re-enable it with `anim_switch 1`.

### Assets are missing or show the default image

The lookup runs in four steps: the pet's own `resource/image/` → global `movie/` → global `icon/` → `default.gif`. A single wrong letter falls all the way back. Confirm the file sits in `data/pets/[pet]/resource/image/` and that its name matches `idle.gif`, `moving.gif` or the value of `icon`.

### The window icon is still the default

`icon` is a **file name**, not a path, and the file must be in the pet's `resource/image/`. An empty string selects the global `default.gif`.

## Plugins

### A plugin's menu does not appear

Check in order:

1. Is the plugin id present in the pet's `load_plugin`?
2. Does `config.json` inside the plugin's zip carry exactly the same `id`?
3. Has the plugin been zipped? The engine reads only zips; a source folder alone is never loaded.
4. Does the entry file assign `api.menu_structure`? Without an assignment there is no menu.
5. Does `config.json` name the entry as a **module without `.py`** (`"enter": "enter"`)? Writing `enter.py` makes the engine look for `enter.py.py`, and `init()` returns `False`.
6. With a typo or duplicate id, only the first match loads; see [Plugins](plugins.md).

### I edited the plugin but nothing changed

Plugins are read from the zip, so editing the source folder does nothing. Repack over the same zip and restart, or call `api.plugin_manager.reload(id)` to make the engine run its unload and load steps again.

A common mistake is packaging an extra directory level, which puts `config.json` outside the zip root where the engine cannot see it.

### `from .plugin import *` fails in the entry file

The engine no longer registers `plugin.py` as a submodule, so this line raises `ModuleNotFoundError` at runtime. Fetch it explicitly instead:

```python
if not api.import_from("lib", "plugin", globals()):
    raise RuntimeError("Lib is not available")
```

Keep `from .plugin import *` under `if typing.TYPE_CHECKING:` for editor completion only. `import_from` reads only `<key>.py` in the zip **root**; files in subdirectories are unreachable.

### `print` output is invisible

Standard output only exists when the program is launched from a terminal with `python run.py`. Double-clicking or running a packaged executable has no console. Switch debugging to `logging`: the engine has already configured its handlers, so records land under `data/log/`, see Logging in [Getting Started](getting-started.md).

### Where do I look when something breaks

Start with `data/log/last.log`, the full record of the current run. If the program died during startup and `last.log` is empty, read the hourly `YYYY-MM-DD-HH.log` next to it, which keeps `WARNING` and above.

A `Missing translation key` line means some text key never made it into `language.json`; each key is reported once.

### `api.translater` returns my fallback instead of a translation

The plugin zip has no `language.json`, so the translator is backed by an empty map: every `gt` / `ffm` lookup falls through to the `fallback` you pass and the missing key is logged once. Ship the file to get real strings.

### Do plugins affect each other?

Yes. All plugins share one process and one `api.main_window` with no isolation or sandbox, so a plugin can change global state or even unload another plugin. Install only plugins from sources you trust.

## Other

### Switching to Chinese did nothing

`language` in `setting.json` must be exactly `zh-cn`. When a key or a language is missing the engine falls back to `en-us`, and then to the hard-coded literal, see [Localization](localization.md).

### The pet shows up on a second monitor or is hidden behind the taskbar

The engine uses only the **primary screen's available geometry** (`availableGeometry`, taskbar excluded), so the pet never covers the taskbar and never leaves the primary screen. Moving it to another monitor currently requires changing the engine.

### The app exits immediately without any window

The pet's `version` list does not contain the engine version. On reading the pack config the engine checks its own `VERSION` (`pre-0.0`) and calls `sys.exit()` without a message when it is missing. Add the version and start again, see [Pet Packs](pet-packs.md).

### Where is the packaging helper

The packaging helper now lives at `.src/package.py` and is committed: run `python package.py` from `.src` to rebuild every plugin zip. `.gitignore` still excludes every `_*` path, so files such as `_test.py` stay out of version control. Packaging rules are in [Plugins](plugins.md).

### Startup fails on Windows 7

`PySide6` does not support Windows 7. Install `PyQt5` and keep `qtpy`; no engine change is needed, see [Getting Started](getting-started.md).

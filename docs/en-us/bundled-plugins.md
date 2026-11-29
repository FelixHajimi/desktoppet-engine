# Bundled Plugins

Four plugins ship under `data/plugin/`, each with its source folder and a built zip side by side. The sample pet `Test` loads `test` and `devtools`; the other two work but are not loaded by default.

| Folder | Id | Purpose |
|---|---|---|
| `Test` | `test` | A message submenu demonstrating nested submenus and four dialogs |
| `CommandLine` | `command-line` | A console running one engine command per line, for live tuning |
| `DevTools` | `devtools` | A plugin panel to load, unload, reload and inspect configs |
| `_Template` | `template` | A blank starting point with full annotations |

## Test: the smallest menu example

The context menu gains a "Message" submenu with four dialogs:

| Item | Dialog |
|---|---|
| Information | `QMessageBox.information` |
| Warning | `QMessageBox.warning` |
| Error | `QMessageBox.critical` |
| Question | `QMessageBox.question` |

Its source demonstrates three things: naming a submenu with `ContainerItemHead`, packing several `#` items into one submenu, and routing labels through the translator. It is the best first reference.

## CommandLine: live tuning

Choosing "Command Line" opens a 300×300 window with a multi-line input on top and an "Execute" button below. One command per line, arguments separated by spaces; edit and press Execute again as often as needed.

### Commands

| Command | Effect |
|---|---|
| `pos x y` | Set the window position |
| `motion x y` | Set the velocity |
| `phy_sim 0/1` | Enable or disable physics |
| `size w h` | Resize the window, animation and `pet`, and update `pet_size` |
| `acc x y` | Set acceleration |
| `ela top bottom left right` | Set the four elasticity values |
| `fri top bottom left right` | Set the four friction values |
| `reset` | Return to the default position, clear velocity, reset cursor state and re-enable physics |
| `anim file.gif` | Switch animation through the asset lookup |
| `movie path` | Play an animation file by path |
| `frame n` | Jump to a frame |
| `pause 0/1` | Pause or resume the animation |
| `anim_switch 0/1` | Enable or disable idle/moving switching |
| `hide 0/1` | Hide or show the window |
| `state` | Print the full runtime state, including the whole pet config |
| `log text` | Print text |
| `wait ms` | Delay before the next line |

Unknown command names are silently ignored and do not stop the remaining lines.

### Placeholders

Arguments may contain placeholders that are substituted before evaluation:

| Placeholder | Value |
|---|---|
| `$pos` / `$pos.0` / `$pos.1` | Position / x / y |
| `$motion` / `$motion.0` / `$motion.1` | Velocity / x / y |
| `$phy_sim` | Physics switch |

Substituted text is evaluated to the type the argument expects, falling back to `0`, `[]` or `False` on failure. The usual pattern is changing one axis only:

```
motion $motion.0 5
```

This keeps the current horizontal velocity and sets the vertical one to `5`. Together with `wait` you can script short sequences:

```
phy_sim 0
size 96 96
wait 200
phy_sim 1
state
```

## DevTools: plugin management

Choosing "DevTools" opens a 720×440 window: a table of plugins on the left, config details on the right, and a log at the bottom.

| Column | Meaning |
|---|---|
| `Id` | Plugin id |
| `Name` | Plugin name from `config.json` |
| `Loaded` | `yes` or blank |

Available actions:

- **Load**: find the zip by id, register it with the engine, run the entry file, and append the id to the pet's `load_plugin`.
- **Unload**: drop the engine record, clear that plugin's modules from `sys.modules`, and remove the id from `load_plugin`.
- **Reload**: unload then re-read and re-run the entry file; use it to verify a rebuilt zip.
- **Refresh**: rescan loaded plugins and zips on disk.
- **All plugins**: with this checked, Load / Unload / Reload apply to every plugin except DevTools itself.
- **Double-click a row**: shows that plugin's `config.json` in the detail pane.

It refuses to operate on itself, so the panel cannot uninstall itself. Candidates come from loaded plugins plus zips in `data/plugin/` and every pet's `plugin/` folder, so an unloaded plugin can still be loaded from here.

## _Template: copy and go

`_Template` is a minimal working plugin: a single `HelloWorld` template item that pulls its text through the translator and prints to standard output. It also carries an annotated `plugin.py` stub so the editor completes `api`, `Core` and the rest.

Steps:

1. Copy the `_Template` folder, rename it and **drop the underscore** (underscore folders are skipped by the packaging helper and are not meant for distribution).
2. Update `config.json`: `id`, `name`, `description`, `author`.
3. Rewrite the menu items and behavior in `enter.py`, adding a `language.json` if needed.
4. Zip it into `data/plugin/` and add the new id to the pet's `load_plugin`.

The engine reads only zips, so a source folder without an archive is never loaded; packaging rules are in [Plugins](plugins.md).

## Next steps

- Write your own: [Plugins](plugins.md), [Plugin API](plugin-api.md)
- Menu text: [Localization](localization.md)
- Plugin missing: [FAQ](faq.md)

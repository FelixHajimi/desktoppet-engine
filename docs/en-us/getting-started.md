[← Back to the index](index.md)

# Getting Started

## Requirements

- Python 3.8 or newer. All annotations use the `typing.` form, so no 3.9+ syntax is required.
- `qtpy` plus one Qt binding it supports: `PySide6`, `PyQt5`, `PySide2` or `PyQt6`.

```bash
pip install PySide6 qtpy
```

Windows 7 cannot install PySide6, so use a binding that still supports it:

```bash
pip install PyQt5 qtpy
```

`qtpy` picks whichever binding is installed; the code itself does not need to change.

## Running

Source and runtime data both live under `.src/`. Start from that directory, otherwise the relative `data/` paths resolve somewhere else:

```bash
cd .src
python run.py
```

On first launch the engine fills in any missing directory skeleton, then loads the pet. The skeleton it creates is:

```tree
data/
├─ setting.json                        {"load_pet": "test", "language": "en-us"}
├─ language.json                       {}
├─ log/                                runtime logs
├─ pets/
├─ plugin/
└─ resource/image/
   ├─ icon/
   └─ movie/
```

Directories are only created when absent, so existing files are never overwritten. No pet is included in the skeleton; you add one yourself, see [Pet Packs](pet-packs.md).

## Launch settings

`data/setting.json` holds two fields:

```json
{
    "load_pet": "test",
    "language": "zh-cn"
}
```

| Key | Description |
|---|---|
| `load_pet` | The `id` of the pet to load. The engine walks every folder under `data/pets/`, reads its `config.json` and compares that `id`; the folder name does not have to match |
| `language` | UI language code such as `zh-cn` or `en-us`, used by the menus, the About dialog and every plugin |

When `load_pet` matches nothing, the engine builds a non-existent directory name from it and fails to read that directory, so the program cannot start. The value must equal some pet's `id`.

## Logging

Logs are written under `data/log/`. The root logger is set to `DEBUG` at startup and each handler has its own floor:

| Target | Content |
|---|---|
| `last.log` | Everything from this run; truncated and rewritten on every start |
| `YYYY-MM-DD-HH.log` | `WARNING` and above only, one file per hour, where failures of the same day pile up |
| `stderr` | Every `DEBUG` record mirrored to the console when one exists, so starting from a terminal shows the log live |

Each record is `[level]<source file>(time)` followed by the message on its own line, so `last.log` is the file to read straight through and the hourly one is where you go back to the run that failed.

Startup also prunes old logs: `last.log` is set aside, the rest are sorted by modification time and deleted from the oldest end until at most 10 remain. That means 10 hourly files plus `last.log`, 11 in total.

The first record of every run is a `Startup:` line listing the version, the pet id, the UI language and the four screen edges. On a crash `app.py` catches the exception and writes the full traceback into `last.log`. The console handler is only attached when `stderr` exists, so a windowed build simply loses that copy.

## Window behavior

- Frameless, transparent, always on top. No title bar and no resize grips; the size is exactly the pet's `pet_size`.
- Movement is confined to the primary screen's available geometry (`availableGeometry`, taskbar excluded). With multiple monitors only the primary one counts.
- The starting position is `((right_edge - 128) / 2, bottom_edge - 128)`. The `128` is a hard-coded initial offset and unrelated to `pet_size`.
- The window title is the pet's `name`; the window icon is the pet's `icon`, falling back to the global `default.gif`.

## Interaction

| Action | Behavior |
|---|---|
| Hold the left button and drag | Physics pauses and the cursor becomes a grabbing hand; the window follows the cursor while each frame's movement is recorded as velocity |
| Release the left button | Physics resumes and the window flies off with the velocity of the last drag segment |
| Right-click | Opens the menu: Exit, About, then one group of items per loaded plugin |

The About dialog lists the pet's `id`, `name`, `description`, `author`, `icon`, `version`, `pet_size`, `load_plugin`, plus the full `acceleration`, `elasticity` and `friction` values. It is the first place to look when tuning physics.

## Next steps

- New assets or physics tuning: [Pet Packs](pet-packs.md)
- Additional behavior: [Plugins](plugins.md) and [Plugin API](plugin-api.md)
- Switching or adding a language: [Localization](localization.md)
- Startup errors: [FAQ](faq.md)

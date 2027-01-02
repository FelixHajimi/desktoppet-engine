# DesktopPet-Engine

[![GitHub Repo stars](https://img.shields.io/github/stars/FelixHajimi/desktoppet-engine?style=social)](https://github.com/FelixHajimi/desktoppet-engine)
[![GitHub forks](https://img.shields.io/github/forks/FelixHajimi/desktoppet-engine?style=social)](https://github.com/FelixHajimi/desktoppet-engine)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

A lightweight desktop pet engine built on Qt (through `qtpy`). A frameless, always-on-top, transparent window that falls with gravity, bounces off screen edges, survives being thrown with the mouse, and plays GIF animations. Pets are plain data; everything else comes from zip-packaged Python plugins.

---

## Features

**For users**

- **Desktop pet** — falls with gravity, bounces off the screen edges, slows down by friction
- **Drag and throw** — release the left button and it keeps the velocity of your gesture
- **State animation** — idle and moving animations switch automatically with the current velocity
- **Right-click menu** — Exit, About, and one menu group per loaded plugin
- **Always on top** — never hidden behind other windows
- **Localization** — Chinese and English, switched by one setting

**For developers**

- **Pet packs are data only** — a `config.json` plus a few GIFs, no code required
- **Tunable physics** — acceleration, per-edge elasticity and per-edge friction
- **Zip plugin system** — plugins are Python packages loaded from the zip into memory, never extracted to disk
- **Declarative menus** — a plugin publishes its menu through a single list structure
- **Runtime logs** — one file per run plus hourly files for warnings and errors, under `data/log/`

---

## Requirements

- Python 3.8 or newer
- `qtpy` and one Qt binding it supports (`PySide6`, `PyQt5`, `PySide2` or `PyQt6`)

```bash
pip install PySide6 qtpy
```

On Windows 7, use a binding that still supports it, for example `pip install PyQt5 qtpy`.

---

## Quick Start

```bash
cd .src
python run.py
```

The engine creates the missing `data/` skeleton on first launch, then loads the pet named by `data/setting.json` → `load_pet`.

```tree
.src/
├─ run.py                  entry point, registers the package
├─ app.py                  directory skeleton, Qt application, event loop
├─ init.py                 reads setting.json and the pet config
├─ window.py               window, animation and main loop
├─ physics.py              per-frame physics step
├─ plugin_manager.py       plugin loading and unloading
├─ common/                 shared config models, menu items, paths, state
└─ data/
   ├─ setting.json           launch settings
   ├─ language.json          engine UI strings
   ├─ log/                   runtime logs
   ├─ pets/[pet]/            config.json + resource/image
   ├─ plugin/                global plugins, as .zip
   └─ resource/image/        fallback assets: icon/ and movie/
```

---

## Documentation

Detailed guides live under [`docs/en-us/`](docs/en-us/index.md): getting started, pet packs, plugins, the plugin API, bundled plugins, localization and a FAQ.

---

## Packaging Plugins

Plugins are read only from `.zip` files under `data/plugin/`. Keep the source folder for editing, but ship the archive next to it, named after the folder: the contents must sit at the archive root, so `config.json` and `enter.py` are directly inside `Test.zip`.

Folders starting with `_` are templates and are not meant to be shipped. The repository ships `package.py`: run `python package.py` from `.src` and it clears stale zips, then repacks every folder not starting with `_` into an archive of the same name.

---

## License

Apache License 2.0. See [LICENSE](LICENSE) for the full text.

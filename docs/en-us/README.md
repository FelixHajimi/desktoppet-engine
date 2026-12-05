# Desktop Pet Engine Documentation

These pages describe the current `dev` implementation: a Qt-based desktop pet runtime where pets are data packs and capabilities come from zip-packaged plugins.

## Contents

| Page | Covers |
|---|---|
| [Getting Started](getting-started.md) | Requirements, running, launch settings, log files, window behavior and interaction |
| [Pet Packs](pet-packs.md) | Every field of the pet `config.json`, asset lookup order, physics model and tuning |
| [Plugins](plugins.md) | Plugin package layout, `config.json`, load and unload flow, precedence, logging, packaging |
| [Plugin API](plugin-api.md) | The injected `api` object, menu structure, runtime state, translator, screen edges |
| [Bundled Plugins](bundled-plugins.md) | The single shipped plugin `Lib`: shared classes and templates for plugin development |
| [Localization](localization.md) | The two language tables, fallback rules, adding a language |
| [FAQ](faq.md) | Startup failures, plugins not showing up, animations not switching, log hunting and more |

## Suggested reading order

- Just want a pet on screen: start with [Getting Started](getting-started.md), then swap assets following [Pet Packs](pet-packs.md).
- Writing a plugin: read [Plugins](plugins.md), then [Plugin API](plugin-api.md); [Bundled Plugins](bundled-plugins.md) has the type base to copy.
- Something is broken: go straight to the [FAQ](faq.md).

## Terms

- **Pet**: a pack under `data/pets/` that defines appearance, size, physics parameters and which plugins to load.
- **Plugin**: a zip under `data/plugin/`; once loaded it contributes items to the right-click menu.
- **`api`**: the object the engine injects while loading a plugin, and the plugin's only gateway into the engine.

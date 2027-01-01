# Configs and Directories

These classes are all `@dataclass`; their fields are exactly the things they hold at runtime. Plugins only read them, do not write into them.

## Setting: engine settings

- `load_pet` id of the pet loaded at startup
- `language` interface language

## PetConfig: pet config

Comes from `data/pets/<pet>/config.json`; plugins get it through `api.pet_config`.

- `id` pet id
- `name` pet name
- `description` localized description
- `author` author
- `icon` icon file name
- `version` engine versions this pet supports; must include the current engine version
- `pet_size` pet size, two numbers for width and height
- `load_plugin` plugin ids loaded at startup
- `acceleration` acceleration in each direction
- `elasticity` elasticity coefficient in each direction
- `friction` friction in each direction

## PluginConfig: plugin config

Comes from `config.json` inside the plugin zip.

- `id` plugin id
- `name` localized plugin name
- `description` localized description
- `author` author
- `version` engine versions this plugin supports; must include the current engine version
- `allow_load` pets allowed to load it; `*` means unrestricted
- `enter` entry module name

## PluginData: plugin runtime data

- `id` plugin id
- `config` plugin config
- `zip_file` plugin zip object
- `modules` initialized module names
- `api` API object injected into it

## PluginModule: plugin module object

A subclass of `types.ModuleType` with one extra `api: API` field. Every plugin module receives its api before it is exec'd, so calls starting with `api.` work directly inside the module, with no import needed.

## Image: resource table

- `icon` table from icon names to file names
- `movie` table from animation names to file names

## Resource: resource directory

- `image` image directory together with its Image

## Pet: pet resources

- `plugin` pet plugin directory together with the plugin list
- `resource` resource directory
- `config` config file path

## DirPath: data directories

- `log` log directory
- `pet` pet directory together with Pet
- `plugin` plugin directory together with the zip list
- `resource` resource directory
- `language` language table path
- `setting` settings file path

Fields such as `pet` and `plugin` are "path plus object" pairs; to get the path use `api.dir_path.plugin[0]`.

[Back to the overview](overview.md)

# Plugin Config

Every plugin zip root must contain a `config.json`; the engine uses it to decide whether the plugin can be loaded into the current pet.

- `id` plugin id, unique across the program and also the module name prefix
- `name` localized plugin name
- `description` localized description
- `author` author
- `version` plugin version, three numbers
- `allow_load` pet ids allowed to load it; `*` means unrestricted
- `enter` entry module name, usually `enter`

The most minimal example:

```json
{
    "id": "demo",
    "name": { "en-us": "Demo", "zh-cn": "..." },
    "description": { "en-us": "A small demo plugin", "zh-cn": "..." },
    "author": "you",
    "version": [1, 0, 0],
    "allow_load": ["*"],
    "enter": "enter"
}
```

Localized fields are keyed by language code; the `zh-cn` in the example is only a placeholder.

## Two easy-to-cross lines

`id` determines module names. Plugin modules live in `sys.modules` as `plugin_<id>` followed by the module key, so characters in the id must be valid Python identifiers; avoid hyphens and dots.

If `allow_load` does not admit the current pet, loading fails directly and the log only shows a single `false`, which looks like a broken plugin. Test with `["*"]` first and narrow it down before release.

The file pointed to by `enter` must exist; otherwise initialization is empty and the menu never appears.

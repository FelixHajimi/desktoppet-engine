[← Back to the index](index.md)

# Localization

Text is split into two layers: the engine's own strings live in `data/language.json`, and each plugin's strings live in its own `language.json` inside the zip. Both use the same lookup rules.

## Language codes

`language` in `data/setting.json` selects the current language. Two are built in:

| Code | Language |
|---|---|
| `zh-cn` | Simplified Chinese |
| `en-us` | English |

The code is just a string, so a new language needs no engine change — only new entries in the tables.

## Engine strings: data/language.json

The file is a dictionary of "key → per-language text":

```json
{
    "menu.exit": {
        "zh-cn": "退出",
        "en-us": "Exit"
    }
}
```

Keys the engine uses:

| Key | Where it appears |
|---|---|
| `menu.exit` | The Exit entry in the context menu |
| `menu.about` | The About entry in the context menu |
| `about.title` | Prefix of the About dialog title |
| `about.id` / `name` / `description` / `author` / `version` / `icon` / `pet_size` / `load_plugin` | Field labels in the About dialog |
| `about.acceleration` / `elasticity` / `friction` | Physics paragraphs in the About dialog |
| `direction.top` / `bottom` / `left` / `right` | Edge names inside the physics paragraphs |
| `log.*` | Log messages such as `log.startup`, `log.plugin.inited` or `log.physics.invalid`, filled through `Translater.gt` with `{placeholder}` values |

The file is created as `{}` on first launch, and every key is optional: missing ones fall back to the English literal hard-coded in the engine. `log.*` behaves the same way — the record is still written, just in English.

## Plugin strings: language.json

Ship a `language.json` next to `config.json` inside the plugin zip, in the same format:

```json
{
    "example.menu": {
        "zh-cn": "你好，世界！",
        "en-us": "Hello world!"
    },
    "example.message": {
        "zh-cn": "你好，世界！",
        "en-us": "Hello world!"
    }
}
```

Plugins read it through `api.translater`:

```python
translator = api.translater
label = translator.gt("example.menu", "Hello world!")
```

Convention: prefix keys with the plugin id or a stable prefix (for example `example.menu`, `example.count`). Each plugin reads only its own `language.json` and tables are never shared across plugins, so a duplicate key cannot leak into another plugin; the prefix is for clarity in logs, error messages and when copying code between packages.

## Fallback rules

`gt(key, fallback)` tries, in order:

1. the text for the current `language`;
2. the text for `en-us`;
3. the `fallback` string passed by the caller.

If the key is absent altogether, `fallback` is used. Its default is an empty string, so always pass one unless an empty label is acceptable.

A plugin without `language.json` still gets a translator, backed by an empty map. The lookup falls straight through to step 3 and returns your `fallback`, and the missing key is logged once.

## Adding a language

1. Put the new code in `language` in `data/setting.json`, for example `ja-jp`.
2. Add that language to every key in `data/language.json`; anything left out falls back to `en-us` per field.
3. Add the same language to each plugin's `language.json`.

A pet's `description` in `config.json` is also a "language → text" map. The About dialog picks the current `language` and falls back to `en-us`; that logic belongs to the engine, plugins cannot change it.

## Relation to pet metadata

A pet's `name` is a single string and is not localized; only `description` is. To make the name follow the language, implement it in a plugin (for example by setting the window title), since the engine exposes no field for it.

## Next steps

- Using the translator in plugins: [Plugin API](plugin-api.md)
- Package layout and entry file: [Plugins](plugins.md)
- Language not applied: [FAQ](faq.md)

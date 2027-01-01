# Translater

## Translater

Every plugin has its own translater; `api.T` is it. It reads `language.json` and `fallback.json` inside the plugin zip: when the current language has no entry for a key it falls back to `en-us` inside `language.json` first, and only a key missing from the text table entirely reaches `fallback.json`.

- `text_map` localized texts, a table from keys to language tables
- `fallback_map` English fallback, a table from keys to English text
- `language` current language
- `missing_keys` keys already reported as missing, used to avoid spamming the same key
- `configure` swap the text tables and language in place and clear `missing_keys`, without creating a new instance
- `find_from_item` take the current language from one localized text item; alias `ffi`
- `find_from_map` take one text by `text_key`; alias `ffm`
- `get_text` take one text and fill placeholders; the parameter is `text_key`, alias `gt`

All three methods have aliases; the code convention is the short form: `api.T.gt("demo.tip", name="doubao")`.

## Lookup order

`gt` looks in `text_map` first: if the key is there but the current language is missing, it falls back to `en-us` inside the same entry; only when the whole key is absent from `text_map` does it try `fallback_map`, and when neither has it, it returns a marker string prefixed with `fallback:` and records the key in `missing_keys`. So a missing English entry never crashes the plugin; it only leaves a searchable marker.

Missing keys are logged in plain words, so you can grep `data/log/` for them:

- in the text table only, fallback has it: `No translation for <key>, using the fallback text`
- missing in both: `<key> has no translation and no fallback text, showing a placeholder`

Each key is reported once, so the log does not flood.

## The two files

`language.json` is grouped by language:

```json
{
    "demo.tip": {
        "en-us": "Hello {name}",
        "zh-cn": "..."
    }
}
```

One key per language; values may contain placeholders.

`fallback.json` is flat, one English value per key, and its keys must match `language.json` exactly:

```json
{
    "demo.tip": "Hello {name}"
}
```

Placeholders use curly braces; keep names short and all lowercase. The key parameter of `gt` and `ffm` is `text_key`, so `{key}` stays available as a placeholder.

## Changing language

When the engine changes language it calls `configure` with the new tables and language code. The `api.T` inside a plugin is still the same object, so plugins do not need to listen for language changes themselves; calling `gt` again gives the new text.

[Back to the overview](overview.md)

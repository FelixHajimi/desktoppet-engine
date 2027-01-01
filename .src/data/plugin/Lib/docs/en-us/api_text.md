# Translater

## Translater

Every plugin has its own translater; `api.T` is it. It reads `language.json` inside the plugin zip and falls back to `fallback.json` when the requested language is missing.

- `text_map` localized texts, a table from keys to language tables
- `fallback_map` English fallback, a table from keys to English text
- `language` current language
- `missing_keys` keys already reported as missing, used to avoid spamming the same key
- `configure` swap the text tables and language in place, without creating a new instance
- `find_from_item` take the current language from one localized text item; alias `ffi`
- `find_from_map` take one text by key; alias `ffm`
- `get_text` take one text and fill placeholders; alias `gt`

All three methods have aliases; the code convention is the short form: `api.T.gt("demo.tip", name="doubao")`.

## Lookup order

`gt` first checks `text_map`, then `fallback_map`; if neither has the key it returns a marker string prefixed with `fallback:` and records the key in `missing_keys`. So a missing English entry never crashes the plugin; it only leaves a searchable marker.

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

Placeholders use curly braces; keep names short and all lowercase.

## Changing language

When the engine changes language it calls `configure` with the new tables and language code. The `api.T` inside a plugin is still the same object, so plugins do not need to listen for language changes themselves; calling `gt` again gives the new text.

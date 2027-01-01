# Help page

`Lib.help` is the document system itself: a tree on the left, one Markdown page on the right, both in a `QSplitter`, and one more layer of tool window on top of that is the "Lib Documents" window users see.

## Constants

| Name | Value | Purpose |
|---|---|---|
| `DOC_INDEX` | `docs/index.json` | Path of the table of contents inside the zip |
| `DOC_DIR` | `docs` | Document root |
| `DEFAULT_LANGUAGE` | `en-us` | Used when the index has no tree for the current language |

## Reading documents out of the zip

`read_doc(path)` never touches the disk: it takes the plugin runtime data from `api.plugin_manager.get_plugin(api.plugin_id)` and calls `zip_file.read(path)` directly, then decodes UTF-8. The documents sit inside the zip next to the code and are never extracted.

- no runtime data for the plugin: log `lib.doc.p_miss` and return `None`
- unreadable entry or broken encoding: log `lib.doc.read_fail` and return `None`

## Index and language

`load_index()` reads `docs/index.json` and hands the text to `parse_index()`; anything that is not a top-level dict counts as empty, and the window simply shows nothing.

`select_language(index)` picks the tree to use: `api.T.language` first, `en-us` when that language is missing from the index, the first key in the index as a next step, and `en-us` as the final fallback.

`translate(node, language)` rewrites one entry:

- recurse into `children`
- replace `key` with the text of `api.T.gt(key)` and put it into `label`
- prefix `file` with `docs/<language>/` to get the real path; a group node without a file keeps `None`

`load_nodes(index=None, language=None)` returns the top-level list and can compute both inputs itself when they are omitted.

## The widget

`HelpPage` is a `QWidget`:

- a horizontal `QSplitter` with `Tree` on the left and `Markdown` on the right
- stretch factors `0` and `1`, initial widths `[200, 740]`
- `tree.chosen` goes to `show_doc`, so clicking the tree switches pages
- `view.anchorClicked` goes to `follow_link`, so in-page links switch pages
- after building it logs `lib.doc.built` with the number of top-level nodes

`show_doc(path)` shows a `lib.doc.miss` placeholder when the file cannot be read; when it can, it first moves `current_dir` to the folder of that document and then calls `set_markdown`.

`follow_link(url)` only accepts links ending in `.md`: anything else logs `lib.doc.link_out` and is ignored, never handed to the system browser. A `.md` link is joined onto `current_dir`, normalised with `normpath` and turned back into forward slashes before `show_doc`. That is why in-page links are plain relative file names and keep working when folders move.

## The tool window

`HelpWindow(HelpPage)` adds exactly three things: the title from `lib.doc.win`, the flags `Tool | WindowTitleHint | WindowCloseButtonHint`, and a size of 940x640.

`docs_window()` is a module-level singleton: `_docs_window` is created on first use and handed out every time after that. That is how `Lib.about` swaps its overview window for the document window, so closing the document window and clicking About again still returns the same instance, merely shown again.

```python
api.import_to_self("lib", "help", globals())

window = docs_window()
window.show()
```

## Dependencies

```python
api.import_to_self("lib", "plugin", globals())
api.import_to_self("lib", "markdown", globals())
api.import_to_self("lib", "tree", globals())
```

`plugin` provides `api` and the `Core` names, `markdown` the rendering widget, `tree` the `parse_index` helper and `Tree`. With any of the three missing the page cannot be built.

[Back to the overview](overview.md)

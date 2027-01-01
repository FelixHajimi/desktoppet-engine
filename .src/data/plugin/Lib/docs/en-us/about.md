# About window

`Lib.about` holds a single function, `about()`, and that function builds the small window behind the "About Lib" entry in the right-click menu.

## What the window looks like

- A `QWidget` with no parent (`QtWidgets.QWidget(None)`), window flags `Tool | WindowTitleHint | WindowCloseButtonHint`, so it is a standalone tool window
- Title from `lib.about.title`
- Minimum width 420, a vertical layout, and only two pieces of content
- A `QLabel` showing `lib.about.over`, word wrap on, text selectable with the mouse
- A second `QLabel` holding an `<a href="docs">` link whose text comes from `lib.about.more`; `setOpenExternalLinks(False)`, so clicking it never opens the system browser

```python
api.import_to_self("lib", "about", globals())

about()
```

## What happens on click

The link emits `linkActivated`, wired to `open_docs()`:

1. call `docs_window()` to get the document window (the single `HelpWindow`)
2. `show()`, `raise_()`, `activateWindow()` so it comes to the front
3. close this small window and log a `lib.about.open` debug line

The window itself logs `lib.about.show` when it opens. Both keys are debug only and show up in `last.log`.

## Dependencies

Two lines at the top of the module:

```python
api.import_to_self("lib", "plugin", globals())
api.import_to_self("lib", "help", globals())
```

So taking `about` also pulls in `help`, which in turn pulls in `markdown` and `tree`. All of it lives in the same zip, nothing extra to package.

## Building your own

To change the wording, edit `lib.about.over` and `lib.about.more` in `language.json` / `fallback.json`, no code change needed. To change the layout, write another function along these lines and open the document window through `docs_window()`; that singleton is the public entry point `help` offers.

[Back to the overview](overview.md)

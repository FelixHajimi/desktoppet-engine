# Render Markdown Directly

`Markdown` in `Lib.markdown` is a subclass of `QTextBrowser`. Rendering is done by `QTextDocument.setMarkdown()`; **there is no HTML layer in between**: Markdown text goes in and a formatted page comes out.

## Usage

```python
api.import_to_self("lib", "markdown", globals())

view = Markdown()
view.set_markdown("# Title\n\n- one item\n- another")
```

Reading from a file is just as direct:

```python
view.load_markdown("README.md")
```

`set_markdown` scrolls back to the top once the text is in; `load_markdown` returns a boolean telling whether the read worked, and on failure the page stays exactly as it was instead of turning half blank.

## Links

`Markdown` does not navigate by default: `setOpenLinks(False)` and `setOpenExternalLinks(False)`. Clicking a link only emits the `anchorClicked` signal; the caller decides what to do.

The documentation window uses it this way: links pointing to `*.md` switch pages, while other links are only logged and never launch the system browser.

```python
view.anchorClicked.connect(my_handler)
```

## Styling

Headings, lists, block quotes and code blocks in Markdown are laid out by the parser built into `QTextDocument`; no custom CSS is needed. A `Markdown` widget is created frameless, with a document margin of 16 and word-boundary-first wrapping; to adjust padding use `document().setDocumentMargin()`, and to change wrapping use `setWordWrapMode()`.

## Warm-up

The first widget creation is the slowest: fonts, layout and the style engine are all cold. `warm_up()` first renders a small page that nobody sees completely (including one `grab()` to get the first paint out of the way), then discards the widget:

```python
warm_up()
```

Call it during plugin initialization, for example in the entry file before the menu is laid out. Measured at about 0.6 to 1 second for this one pass; afterwards creating each widget and rendering a page takes only 20 to 40 milliseconds.

## Keep Chinese out of code blocks

Here is the pitfall: indented code blocks (four spaces), fenced code blocks and backtick-wrapped fragments are all typeset as code with a monospace font. Monospace fonts usually lack Chinese glyphs, so every Chinese character falls back font by font; a thousand-character Chinese code block measured 2 to 4 seconds, while the same content as normal prose takes only 20 to 40 milliseconds, two orders of magnitude faster.

So write documentation following these rules:

- Put Chinese only in prose or list items; the sole exception is a short explanation immediately after an identifier
- Put only identifiers, paths and commands inside backticks, never Chinese
- No Chinese comments or Chinese values inside code samples; put explanations outside the code block
- Use nested lists for tree-like hierarchies instead of four-space indentation pretending to be a code block

The check is simple: if Chinese characters appear inside backticks or a fence, you have hit the pitfall.

[Back to the overview](overview.md)

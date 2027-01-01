# Lib Overview

Lib is the **plugin standard library** of the desktop pet engine. All it puts up is one About Lib entry in the right-click menu plus one small overview window, nothing else, and it provides two kinds of things:

- A set of base classes, data classes and API types for plugins (`Core` / `API`)
- A ready-made help page: a document tree (`Lib.tree`), a Markdown reader (`Lib.markdown`), and the help page `Lib.help` that puts the two together

A plugin only needs one line to use it:

```python
api.import_to_self("lib", "plugin", globals())
```

Add one more line for the Markdown reader:

```python
api.import_to_self("lib", "markdown", globals())
```

`import_to_self` merges the names from the target module into the current module, so afterwards you can use `Core`, `QtWidgets`, `Markdown` and the rest directly, without writing `from ... import ...`.

The cost is that static analysis cannot see those names. Every `import_to_self` therefore needs a fake import inside `typing.TYPE_CHECKING` in front of it, just for editor completion and type annotations. See "API and module level functions" for the pattern.

## Positioning

Lib is **not** a feature plugin for end users and has no main interface. The only thing users see is the "About Lib" entry in the right-click menu. It opens a small overview dialog, and clicking through from there reaches these documents.

## Documentation navigation

- [Configs and directories](api_core.md)
- [Menu items and timed callbacks](api_menu.md)
- [Runtime state](api_var.md)
- [Translater](api_text.md)
- [Plugin manager and main window](api_manager.md)
- [API and module level functions](api_api.md)
- [Render Markdown directly](markdown.md)
- [About window](about.md)
- [Help page](help.md)
- [Document tree](tree.md)
- [Plugin config](plugin_config.md)
- [Plugin entry](plugin_enter.md)

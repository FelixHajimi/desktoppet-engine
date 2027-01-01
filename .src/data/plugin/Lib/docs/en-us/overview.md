# Lib Overview

Lib is the **plugin standard library** of the desktop pet engine. It publishes no menu of its own and touches no window; it only provides two kinds of things:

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

## What next

- To look up the fields of a class, read the group under "Public classes and methods", split by configs, menu items, state, translater, manager and API
- To render Markdown inside your own plugin, read "Markdown reader"
- To write a new plugin, read "Plugin config" and "Plugin entry" under "Plugins"

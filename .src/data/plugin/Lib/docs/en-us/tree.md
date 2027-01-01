# Document tree

`Lib.tree` does two things only: turn the text of `index.json` into data, then spread that data onto a `QTreeWidget`.

## Parsing

```python
parse_index(text) -> typing.Any
```

It is `json.loads` with one extra: broken JSON returns an empty list `[]` instead of raising. The caller, `load_index()`, then treats anything that is not a top-level dict as empty, so the document window still opens with an empty tree.

## The tree itself

`Tree(QTreeWidget)`:

- class attribute `chosen = QtCore.Signal(str)`, carrying the path of the document inside the zip
- header hidden, minimum width 180
- `itemClicked` wired to its own `on_click`

A node only understands three fields:

| Field | Purpose |
|---|---|
| `label` | Text to show, already translated when it arrives; the tree never touches translation |
| `file` | Document path, kept in `UserRole`; group nodes have none |
| `children` | List of child nodes; absent or empty means a leaf |

`set_nodes(nodes)` calls `clear()` and then `fill(nodes, invisibleRootItem())`, so calling it repeatedly never stacks duplicate rows.

`fill(nodes, parent)` builds one `QTreeWidgetItem` per node: `setText(0, label)`, `file` into `UserRole`, then recursion for children, with the item collapsed (`setExpanded(False)`).

## Clicking

```python
def on_click(self, item, column):
    path = item.data(0, QtCore.Qt.ItemDataRole.UserRole)
    if not path:
        item.setExpanded(not item.isExpanded())
        return
    self.chosen.emit(path)
```

A node without `file`, meaning a group node, only expands or collapses. A node with `file` emits `chosen`, and `HelpPage` reads the file and swaps the page. So "clicking a group expands the table of contents" and "clicking a leaf opens a document" stay separate, with no double-click handler to add.

A group node with `children` normally has no `file`, which is the usual shape of `index.json`. A node that has both emits `chosen` and opens the document but does not expand, so avoid that shape in the table of contents.

## Using it yourself

Only `Tree` and `parse_index` are needed:

```python
api.import_to_self("lib", "tree", globals())

nodes = parse_index('{"label": "x", "file": null}')
tree = Tree()
tree.set_nodes([{"label": "First", "file": "docs/en-us/overview.md", "children": []}])
tree.chosen.connect(print)
```

`set_nodes` takes translated data; to feed in another index format, just supply `label`, `file` and `children` yourself.

[Back to the overview](overview.md)

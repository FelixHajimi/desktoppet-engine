import typing

from qtpy import QtGui, QtWidgets


class Markdown(QtWidgets.QTextBrowser):
    """
    Render Markdown straight from the text.

    QTextDocument reads Markdown itself (setMarkdown), so there is no
    HTML pass in between: the text goes in, the formatted page comes out.
    """

    def __init__(self, parent: typing.Optional[QtWidgets.QWidget] = None):
        super().__init__(parent)
        self.setOpenLinks(False)
        self.setOpenExternalLinks(False)
        self.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.setWordWrapMode(QtGui.QTextOption.WrapMode.WrapAtWordBoundaryOrAnywhere)
        self.document().setDocumentMargin(16)

    def set_markdown(self, text: str):
        self.setMarkdown(text)
        self.verticalScrollBar().setValue(0)

    def load_markdown(self, path: str) -> bool:
        try:
            with open(path, encoding="utf-8") as file:
                self.set_markdown(file.read())
        except (OSError, UnicodeDecodeError):
            return False
        return True


def warm_up():
    """
    Render one small page in a throwaway widget first.

    Building a QTextBrowser is cheap, but its first layout and first paint
    are not: font lookup, text shaping and the style engine all start cold.
    Render one page nobody looks at, then drop the widget, so the first real
    page comes up fast.
    """

    sample = (
        "# Warm up\n\nOne paragraph of body text.\n\n"
        "- one list item\n- another list item\n\n    code block\n\n> quote\n"
    )
    view = Markdown()
    view.resize(640, 480)
    view.set_markdown(sample)
    view.grab()
    view.close()
    view.deleteLater()

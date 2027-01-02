import typing

if typing.TYPE_CHECKING:
    from Lib.plugin import *

api.import_to_self("lib", "plugin", globals())


def wrap_scroll(page: QtWidgets.QWidget) -> QtWidgets.QScrollArea:
    scroll_area = QtWidgets.QScrollArea()
    scroll_area.setWidgetResizable(True)
    scroll_area.setWidget(page)
    return scroll_area


def create_settings(
    layout: QtWidgets.QFormLayout, data: typing.Dict[str, typing.Any], language: str
):
    for key, item in data.items():
        if key.startswith("_"):
            continue
        if item["_type"] == "item":
            new_item_layout = QtWidgets.QHBoxLayout()
            new_item = QtWidgets.QWidget()
            new_item.setLayout(new_item_layout)
            if item["_value_type"] == "language":
                new_widget = QtWidgets.QComboBox()
                new_widget.setObjectName(item["_id"])
                new_widget.addItems(item["_value_list"])
                new_widget.setCurrentText(item["_default"])
                new_item_layout.addWidget(new_widget)
            elif item["_value_type"] == "combobox":
                new_widget = QtWidgets.QComboBox()
                new_widget.setObjectName(item["_id"])
                new_widget.addItems(item["_value_list"][language])
                new_widget.setCurrentText(item["_default"][language])
                new_item_layout.addWidget(new_widget)
            elif item["_value_type"] == "checkbox":
                new_widget = QtWidgets.QCheckBox()
                new_widget.setObjectName(item["_id"])
                new_widget.setChecked(item["_default"][language])
                new_item_layout.addWidget(new_widget)
            elif item["_value_type"] == "slider":
                new_widget = QtWidgets.QSlider()
                new_widget.setObjectName(item["_id"])
                new_widget.setOrientation(QtCore.Qt.Orientation.Horizontal)
                new_widget.setMinimum(item["_min"])
                new_widget.setMaximum(item["_max"])
                new_widget.setValue(item["_default"])
                new_item_layout.addWidget(new_widget)
                new_sub_widget = QtWidgets.QLabel()
                new_sub_widget.setText(
                    item["_prefix"][language]
                    + str(new_widget.value())
                    + item["_suffix"][language]
                    + f"({item['_min']}-{item['_max']})"
                )
                new_widget.valueChanged.connect(
                    lambda _, item=item, new_widget=new_widget, new_widget_label=new_sub_widget: (
                        new_widget_label.setText(
                            item["_prefix"][language]
                            + str(new_widget.value())
                            + item["_suffix"][language]
                            + f"({item['_min']}-{item['_max']})"
                        )
                    )
                )
                new_item_layout.addWidget(new_sub_widget)
            elif item["_value_type"] == "spinbox":
                new_widget = QtWidgets.QSpinBox()
                new_widget.setObjectName(item["_id"])
                new_widget.setMinimum(item["_min"])
                new_widget.setMaximum(item["_max"])
                new_widget.setValue(item["_default"])
                new_item_layout.addWidget(new_widget)
                new_sub_widget = QtWidgets.QLabel()
                new_sub_widget.setText(
                    item["_prefix"][language]
                    + str(new_widget.value())
                    + item["_suffix"][language]
                    + f"({item['_min']}-{item['_max']})"
                )
                new_widget.valueChanged.connect(
                    lambda _, item=item, new_widget=new_widget, new_widget_label=new_sub_widget: (
                        new_widget_label.setText(
                            item["_prefix"][language]
                            + str(new_widget.value())
                            + item["_suffix"][language]
                            + f"({item['_min']}-{item['_max']})"
                        )
                    )
                )
                new_item_layout.addWidget(new_sub_widget)
            elif item["_value_type"] == "lineedit":
                new_widget = QtWidgets.QLineEdit()
                new_widget.setObjectName(item["_id"])
                new_widget.setPlaceholderText(item["_placeholder"][language])
                new_widget.setText(item["_default"][language])
                new_item_layout.addWidget(new_widget)
            elif item["_value_type"] == "filepicker":
                new_widget = QtWidgets.QLineEdit()
                new_widget.setObjectName(item["_id"])
                new_widget.setText(item["_default"])
                new_item_layout.addWidget(new_widget)
                new_sub_widget = QtWidgets.QPushButton()
                new_sub_widget.setText("...")

                def open_dialog(_, item=item, new_widget=new_widget):
                    dialog = QtWidgets.QFileDialog(
                        parent=None, caption=item["_label"][language]
                    )
                    dialog.setNameFilter(item["_filter"][language])
                    if dialog.exec():
                        new_widget.setText(dialog.selectedFiles()[0])

                new_sub_widget.clicked.connect(open_dialog)
                new_item_layout.addWidget(new_sub_widget)
            elif item["_value_type"] == "colorpicker":
                new_widget = QtWidgets.QLineEdit()
                new_widget.setObjectName(item["_id"])
                new_widget.setText(item["_default"])
                new_item_layout.addWidget(new_widget)
                new_sub_widget = QtWidgets.QPushButton()
                new_sub_widget.setStyleSheet(
                    f"border: 1px solid black;background-color: {item['_default']};"
                )
                new_widget.textChanged.connect(
                    lambda _, new_sub_widget=new_sub_widget, new_widget=new_widget: (
                        new_sub_widget.setStyleSheet(
                            f"border: 1px solid black;background-color: {new_widget.text()};"
                        )
                        if QtGui.QColor(new_widget.text()).isValid()
                        else 0
                    )
                )

                def open_dialog(
                    _, new_sub_widget=new_sub_widget, new_widget=new_widget
                ):
                    dialog = QtWidgets.QColorDialog(None)
                    dialog.setCurrentColor(new_widget.text())
                    if dialog.exec():
                        new_widget.setText(dialog.selectedColor().name())
                        new_sub_widget.setStyleSheet(
                            f"border: 1px solid black;background-color:{dialog.selectedColor().name()};"
                        )

                new_sub_widget.clicked.connect(open_dialog)
                new_item_layout.addWidget(new_sub_widget)
            layout.addRow(f"{item['_label'][language]}: ", new_item)
        elif item["_type"] == "group":
            new_group_layout = QtWidgets.QFormLayout()
            new_group = QtWidgets.QGroupBox()
            new_group.setLayout(new_group_layout)
            new_group.setTitle(item["_label"][language])
            create_settings(new_group_layout, item, language)
            layout.addWidget(new_group)

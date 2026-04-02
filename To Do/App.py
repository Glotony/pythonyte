from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QFrame, QListWidget, QListWidgetItem, QInputDialog
from PyQt6.QtCore import Qt, QMimeData
from PyQt6.QtGui import QColor, QBrush, QDrag
import sys

# Custom list widget that allows drag & drop between sections
class KanbanList(QListWidget):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setAcceptDrops(True)
        self.setDragEnabled(True)
        self.setDropIndicatorShown(True)
        self.setDragDropMode(QListWidget.DragDropMode.DragDrop)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)

    def startDrag(self, dropActions):
        item = self.currentItem()
        if item:
            drag = QDrag(self)
            mime = QMimeData()
            mime.setText(item.text())
            drag.setMimeData(mime)
            drag.exec(Qt.DropAction.MoveAction)

    def dragEnterEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        if event.mimeData().hasText():
            event.acceptProposedAction()

    def dropEvent(self, event):
        if event.mimeData().hasText():
            text = event.mimeData().text()
            # Create new item with same style
            new_item = QListWidgetItem(text)
            if self.objectName() == "To Do":
                new_item.setBackground(QBrush(QColor("#C55883")))
            elif self.objectName() == "On Going":
                new_item.setBackground(QBrush(QColor("#127DC0")))
            else:
                new_item.setBackground(QBrush(QColor("#8F040400")))
            new_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.addItem(new_item)
            # Remove original
            source = event.source()
            source.takeItem(source.currentRow())
            event.acceptProposedAction()

class KanbanApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("glotony To-Do App")
        self.setGeometry(100, 100, 900, 450)

        main_layout = QHBoxLayout()
        self.sections = {}

        colors = {"To Do": "#C55883", "On Going": "#127DC0", "Done": "#8F040400"}

        for section in ["To Do", "On Going", "Done"]:
            column_layout = QVBoxLayout()

            # Section title
            label = QLabel(section)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("font-weight: bold; font-size: 16px;")
            column_layout.addWidget(label)

            # Custom drag-drop list
            list_widget = KanbanList()
            list_widget.setObjectName(section)
            column_layout.addWidget(list_widget)

            # Buttons
            add_btn = QPushButton("Add Task")
            add_btn.clicked.connect(lambda checked, s=section: self.add_task(s))
            remove_btn = QPushButton("Remove Task")
            remove_btn.clicked.connect(lambda checked, lw=list_widget: self.remove_task(lw))
            column_layout.addWidget(add_btn)
            column_layout.addWidget(remove_btn)

            # Frame to hold column
            frame = QFrame()
            frame.setLayout(column_layout)
            frame.setFrameShape(QFrame.Shape.StyledPanel)
            main_layout.addWidget(frame)

            self.sections[section] = list_widget

        self.setLayout(main_layout)

    def add_task(self, section):
        text, ok = QInputDialog.getText(self, "Add Task", "Task name:")
        if ok and text:
            item = QListWidgetItem(text)
            item.setBackground(QBrush(QColor({"To Do": "#C55883", "On Going": "#127DC0", "Done": "#8F040400"}[section])))
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sections[section].addItem(item)

    def remove_task(self, list_widget):
        for item in list_widget.selectedItems():
            list_widget.takeItem(list_widget.row(item))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = KanbanApp()
    window.show()
    sys.exit(app.exec())
import sys

from PySide6.QtWidgets import QApplication, QLabel, QMainWindow

app = QApplication(sys.argv)
window = QMainWindow()
window.setWindowTitle("Test")
window.setCentralWidget(QLabel("Hello"))
window.show()
sys.exit(app.exec())

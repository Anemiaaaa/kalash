import sys
from PyQt6.QtWidgets import QApplication
from main_win import MainWindow

app = QApplication(sys.argv)

window = MainWindow()
window.show()

sys.exit(app.exec())
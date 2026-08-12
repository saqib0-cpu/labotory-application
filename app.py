import sys
from PyQt5.QtWidgets import QApplication
from login import LoginDialog   # only import what exists
from auto_backup_service import auto_backup_service

if __name__ == "__main__":
    auto_backup_service.start()
    app = QApplication(sys.argv)
    login_dialog = LoginDialog()
    login_dialog.show()
    sys.exit(app.exec_())
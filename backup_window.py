import os
import sys
import pyodbc
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QComboBox, QLineEdit, QFileDialog, QMessageBox, QTimeEdit,
    QGroupBox, QFormLayout
)
from PyQt5.QtCore import Qt, QTime
from PyQt5.QtGui import QFont

# Assumes get_connection is correctly implemented
from db_connection import get_connection
import string

def get_available_drives():
    """Returns a list of available drive letters on Windows."""
    drives = []
    if sys.platform == 'win32':
        import ctypes
        bitmask = ctypes.windll.kernel32.GetLogicalDrives()
        for letter in string.ascii_uppercase:
            if bitmask & 1:
                drives.append(f"{letter}:\\")
            bitmask >>= 1
    else:
        drives.append("/")
    return drives

class BackupWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Backup & Restore Data")
        self.setMinimumSize(800, 600)
        self.setStyleSheet("""
            QWidget { background-color: #f0f2f5; font-family: 'Segoe UI', Arial; }
            QGroupBox { font-size: 16px; font-weight: bold; border: 2px solid #3498db; border-radius: 8px; margin-top: 10px; padding-top: 20px; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 5px; color: #2c3e50; }
            QPushButton { background-color: #3498db; color: white; border: none; border-radius: 5px; padding: 10px 20px; font-size: 14px; font-weight: bold; }
            QPushButton:hover { background-color: #2980b9; }
            QLineEdit { padding: 8px; border: 1px solid #ccc; border-radius: 4px; font-size: 14px; }
            QComboBox { padding: 8px; border: 1px solid #ccc; border-radius: 4px; font-size: 14px; }
            QTimeEdit { padding: 8px; border: 1px solid #ccc; border-radius: 4px; font-size: 14px; }
        """)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Database Backup Management")
        title.setFont(QFont("Segoe UI", 24, QFont.Bold))
        title.setStyleSheet("color: #2c3e50; background: none;")
        layout.addWidget(title)

        # -----------------------------
        # Manual Backup Group
        # -----------------------------
        manual_group = QGroupBox("Manual Backup")
        manual_layout = QVBoxLayout(manual_group)
        manual_layout.setSpacing(15)

        # Local Drive Backup (D:)
        local_layout = QHBoxLayout()
        local_layout.addWidget(QLabel("Local Folder (D: Drive):"))
        self.local_path_input = QLineEdit("D:\\LabBackups")
        local_layout.addWidget(self.local_path_input)
        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse_local)
        local_layout.addWidget(browse_btn)
        manual_layout.addLayout(local_layout)

        # USB Drive Backup
        usb_layout = QHBoxLayout()
        usb_layout.addWidget(QLabel("USB Drive:"))
        self.usb_combo = QComboBox()
        self.usb_combo.addItems(get_available_drives())
        usb_layout.addWidget(self.usb_combo)
        refresh_btn = QPushButton("Refresh Drives")
        refresh_btn.clicked.connect(self.refresh_drives)
        usb_layout.addWidget(refresh_btn)
        manual_layout.addLayout(usb_layout)

        # Backup Button
        backup_btn = QPushButton("Backup Now")
        backup_btn.setStyleSheet("background-color: #27ae60; font-size: 16px;")
        backup_btn.clicked.connect(self.perform_manual_backup)
        manual_layout.addWidget(backup_btn)

        layout.addWidget(manual_group)

        # -----------------------------
        # Auto-Backup Settings Group
        # -----------------------------
        auto_group = QGroupBox("Auto-Backup (AI Scheduled)")
        auto_layout = QFormLayout(auto_group)
        auto_layout.setSpacing(15)
        
        self.auto_time_input = QTimeEdit()
        self.auto_time_input.setTime(QTime(23, 0)) # Default 11:00 PM
        auto_layout.addRow(QLabel("Daily Backup Time:"), self.auto_time_input)

        save_auto_btn = QPushButton("Save Auto-Backup Settings")
        save_auto_btn.clicked.connect(self.save_auto_settings)
        auto_layout.addWidget(save_auto_btn)

        layout.addWidget(auto_group)
        layout.addStretch()

    def browse_local(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Backup Folder", "D:\\")
        if folder:
            self.local_path_input.setText(os.path.normpath(folder))

    def refresh_drives(self):
        self.usb_combo.clear()
        self.usb_combo.addItems(get_available_drives())

    def perform_manual_backup(self):
        local_path = self.local_path_input.text()
        usb_drive = self.usb_combo.currentText()
        
        # Ensure directories exist
        os.makedirs(local_path, exist_ok=True)
        usb_path = os.path.join(usb_drive, "LabBackups")
        try:
            os.makedirs(usb_path, exist_ok=True)
        except Exception as e:
            # USB might not be writable or available
            usb_path = None
            
        success_local = self.execute_sql_backup(local_path, "local_backup")
        
        msg = ""
        if success_local:
            msg += f"✅ Successfully backed up to {local_path}\n"
        else:
            msg += f"❌ Failed to backup to {local_path}\n"
            
        if usb_path:
            success_usb = self.execute_sql_backup(usb_path, "usb_backup")
            if success_usb:
                msg += f"✅ Successfully backed up to USB ({usb_path})\n"
            else:
                msg += f"❌ Failed to backup to USB ({usb_path})\n"
        else:
            msg += "⚠️ USB backup skipped (drive not accessible)."
            
        QMessageBox.information(self, "Backup Status", msg)

    def execute_sql_backup(self, dir_path, prefix):
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{prefix}_{timestamp}.bak"
        full_path = os.path.join(dir_path, filename)
        
        try:
            conn, conn_type = get_connection()
            if not conn:
                return False
            
            # Must run backup outside of a transaction
            conn.autocommit = True
            cursor = conn.cursor()
            
            # Using standard SQL Server Backup command. Assumes DB name is 'Laboratory'.
            # The exact name 'Laboratory' should be dynamically fetched if possible,
            # but standard settings define it as 'Laboratory'.
            query = f"BACKUP DATABASE Laboratory TO DISK = '{full_path}'"
            cursor.execute(query)
            conn.close()
            return True
        except Exception as e:
            print(f"Backup Error to {full_path}:", e)
            return False

    def save_auto_settings(self):
        # We save this to settings.json
        from db_connection import load_settings, save_settings
        config = load_settings()
        config['auto_backup_time'] = self.auto_time_input.time().toString("HH:mm")
        config['auto_backup_folder'] = self.local_path_input.text()
        save_settings(config)
        QMessageBox.information(self, "Settings Saved", f"Auto-backup scheduled for {config['auto_backup_time']} at {config['auto_backup_folder']}.")

import os
import json
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QLineEdit, QRadioButton,
    QPushButton, QHBoxLayout, QMessageBox, QGroupBox, QScrollArea, QFileDialog
)
from db_connection import load_settings, save_settings, get_connection

def get_app_data_folder():
    home_dir = os.path.expanduser("~")
    app_data_dir = os.path.join(home_dir, "LaboratoryReceipts")
    if not os.path.exists(app_data_dir):
        os.makedirs(app_data_dir)
    return app_data_dir

class SettingsWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Application & Database Settings")
        self.setMinimumSize(550, 700)
        self.config = load_settings()
        self.receipt_config = self.load_receipt_settings()
        self.init_ui()

    def load_receipt_settings(self):
        default_settings = {
            'hospital_name': 'GLOBAL HEART CARE AND GENERAL HOSPITAL',
            'address': 'Bypass road,Opposite Gul Tower Timergara and Deen petrol pump.',
            'phone': '0318-4195431',
            'email': 'i----------------',
            'website': '----------------',
            'left_logo_path': '',
            'right_logo_path': '',
            'footer_text': 'This is a computer-generated receipt.',
            'show_watermark': True,
            'show_header': True,
            'show_footer': True
        }
        try:
            settings_path = os.path.join(get_app_data_folder(), 'settings.json')
            if os.path.exists(settings_path):
                with open(settings_path, 'r') as f:
                    default_settings.update(json.load(f))
        except Exception as e:
            print(f"Error loading receipt settings: {e}")
        return default_settings

    def save_receipt_settings_file(self):
        try:
            settings_path = os.path.join(get_app_data_folder(), 'settings.json')
            with open(settings_path, 'w') as f:
                json.dump(self.receipt_config, f, indent=4)
        except Exception as e:
            print(f"Error saving receipt settings: {e}")

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        
        container = QWidget()
        layout = QVBoxLayout(container)
        
        # --- Database Settings ---
        db_group = QGroupBox("Database Connection Mode")
        db_layout = QVBoxLayout(db_group)
        self.rb_local = QRadioButton(" Local SQL Server (Windows Auth)")
        self.rb_remote = QRadioButton(" Remote SQL Server (SQL Auth)")
        if self.config.get("mode") == "local":
            self.rb_local.setChecked(True)
        else:
            self.rb_remote.setChecked(True)
        db_layout.addWidget(self.rb_local)
        db_layout.addWidget(self.rb_remote)
        layout.addWidget(db_group)

        # Local settings
        local_group = QGroupBox("Local SQL Server Settings")
        local_form = QFormLayout(local_group)
        self.local_server = QLineEdit(self.config.get("server", "DESKTOP-G8104LP\\SQLEXPRESS"))
        self.local_port   = QLineEdit(self.config.get("port", "1433"))
        self.local_db     = QLineEdit(self.config.get("db_name", "Laboratory"))
        local_form.addRow("Server:", self.local_server)
        local_form.addRow("Port:", self.local_port)
        local_form.addRow("Database:", self.local_db)
        layout.addWidget(local_group)

        # Remote settings
        remote_group = QGroupBox("Remote SQL Server Settings")
        remote_form = QFormLayout(remote_group)
        self.remote_server = QLineEdit(self.config.get("server", "127.0.0.1"))
        self.remote_port   = QLineEdit(self.config.get("port", "1433"))
        self.remote_db     = QLineEdit(self.config.get("db_name", "Laboratory"))
        self.remote_user   = QLineEdit(self.config.get("db_user", "sa"))
        self.remote_pass   = QLineEdit(self.config.get("db_pass", ""))
        self.remote_pass.setEchoMode(QLineEdit.Password)
        remote_form.addRow("Server:", self.remote_server)
        remote_form.addRow("Port:", self.remote_port)
        remote_form.addRow("Database:", self.remote_db)
        remote_form.addRow("User:", self.remote_user)
        remote_form.addRow("Password:", self.remote_pass)
        layout.addWidget(remote_group)

        # AI Settings
        ai_group = QGroupBox("AI Chatbot Settings")
        ai_form = QFormLayout(ai_group)
        self.ai_api_key = QLineEdit(self.config.get("ai_api_key", ""))
        self.ai_api_key.setEchoMode(QLineEdit.Password)
        ai_form.addRow("OpenAI API Key:", self.ai_api_key)
        layout.addWidget(ai_group)
        
        # --- Receipt Print Settings ---
        receipt_group = QGroupBox("Receipt Print Settings")
        receipt_form = QFormLayout(receipt_group)
        
        self.rec_hospital = QLineEdit(self.receipt_config.get('hospital_name', ''))
        self.rec_address = QLineEdit(self.receipt_config.get('address', ''))
        self.rec_phone = QLineEdit(self.receipt_config.get('phone', ''))
        self.rec_email = QLineEdit(self.receipt_config.get('email', ''))
        self.rec_website = QLineEdit(self.receipt_config.get('website', ''))
        self.rec_footer = QLineEdit(self.receipt_config.get('footer_text', 'This is a computer-generated receipt.'))
        
        receipt_form.addRow("Hospital Name:", self.rec_hospital)
        receipt_form.addRow("Address:", self.rec_address)
        receipt_form.addRow("Phone:", self.rec_phone)
        receipt_form.addRow("Email:", self.rec_email)
        receipt_form.addRow("Website:", self.rec_website)
        receipt_form.addRow("Footer Text:", self.rec_footer)
        
        # Left Logo
        left_logo_layout = QHBoxLayout()
        self.rec_left_logo = QLineEdit(self.receipt_config.get('left_logo_path', ''))
        self.rec_left_logo.setReadOnly(True)
        btn_browse_left = QPushButton("Browse...")
        btn_browse_left.clicked.connect(lambda: self.browse_image(self.rec_left_logo))
        left_logo_layout.addWidget(self.rec_left_logo)
        left_logo_layout.addWidget(btn_browse_left)
        receipt_form.addRow("Left Logo:", left_logo_layout)
        
        # Right Logo
        right_logo_layout = QHBoxLayout()
        self.rec_right_logo = QLineEdit(self.receipt_config.get('right_logo_path', ''))
        self.rec_right_logo.setReadOnly(True)
        btn_browse_right = QPushButton("Browse...")
        btn_browse_right.clicked.connect(lambda: self.browse_image(self.rec_right_logo))
        right_logo_layout.addWidget(self.rec_right_logo)
        right_logo_layout.addWidget(btn_browse_right)
        receipt_form.addRow("Right Logo:", right_logo_layout)
        
        layout.addWidget(receipt_group)

        self.scroll_area.setWidget(container)
        main_layout.addWidget(self.scroll_area)

        # Buttons
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton(" Save All Settings")
        self.test_btn = QPushButton(" Test DB Connection")
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.test_btn)
        main_layout.addLayout(btn_layout)

        # Actions
        self.save_btn.clicked.connect(self.save_all_settings)
        self.test_btn.clicked.connect(self.test_connection)

    def browse_image(self, target_line_edit):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Logo Image", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if file_path:
            target_line_edit.setText(file_path)

    def save_all_settings(self):
        # Save Database & AI Settings
        if self.rb_local.isChecked():
            self.config = {
                "mode": "local",
                "server": self.local_server.text(),
                "port": self.local_port.text(),
                "db_name": self.local_db.text(),
                "ai_api_key": self.ai_api_key.text()
            }
        elif self.rb_remote.isChecked():
            self.config = {
                "mode": "remote",
                "server": self.remote_server.text(),
                "port": self.remote_port.text(),
                "db_name": self.remote_db.text(),
                "db_user": self.remote_user.text(),
                "db_pass": self.remote_pass.text(),
                "ai_api_key": self.ai_api_key.text()
            }
        save_settings(self.config)
        
        # Save Receipt Settings
        self.receipt_config['hospital_name'] = self.rec_hospital.text()
        self.receipt_config['address'] = self.rec_address.text()
        self.receipt_config['phone'] = self.rec_phone.text()
        self.receipt_config['email'] = self.rec_email.text()
        self.receipt_config['website'] = self.rec_website.text()
        self.receipt_config['footer_text'] = self.rec_footer.text()
        self.receipt_config['left_logo_path'] = self.rec_left_logo.text()
        self.receipt_config['right_logo_path'] = self.rec_right_logo.text()
        
        self.save_receipt_settings_file()
        
        QMessageBox.information(self, "Settings Saved", "✅ All settings saved successfully!")

    def test_connection(self):
        try:
            self.save_all_settings()  # save before testing
            conn, mode = get_connection()
            conn.close()
            QMessageBox.information(self, "Connection OK", f"✅ Connected in {mode.upper()} mode.")
        except Exception as e:
            QMessageBox.critical(self, "Connection Failed", f"❌ Failed: {e}")

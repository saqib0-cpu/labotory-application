import sys
import threading
from PyQt5.QtWidgets import (
    QApplication, QDialog, QHBoxLayout, QVBoxLayout,
    QLabel, QLineEdit, QPushButton, QCheckBox, QFrame,
    QSizePolicy, QComboBox, QMessageBox, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QEvent, QTimer
from PyQt5.QtGui import QFont, QPixmap, QImage, QPainter, QPainterPath, QColor
from home_window import HomeWindow
from db_connection import get_connection

MIN_WIDTH = 1200
MIN_HEIGHT = 650
MAX_WIDTH = 1600
MAX_HEIGHT = 1000

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        # Window properties
        self.setWindowTitle("Lab Management System - Login")
        self.setMinimumSize(MIN_WIDTH, MIN_HEIGHT)
        self.setMaximumSize(MAX_WIDTH, MAX_HEIGHT)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet("""
            QDialog { background-color: #f0f2f5; font-family: 'Segoe UI', Arial, sans-serif; }
        """)
        self.init_ui()
        # Load software picture in background thread for fast startup
        threading.Thread(target=self.load_software_picture, daemon=True).start()
        
    # -------------------------------
    # Database-driven picture loader
    # -------------------------------
    def load_software_picture(self):
        """Loads software/developer picture from database"""
        try:
            # Updated to use the new signature
            conn, conn_type = get_connection()
            if not conn:
                self.set_default_picture_icon()
                return
            cursor = conn.cursor()
            cursor.execute("SELECT ProfilePic FROM dbo.UserPictures WHERE UserID = ?", (1,))
            row = cursor.fetchone()
            if row and row[0]:
                img_data = row[0]
                image = QImage.fromData(img_data)
                if image.isNull():
                    self.set_default_picture_icon()
                    return
                target_size = 130
                pixmap = QPixmap(target_size, target_size)
                pixmap.fill(Qt.transparent)
                path = QPainterPath()
                path.addEllipse(0, 0, target_size, target_size)
                painter = QPainter(pixmap)
                painter.setRenderHint(QPainter.Antialiasing)
                painter.setClipPath(path)
                scaled_image = image.scaled(
                    target_size, target_size,
                    Qt.KeepAspectRatioByExpanding,
                    Qt.SmoothTransformation
                )
                x = (target_size - scaled_image.width()) // 2
                y = (target_size - scaled_image.height()) // 2
                painter.drawImage(x, y, scaled_image)
                painter.end()
                # Update GUI in main thread
                self.picture_label.setPixmap(pixmap)
            else:
                self.set_default_picture_icon()
        except Exception as e:
            print("Database connection failed:", e)
            self.set_default_picture_icon()
            # Show non-blocking message in GUI thread
            self.show_db_warning(str(e))
        finally:
            if 'conn' in locals() and conn:
                conn.close()
                
    def set_default_picture_icon(self):
        """Fallback picture if no image found"""
        self.picture_label.setText("👤")
        self.picture_label.setStyleSheet("""
            QLabel {
                border: 5px solid #3498db;
                border-radius: 75px;
                background-color: #ecf0f1;
                font-size: 60px;
                color: #bdc3c7;
            }
        """)
        
    def show_db_warning(self, message):
        """Show a warning message without closing the app"""
        def show_msg():
            QMessageBox.warning(self, "Database Connection Warning",
                                f"Database could not connect:\n{message}\nYou can continue without DB.")
        QTimer.singleShot(0, show_msg)
        
    # -------------------------------
    # UI Initialization
    # -------------------------------
    def init_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # -------------------------------
        # Left Profile Section
        # -------------------------------
        profile_container = QFrame()
        profile_container.setFixedWidth(700)
        profile_container.setStyleSheet("""
            QFrame { background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #2c3e50, stop:1 #1a2530); color: white; }
        """)
        profile_layout = QVBoxLayout(profile_container)
        profile_layout.setContentsMargins(20, 20, 20, 20)
        profile_layout.setAlignment(Qt.AlignCenter)
        profile_layout.setSpacing(15)
        
        # Picture card
        picture_card = QFrame()
        picture_card.setFixedSize(180, 180)
        picture_card.setStyleSheet("QFrame { background-color: #34495e; border-radius: 12px; }")
        card_shadow = QGraphicsDropShadowEffect()
        card_shadow.setBlurRadius(20)
        card_shadow.setColor(QColor(0, 0, 0, 180))
        card_shadow.setOffset(0, 8)
        picture_card.setGraphicsEffect(card_shadow)
        
        self.picture_label = QLabel()
        self.picture_label.setFixedSize(150, 150)
        self.picture_label.setAlignment(Qt.AlignCenter)
        self.picture_label.setStyleSheet("""
            QLabel { border: 5px solid #3498db; border-radius: 75px; background-color: #ecf0f1; }
        """)
        inner_shadow = QGraphicsDropShadowEffect()
        inner_shadow.setBlurRadius(12)
        inner_shadow.setColor(QColor(0, 0, 0, 100))
        inner_shadow.setOffset(0, 4)
        self.picture_label.setGraphicsEffect(inner_shadow)
        
        picture_layout = QVBoxLayout(picture_card)
        picture_layout.setContentsMargins(15, 15, 15, 15)
        picture_layout.addWidget(self.picture_label, alignment=Qt.AlignCenter)
        profile_layout.addWidget(picture_card, alignment=Qt.AlignCenter)
        
        # Developer Info
        script_title = QLabel("Developed by Saqib Rehman")
        script_title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        script_title.setAlignment(Qt.AlignCenter)
        script_title.setStyleSheet("color: #ecf0f1; margin-top: 5px;")
        profile_layout.addWidget(script_title, alignment=Qt.AlignCenter)
        
        script_about = QLabel(
            "👋 Hi, I'm Saqib Rehman, a Software & Website Developer with a passion for building efficient, scalable, and user-friendly applications.\n\n"
            "🎓 Studying BS Computer Science at NUML University, Islamabad.\n\n"
            "💻 For assistance, reach out through contact details below."
        )
        script_about.setFont(QFont("Segoe UI", 10))
        script_about.setWordWrap(True)
        script_about.setAlignment(Qt.AlignCenter)
        script_about.setStyleSheet("""
            color: #bdc3c7; line-height: 1.4; padding: 8px 15px; background-color: rgba(52, 73, 94, 0.5); border-radius: 8px;
        """)
        profile_layout.addWidget(script_about, alignment=Qt.AlignCenter)
        
        # Contact Information
        contact_frame = QFrame()
        contact_frame.setStyleSheet("""
            QFrame { background-color: rgba(255, 255, 255, 0.1); border-radius: 8px; padding: 12px; }
        """)
        contact_layout = QVBoxLayout(contact_frame)
        contact_layout.setSpacing(8)
        
        contact_title = QLabel("Contact Information")
        contact_title.setFont(QFont("Segoe UI", 12, QFont.Bold))
        contact_title.setAlignment(Qt.AlignCenter)
        contact_title.setStyleSheet("color: #ecf0f1; margin-bottom: 5px;")
        contact_layout.addWidget(contact_title)
        
        fb_layout = QHBoxLayout()
        fb_icon = QLabel("🌐")
        fb_icon.setFont(QFont("Segoe UI", 14))
        fb_layout.addWidget(fb_icon)
        fb_link = QLabel("<a href='https://www.facebook.com/share/1BQf4DJEQx/?mibextid=wwXIfr' style='color: #3498db; text-decoration: none;'>Design code by Saqib</a>")
        fb_link.setFont(QFont("Segoe UI", 10))
        fb_link.setOpenExternalLinks(True)
        fb_layout.addWidget(fb_link)
        fb_layout.addStretch()
        contact_layout.addLayout(fb_layout)
        
        wa_layout = QHBoxLayout()
        wa_icon = QLabel("📱")
        wa_icon.setFont(QFont("Segoe UI", 14))
        wa_layout.addWidget(wa_icon)
        wa_number = QLabel("03469511728")
        wa_number.setFont(QFont("Segoe UI", 10))
        wa_number.setStyleSheet("color: #bdc3c7;")
        wa_layout.addWidget(wa_number)
        wa_layout.addStretch()
        contact_layout.addLayout(wa_layout)
        
        profile_layout.addWidget(contact_frame)
        profile_layout.addStretch()
        
        footer = QLabel("© 2023 LabMS Pro. All rights reserved.")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("color: #95a5a6; font-size: 10px;")
        profile_layout.addWidget(footer)
        
        # -------------------------------
        # Right Login Section
        # -------------------------------
        login_container = QFrame()
        login_container.setStyleSheet("QFrame { background-color: #ffffff; border-left: 1px solid #e0e0e0; }")
        login_layout_wrapper = QVBoxLayout(login_container)
        login_layout_wrapper.setAlignment(Qt.AlignCenter)
        
        login_frame = QFrame()
        login_frame.setMaximumWidth(450)
        login_layout = QVBoxLayout(login_frame)
        login_layout.setContentsMargins(50, 50, 50, 50)
        login_layout.setSpacing(25)
        
        # Title
        title_layout = QHBoxLayout()
        title_icon = QLabel("🔐")
        title_icon.setFont(QFont("Segoe UI", 28))
        title_icon.setStyleSheet("color: #3498db;")
        title_layout.addWidget(title_icon, alignment=Qt.AlignLeft)
        
        title_text = QVBoxLayout()
        login_title = QLabel("Welcome !")
        login_title.setFont(QFont("Segoe UI", 28, QFont.Bold))
        login_title.setStyleSheet("color: #2c3e50;")
        title_text.addWidget(login_title)
        
        login_subtitle = QLabel("Sign in to continue to Lab Management")
        login_subtitle.setStyleSheet("color: #7f8c8d; font-size: 14px;")
        title_text.addWidget(login_subtitle)
        
        title_layout.addLayout(title_text)
        login_layout.addLayout(title_layout)
        login_layout.addSpacing(20)
        
        # Username Combo
        self.username_combo = QComboBox()
        self.username_combo.setEditable(True)
        self.username_combo.setPlaceholderText("Select or enter username")
        self.username_combo.addItems(["admin", "Operator", "technician"])
        self.username_combo.setCurrentText("admin")
        self.username_combo.setMinimumHeight(55)
        self.username_combo.setStyleSheet("""
            QComboBox { padding: 15px; border: 2px solid #e0e0e0; border-radius: 10px; font-size: 16px; background-color: #f8f9fa; }
            QComboBox:focus { border-color: #3498db; background-color: #ffffff; }
        """)
        login_layout.addWidget(self.username_combo)
        
        # Password Input
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setText("password")
        self.password_input.setMinimumHeight(55)
        self.password_input.setStyleSheet("""
            QLineEdit { padding: 15px; border: 2px solid #e0e0e0; border-radius: 10px; font-size: 16px; background-color: #f8f9fa; }
            QLineEdit:focus { border-color: #3498db; background-color: #ffffff; }
        """)
        login_layout.addWidget(self.password_input)
        
        # Options
        options_layout = QHBoxLayout()
        self.remember_check = QCheckBox("Remember me")
        self.remember_check.setStyleSheet("color: #7f8c8d; font-size: 14px;")
        options_layout.addWidget(self.remember_check)
        options_layout.addStretch()
        forgot_link = QLabel("<a href='#' style='color: #3498db; text-decoration: none;'>Forgot password?</a>")
        forgot_link.setStyleSheet("font-size: 14px;")
        options_layout.addWidget(forgot_link)
        login_layout.addLayout(options_layout)
        
        # Login Button
        self.login_button = QPushButton("Login")
        self.login_button.setFont(QFont("Segoe UI", 16, QFont.Bold))
        self.login_button.setMinimumHeight(60)
        self.login_button.setCursor(Qt.PointingHandCursor)
        self.login_button.setStyleSheet("""
            QPushButton { background-color: #3498db; color: white; border-radius: 10px; padding: 15px; font-weight: bold; }
            QPushButton:hover { background-color: #2980b9; }
            QPushButton:pressed { background-color: #1a5276; }
        """)
        button_shadow = QGraphicsDropShadowEffect()
        button_shadow.setBlurRadius(20)
        button_shadow.setColor(QColor(52, 152, 219, 150))
        button_shadow.setOffset(0, 6)
        self.login_button.setGraphicsEffect(button_shadow)
        login_layout.addWidget(self.login_button)
        
        # Add login frame
        login_layout_wrapper.addWidget(login_frame)
        
        main_layout.addWidget(profile_container, 3)
        main_layout.addWidget(login_container, 7)
        self.setLayout(main_layout)
        
        # Connect login button
        self.login_button.clicked.connect(self.handle_login)
        
    # -------------------------------
    # Login Handler
    # -------------------------------
    def handle_login(self):
        username = self.username_combo.currentText()
        password = self.password_input.text()
        # Optional: check DB connection
        try:
            # Updated to use the new signature
            conn, _ = get_connection()
            if not conn:
                print("No DB connection, proceeding offline...")
                QMessageBox.warning(self, "Database Connection", 
                                   "⚠️ Could not connect to the database.\nProceeding in offline mode.")
        except Exception as e:
            print(f"DB check failed, proceeding offline...: {e}")
            QMessageBox.warning(self, "Database Connection Error", 
                               f"⚠️ Database connection error: {e}\nProceeding in offline mode.")
        # Dummy login check
        if username == "admin" and password == "password":
            QMessageBox.information(self, "Login Success", f"✅ Welcome, {username}!")
            self.home_window = HomeWindow()
            self.home_window.show()
            self.close()
        else:
            QMessageBox.warning(self, "Login Failed", "❌ Invalid username or password")
            self.password_input.clear()
            self.password_input.setStyleSheet("""
                QLineEdit { padding: 15px; border: 2px solid #e74c3c; border-radius: 10px; font-size: 16px; background-color: #f8f9fa; }
                QLineEdit:focus { border-color: #3498db; background-color: #ffffff; }
            """)
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QApplication,
    QGroupBox, QFrame, QGridLayout, QMessageBox, QDialog, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QIcon, QColor, QPalette, QLinearGradient, QBrush, QPainter, QPixmap
import sys

class FeatureUnderDevelopmentDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Feature Status")
        self.setFixedSize(500, 350)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # Main container with shadow effect
        self.main_widget = QWidget()
        self.main_widget.setObjectName("mainWidget")
        self.main_layout = QVBoxLayout(self.main_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Header with gradient background
        self.header = QWidget()
        self.header.setObjectName("header")
        self.header.setFixedHeight(80)
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(20, 0, 20, 0)
        
        # Title label
        self.title_label = QLabel("Feature Under Development")
        self.title_label.setObjectName("titleLabel")
        self.title_label.setAlignment(Qt.AlignCenter)
        
        header_layout.addWidget(self.title_label)
        
        # Content area
        self.content = QWidget()
        self.content.setObjectName("content")
        content_layout = QVBoxLayout(self.content)
        content_layout.setSpacing(20)
        content_layout.setContentsMargins(30, 30, 30, 30)
        
        # Message icon and text
        message_layout = QHBoxLayout()
        message_layout.setSpacing(15)
        
        # Icon
        self.icon_label = QLabel()
        self.icon_label.setPixmap(self.create_info_icon().scaled(60, 60, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        
        # Message text
        self.message_label = QLabel("This feature is currently under development.")
        self.message_label.setObjectName("messageLabel")
        self.message_label.setWordWrap(True)
        
        message_layout.addWidget(self.icon_label)
        message_layout.addWidget(self.message_label, 1)
        
        # Contact information
        self.contact_label = QLabel("Please contact the software developer for more information:")
        self.contact_label.setObjectName("contactLabel")
        self.contact_label.setAlignment(Qt.AlignCenter)
        
        # Developer info
        self.developer_info = QLabel(
            "<b>Developer:</b> Saqib Rehman<br>"
            "<b>Email:</b> saqibrehman9393.com<br>"
            "<b>Phone:</b> 03469511728"
        )
        self.developer_info.setObjectName("developerInfo")
        self.developer_info.setAlignment(Qt.AlignCenter)
        
        # OK button
        self.ok_button = QPushButton("OK")
        self.ok_button.setObjectName("okButton")
        self.ok_button.setFixedSize(120, 40)
        self.ok_button.clicked.connect(self.accept)
        
        # Add to content layout
        content_layout.addLayout(message_layout)
        content_layout.addWidget(self.contact_label)
        content_layout.addWidget(self.developer_info)
        content_layout.addWidget(self.ok_button, 0, Qt.AlignCenter)
        
        # Add header and content to main layout
        self.main_layout.addWidget(self.header)
        self.main_layout.addWidget(self.content)
        
        # Main layout for dialog
        self.dialog_layout = QVBoxLayout(self)
        self.dialog_layout.setContentsMargins(10, 10, 10, 10)
        self.dialog_layout.addWidget(self.main_widget)
        
        # Apply styling
        self.setStyleSheet("""
            #mainWidget {
                background-color: white;
                border-radius: 15px;
            }
            #header {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #6366f1, stop:1 #8b5cf6);
                border-top-left-radius: 15px;
                border-top-right-radius: 15px;
            }
            #titleLabel {
                color: white;
                font-size: 22px;
                font-weight: bold;
                padding: 10px;
            }
            #content {
                background-color: white;
                border-bottom-left-radius: 15px;
                border-bottom-right-radius: 15px;
            }
            #messageLabel {
                color: #1f2937;
                font-size: 16px;
                padding: 5px;
            }
            #contactLabel {
                color: #4b5563;
                font-size: 14px;
                padding: 5px;
            }
            #developerInfo {
                color: #374151;
                font-size: 14px;
                padding: 10px;
                background-color: #f3f4f6;
                border-radius: 8px;
            }
            #okButton {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #6366f1, stop:1 #8b5cf6);
                color: white;
                border: none;
                border-radius: 20px;
                font-weight: bold;
                font-size: 14px;
            }
            #okButton:hover {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #4f46e5, stop:1 #7c3aed);
            }
            #okButton:pressed {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                stop:0 #4338ca, stop:1 #6d28d9);
            }
        """)
        
        # Add shadow effect
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 5)
        self.main_widget.setGraphicsEffect(shadow)
    
    def create_info_icon(self):
        # Create a custom info icon with gradient
        pixmap = QPixmap(60, 60)
        pixmap.fill(Qt.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw circle with gradient
        gradient = QLinearGradient(0, 0, 60, 60)
        gradient.setColorAt(0, QColor(99, 102, 241))  # #6366f1
        gradient.setColorAt(1, QColor(139, 92, 246))  # #8b5cf6
        
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(5, 5, 50, 50)
        
        # Draw info symbol
        painter.setPen(Qt.white)
        painter.setFont(QFont("Arial", 24, QFont.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "i")
        
        painter.end()
        return pixmap

class TestRemarksWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Test Remarks Management System")
        self.setMinimumSize(900, 650)
        
        # Apply modern styling with matching borders for grid view container and header
        self.setStyleSheet("""
            QWidget {
                background-color: #f0f2f5;
                font-family: 'Segoe UI', Arial, sans-serif;
                color: #333333;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #d1d5db;
                border-radius: 10px;
                margin-top: 1ex;
                padding-top: 15px;
                background-color: white;
                color: #1f2937;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
                background-color: white;
                color: #3b82f6;
                font-size: 14px;
                font-weight: bold;
            }
            QLineEdit, QComboBox {
                padding: 12px;
                border: 2px solid #e5e7eb;
                border-radius: 8px;
                background-color: #ffffff;
                font-size: 14px;
                color: #374151;
                selection-background-color: #3b82f6;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #3b82f6;
                outline: none;
            }
            QPushButton {
                background-color: #3b82f6;
                border: none;
                color: white;
                padding: 12px 24px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
                min-height: 45px;
            }
            QPushButton:hover {
                background-color: #2563eb;
            }
            QPushButton:pressed {
                background-color: #1d4ed8;
            }
            QPushButton#searchBtn {
                background-color: #10b981;
            }
            QPushButton#searchBtn:hover {
                background-color: #059669;
            }
            QPushButton#saveBtn {
                background-color: #8b5cf6;
            }
            QPushButton#saveBtn:hover {
                background-color: #7c3aed;
            }
            QPushButton#okBtn {
                background-color: #4b5563;
            }
            QPushButton#okBtn:hover {
                background-color: #374151;
            }
            QTableWidget {
                gridline-color: #e5e7eb;
                border: 2px solid #e5e7eb;  /* Same as search box border */
                border-radius: 8px;
                background-color: white;
                alternate-background-color: #f9fafb;
                selection-background-color: #dbeafe;
                selection-color: #1e40af;
                font-size: 14px;
            }
            QTableWidget::item:selected {
                background-color: #3b82f6;
                color: white;
            }
            QHeaderView::section {
                background-color: #e5e7eb;  /* Same as search box border color */
                color: #374151;  /* Same as label text color */
                padding: 12px;
                border: none;
                border-right: 1px solid #d1d5db;  /* Subtle border between sections */
                font-weight: bold;
                font-size: 14px;
            }
            QHeaderView::section:first {
                border-top-left-radius: 8px;
            }
            QHeaderView::section:last {
                border-right: none;
                border-top-right-radius: 8px;
            }
            QLabel {
                color: #374151;
                font-weight: 600;
                font-size: 14px;
            }
            QFrame#infoFrame {
                background-color: #f3f4f6;
                border: 2px solid #d1d5db;
                border-radius: 10px;
                padding: 15px;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
            }
            QLabel.infoLabel {
                font-weight: 600;
                color: #1f2937;
                padding: 8px 12px;
                background-color: white;
                border-radius: 6px;
                border: 1px solid #e5e7eb;
                font-size: 14px;
            }
        """)
        
        self.init_ui()
        
        # Show message box immediately after window creation
        self.show_development_message()
        
    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(25)
        main_layout.setContentsMargins(25, 25, 25, 25)
        
        # === Search Test Section ===
        search_group = QGroupBox("Search Test")
        search_layout = QVBoxLayout(search_group)
        search_layout.setSpacing(15)
        
        search_input_layout = QHBoxLayout()
        search_label = QLabel("Search by Test No / ID / Description:")
        search_label.setFont(QFont("Arial", 11, QFont.Bold))
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter test number, ID, or description...")
        self.search_input.setMinimumHeight(45)
        
        self.search_btn = QPushButton(" Search")
        self.search_btn.setObjectName("searchBtn")
        self.search_btn.setIcon(QIcon.fromTheme("edit-find"))
        self.search_btn.setMinimumHeight(45)
        self.search_btn.clicked.connect(self.load_test_details)
        
        search_input_layout.addWidget(search_label)
        search_input_layout.addWidget(self.search_input)
        search_input_layout.addWidget(self.search_btn)
        
        search_layout.addLayout(search_input_layout)
        main_layout.addWidget(search_group)
        
        # === Selected Test Details ===
        info_frame = QFrame()
        info_frame.setObjectName("infoFrame")
        info_layout = QGridLayout(info_frame)
        info_layout.setSpacing(15)
        
        info_layout.addWidget(QLabel("Test No:"), 0, 0)
        self.test_no_label = QLabel("Not selected")
        self.test_no_label.setObjectName("infoLabel")
        self.test_no_label.setStyleSheet("font-weight: bold; color: #dc2626; background-color: #fee2e2; border: 1px solid #fecaca;")
        info_layout.addWidget(self.test_no_label, 0, 1)
        
        info_layout.addWidget(QLabel("Test ID:"), 0, 2)
        self.test_id_label = QLabel("Not selected")
        self.test_id_label.setObjectName("infoLabel")
        self.test_id_label.setStyleSheet("font-weight: bold; color: #dc2626; background-color: #fee2e2; border: 1px solid #fecaca;")
        info_layout.addWidget(self.test_id_label, 0, 3)
        
        info_layout.addWidget(QLabel("Description:"), 1, 0)
        self.test_desc_label = QLabel("Not selected")
        self.test_desc_label.setObjectName("infoLabel")
        self.test_desc_label.setStyleSheet("font-weight: bold; color: #dc2626; background-color: #fee2e2; border: 1px solid #fecaca;")
        info_layout.addWidget(self.test_desc_label, 1, 1, 1, 3)
        
        main_layout.addWidget(info_frame)
        
        # === Remarks Type Selection ===
        type_group = QGroupBox("Remarks Type")
        type_layout = QHBoxLayout(type_group)
        type_layout.setSpacing(15)
        
        type_label = QLabel("Select Remark Type:")
        type_label.setFont(QFont("Arial", 11, QFont.Bold))
        
        self.rcm_combo = QComboBox()
        self.rcm_combo.addItems(["General Remarks", "Technical Comments", "Methodology Notes", 
                               "Quality Control", "Interpretation Guidelines"])
        self.rcm_combo.setMinimumHeight(45)
        self.rcm_combo.currentTextChanged.connect(self.update_remarks_table)
        
        type_layout.addWidget(type_label)
        type_layout.addWidget(self.rcm_combo)
        type_layout.addStretch()
        
        main_layout.addWidget(type_group)
        
        # === Remarks Grid/Table ===
        table_group = QGroupBox("Remarks Details")
        table_layout = QVBoxLayout(table_group)
        table_layout.setSpacing(10)
        
        self.remarks_table = QTableWidget()
        self.remarks_table.setColumnCount(2)
        self.remarks_table.setHorizontalHeaderLabels(["Parameter", "Value/Description"])
        self.remarks_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.remarks_table.setAlternatingRowColors(True)
        self.remarks_table.setMinimumHeight(250)
        
        table_layout.addWidget(self.remarks_table)
        main_layout.addWidget(table_group)
        
        # === Action Buttons ===
        button_container = QWidget()
        button_layout = QHBoxLayout(button_container)
        button_layout.setSpacing(15)
        
        self.save_btn = QPushButton(" Save Remarks")
        self.save_btn.setObjectName("saveBtn")
        self.save_btn.setIcon(QIcon.fromTheme("document-save"))
        self.save_btn.setMinimumHeight(50)
        self.save_btn.clicked.connect(self.show_feature_under_development)
        
        self.ok_btn = QPushButton(" OK")
        self.ok_btn.setObjectName("okBtn")
        self.ok_btn.setIcon(QIcon.fromTheme("dialog-ok"))
        self.ok_btn.setMinimumHeight(50)
        self.ok_btn.clicked.connect(self.close)
        
        button_layout.addStretch()
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.ok_btn)
        
        main_layout.addWidget(button_container)
        self.setLayout(main_layout)
        
        # Placeholder for test records
        self.test_records = [
            {"no": "001", "id": "HEM-001", "description": "Complete Blood Count (CBC)"},
            {"no": "002", "id": "BIO-001", "description": "Liver Function Test"},
            {"no": "003", "id": "URI-001", "description": "Urinalysis Complete"},
            {"no": "004", "id": "BIO-002", "description": "Lipid Profile"},
            {"no": "005", "id": "HEM-002", "description": "Hemoglobin A1C"}
        ]
        
    def load_test_details(self):
        search_text = self.search_input.text().strip().lower()
        found = None
        
        for test in self.test_records:
            if (search_text in test["no"].lower() or
                search_text in test["id"].lower() or
                search_text in test["description"].lower()):
                found = test
                break
                
        if found:
            # Update test information labels
            self.test_no_label.setText(found['no'])
            self.test_no_label.setStyleSheet("font-weight: bold; color: #059669; background-color: #d1fae5; border: 1px solid #a7f3d0;")
            
            self.test_id_label.setText(found['id'])
            self.test_id_label.setStyleSheet("font-weight: bold; color: #059669; background-color: #d1fae5; border: 1px solid #a7f3d0;")
            
            self.test_desc_label.setText(found['description'])
            self.test_desc_label.setStyleSheet("font-weight: bold; color: #059669; background-color: #d1fae5; border: 1px solid #a7f3d0;")
            
            # Populate remarks table based on selected type
            self.update_remarks_table()
        else:
            # Reset labels
            self.test_no_label.setText("Not found")
            self.test_no_label.setStyleSheet("font-weight: bold; color: #dc2626; background-color: #fee2e2; border: 1px solid #fecaca;")
            
            self.test_id_label.setText("Not found")
            self.test_id_label.setStyleSheet("font-weight: bold; color: #dc2626; background-color: #fee2e2; border: 1px solid #fecaca;")
            
            self.test_desc_label.setText("Please try a different search term")
            self.test_desc_label.setStyleSheet("font-weight: bold; color: #dc2626; background-color: #fee2e2; border: 1px solid #fecaca;")
            
            self.remarks_table.setRowCount(0)
            
    def update_remarks_table(self):
        if self.test_no_label.text() == "Not selected" or self.test_no_label.text() == "Not found":
            return
            
        remark_type = self.rcm_combo.currentText()
        
        # Different remark templates based on type
        remark_templates = {
            "General Remarks": [
                ["Clinical Significance", ""],
                ["Sample Requirements", ""],
                ["Turnaround Time", ""],
                ["Special Instructions", ""]
            ],
            "Technical Comments": [
                ["Methodology", ""],
                ["Equipment Used", ""],
                ["Quality Assurance", ""],
                ["Technical Limitations", ""]
            ],
            "Methodology Notes": [
                ["Test Principle", ""],
                ["Reagents", ""],
                ["Calibration", ""],
                ["Validation", ""]
            ],
            "Quality Control": [
                ["QC Frequency", ""],
                ["Acceptance Criteria", ""],
                ["Corrective Actions", ""],
                ["Documentation", ""]
            ],
            "Interpretation Guidelines": [
                ["Normal Range", ""],
                ["Critical Values", ""],
                ["Clinical Correlation", ""],
                ["Follow-up Testing", ""]
            ]
        }
        
        # Populate table with template
        template = remark_templates.get(remark_type, [])
        self.remarks_table.setRowCount(len(template))
        
        for row, (field, default_value) in enumerate(template):
            # Field column (read-only)
            field_item = QTableWidgetItem(field)
            field_item.setFlags(field_item.flags() & ~Qt.ItemIsEditable)
            field_item.setBackground(QColor("#f3f4f6"))
            self.remarks_table.setItem(row, 0, field_item)
            
            # Value column (editable)
            value_item = QTableWidgetItem(default_value)
            self.remarks_table.setItem(row, 1, value_item)
            
            # Set row height
            self.remarks_table.setRowHeight(row, 45)
            
    def show_feature_under_development(self):
        """Show a message box indicating the feature is under development"""
        dialog = FeatureUnderDevelopmentDialog(self)
        dialog.exec_()
        
    def show_development_message(self):
        """Show a message box immediately when the window opens"""
        dialog = FeatureUnderDevelopmentDialog(self)
        dialog.exec_()

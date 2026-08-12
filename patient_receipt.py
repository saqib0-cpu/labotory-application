import sys
import pyodbc
import datetime
import os
import webbrowser
import base64
from io import BytesIO
from PIL import Image
import json
from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QComboBox, QDateEdit, QTimeEdit,
    QVBoxLayout, QHBoxLayout, QFormLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHeaderView, QGroupBox, QGridLayout, QFrame,
    QSpacerItem, QMessageBox, QApplication, QAction, QFileDialog,
    QScrollArea, QSizePolicy, QSplitter
)
from db_connection import get_connection
from PyQt5.QtCore import Qt, QDate, QTime, QEvent, QSize
from PyQt5.QtGui import QFont, QIcon, QKeySequence, QIntValidator
from settings import SettingsWindow

# --- Helper function to get a writable application data folder ---
def get_app_data_folder():
    home_dir = os.path.expanduser("~")
    app_data_dir = os.path.join(home_dir, "LaboratoryReceipts")
    if not os.path.exists(app_data_dir):
        os.makedirs(app_data_dir)
    return app_data_dir

class PatientReceiptWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Patient Receipt System")
        self.setMinimumSize(800, 600)  # Reduced minimum size for better responsiveness
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Settings will be loaded from a JSON file
        self.settings = {}
        self.load_settings()
        
        # Responsive stylesheet
        self.setStyleSheet("""
            QWidget {
                font-family: 'Segoe UI', Arial;
                background-color: #f5f7fa;
                font-size: 12px;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #3498db;
                border-radius: 8px;
                margin-top: 1ex;
                padding-top: 15px;
                background-color: white;
                color: #2c3e50;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
                background-color: white;
                color: #3498db;
            }
            QPushButton {
                background-color: #3498db;
                border: none;
                color: white;
                padding: 8px 16px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
                min-width: 80px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QPushButton#deleteBtn {
                background-color: #e74c3c;
            }
            QPushButton#deleteBtn:hover {
                background-color: #c0392b;
            }
            QPushButton#viewBtn {
                background-color: #9b59b6;
            }
            QPushButton#viewBtn:hover {
                background-color: #8e44ad;
            }
            QPushButton#printBtn {
                background-color: #28a745;
            }
            QPushButton#printBtn:hover {
                background-color: #218838;
            }
            QPushButton#whatsappBtn {
                background-color: #25D366;
            }
            QPushButton#whatsappBtn:hover {
                background-color: #128C7E;
            }
            QTableWidget {
                gridline-color: #d0d0d0;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                background-color: white;
                alternate-background-color: #f8f9fa;
                min-height: 150px;
            }
            QTableWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            QHeaderView::section {
                background-color: #3498db;
                color: white;
                padding: 6px;
                border: none;
                font-weight: bold;
                font-size: 12px;
            }
            QLineEdit, QComboBox, QDateEdit, QTimeEdit {
                padding: 6px;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                background-color: white;
                font-size: 13px;
                min-height: 30px;
            }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QTimeEdit:focus {
                border: 2px solid #3498db;
            }
            QLineEdit[readOnly="true"] {
                background-color: #f8f9fa;
                color: #7f8c8d;
            }
            QLabel {
                color: #2c3e50;
                font-weight: 600;
                font-size: 13px;
            }
        """)
        
        self.init_ui()
        self.current_patient_id = None
        self.current_receipt_id = None
        self.current_patient_data = {} # Used for printing
        
    def init_ui(self):
        # Create a scroll area for the entire form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Main container widget
        main_container = QWidget()
        main_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Main layout for the container
        main_layout = QVBoxLayout(main_container)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # ---------------- Patient Info Section ----------------
        patient_group = QGroupBox("Patient Information")
        patient_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        patient_layout = QGridLayout()
        patient_layout.setSpacing(10)
        patient_layout.setColumnStretch(1, 1)
        patient_layout.setColumnStretch(3, 1)
        
        # Row 0 - Patient ID (auto-generated)
        patient_layout.addWidget(QLabel("Patient ID:"), 0, 0)
        self.patient_id = QLineEdit()
        self.patient_id.setReadOnly(True)
        patient_layout.addWidget(self.patient_id, 0, 1)
        
        patient_layout.addWidget(QLabel("Receipt ID:"), 0, 2)
        self.receipt_id = QLineEdit()
        self.receipt_id.setPlaceholderText("Auto-generated")
        self.receipt_id.setReadOnly(True)
        patient_layout.addWidget(self.receipt_id, 0, 3)
        
        # Row 1
        patient_layout.addWidget(QLabel("Patient Name:"), 1, 0)
        self.patient_name = QLineEdit()
        patient_layout.addWidget(self.patient_name, 1, 1)
        
        patient_layout.addWidget(QLabel("Refer By:"), 1, 2)
        self.refer_by = QComboBox()
        self.refer_by.addItems(["DR ATIQ UR RAHMAN", "DR YASIR RAHMAN"])
        patient_layout.addWidget(self.refer_by, 1, 3)
        
        # Row 2
        patient_layout.addWidget(QLabel("Age:"), 2, 0)
        self.age = QLineEdit()
        patient_layout.addWidget(self.age, 2, 1)
        
        patient_layout.addWidget(QLabel("Gender:"), 2, 2)
        self.gender = QComboBox()
        self.gender.addItems(["Male", "Female", "Other"])
        patient_layout.addWidget(self.gender, 2, 3)
        
        # Row 3
        patient_layout.addWidget(QLabel("Phone Number:"), 3, 0)
        self.phone = QLineEdit()
        patient_layout.addWidget(self.phone, 3, 1)
        
        patient_layout.addWidget(QLabel("Address:"), 3, 2)
        self.address = QLineEdit()
        patient_layout.addWidget(self.address, 3, 3)
        
        # Row 4
        patient_layout.addWidget(QLabel("Specimen:"), 4, 0)
        self.specimen = QComboBox()
        self.specimen.addItems(["Taken in Lab", "Other"])
        patient_layout.addWidget(self.specimen, 4, 1)
        
        patient_layout.addWidget(QLabel("Date:"), 4, 2)
        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)
        patient_layout.addWidget(self.date, 4, 3)
        
        # Row 5
        patient_layout.addWidget(QLabel("Time:"), 5, 0)
        self.time = QTimeEdit(QTime.currentTime())
        patient_layout.addWidget(self.time, 5, 1)
        
        patient_group.setLayout(patient_layout)
        main_layout.addWidget(patient_group)
        
        # ---------------- Action Buttons ----------------
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.new_btn = QPushButton("New")
        self.new_btn.setIcon(QIcon.fromTheme("document-new"))
        self.new_btn.clicked.connect(self.new_receipt)
        
        self.save_btn = QPushButton("Save")
        self.save_btn.setIcon(QIcon.fromTheme("document-save"))
        self.save_btn.clicked.connect(self.save_receipt)
        
        self.update_btn = QPushButton("Update")
        self.update_btn.setIcon(QIcon.fromTheme("document-edit"))
        self.update_btn.clicked.connect(self.update_receipt)
        
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.setIcon(QIcon.fromTheme("edit-delete"))
        self.delete_btn.clicked.connect(self.delete_receipt)
        
        self.view_btn = QPushButton("View")
        self.view_btn.setObjectName("viewBtn")
        self.view_btn.setIcon(QIcon.fromTheme("document-open"))
        self.view_btn.clicked.connect(self.view_receipt_dialog)
        
        self.print_btn = QPushButton("Print")
        self.print_btn.setObjectName("printBtn")
        self.print_btn.setIcon(QIcon.fromTheme("document-print"))
        self.print_btn.clicked.connect(self.print_receipt)
        
        self.whatsapp_btn = QPushButton("WhatsApp")
        self.whatsapp_btn.setObjectName("whatsappBtn")
        self.whatsapp_btn.setIcon(QIcon.fromTheme("mail-send"))
        self.whatsapp_btn.clicked.connect(self.send_whatsapp)
        
        button_layout.addWidget(self.new_btn)
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.update_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.view_btn)
        button_layout.addWidget(self.print_btn)
        button_layout.addWidget(self.whatsapp_btn)
        
        main_layout.addLayout(button_layout)
        
        # ---------------- Tests Section ----------------
        tests_group = QGroupBox("Tests Selection")
        tests_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        tests_layout = QVBoxLayout(tests_group)
        tests_layout.setContentsMargins(10, 15, 10, 10)
        
        # Create a splitter for the test tables
        test_splitter = QSplitter(Qt.Horizontal)
        test_splitter.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Left: Available tests Group Box
        available_tests_group = QGroupBox("Available Tests")
        available_tests_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        available_tests_layout = QVBoxLayout(available_tests_group)
        available_tests_layout.setContentsMargins(10, 10, 10, 10)
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("Search:"))
        self.search_test = QLineEdit()
        self.search_test.setPlaceholderText("Search test by name...")
        self.search_test.textChanged.connect(self.filter_tests)
        search_layout.addWidget(self.search_test)
        available_tests_layout.addLayout(search_layout)
        
        self.available_tests = QTableWidget()
        self.available_tests.setColumnCount(3)
        self.available_tests.setHorizontalHeaderLabels(["ID", "Name", "Price"])
        self.available_tests.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.available_tests.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.available_tests.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.available_tests.setSelectionMode(QTableWidget.ExtendedSelection)
        self.available_tests.setSelectionBehavior(QTableWidget.SelectRows)
        self.available_tests.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        available_tests_layout.addWidget(self.available_tests)
        
        # Add available tests to splitter
        test_splitter.addWidget(available_tests_group)
        
        # Center: Add/Remove Buttons Column
        button_column_layout = QVBoxLayout()
        button_column_layout.addStretch()
        self.add_btn = QPushButton("Add Selected Test →")
        self.add_btn.clicked.connect(self.add_test)
        self.add_btn.setStyleSheet("background-color: #27ae60;")
        self.add_btn.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        button_column_layout.addWidget(self.add_btn, alignment=Qt.AlignCenter)
        self.remove_btn = QPushButton("← Remove Selected Test")
        self.remove_btn.clicked.connect(self.remove_test)
        self.remove_btn.setStyleSheet("background-color: #e74c3c;")
        self.remove_btn.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        button_column_layout.addWidget(self.remove_btn, alignment=Qt.AlignCenter)
        button_column_layout.addStretch()
        
        # Create a container for the buttons
        button_container = QWidget()
        button_container.setLayout(button_column_layout)
        button_container.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Expanding)
        test_splitter.addWidget(button_container)
        
        # Right: Selected tests Group Box
        selected_tests_group = QGroupBox("Selected Tests")
        selected_tests_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        selected_tests_layout = QVBoxLayout(selected_tests_group)
        selected_tests_layout.setContentsMargins(10, 10, 10, 10)
        
        self.selected_tests = QTableWidget()
        self.selected_tests.setColumnCount(3)
        self.selected_tests.setHorizontalHeaderLabels(["ID", "Name", "Price"])
        self.selected_tests.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.selected_tests.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.selected_tests.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.selected_tests.setSelectionBehavior(QTableWidget.SelectRows)
        self.selected_tests.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        selected_tests_layout.addWidget(self.selected_tests)
        
        # Total price label
        total_frame = QFrame()
        total_frame.setFrameShape(QFrame.StyledPanel)
        total_frame.setStyleSheet("background-color: #f8f9fa; border-radius: 6px;")
        total_layout = QHBoxLayout(total_frame)
        total_layout.addWidget(QLabel("Total Amount:"))
        self.total_label = QLabel("0.00")
        self.total_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.total_label.setStyleSheet("color: #e74c3c;")
        total_layout.addWidget(self.total_label)
        total_layout.addStretch()
        selected_tests_layout.addWidget(total_frame)
        
        # Add selected tests to splitter
        test_splitter.addWidget(selected_tests_group)
        
        # Set splitter sizes (40%, 20%, 40%)
        test_splitter.setSizes([400, 200, 400])
        
        # Add splitter to tests layout
        tests_layout.addWidget(test_splitter)
        main_layout.addWidget(tests_group)
        
        # Set the main container as the scroll area's widget
        scroll.setWidget(main_container)
        
        # Create a layout for the window and add the scroll area
        window_layout = QVBoxLayout(self)
        window_layout.setContentsMargins(0, 0, 0, 0)
        window_layout.addWidget(scroll)
        
        self.set_tab_order()
        self.install_event_filters()
        self.setup_shortcuts()
        self.load_available_tests_from_db()
    
    def load_settings(self):
        # This method is adapted from your PatientReportWindow
        default_settings = {
            'hospital_name': 'GLOBAL HEART CARE AND GENERAL HOSPITAL',
            'address': 'Bypass road,Opposite Gul Tower Timergara and Deen petrol pump.',
            'phone': '0318-4195431',
            'email': 'i----------------',
            'website': '----------------',
            'logo_path': '',
            'show_watermark': True,
            'show_header': True,
            'show_footer': True
        }
        try:
            settings_path = os.path.join(get_app_data_folder(), 'settings.json')
            if os.path.exists(settings_path):
                with open(settings_path, 'r') as f:
                    default_settings.update(json.load(f))
            self.settings = default_settings
        except Exception as e:
            print(f"Error loading settings: {e}")
            self.settings = default_settings
    
    def set_tab_order(self):
        # Set tab order for form fields
        self.setTabOrder(self.patient_name, self.refer_by)
        self.setTabOrder(self.refer_by, self.age)
        self.setTabOrder(self.age, self.gender)
        self.setTabOrder(self.gender, self.phone)
        self.setTabOrder(self.phone, self.address)
        self.setTabOrder(self.address, self.specimen)
        self.setTabOrder(self.specimen, self.date)
        self.setTabOrder(self.date, self.time)
        self.setTabOrder(self.time, self.new_btn)
        self.setTabOrder(self.new_btn, self.save_btn)
        self.setTabOrder(self.save_btn, self.update_btn)
        self.setTabOrder(self.update_btn, self.delete_btn)
        self.setTabOrder(self.delete_btn, self.view_btn)
        self.setTabOrder(self.view_btn, self.print_btn)
        self.setTabOrder(self.print_btn, self.search_test)
    
    def install_event_filters(self):
        # Install event filter for Enter key navigation on all relevant input fields
        for field in [self.patient_name, self.age, self.phone, self.address,
                       self.refer_by, self.gender, self.specimen, self.date, self.time]:
            field.installEventFilter(self)
    
    def setup_shortcuts(self):
        # Ctrl+N for New
        new_shortcut = QAction("New", self)
        new_shortcut.setShortcut(QKeySequence("Ctrl+N"))
        new_shortcut.triggered.connect(self.new_receipt)
        self.addAction(new_shortcut)
        # Ctrl+S for Save
        save_shortcut = QAction("Save", self)
        save_shortcut.setShortcut(QKeySequence("Ctrl+S"))
        save_shortcut.triggered.connect(self.save_receipt)
        self.addAction(save_shortcut)
        # Ctrl+P for Print
        print_shortcut = QAction("Print", self)
        print_shortcut.setShortcut(QKeySequence("Ctrl+P"))
        print_shortcut.triggered.connect(self.print_receipt)
        self.addAction(print_shortcut)
    
    def eventFilter(self, obj, event):
        if event.type() == QEvent.KeyPress:
            # Handle Enter key for navigation
            if (event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter) and obj in [
                self.patient_name, self.refer_by, self.age, self.gender, 
                self.phone, self.address, self.specimen, self.date, self.time
            ]:
                self.focusNextChild()
                return True
            
            # Handle 'F' and 'M' for Gender ComboBox
            if obj == self.gender:
                if event.key() == Qt.Key_F:
                    index = self.gender.findText("Female", Qt.MatchFixedString)
                    if index != -1:
                        self.gender.setCurrentIndex(index)
                        return True
                elif event.key() == Qt.Key_M:
                    index = self.gender.findText("Male", Qt.MatchFixedString)
                    if index != -1:
                        self.gender.setCurrentIndex(index)
                        return True
        return super().eventFilter(obj, event)
    
    def load_available_tests_from_db(self):
        try:
            # Updated to use the new signature
            conn, conn_type = get_connection()
            if not conn:
                QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
                return
                
            cursor = conn.cursor()
            
            # Execute query to get all tests
            cursor.execute("SELECT TestID, TestName, Charges FROM Tests")
            rows = cursor.fetchall()
            
            # Convert to list of dictionaries
            self.all_tests = []
            for row in rows:
                self.all_tests.append({
                    "id": row[0],
                    "name": row[1],
                    "price": float(row[2]) if row[2] is not None else 0.0
                })
            
            conn.close()
            
            # Load tests into table
            self.load_available_tests()
            
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Error loading tests: {str(e)}")
    
    def save_receipt_to_db(self):
        try:
            # Updated to use the new signature
            conn, conn_type = get_connection()
            if not conn:
                QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
                return False
                
            cursor = conn.cursor()
            
            # Generate receipt ID
            self.current_receipt_id = f"RCPT{QDate.currentDate().toString('yyyyMMdd')}{QTime.currentTime().toString('HHmmss')}"
            
            # Get patient data
            patient_name = self.patient_name.text()
            refer_by = self.refer_by.currentText()
            age_str = self.age.text()
            age = int(age_str) if age_str.isdigit() else 0
            gender = self.gender.currentText()
            phone = self.phone.text()
            address = self.address.text()
            specimen = self.specimen.currentText()
            test_date = self.date.date().toString("yyyy-MM-dd")
            test_time = self.time.time().toString("HH:mm:ss")
            
            total_amount_str = self.total_label.text()
            total_amount = float(total_amount_str) if total_amount_str else 0.0
            
            # Insert patient data and get the auto-generated PatientID
            cursor.execute("""
                INSERT INTO Patients (ReceiptID, PatientName, ReferBy, Age, Gender, Phone, 
                                     Address, Specimen, TestDate, TestTime, TotalAmount)
                OUTPUT INSERTED.PatientID
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (self.current_receipt_id, patient_name, refer_by, age, gender, phone, 
                  address, specimen, test_date, test_time, total_amount))
            
            # Get the auto-generated PatientID
            patient_id = cursor.fetchval()
            self.current_patient_id = patient_id
            
            # Insert selected tests
            for row in range(self.selected_tests.rowCount()):
                test_id = self.selected_tests.item(row, 0).text()
                test_name = self.selected_tests.item(row, 1).text()
                
                price_text = self.selected_tests.item(row, 2).text()
                price = float(price_text) if price_text else 0.0
                
                cursor.execute("""
                    INSERT INTO ReceiptTests (PatientID, TestID, TestName, Price)
                    VALUES (?, ?, ?, ?)
                """, (patient_id, test_id, test_name, price))
            
            conn.commit()
            conn.close()
            
            # Update UI with generated IDs
            self.patient_id.setText(str(patient_id))
            self.receipt_id.setText(self.current_receipt_id)
            
            return True
            
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Error saving receipt: {str(e)}")
            return False
    
    def update_receipt_in_db(self):
        try:
            # Updated to use the new signature
            conn, conn_type = get_connection()
            if not conn:
                QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
                return False
                
            cursor = conn.cursor()
            
            # Get patient data
            patient_id = self.current_patient_id
            if not patient_id:
                QMessageBox.warning(self, "Update Error", "⚠️ No patient selected for update.")
                return False
            patient_name = self.patient_name.text()
            refer_by = self.refer_by.currentText()
            age_str = self.age.text()
            age = int(age_str) if age_str.isdigit() else 0
            gender = self.gender.currentText()
            phone = self.phone.text()
            address = self.address.text()
            specimen = self.specimen.currentText()
            test_date = self.date.date().toString("yyyy-MM-dd")
            test_time = self.time.time().toString("HH:mm:ss")
            
            total_amount_str = self.total_label.text()
            total_amount = float(total_amount_str) if total_amount_str else 0.0
            
            # Update patient data
            cursor.execute("""
                UPDATE Patients 
                SET PatientName = ?, ReferBy = ?, Age = ?, Gender = ?, Phone = ?, 
                    Address = ?, Specimen = ?, TestDate = ?, TestTime = ?, TotalAmount = ?
                WHERE PatientID = ?
            """, (patient_name, refer_by, age, gender, phone, address, 
                  specimen, test_date, test_time, total_amount, patient_id))
            
            # Delete existing tests for this patient
            cursor.execute("DELETE FROM ReceiptTests WHERE PatientID = ?", (patient_id,))
            
            # Insert selected tests
            for row in range(self.selected_tests.rowCount()):
                test_id = self.selected_tests.item(row, 0).text()
                test_name = self.selected_tests.item(row, 1).text()
                
                price_text = self.selected_tests.item(row, 2).text()
                price = float(price_text) if price_text else 0.0
                
                cursor.execute("""
                    INSERT INTO ReceiptTests (PatientID, TestID, TestName, Price)
                    VALUES (?, ?, ?, ?)
                """, (patient_id, test_id, test_name, price))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Error updating receipt: {str(e)}")
            return False
    
    def delete_receipt_from_db(self):
        try:
            # Updated to use the new signature
            conn, conn_type = get_connection()
            if not conn:
                QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
                return False
                
            cursor = conn.cursor()
            
            patient_id = self.current_patient_id
            if not patient_id:
                QMessageBox.warning(self, "Delete Error", "⚠️ No patient selected for deletion.")
                return False
            
            # Delete patient (cascade will delete related tests if defined in DB schema)
            # If not cascaded, delete from ReceiptTests first, then Patients
            cursor.execute("DELETE FROM ReceiptTests WHERE PatientID = ?", (patient_id,))
            cursor.execute("DELETE FROM Patients WHERE PatientID = ?", (patient_id,))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Error deleting receipt: {str(e)}")
            return False
    
    def load_receipt_from_db(self, patient_id):
        try:
            # Updated to use the new signature
            conn, conn_type = get_connection()
            if not conn:
                QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
                return False
                
            cursor = conn.cursor()
            
            # Get patient data
            cursor.execute("""
                SELECT PatientID, ReceiptID, PatientName, ReferBy, Age, Gender, Phone, 
                       Address, Specimen, TestDate, TestTime, TotalAmount
                FROM Patients
                WHERE PatientID = ?
            """, (patient_id,))
            
            patient_data = cursor.fetchone()
            
            if not patient_data:
                QMessageBox.warning(self, "Not Found", f"⚠️ Receipt with Patient ID {patient_id} not found.")
                return False
            
            # Update UI with patient data
            self.current_patient_id = patient_data[0]
            self.current_receipt_id = patient_data[1]
            self.patient_id.setText(str(patient_data[0]))
            self.receipt_id.setText(patient_data[1])
            self.patient_name.setText(patient_data[2])
            self.refer_by.setCurrentText(patient_data[3])
            self.age.setText(str(patient_data[4]))
            self.gender.setCurrentText(patient_data[5])
            self.phone.setText(patient_data[6])
            self.address.setText(patient_data[7])
            self.specimen.setCurrentText(patient_data[8])
            
            # Handle date and time conversion
            if isinstance(patient_data[9], datetime.date):
                self.date.setDate(QDate.fromString(patient_data[9].strftime("%Y-%m-%d"), "yyyy-MM-dd"))
            else:
                self.date.setDate(QDate.fromString(patient_data[9], "yyyy-MM-dd"))
            if isinstance(patient_data[10], datetime.time):
                self.time.setTime(QTime.fromString(patient_data[10].strftime("%H:%M:%S"), "HH:mm:ss"))
            else:
                self.time.setTime(QTime.fromString(patient_data[10], "HH:mm:ss"))
                
            self.total_label.setText(f"{patient_data[11]:.2f}")
            
            # Clear selected tests before loading new ones
            self.selected_tests.setRowCount(0)
            
            # Get tests for this patient
            cursor.execute("""
                SELECT TestID, TestName, Price
                FROM ReceiptTests
                WHERE PatientID = ?
            """, (patient_id,))
            
            test_rows = cursor.fetchall()
            
            # Add tests to selected tests table
            for row_data in test_rows:
                row_position = self.selected_tests.rowCount()
                self.selected_tests.insertRow(row_position)
                self.selected_tests.setItem(row_position, 0, QTableWidgetItem(str(row_data[0])))
                self.selected_tests.setItem(row_position, 1, QTableWidgetItem(row_data[1]))
                self.selected_tests.setItem(row_position, 2, QTableWidgetItem(f"{float(row_data[2]):.2f}"))
                self.selected_tests.setRowHeight(row_position, 25)
            
            conn.close()
            self.update_total()
            return True
            
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Error loading receipt: {str(e)}")
            return False
    
    def load_available_tests(self, filtered=None):
        data = filtered if filtered is not None else self.all_tests
        self.available_tests.setRowCount(len(data))
        for row, test in enumerate(data):
            self.available_tests.setItem(row, 0, QTableWidgetItem(str(test["id"])))
            self.available_tests.setItem(row, 1, QTableWidgetItem(test["name"]))
            # Format price as decimal with 2 places
            price_str = f"{test['price']:.2f}"
            self.available_tests.setItem(row, 2, QTableWidgetItem(price_str))
            
        # Adjust row height for better appearance
        for row in range(self.available_tests.rowCount()):
            self.available_tests.setRowHeight(row, 25)
    
    def filter_tests(self):
        text = self.search_test.text().lower()
        if text:
            filtered = [t for t in self.all_tests if text in t["name"].lower()]
        else:
            filtered = self.all_tests
        self.load_available_tests(filtered)
    
    def add_test(self):
        selected_rows = self.available_tests.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Required", "⚠️ Please select a test to add.")
            return
            
        # Get existing test IDs in the selected_tests table for quick duplicate checking
        existing_ids = {self.selected_tests.item(r, 0).text() for r in range(self.selected_tests.rowCount())}
        
        tests_added_count = 0
        for row_index in selected_rows:
            test_id = self.available_tests.item(row_index.row(), 0).text()
            test_name = self.available_tests.item(row_index.row(), 1).text()
            test_price = self.available_tests.item(row_index.row(), 2).text()
            
            if test_id in existing_ids:
                QMessageBox.information(self, "Duplicate Test", f"ℹ️ Test '{test_name}' is already added.")
                continue
                    
            # If not a duplicate, add it to the selected_tests table
            row_position = self.selected_tests.rowCount()
            self.selected_tests.insertRow(row_position)
            self.selected_tests.setItem(row_position, 0, QTableWidgetItem(test_id))
            self.selected_tests.setItem(row_position, 1, QTableWidgetItem(test_name))
            self.selected_tests.setItem(row_position, 2, QTableWidgetItem(test_price))
            self.selected_tests.setRowHeight(row_position, 25)
            
            # Add the newly added test's ID to the set of existing IDs
            existing_ids.add(test_id) 
            tests_added_count += 1
            
        if tests_added_count > 0: 
            self.update_total()
    
    def remove_test(self):
        selected_rows = self.selected_tests.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Selection Required", "⚠️ Please select a test to remove.")
            return
            
        # Get rows to remove and sort them in reverse order to avoid index issues
        rows_to_remove = sorted([r.row() for r in selected_rows], reverse=True)
        
        for row in rows_to_remove:
            self.selected_tests.removeRow(row)
        self.update_total()
    
    def update_total(self):
        total = 0.0
        for row in range(self.selected_tests.rowCount()):
            item = self.selected_tests.item(row, 2)
            if item:
                price_text = item.text()
                try:
                    price = float(price_text)
                    total += price
                except ValueError:
                    pass
        self.total_label.setText(f"{total:.2f}")
    
    def new_receipt(self):
        # Clear all fields
        self.patient_id.clear()
        self.receipt_id.clear()
        self.patient_name.clear()
        self.refer_by.setCurrentIndex(0)
        self.age.clear()
        self.gender.setCurrentIndex(0)
        self.phone.clear()
        self.address.clear()
        self.specimen.setCurrentIndex(0)
        self.date.setDate(QDate.currentDate())
        self.time.setTime(QTime.currentTime())
        
        # Clear selected tests
        self.selected_tests.setRowCount(0)
        self.update_total()
        
        # Reset current IDs
        self.current_patient_id = None
        self.current_receipt_id = None
        
        QMessageBox.information(self, "New Receipt", "✅ New receipt form is ready. Please fill in the details.")
    
    def save_receipt(self):
        # Validate required fields
        if not self.patient_name.text().strip():
            QMessageBox.warning(self, "Validation Error", "⚠️ Patient name is required.")
            return
            
        if self.selected_tests.rowCount() == 0:
            QMessageBox.warning(self, "Validation Error", "⚠️ Please add at least one test.")
            return
            
        # Prevent saving if a receipt is already loaded and it's not a 'new' form
        if self.current_patient_id is not None:
             QMessageBox.warning(self, "Action Error", "⚠️ This is an existing record. Use 'Update' instead or click 'New' to create a new one.")
             return
        # Save to database
        if self.save_receipt_to_db():
            QMessageBox.information(self, "Success", "✅ Receipt saved successfully!")
    
    def update_receipt(self):
        if not self.current_patient_id:
            QMessageBox.warning(self, "No Receipt", "⚠️ Please create or load a receipt first before updating.")
            return
            
        # Validate required fields
        if not self.patient_name.text().strip():
            QMessageBox.warning(self, "Validation Error", "⚠️ Patient name is required.")
            return
            
        if self.selected_tests.rowCount() == 0:
            QMessageBox.warning(self, "Validation Error", "⚠️ Please add at least one test.")
            return
            
        # Update in database
        if self.update_receipt_in_db():
            QMessageBox.information(self, "Success", "✅ Receipt updated successfully!")
    
    def delete_receipt(self):
        if not self.current_patient_id:
            QMessageBox.warning(self, "No Receipt", "⚠️ No receipt to delete.")
            return
            
        reply = QMessageBox.question(self, "Confirm Delete", 
                                   f"Are you sure you want to delete receipt {self.current_receipt_id} (Patient ID: {self.current_patient_id})?",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            # Delete from database
            if self.delete_receipt_from_db():
                self.new_receipt()  # Clear the form
                QMessageBox.information(self, "Deleted", "✅ Receipt deleted successfully!")
    
    def view_receipt_dialog(self):
        # Create a dialog to enter patient ID
        dialog = QWidget(self, Qt.Window)
        dialog.setWindowTitle("View Receipt")
        dialog.setFixedSize(300, 150)
        
        layout = QVBoxLayout(dialog)
        
        label = QLabel("Enter Patient ID:")
        layout.addWidget(label)
        
        input_field = QLineEdit()
        input_field.setPlaceholderText("e.g., 1, 2, 3...")
        input_field.setValidator(QIntValidator())
        layout.addWidget(input_field)
        
        button_layout = QHBoxLayout()
        
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(lambda: self.load_patient_receipt_from_dialog(input_field.text(), dialog))
        button_layout.addWidget(ok_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dialog.close)
        button_layout.addWidget(cancel_btn)
        
        layout.addLayout(button_layout)
        
        dialog.show()
    
    def load_patient_receipt_from_dialog(self, patient_id_str, dialog):
        if not patient_id_str.strip():
            QMessageBox.warning(self, "Invalid Input", "⚠️ Patient ID cannot be empty.")
            return
        try:
            patient_id = int(patient_id_str)
            if self.load_receipt_from_db(patient_id):
                QMessageBox.information(self, "Success", "✅ Receipt loaded successfully!")
                dialog.close()
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "⚠️ Please enter a valid Patient ID (a number).")
    
    def generate_html_content(self):
        # Gather selected tests and total price
        selected_tests = []
        total_price = 0.0
        for row in range(self.selected_tests.rowCount()):
            test_name = self.selected_tests.item(row, 1).text()
            price_text = self.selected_tests.item(row, 2).text()
            try:
                price = float(price_text)
                total_price += price
            except ValueError:
                price = 0.0
            selected_tests.append({'name': test_name, 'price': price})
            
        # Create the patient data dictionary for the header method
        self.current_patient_data = {
            'PatientName': self.patient_name.text(),
            'Age': self.age.text(),
            'Gender': self.gender.currentText(),
            'TestDate': self.date.date().toPyDate(), # Convert QDate to Python date
            'ReferBy': self.refer_by.currentText(),
            'PatientID': self.patient_id.text(),
            'Specimen': self.specimen.currentText(),
            'Phone': self.phone.text()
        }
        
        # Load and process the logos
        left_logo_base64 = None
        right_logo_base64 = None
        
        left_path = self.settings.get('left_logo_path')
        right_path = self.settings.get('right_logo_path')
        
        # Compatibility with older logo_path setting if left_path isn't set yet
        if not left_path and self.settings.get('logo_path'):
            left_path = self.settings.get('logo_path')
            
        if left_path and os.path.exists(left_path):
            try:
                with Image.open(left_path) as img:
                    img.thumbnail((180, 70), Image.LANCZOS)
                    buf = BytesIO()
                    img.save(buf, format="PNG")
                    left_logo_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
            except Exception as e:
                print(f"Left logo error: {e}")
                
        if right_path and os.path.exists(right_path):
            try:
                with Image.open(right_path) as img:
                    img.thumbnail((180, 70), Image.LANCZOS)
                    buf = BytesIO()
                    img.save(buf, format="PNG")
                    right_logo_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
            except Exception as e:
                print(f"Right logo error: {e}")
        
        # Assemble HTML content
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Patient Receipt - {self.receipt_id.text()}</title>
            {self.get_print_style()}
        </head>
        <body>
            {f'<div class="watermark">{self.settings["hospital_name"]}</div>' if self.settings.get("show_watermark") else ''}
            <div class="report-container">
                {self.get_print_header(left_logo_base64, right_logo_base64)}
                <div class="content">
                    {self.get_print_body(selected_tests, total_price)}
                </div>
                {self.get_print_footer()}
            </div>
        </body>
        </html>
        """
        return html_content

    def print_receipt(self):
        if not self.current_patient_id:
            QMessageBox.warning(self, "No Receipt", "⚠️ Please load or save a receipt before printing.")
            return
        
        try:
            html_content = self.generate_html_content()
            
            report_path = os.path.join(get_app_data_folder(), 'receipt.html')
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
                
            webbrowser.open('file://' + os.path.realpath(report_path))
            
        except Exception as e:
            QMessageBox.critical(self, "Printing Error", f"❌ Could not generate receipt: {str(e)}")
            
    def send_whatsapp(self):
        if not self.current_patient_id:
            QMessageBox.warning(self, "No Receipt", "⚠️ Please load or save a receipt before sending on WhatsApp.")
            return
            
        phone = self.phone.text().strip()
        if not phone:
            QMessageBox.warning(self, "No Phone", "⚠️ Patient phone number is missing.")
            return
            
        # Clean phone number (remove spaces, dashes)
        clean_phone = ''.join(filter(str.isdigit, phone))
        
        # Format the number, assuming Pakistani numbers (03xx -> 923xx)
        if clean_phone.startswith('0'):
            clean_phone = '92' + clean_phone[1:]
            
        try:
            # Generate the HTML content
            html_content = self.generate_html_content()
            
            # Setup PDF Generation via QTextDocument
            from PyQt5.QtPrintSupport import QPrinter
            from PyQt5.QtGui import QTextDocument
            from PyQt5.QtCore import QMimeData, QUrl
            
            pdf_filename = f"Receipt_{self.current_receipt_id}.pdf"
            pdf_path = os.path.join(get_app_data_folder(), pdf_filename)
            pdf_path = os.path.abspath(pdf_path)
            
            printer = QPrinter(QPrinter.HighResolution)
            printer.setOutputFormat(QPrinter.PdfFormat)
            printer.setOutputFileName(pdf_path)
            
            doc = QTextDocument()
            doc.setHtml(html_content)
            doc.print_(printer)
            
            # Put the PDF in the clipboard for easy pasting
            mime_data = QMimeData()
            mime_data.setUrls([QUrl.fromLocalFile(pdf_path)])
            QApplication.clipboard().setMimeData(mime_data)
            
            # Let the user know the magic trick
            QMessageBox.information(self, "WhatsApp Ready", 
                f"✅ The PDF Receipt has been generated successfully!\n\n"
                f"It has automatically been copied to your clipboard.\n\n"
                f"WhatsApp Web will now open. Just press Ctrl+V inside the chat to attach and send the PDF directly.")
            
            whatsapp_url = f"https://web.whatsapp.com/send?phone={clean_phone}"
            webbrowser.open(whatsapp_url)
            
        except Exception as e:
            QMessageBox.critical(self, "Send Error", f"❌ Could not generate PDF for WhatsApp: {str(e)}")
    
    def get_print_style(self):
        # This style is from your PatientReportWindow for consistency
        return """
        <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&display=swap');
    body { 
        font-family: 'Roboto', sans-serif; 
        margin: 0; 
        background-color: #f4f4f4; 
        color: #333; 
        font-size: 8pt; 
        line-height: 1.4;
    }
    .report-container { 
        max-width: 850px; 
        margin: 20px auto 40px auto; /* extra bottom spacing */
        background: #fff; 
        border: 1px solid #ddd; 
        box-shadow: 0 1px 4px rgba(0,0,0,0.08);
        padding-bottom: 25px; /* bottom breathing space */
    }
    /* ---------------- HEADER ---------------- */
    .header { 
        padding: 12px 20px; 
        border-bottom: 2px solid #3498db; 
        display: flex; 
        justify-content: space-between; 
        align-items: center; 
        background: #fafafa;
    }
    .logo-container { flex: 1; }
    .logo-container.left { text-align: left; }
    .logo-container.right { text-align: right; }
    .logo { max-height: 45px; max-width: 140px; }
    .hospital-info { flex: 3; text-align: center; }
    .hospital-name { font-size: 14pt; font-weight: 700; color: #2c3e50; margin: 0; letter-spacing: 0.5px; }
    .hospital-contact { font-size: 9pt; margin: 2px 0; color: #444; font-weight: 500; } /* bigger + darker */
    /* ---------------- CONTENT ---------------- */
    .content { padding: 12px 20px; }
    .mrno { 
        font-size: 9.5pt; 
        font-weight: 700; 
        color: #2c3e50; 
        margin-bottom: 8px; 
        padding: 4px 10px; 
        background: #f0f4f8; 
        border-left: 3px solid #3498db; 
        display: inline-block;
    }
    .patient-info-grid { 
        display: grid; 
        grid-template-columns: repeat(4, 1fr); 
        gap: 4px 12px; 
        padding: 8px 12px; 
        font-size: 8pt; 
        background: #fafafa; 
        border: 1px solid #eee; 
        border-radius: 4px;
        margin-bottom: 18px; /* <-- more margin below patient info */
    }
    .patient-info-grid div { padding: 1px; }
    .patient-info-grid strong { color: #2c3e50; font-weight: 600; }
    hr.separator { 
        border: 0; 
        border-top: 1px dashed #bbb; 
        margin: 8px 0; 
    }
    .test-title { 
        font-size: 10pt; 
        font-weight: 700; 
        color: #34495e; 
        text-align: center; 
        padding: 5px; 
        margin: 12px 0; 
        background: #ecf5fc; 
        border-radius: 3px;
    }
    /* ---------------- TABLE ---------------- */
    .report-table { 
        width: 100%; 
        border-collapse: collapse; 
        margin-bottom: 15px; 
        font-size: 8pt; 
    }
    .report-table th, 
    .report-table td { 
        border: 1px solid #ddd; 
        padding: 4px 7px; 
        text-align: left; 
    }
    .report-table th { 
        background-color: #f0f4f8; 
        font-weight: 600; 
        color: #2c3e50; 
        text-transform: uppercase; 
        font-size: 8pt;
    }
    .report-table tr:nth-child(even) td {
        background-color: #fafafa;
    }
    /* ---------------- FOOTER ---------------- */
    .footer { 
        padding: 10px; 
        background: #f8f9fa; 
        border-top: 1px solid #3498db; 
        font-size: 7.8pt; 
        text-align: center; 
        color: #555;
        margin-top: 25px;
    }
    .footer p { margin: 3px 0; }
    /* ---------------- WATERMARK ---------------- */
    .watermark { 
        position: fixed; 
        top: 50%; 
        left: 50%; 
        transform: translate(-50%, -50%) rotate(-35deg); 
        font-size: 70px; 
        color: rgba(0,0,0,0.04); 
        z-index: -1; 
        white-space: nowrap; 
        font-weight: 700; 
        pointer-events: none;
    }
    /* ---------------- PRINT STYLES ---------------- */
    @media print { 
        body { background: none; } 
        .report-container { box-shadow: none; border: none; margin-bottom: 40px; } 
        .header { border-bottom: 1px solid #333; background: none; }
        .footer { border-top: 1px solid #333; background: none; }
        .watermark { font-size: 90px; }
    }
</style>
        """
    
    def get_print_header(self, left_logo_base64, right_logo_base64):
        # This header is from your PatientReportWindow
        if not self.settings.get("show_header"): return ""
        p = self.current_patient_data
        date_str = p.get('TestDate').strftime('%d-%b-%Y') if isinstance(p.get('TestDate'), datetime.date) else str(p.get('TestDate', 'N/A'))
        
        left_img = f'<img src="data:image/png;base64,{left_logo_base64}" class="logo">' if left_logo_base64 else ''
        right_img = f'<img src="data:image/png;base64,{right_logo_base64}" class="logo">' if right_logo_base64 else ''
        
        return f"""
        <div class="header">
            <div class="logo-container left">{left_img}</div>
            <div class="hospital-info">
                <h1 class="hospital-name">{self.settings.get('hospital_name', '')}</h1>
                <p class="hospital-contact">{self.settings.get('address', '')}</p>
                <p class="hospital-contact">Ph: {self.settings.get('phone', '')} | Email: {self.settings.get('email', '')} | Web: {self.settings.get('website', '')}</p>
            </div>
            <div class="logo-container right">{right_img}</div>
        </div>
        <div class="content" style="padding-bottom:0;">
             <h3 class="test-title">PATIENT RECEIPT</h3>
            <div class="patient-info-grid">
                <div><strong>Patient Name:</strong> {p.get('PatientName', 'N/A')}</div>
                <div><strong>Age/Sex:</strong> {p.get('Age', 'N/A')} Yrs / {p.get('Gender', 'N/A')}</div>
                <div><strong>Receipt Date:</strong> {date_str}</div>
                <div><strong>Receipt ID:</strong> {self.receipt_id.text()}</div>
                <div><strong>Referer:</strong> {p.get('ReferBy', 'N/A')}</div>
                <div><strong>MR No:</strong> {p.get('PatientID', 'N/A')}</div>
                <div><strong>Specimen:</strong> {p.get('Specimen', 'N/A')}</div>
                <div><strong>Phone:</strong> {p.get('Phone', 'N/A')}</div>
            </div>
            <hr class="separator">
        </div>"""
    
    def get_print_body(self, selected_tests, total_price):
        # This is a custom body for the receipt, using the new styles
        html = []
        html.append('<table class="report-table"><thead><tr><th>Test Name</th><th style="text-align:right;">Price (PKR)</th></tr></thead><tbody>')
        for test in selected_tests:
            html.append(f"<tr><td>{test['name']}</td><td style='text-align:right;'>{test['price']:,.2f}</td></tr>")
        html.append('</tbody></table>')
        
        # Custom total section
        html.append(f"""
            <div style="display: flex; justify-content: flex-end; margin-top: 20px;">
                <div style="background: #f0f0f0; border-radius: 6px; padding: 10px 15px; min-width: 250px; text-align: right; border: 1px solid #ddd;">
                    <p style="font-size: 10pt; color: #333; margin: 0; font-weight: bold;">Total Amount</p>
                    <p style="font-size: 16pt; font-weight: 700; color: #2c3e50; margin: 5px 0 0;">PKR {total_price:,.2f}</p>
                </div>
            </div>
        """)
        return "".join(html)
    
    def get_print_footer(self):
        # A simple footer suitable for a receipt
        if not self.settings.get("show_footer"):
            return ""
            
        footer_text = self.settings.get("footer_text", "This is a computer-generated receipt.")
        
        return f"""
        <div class="footer">
            <p>{footer_text}</p>
            <p>{self.settings.get('address', '')} | Ph: {self.settings.get('phone', '')}</p>
            <p>Generated on {datetime.datetime.now().strftime("%B %d, %Y at %I:%M %p")}</p>
        </div>
        """
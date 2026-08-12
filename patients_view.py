from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QComboBox, QDateEdit, QTimeEdit,
    QVBoxLayout, QHBoxLayout, QFormLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QHeaderView, QGroupBox, QGridLayout, QFrame, QSizePolicy,
    QSpacerItem, QMessageBox, QApplication, QDialog, QScrollArea
)
from PyQt5.QtCore import Qt, QDate, QTime, QTimer, QEvent, pyqtSignal
from PyQt5.QtGui import QFont, QPalette, QColor, QIcon, QKeySequence
import sys
import pyodbc
from db_connection import get_connection

# Database connection function
def get_db_connection():
    # Updated to use the new signature
    conn, conn_type = get_connection()
    if conn is None:
        print("Failed to connect to the database.")
    return conn

class PatientsViewWindow(QWidget):
    # Signal to emit when a patient is selected for editing
    patient_selected = pyqtSignal(int)
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Patient Records")
        self.setMinimumSize(800, 600)  # Reduced minimum size for better responsiveness
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Modern styling with better colors (matching PatientReceiptWindow)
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
                min-height: 30px;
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
            QPushButton#editBtn {
                background-color: #f39c12;
            }
            QPushButton#editBtn:hover {
                background-color: #d35400;
            }
            QPushButton#viewBtn {
                background-color: #9b59b6;
            }
            QPushButton#viewBtn:hover {
                background-color: #8e44ad;
            }
            QPushButton#refreshBtn {
                background-color: #27ae60;
            }
            QPushButton#refreshBtn:hover {
                background-color: #229954;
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
            QLabel {
                color: #2c3e50;
                font-weight: 600;
                font-size: 13px;
            }
        """)
        
        self.init_ui()
        self.load_patient_records()
    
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
        
        # ---------------- Search Section ----------------
        search_group = QGroupBox("Search Patients")
        search_layout = QHBoxLayout()
        search_layout.setSpacing(10)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name, receipt ID, phone, or address...")
        self.search_input.textChanged.connect(self.filter_patients)
        search_layout.addWidget(self.search_input)
        
        self.search_criteria = QComboBox()
        self.search_criteria.addItems(["All Fields", "Patient Name", "Receipt ID", "Phone", "Address"])
        search_layout.addWidget(self.search_criteria)
        
        self.date_filter = QComboBox()
        self.date_filter.addItems(["All Dates", "Today", "Last 7 Days", "Last 30 Days", "Custom Range"])
        self.date_filter.currentIndexChanged.connect(self.filter_patients)
        search_layout.addWidget(self.date_filter)
        
        search_group.setLayout(search_layout)
        main_layout.addWidget(search_group)
        
        # ---------------- Patient Records Table ----------------
        table_group = QGroupBox("Patient Records")
        table_layout = QVBoxLayout()
        
        self.patient_table = QTableWidget()
        self.patient_table.setColumnCount(11)
        self.patient_table.setHorizontalHeaderLabels([
            "Patient ID", "Receipt ID", "Patient Name", "Refer By", "Age", 
            "Gender", "Phone", "Address", "Specimen", "Date", "Total Amount"
        ])
        
        # Set column resize policies for better responsiveness
        self.patient_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)  # Patient ID
        self.patient_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Receipt ID
        self.patient_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)            # Patient Name
        self.patient_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)            # Refer By
        self.patient_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Age
        self.patient_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Gender
        self.patient_table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeToContents)  # Phone
        self.patient_table.horizontalHeader().setSectionResizeMode(7, QHeaderView.Stretch)            # Address
        self.patient_table.horizontalHeader().setSectionResizeMode(8, QHeaderView.ResizeToContents)  # Specimen
        self.patient_table.horizontalHeader().setSectionResizeMode(9, QHeaderView.ResizeToContents)  # Date
        self.patient_table.horizontalHeader().setSectionResizeMode(10, QHeaderView.ResizeToContents) # Total Amount
        
        self.patient_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.patient_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.patient_table.setAlternatingRowColors(True)
        self.patient_table.doubleClicked.connect(self.view_patient_details)
        self.patient_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        table_layout.addWidget(self.patient_table)
        table_group.setLayout(table_layout)
        main_layout.addWidget(table_group)
        
        # ---------------- Action Buttons ----------------
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        self.view_btn = QPushButton("View Details")
        self.view_btn.setObjectName("viewBtn")
        self.view_btn.setIcon(QIcon.fromTheme("document-open"))
        self.view_btn.clicked.connect(self.view_patient_details)
        
        self.edit_btn = QPushButton("Edit")
        self.edit_btn.setObjectName("editBtn")
        self.edit_btn.setIcon(QIcon.fromTheme("document-edit"))
        self.edit_btn.clicked.connect(self.edit_patient)
        
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.setObjectName("deleteBtn")
        self.delete_btn.setIcon(QIcon.fromTheme("edit-delete"))
        self.delete_btn.clicked.connect(self.delete_patient)
        
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.setObjectName("refreshBtn")
        self.refresh_btn.setIcon(QIcon.fromTheme("view-refresh"))
        self.refresh_btn.clicked.connect(self.load_patient_records)
        
        button_layout.addStretch()
        button_layout.addWidget(self.view_btn)
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.refresh_btn)
        button_layout.addStretch()
        
        main_layout.addLayout(button_layout)
        
        # ---------------- Status Bar ----------------
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("color: #7f8c8d; font-style: italic;")
        main_layout.addWidget(self.status_label)
        
        # Set the main container as the scroll area's widget
        scroll.setWidget(main_container)
        
        # Create a layout for the window and add the scroll area
        window_layout = QVBoxLayout(self)
        window_layout.setContentsMargins(0, 0, 0, 0)
        window_layout.addWidget(scroll)
    
    def load_patient_records(self):
        try:
            # Updated to use the new signature
            conn, conn_type = get_connection()
            if not conn:
                QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
                return
                
            cursor = conn.cursor()
            
            # Execute query to get all patients
            cursor.execute("""
                SELECT PatientID, ReceiptID, PatientName, ReferBy, Age, Gender, 
                       Phone, Address, Specimen, TestDate, TotalAmount
                FROM Patients
                ORDER BY TestDate DESC, PatientID DESC
            """)
            
            rows = cursor.fetchall()
            conn.close()
            
            # Store all patient data for filtering
            self.all_patients = []
            for row in rows:
                self.all_patients.append({
                    "patient_id": row[0],
                    "receipt_id": row[1],
                    "patient_name": row[2],
                    "refer_by": row[3],
                    "age": row[4],
                    "gender": row[5],
                    "phone": row[6],
                    "address": row[7],
                    "specimen": row[8],
                    "test_date": row[9].strftime("%Y-%m-%d") if row[9] else "",
                    "total_amount": row[10]
                })
            
            # Load patients into table
            self.load_patient_table(self.all_patients)
            self.status_label.setText(f"✅ Loaded {len(self.all_patients)} patient records")
            
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Error loading patient records: {str(e)}")
            self.status_label.setText("❌ Error loading records")
    
    def load_patient_table(self, patients):
        self.patient_table.setRowCount(len(patients))
        
        for row, patient in enumerate(patients):
            self.patient_table.setItem(row, 0, QTableWidgetItem(str(patient["patient_id"])))
            self.patient_table.setItem(row, 1, QTableWidgetItem(patient["receipt_id"]))
            self.patient_table.setItem(row, 2, QTableWidgetItem(patient["patient_name"]))
            self.patient_table.setItem(row, 3, QTableWidgetItem(patient["refer_by"]))
            self.patient_table.setItem(row, 4, QTableWidgetItem(str(patient["age"])))
            self.patient_table.setItem(row, 5, QTableWidgetItem(patient["gender"]))
            self.patient_table.setItem(row, 6, QTableWidgetItem(patient["phone"]))
            self.patient_table.setItem(row, 7, QTableWidgetItem(patient["address"]))
            self.patient_table.setItem(row, 8, QTableWidgetItem(patient["specimen"]))
            self.patient_table.setItem(row, 9, QTableWidgetItem(patient["test_date"]))
            self.patient_table.setItem(row, 10, QTableWidgetItem(f"{patient['total_amount']:.2f}"))
            
            # Set row height for better appearance
            self.patient_table.setRowHeight(row, 30)
    
    def filter_patients(self):
        search_text = self.search_input.text().lower()
        criteria = self.search_criteria.currentText()
        date_filter = self.date_filter.currentText()
        
        filtered_patients = self.all_patients.copy()
        
        # Apply text filter
        if search_text:
            if criteria == "All Fields":
                filtered_patients = [
                    p for p in filtered_patients
                    if search_text in p["patient_name"].lower() or
                       search_text in p["receipt_id"].lower() or
                       search_text in p["phone"].lower() or
                       search_text in p["address"].lower()
                ]
            elif criteria == "Patient Name":
                filtered_patients = [
                    p for p in filtered_patients
                    if search_text in p["patient_name"].lower()
                ]
            elif criteria == "Receipt ID":
                filtered_patients = [
                    p for p in filtered_patients
                    if search_text in p["receipt_id"].lower()
                ]
            elif criteria == "Phone":
                filtered_patients = [
                    p for p in filtered_patients
                    if search_text in p["phone"].lower()
                ]
            elif criteria == "Address":
                filtered_patients = [
                    p for p in filtered_patients
                    if search_text in p["address"].lower()
                ]
        
        # Apply date filter
        if date_filter != "All Dates":
            today = QDate.currentDate()
            
            if date_filter == "Today":
                filtered_patients = [
                    p for p in filtered_patients
                    if p["test_date"] == today.toString("yyyy-MM-dd")
                ]
            elif date_filter == "Last 7 Days":
                week_ago = today.addDays(-7)
                filtered_patients = [
                    p for p in filtered_patients
                    if QDate.fromString(p["test_date"], "yyyy-MM-dd") >= week_ago
                ]
            elif date_filter == "Last 30 Days":
                month_ago = today.addDays(-30)
                filtered_patients = [
                    p for p in filtered_patients
                    if QDate.fromString(p["test_date"], "yyyy-MM-dd") >= month_ago
                ]
        
        # Load filtered data into table
        self.load_patient_table(filtered_patients)
        self.status_label.setText(f"Showing {len(filtered_patients)} of {len(self.all_patients)} patient records")
    
    def get_selected_patient_id(self):
        selected_rows = self.patient_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "No Selection", "⚠️ Please select a patient record.")
            return None
            
        row = selected_rows[0].row()
        patient_id_item = self.patient_table.item(row, 0)
        if patient_id_item:
            return int(patient_id_item.text())
        return None
    
    def view_patient_details(self):
        patient_id = self.get_selected_patient_id()
        if not patient_id:
            return
            
        try:
            # Updated to use the new signature
            conn, conn_type = get_connection()
            if not conn:
                QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
                return
                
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
                QMessageBox.warning(self, "Not Found", "⚠️ Patient record not found.")
                return
            
            # Get tests for this patient
            cursor.execute("""
                SELECT TestID, TestName, Price
                FROM ReceiptTests
                WHERE PatientID = ?
            """, (patient_id,))
            
            test_rows = cursor.fetchall()
            conn.close()
            
            # Create and show patient details dialog
            dialog = PatientDetailsDialog(patient_data, test_rows, self)
            dialog.exec_()
            
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Error loading patient details: {str(e)}")
    
    def edit_patient(self):
        patient_id = self.get_selected_patient_id()
        if not patient_id:
            return
            
        # Emit signal to notify main window to open receipt form with this patient
        self.patient_selected.emit(patient_id)
    
    def delete_patient(self):
        patient_id = self.get_selected_patient_id()
        if not patient_id:
            return
            
        reply = QMessageBox.question(self, "Confirm Delete", 
                                   f"Are you sure you want to delete this patient record?",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                # Updated to use the new signature
                conn, conn_type = get_connection()
                if not conn:
                    QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
                    return
                    
                cursor = conn.cursor()
                
                # Delete patient (cascade will delete related tests)
                cursor.execute("DELETE FROM Patients WHERE PatientID = ?", (patient_id,))
                
                conn.commit()
                conn.close()
                
                # Refresh the table
                self.load_patient_records()
                QMessageBox.information(self, "Success", "✅ Patient record deleted successfully!")
                
            except Exception as e:
                QMessageBox.critical(self, "Database Error", f"❌ Error deleting patient record: {str(e)}")

class PatientDetailsDialog(QDialog):
    def __init__(self, patient_data, test_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Patient Details")
        self.setMinimumSize(500, 400)  # Changed from fixed size to minimum size
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Apply similar styling
        self.setStyleSheet("""
            QDialog {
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
            QLabel {
                color: #2c3e50;
                font-weight: 600;
                font-size: 13px;
            }
            QLabel#value {
                color: #34495e;
                font-weight: normal;
                font-size: 13px;
            }
            QTableWidget {
                gridline-color: #d0d0d0;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                background-color: white;
                alternate-background-color: #f8f9fa;
                min-height: 150px;
            }
            QHeaderView::section {
                background-color: #3498db;
                color: white;
                padding: 6px;
                border: none;
                font-weight: bold;
                font-size: 12px;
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
                min-height: 30px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        self.init_ui(patient_data, test_data)
    
    def init_ui(self, patient_data, test_data):
        # Create a scroll area for the entire form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Main container widget
        main_container = QWidget()
        main_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Main layout for the container
        layout = QVBoxLayout(main_container)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # Patient info group
        info_group = QGroupBox("Patient Information")
        info_layout = QFormLayout()
        info_layout.setSpacing(10)
        
        # Extract patient data
        patient_id, receipt_id, patient_name, refer_by, age, gender, phone, address, specimen, test_date, test_time, total_amount = patient_data
        
        # Add patient info to form
        info_layout.addRow("Patient ID:", QLabel(str(patient_id)))
        info_layout.addRow("Receipt ID:", QLabel(receipt_id))
        info_layout.addRow("Patient Name:", QLabel(patient_name))
        info_layout.addRow("Refer By:", QLabel(refer_by))
        info_layout.addRow("Age:", QLabel(str(age)))
        info_layout.addRow("Gender:", QLabel(gender))
        info_layout.addRow("Phone:", QLabel(phone))
        info_layout.addRow("Address:", QLabel(address))
        info_layout.addRow("Specimen:", QLabel(specimen))
        info_layout.addRow("Date:", QLabel(test_date))
        info_layout.addRow("Time:", QLabel(test_time))
        info_layout.addRow("Total Amount:", QLabel(f"{total_amount:.2f}"))
        
        # Style the value labels
        for i in range(info_layout.rowCount()):
            label = info_layout.itemAt(i, QFormLayout.FieldRole).widget()
            label.setObjectName("value")
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        # Tests group
        tests_group = QGroupBox("Tests")
        tests_layout = QVBoxLayout()
        
        tests_table = QTableWidget()
        tests_table.setColumnCount(3)
        tests_table.setHorizontalHeaderLabels(["Test ID", "Test Name", "Price"])
        tests_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)  # Test ID
        tests_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)            # Test Name
        tests_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Price
        tests_table.setEditTriggers(QTableWidget.NoEditTriggers)
        tests_table.setAlternatingRowColors(True)
        tests_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Add test data
        tests_table.setRowCount(len(test_data))
        for row, test in enumerate(test_data):
            tests_table.setItem(row, 0, QTableWidgetItem(test[0]))
            tests_table.setItem(row, 1, QTableWidgetItem(test[1]))
            tests_table.setItem(row, 2, QTableWidgetItem(f"{test[2]:.2f}"))
            tests_table.setRowHeight(row, 25)
        
        tests_layout.addWidget(tests_table)
        tests_group.setLayout(tests_layout)
        layout.addWidget(tests_group)
        
        # Close button
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(close_btn)
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        # Set the main container as the scroll area's widget
        scroll.setWidget(main_container)
        
        # Create a layout for the dialog and add the scroll area
        dialog_layout = QVBoxLayout(self)
        dialog_layout.setContentsMargins(0, 0, 0, 0)
        dialog_layout.addWidget(scroll)
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QGroupBox, QFormLayout, QMessageBox, QScrollArea, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon, QColor
import pyodbc
from db_connection import get_connection

class AddNewTestWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Laboratory Test Management System")
        self.setMinimumSize(900, 700)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        self.fields = {}  # Dictionary to hold input fields
        self.init_ui()    # Build UI
        self.load_tests_from_db()  # Load existing tests
        
    def init_ui(self):
        # Create a scroll area for the entire form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Main container widget
        main_container = QWidget()
        main_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Main layout for the container
        main_layout = QHBoxLayout(main_container)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # ----- Left Panel (Form) -----
        left_widget = QWidget()
        left_widget.setMaximumWidth(550)
        left_widget.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        left_layout = QVBoxLayout(left_widget)
        
        title = QLabel("Add New Laboratory Test")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 16, QFont.Bold))
        left_layout.addWidget(title)
        left_layout.addSpacing(20)
        
        form_group = QGroupBox("Test Details")
        form_layout = QFormLayout(form_group)
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        field_config = [
            ("Test ID", "T-001", "Unique identifier for the test"),
            ("Test Name", "Complete Blood Count", "Name of the laboratory test"),
            ("Charges", "500", "Cost of the test in local currency"),
            ("Sample Required", "Blood", "Type of sample needed"),
            ("Carry Out", "In-house", "Where test is performed"),
            ("Report Name", "Hematology Report", "Name of the report"),
            ("Category", "Hematology", "Test category"),
            ("Report Heading", "CBC Results", "Heading for the report")
        ]
        
        for name, placeholder, tooltip in field_config:
            label = QLabel(f"{name}:")
            label.setFont(QFont("Arial", 10, QFont.Bold))
            line_edit = QLineEdit()
            line_edit.setPlaceholderText(placeholder)
            line_edit.setToolTip(tooltip)
            line_edit.setMinimumHeight(40)
            form_layout.addRow(label, line_edit)
            self.fields[name] = line_edit
            
        left_layout.addWidget(form_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.save_btn = QPushButton(" Save Test")
        self.save_btn.setIcon(QIcon.fromTheme("document-save"))
        self.save_btn.clicked.connect(self.save_test)
        self.clear_btn = QPushButton(" Clear Form")
        self.clear_btn.setIcon(QIcon.fromTheme("edit-clear"))
        self.clear_btn.clicked.connect(self.clear_form)
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.clear_btn)
        left_layout.addLayout(button_layout)
        left_layout.addStretch()
        
        # ----- Right Panel (Table) -----
        right_widget = QWidget()
        right_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        right_layout = QVBoxLayout(right_widget)
        
        table_title = QLabel("All Laboratory Tests")
        table_title.setFont(QFont("Arial", 14, QFont.Bold))
        table_title.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(table_title)
        
        self.test_table = QTableWidget()
        self.test_table.setColumnCount(len(field_config))
        self.test_table.setHorizontalHeaderLabels([name for name, _, _ in field_config])
        self.test_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.test_table.setAlternatingRowColors(True)
        self.test_table.setSortingEnabled(True)
        self.test_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        right_layout.addWidget(self.test_table)
        
        # Add panels to main layout
        main_layout.addWidget(left_widget, 45)
        main_layout.addWidget(right_widget, 55)
        
        # Set the main container as the scroll area's widget
        scroll.setWidget(main_container)
        
        # Create a layout for the window and add the scroll area
        window_layout = QVBoxLayout(self)
        window_layout.setContentsMargins(0, 0, 0, 0)
        window_layout.addWidget(scroll)
        
        # Apply modern styling matching other windows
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
            QLineEdit {
                padding: 6px;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                background-color: white;
                font-size: 13px;
                min-height: 30px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
            QLabel {
                color: #2c3e50;
                font-weight: 600;
                font-size: 13px;
            }
            QLabel#title {
                color: #2c3e50;
                font-size: 18px;
                font-weight: bold;
            }
        """)
        
    # ---------------- Database Operations ----------------
    def load_tests_from_db(self):
        try:
            conn, _ = get_connection()
            if not conn:
                QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
                return
                
            cursor = conn.cursor()
            cursor.execute("SELECT TestID, TestName, Charges, SampleRequired, CarryOut, Report, Category, ReportHeading FROM Tests")
            rows = cursor.fetchall()
            self.test_table.setRowCount(0)
            for row_idx, row in enumerate(rows):
                self.test_table.insertRow(row_idx)
                for col_idx, value in enumerate(row):
                    self.test_table.setItem(row_idx, col_idx, QTableWidgetItem(str(value)))
                self.test_table.setRowHeight(row_idx, 35)
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Error loading data: {str(e)}")
            
    def save_test(self):
        test_data = [self.fields[name].text().strip() for name in self.fields]
        if any(not val for val in test_data):
            QMessageBox.warning(self, "Validation Error", "⚠️ Please fill all fields before saving!")
            return
            
        test_id, test_name, charges_str, sample_required, carry_out, report_name, category, report_heading = test_data
        
        try:
            charges = float(charges_str)
        except ValueError:
            QMessageBox.warning(self, "Validation Error", "⚠️ Charges must be a valid number!")
            return
            
        conn, _ = get_connection()
        if not conn:
            QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
            return
            
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM Tests WHERE TestID = ?", test_id)
            if cursor.fetchone()[0] > 0:
                QMessageBox.warning(self, "Duplicate ID", f"⚠️ Test ID '{test_id}' already exists.")
                return
                
            cursor.execute("""
                INSERT INTO Tests (TestID, TestName, Charges, SampleRequired, CarryOut, Report, Category, ReportHeading)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (test_id, test_name, charges, sample_required, carry_out, report_name, category, report_heading))
            
            conn.commit()
            QMessageBox.information(self, "Success", "✅ Test saved successfully!")
            self.clear_form()
            self.load_tests_from_db()
            
        except pyodbc.IntegrityError as e:
            QMessageBox.critical(self, "Database Error", f"❌ Integrity error: {e}")
            conn.rollback()
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Error saving data: {e}")
            conn.rollback()
        finally:
            conn.close()
            
    def clear_form(self):
        for field in self.fields.values():
            field.clear()
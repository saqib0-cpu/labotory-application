import sys
import pyodbc
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QApplication,
    QGroupBox, QFrame, QMessageBox, QScrollArea, QSizePolicy, QDialog,
    QFormLayout, QDialogButtonBox
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont, QIcon, QColor
from db_connection import get_connection

# ---------------- Database Helper ----------------
def get_db_connection():
    # Updated to use the new signature
    conn, conn_type = get_connection()
    if conn is None:
        print("Failed to connect to the database.")
    return conn
   
class Database:
    def __init__(self):
        # Updated to use the new signature
        self.conn, self.conn_type = get_connection()
        if not self.conn:
            raise ConnectionError("❌ Could not connect to database.")
    
    def get_all_tests(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT TestID, TestName, Charges FROM Tests ORDER BY TestName")
        return cursor.fetchall()
    
    def get_filtered_tests(self, search_text):
        cursor = self.conn.cursor()
        query = "SELECT TestID, TestName, Charges FROM Tests WHERE TestName LIKE ? OR TestID LIKE ? ORDER BY TestName"
        cursor.execute(query, f"%{search_text}%", f"%{search_text}%")
        return cursor.fetchall()
    def insert_test(self, test_id, test_name, charges):
        cursor = self.conn.cursor()
        try:
            cursor.execute("INSERT INTO Tests (TestID, TestName, Charges) VALUES (?, ?, ?)",
                           test_id, test_name, charges)
            self.conn.commit()
            return True
        except pyodbc.IntegrityError as e:
            QMessageBox.warning(None, "Database Error", f"⚠️ Cannot add test: Duplicate Test ID '{test_id}'. Please use a unique ID. Error: {e}")
            self.conn.rollback()
            return False
        except Exception as e:
            QMessageBox.critical(None, "Database Error", f"❌ Error inserting test: {e}")
            self.conn.rollback()
            return False
    def update_test(self, test_id, test_name, charges):
        cursor = self.conn.cursor()
        try:
            cursor.execute("UPDATE Tests SET TestName = ?, Charges = ? WHERE TestID = ?",
                           test_name, charges, test_id)
            self.conn.commit()
            return True
        except Exception as e:
            QMessageBox.critical(None, "Database Error", f"❌ Error updating test: {e}")
            self.conn.rollback()
            return False
    def delete_test(self, test_id):
        cursor = self.conn.cursor()
        try:
            cursor.execute("DELETE FROM Tests WHERE TestID = ?", test_id)
            self.conn.commit()
            return True
        except Exception as e:
            QMessageBox.critical(None, "Database Error", f"❌ Error deleting test: {e}")
            self.conn.rollback()
            return False

# ---------------- Edit Test Dialog ----------------
class EditTestDialog(QDialog):
    def __init__(self, test_data=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Test")
        self.setMinimumSize(400, 250)
        self.setModal(True)
        
        # Apply consistent styling
        self.setStyleSheet("""
            QDialog {
                font-family: 'Segoe UI', Arial;
                background-color: #f5f7fa;
            }
            QLabel {
                color: #2c3e50;
                font-weight: 600;
                font-size: 13px;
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
            QPushButton#cancelBtn {
                background-color: #e74c3c;
            }
            QPushButton#cancelBtn:hover {
                background-color: #c0392b;
            }
        """)
        
        self.test_id = None
        self.init_ui(test_data)
        
    def init_ui(self, test_data):
        layout = QVBoxLayout(self)
        form_layout = QFormLayout()
        form_layout.setSpacing(15)
        form_layout.setLabelAlignment(Qt.AlignRight)
        
        # Test ID field
        self.id_edit = QLineEdit()
        self.id_edit.setPlaceholderText("Enter Test ID")
        if test_data:
            self.id_edit.setText(test_data[0])
            self.test_id = test_data[0]
            self.id_edit.setReadOnly(True)  # ID cannot be changed
        form_layout.addRow("Test ID:", self.id_edit)
        
        # Test Name field
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Enter Test Name")
        if test_data:
            self.name_edit.setText(test_data[1])
        form_layout.addRow("Test Name:", self.name_edit)
        
        # Charges field
        self.charges_edit = QLineEdit()
        self.charges_edit.setPlaceholderText("Enter Charges")
        if test_data:
            self.charges_edit.setText(str(test_data[2]))
        form_layout.addRow("Charges:", self.charges_edit)
        
        layout.addLayout(form_layout)
        
        # Buttons
        button_box = QDialogButtonBox()
        update_button = button_box.addButton("Update", QDialogButtonBox.AcceptRole)
        update_button.setObjectName("updateBtn")
        cancel_button = button_box.addButton("Cancel", QDialogButtonBox.RejectRole)
        cancel_button.setObjectName("cancelBtn")
        
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        
        layout.addWidget(button_box)
    
    def get_test_data(self):
        test_id = self.id_edit.text().strip()
        test_name = self.name_edit.text().strip()
        charges_str = self.charges_edit.text().strip()
        
        try:
            charges = float(charges_str)
        except ValueError:
            QMessageBox.warning(self, "Validation Error", "⚠️ Charges must be a valid number!")
            return None
            
        if not test_id or not test_name:
            QMessageBox.warning(self, "Validation Error", "⚠️ Test ID and Test Name are required!")
            return None
            
        return (test_id, test_name, charges)

# ---------------- GUI ----------------
class TestChargesWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Test Charges Management System")
        self.setMinimumSize(800, 600)  # Reduced minimum size for better responsiveness
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Database connection
        try:
            self.db = Database()
        except ConnectionError as e:
            QMessageBox.critical(self, "Database Connection Error", f"❌ {e}")
            sys.exit(1) # Exit if no DB connection
            
        # This will store the state of the tests when loaded from DB,
        # useful for tracking changes for saving.
        self.initial_db_tests_state = {} # {test_id: {"name": "TestName", "charges": "123.45"}}
        
        # Apply modern styling (retained and adjusted for consistency)
        self.setStyleSheet("""
            QWidget {
                background-color: #f5f7fa; /* Light grey/blue background for consistency */
                font-family: 'Segoe UI', Arial, sans-serif;
                color: #2c3e50; /* Dark text for general widgets */
                font-size: 12px;
            }
            QLabel { /* General QLabel style */
                color: #2c3e50;
                font-weight: 600;
                font-size: 13px;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #3498db; /* Consistent blue border */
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
                color: #3498db; /* Consistent blue title */
            }
            QLineEdit {
                padding: 6px; /* Slightly reduced padding */
                border: 1px solid #d0d0d0; /* Lighter border for consistency */
                border-radius: 6px; /* Consistent border radius */
                background-color: white;
                font-size: 13px; /* Consistent font size */
                min-height: 30px;
            }
            QLineEdit:focus {
                border: 2px solid #3498db; /* Consistent focus border */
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
            QPushButton#searchBtn {
                background-color: #2ecc71; /* Green search button */
            }
            QPushButton#searchBtn:hover {
                background-color: #27ae60;
            }
            QPushButton#addBtn {
                background-color: #9b59b6; /* Purple add button */
            }
            QPushButton#addBtn:hover {
                background-color: #8e44ad;
            }
            QPushButton#saveBtn {
                background-color: #f39c12; /* Orange save button */
            }
            QPushButton#saveBtn:hover {
                background-color: #d35400;
            }
            QPushButton#refreshBtn {
                background-color: #34495e; /* Darker refresh button */
            }
            QPushButton#refreshBtn:hover {
                background-color: #2c3e50;
            }
            QPushButton#editBtn {
                background-color: #3498db;
                max-width: 80px;
                font-size: 12px;
                padding: 6px 12px;
            }
            QPushButton#editBtn:hover {
                background-color: #2980b9;
            }
            QTableWidget {
                gridline-color: #d0d0d0;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                background-color: white;
                alternate-background-color: #f8f9fa; /* Lighter alternate background */
                min-height: 150px;
            }
            QTableWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            QHeaderView::section {
                background-color: #3498db; /* Consistent blue header */
                color: white;
                padding: 6px; /* Consistent padding */
                border: none; /* No border for header sections */
                font-weight: bold;
                font-size: 12px; /* Consistent font size */
            }
            QTableWidget::item {
                padding: 6px; /* Adjusted item padding */
            }
            QTableWidget::item:focus {
                border: 2px solid #3498db;
                background-color: #e8f4fc;
            }
            QFrame { /* Style for statistics frame */
                background-color: #ecf0f1;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                padding: 10px;
            }
            QFrame QLabel {
                font-weight: bold;
                color: #2c3e50;
                padding: 3px 8px; /* Padding for stats labels */
                background-color: #e0e6ea; /* Slightly darker background for stats labels */
                border-radius: 4px;
                font-size: 12px;
            }
        """)
        
        self.init_ui()
        self.load_table() # Load data from DB on startup
        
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
        
        # === Search Section ===
        search_group = QGroupBox("Search Tests")
        search_layout = QHBoxLayout(search_group)
        
        search_label = QLabel("Search Test:")
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter Test Name or ID...")
        self.search_input.textChanged.connect(self.search_test) # Dynamic search
        
        self.search_btn = QPushButton(" Search")
        self.search_btn.setObjectName("searchBtn")
        self.search_btn.setIcon(QIcon.fromTheme("edit-find"))
        self.search_btn.clicked.connect(self.search_test) # Explicit search
        
        self.refresh_btn = QPushButton(" Refresh")
        self.refresh_btn.setObjectName("refreshBtn")
        self.refresh_btn.setIcon(QIcon.fromTheme("view-refresh"))
        self.refresh_btn.clicked.connect(self.load_table)
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_btn)
        search_layout.addWidget(self.refresh_btn)
        
        main_layout.addWidget(search_group)
        
        # === Statistics Frame ===
        stats_frame = QFrame()
        stats_layout = QHBoxLayout(stats_frame)
        
        self.total_tests_label = QLabel("Total Tests: 0")
        self.filtered_tests_label = QLabel("Filtered: 0")
        self.avg_charge_label = QLabel("Avg Charge: ₹0.00") # More precise initial value
        
        stats_layout.addWidget(self.total_tests_label)
        stats_layout.addWidget(self.filtered_tests_label)
        stats_layout.addWidget(self.avg_charge_label)
        stats_layout.addStretch()
        
        main_layout.addWidget(stats_frame)
        
        # === Test Charges Table ===
        table_group = QGroupBox("Test Charges (Double-click to edit charges)")
        table_layout = QVBoxLayout(table_group)
        
        self.test_table = QTableWidget()
        self.test_table.setColumnCount(4)  # Added a column for the edit button
        self.test_table.setHorizontalHeaderLabels(["Test ID", "Test Name", "Charges (₹)", "Actions"])
        self.test_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents) # Test ID
        self.test_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)       # Test Name
        self.test_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents) # Charges
        self.test_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents) # Actions
        self.test_table.setAlternatingRowColors(True)
        self.test_table.setEditTriggers(QTableWidget.DoubleClicked | QTableWidget.EditKeyPressed)
        self.test_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        table_layout.addWidget(self.test_table)
        main_layout.addWidget(table_group)
        
        # === Action Buttons ===
        btn_group = QGroupBox("Actions")
        btn_layout = QHBoxLayout(btn_group)
        
        self.add_btn = QPushButton(" Add New Test")
        self.add_btn.setObjectName("addBtn")
        self.add_btn.setIcon(QIcon.fromTheme("list-add"))
        self.add_btn.clicked.connect(self.add_new_test)
        
        self.save_btn = QPushButton(" Save All Changes")
        self.save_btn.setObjectName("saveBtn")
        self.save_btn.setIcon(QIcon.fromTheme("document-save"))
        self.save_btn.clicked.connect(self.save_changes)
        
        btn_layout.addWidget(self.add_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self.save_btn)
        
        main_layout.addWidget(btn_group)
        
        # Set the main container as the scroll area's widget
        scroll.setWidget(main_container)
        
        # Create a layout for the window and add the scroll area
        window_layout = QVBoxLayout(self)
        window_layout.setContentsMargins(0, 0, 0, 0)
        window_layout.addWidget(scroll)
        
    def load_table(self):
        """Loads all test records from the database into the table and updates statistics."""
        self.test_table.setRowCount(0) # Clear table
        
        try:
            db_records = self.db.get_all_tests()
            self.initial_db_tests_state = {str(test[0]): {"name": str(test[1]), "charges": str(float(test[2])) if test[2] is not None else "0.00"} for test in db_records}
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Failed to load tests from database: {e}")
            db_records = []
            self.initial_db_tests_state = {}
        self._populate_table_and_stats(db_records, is_filtered=False)
        
    def search_test(self):
        """Filters test records based on search input and updates the table and statistics."""
        search_text = self.search_input.text().strip().lower()
        
        if not search_text:
            self.load_table() # If search box is empty, show all tests
            return
            
        try:
            filtered_records = self.db.get_filtered_tests(search_text)
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Failed to search tests in database: {e}")
            filtered_records = []
        self._populate_table_and_stats(filtered_records, is_filtered=True)
        
    def _populate_table_and_stats(self, records, is_filtered=False):
        """Helper to populate the table and update statistics based on a list of records."""
        self.test_table.setRowCount(len(records))
        total_charges = 0.0
        
        for row, test in enumerate(records):
            test_id = str(test[0])
            test_name = str(test[1])
            charges = float(test[2]) if test[2] is not None else 0.0
            self.test_table.setItem(row, 0, QTableWidgetItem(test_id))
            self.test_table.setItem(row, 1, QTableWidgetItem(test_name))
            
            charge_item = QTableWidgetItem(f"{charges:.2f}")
            charge_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.test_table.setItem(row, 2, charge_item)
            
            # Add edit button
            edit_btn = QPushButton("Edit")
            edit_btn.setObjectName("editBtn")
            edit_btn.setIcon(QIcon.fromTheme("document-edit"))
            edit_btn.setProperty("row", row)
            edit_btn.clicked.connect(self.edit_test)
            
            # Create a widget to hold the button and set it as the cell widget
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(2, 2, 2, 2)
            btn_layout.addWidget(edit_btn)
            btn_layout.setAlignment(Qt.AlignCenter)
            
            self.test_table.setCellWidget(row, 3, btn_widget)
            
            total_charges += charges
            self.test_table.setRowHeight(row, 35) # Consistent row height
            
        # Update statistics labels
        if not is_filtered:
            self.total_tests_label.setText(f"Total Tests: {len(records)}")
        self.filtered_tests_label.setText(f"Filtered: {len(records)}")
        avg_charge = total_charges / len(records) if records else 0.0
        self.avg_charge_label.setText(f"Avg Charge: ₹{avg_charge:.2f}")
        
    def add_new_test(self):
        """Adds a new empty, editable row to the table."""
        row_pos = self.test_table.rowCount()
        self.test_table.insertRow(row_pos)
        
        # Add empty items, making the TestID editable for new entries
        test_id_item = QTableWidgetItem("")
        test_id_item.setFlags(test_id_item.flags() | Qt.ItemIsEditable) # Explicitly set editable
        self.test_table.setItem(row_pos, 0, test_id_item)
        test_name_item = QTableWidgetItem("")
        test_name_item.setFlags(test_name_item.flags() | Qt.ItemIsEditable)
        self.test_table.setItem(row_pos, 1, test_name_item)
            
        charge_item = QTableWidgetItem("0.00") # Default charge
        charge_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
        charge_item.setFlags(charge_item.flags() | Qt.ItemIsEditable)
        self.test_table.setItem(row_pos, 2, charge_item)
        
        # Add edit button
        edit_btn = QPushButton("Edit")
        edit_btn.setObjectName("editBtn")
        edit_btn.setIcon(QIcon.fromTheme("document-edit"))
        edit_btn.setProperty("row", row_pos)
        edit_btn.clicked.connect(self.edit_test)
        
        # Create a widget to hold the button and set it as the cell widget
        btn_widget = QWidget()
        btn_layout = QHBoxLayout(btn_widget)
        btn_layout.setContentsMargins(2, 2, 2, 2)
        btn_layout.addWidget(edit_btn)
        btn_layout.setAlignment(Qt.AlignCenter)
        
        self.test_table.setCellWidget(row_pos, 3, btn_widget)
        
        self.test_table.setRowHeight(row_pos, 35)
        self.test_table.scrollToBottom()
        
        # Set focus to the first cell of new row for immediate input
        self.test_table.setCurrentCell(row_pos, 0)
        
    def edit_test(self):
        """Opens a dialog to edit the selected test."""
        # Get the row index from the button's property
        button = self.sender()
        if not button:
            return
            
        row = button.property("row")
        if row is None or row < 0 or row >= self.test_table.rowCount():
            return
            
        # Get the test data from the table
        test_id_item = self.test_table.item(row, 0)
        test_name_item = self.test_table.item(row, 1)
        charges_item = self.test_table.item(row, 2)
        
        if not test_id_item or not test_name_item or not charges_item:
            return
            
        test_id = test_id_item.text()
        test_name = test_name_item.text()
        charges_str = charges_item.text()
        
        try:
            charges = float(charges_str)
        except ValueError:
            charges = 0.0
            
        # Open the edit dialog
        dialog = EditTestDialog((test_id, test_name, charges), self)
        if dialog.exec_() == QDialog.Accepted:
            # Get the updated data from the dialog
            updated_data = dialog.get_test_data()
            if updated_data:
                # Update the table with the new data
                self.test_table.setItem(row, 1, QTableWidgetItem(updated_data[1]))
                charge_item = QTableWidgetItem(f"{updated_data[2]:.2f}")
                charge_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.test_table.setItem(row, 2, charge_item)
                
                # Show success message
                QMessageBox.information(self, "Success", "✅ Test updated successfully!")
                
    def save_changes(self):
        """
        Saves all changes (new, updated, and deleted rows) from the table to the database.
        """
        if not self.db.conn:
            QMessageBox.critical(self, "Database Error", "❌ No database connection to save changes.")
            return False
        current_ui_tests = {} # {test_id: {"name": ..., "charges": ...}} from current UI
        for row in range(self.test_table.rowCount()):
            test_id_item = self.test_table.item(row, 0)
            test_name_item = self.test_table.item(row, 1)
            charges_item = self.test_table.item(row, 2)
            test_id = test_id_item.text().strip() if test_id_item else ""
            test_name = test_name_item.text().strip() if test_name_item else ""
            charges_str = charges_item.text().strip() if charges_item else "0.00"
            if not test_id:
                QMessageBox.warning(self, "Validation Error", f"⚠️ Row {row+1}: Test ID cannot be empty.")
                self.test_table.scrollToItem(test_id_item or QTableWidgetItem()) # Scroll to problematic cell
                return
            try:
                charges = float(charges_str)
            except ValueError:
                QMessageBox.warning(self, "Validation Error", f"⚠️ Row {row+1}: Charges must be a valid number.")
                self.test_table.scrollToItem(charges_item or QTableWidgetItem())
                return
            current_ui_tests[test_id] = {"name": test_name, "charges": f"{charges:.2f}"}
        # Identify changes
        tests_to_delete = set(self.initial_db_tests_state.keys()) - set(current_ui_tests.keys())
        tests_to_add = set(current_ui_tests.keys()) - set(self.initial_db_tests_state.keys())
        tests_to_update = set(current_ui_tests.keys()) & set(self.initial_db_tests_state.keys())
        overall_success = True
        
        # 1. Delete removed tests
        for test_id in tests_to_delete:
            if not self.db.delete_test(test_id):
                overall_success = False
        # 2. Add new tests
        for test_id in tests_to_add:
            test_data = current_ui_tests[test_id]
            if not self.db.insert_test(test_id, test_data["name"], test_data["charges"]):
                overall_success = False
        # 3. Update existing tests if changed
        for test_id in tests_to_update:
            db_data = self.initial_db_tests_state[test_id]
            ui_data = current_ui_tests[test_id]
            
            # Compare name and charges (convert charges to float for comparison)
            if db_data["name"] != ui_data["name"] or float(db_data["charges"]) != float(ui_data["charges"]):
                if not self.db.update_test(test_id, ui_data["name"], ui_data["charges"]):
                    overall_success = False
        if overall_success:
            QMessageBox.information(self, "Success", "✅ All changes have been saved successfully!")
            self.load_table()  # Refresh table to show updated data from DB
        else:
            QMessageBox.warning(self, "Partial Success/Error", "⚠️ Some changes could not be saved due to database errors. Check console for details.")
            
    def closeEvent(self, event):
        """Closes the database connection when the window is closed."""
        if self.db.conn:
            self.db.conn.close()
        event.accept()
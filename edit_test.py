import sys
import pyodbc
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QApplication,
    QGroupBox, QFrame, QMessageBox, QGridLayout
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon
from db_connection import get_connection

# ---------------- Database Helper ----------------
def get_db_connection():
    conn, conn_type = get_connection()
    if conn is None:
        print(f"Database connection error: Failed to connect to database.")
        return None
    return conn

class Database:
    def __init__(self):
        self.conn, self.conn_type = get_connection()
        if not self.conn:
            # Raise an exception here if connection is critical for application start
            # or handle it gracefully in the calling code.
            raise ConnectionError("❌ Could not connect to database.")
    
    def search_test(self, name):
        """
        Searches for tests by name and returns TestID, TestName, ReportHeading.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT TestID, TestName, ReportHeading FROM Tests WHERE TestName LIKE ?",
            f"%{name}%"
        )
        return cursor.fetchall()
    
    def get_test_info_by_id(self, test_id):
        """
        Retrieves TestName and ReportHeading for a given TestID.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT TestName, ReportHeading FROM Tests WHERE TestID = ?",
            test_id
        )
        return cursor.fetchone()
        
    def get_test_parameters(self, test_id):
        """
        Retrieves all parameters for a given TestID from EditsTest.
        """
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT TestNo, TestID, Particulars, PartHeadNo, PartHead, Result, Units, MaleRange, FemaleRange "
            "FROM EditsTest WHERE TestID = ?",
            test_id
        )
        return cursor.fetchall()
        
    def save_edit_row(self, row_data):
        """
        Inserts or updates a single row in the EditsTest table.
        row_data = (TestNo, TestID, Particulars, PartHeadNo, PartHead, Result, Units, MaleRange, FemaleRange)
        """
        cursor = self.conn.cursor()
        
        # Ensure TestID and Particulars are not empty for the WHERE clause
        test_id = row_data[1]
        particulars = row_data[2]
        
        if not test_id or not particulars:
            print(f"Skipping save for invalid row: TestID='{test_id}', Particulars='{particulars}'")
            return
            
        # Check if row exists based on TestID and Particulars
        cursor.execute("""
            SELECT COUNT(*) FROM EditsTest
            WHERE TestID = ? AND Particulars = ?
        """, (test_id, particulars))
        exists = cursor.fetchone()[0]
        
        if exists:
            # Update existing row
            cursor.execute("""
                UPDATE EditsTest
                SET TestNo=?, PartHeadNo=?, PartHead=?, Result=?, Units=?, MaleRange=?, FemaleRange=?
                WHERE TestID=? AND Particulars=?
            """, (row_data[0], row_data[3], row_data[4], row_data[5], row_data[6], row_data[7], row_data[8],
                  test_id, particulars))
        else:
            # Insert new row
            cursor.execute("""
                INSERT INTO EditsTest
                (TestNo, TestID, Particulars, PartHeadNo, PartHead, Result, Units, MaleRange, FemaleRange)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, row_data)
        # Commit outside the loop in save_changes for efficiency
        # self.conn.commit()
        
    def delete_edit_row(self, test_id, particulars):
        """
        Deletes a specific parameter row from EditsTest.
        """
        cursor = self.conn.cursor()
        cursor.execute("""
            DELETE FROM EditsTest WHERE TestID = ? AND Particulars = ?
        """, (test_id, particulars))
        # Commit outside the loop in save_changes for efficiency
        # self.conn.commit()

# ---------------- GUI ----------------
class EditTestWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Laboratory Test Editor")
        self.setMinimumSize(1000, 700)
        
        # Apply modern styling matching other forms
        self.setStyleSheet("""
            QWidget {
                font-family: 'Segoe UI', Arial;
                background-color: #f5f7fa;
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
                padding: 10px 20px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
            QPushButton#searchBtn {
                background-color: #2ecc71;
            }
            QPushButton#searchBtn:hover {
                background-color: #27ae60;
            }
            QPushButton#addBtn {
                background-color: #9b59b6;
            }
            QPushButton#addBtn:hover {
                background-color: #8e44ad;
            }
            QPushButton#removeBtn {
                background-color: #e74c3c;
            }
            QPushButton#removeBtn:hover {
                background-color: #c0392b;
            }
            QPushButton#saveBtn {
                background-color: #f39c12;
            }
            QPushButton#saveBtn:hover {
                background-color: #d35400;
            }
            QTableWidget {
                gridline-color: #d0d0d0;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                background-color: white;
                alternate-background-color: #f8f9fa;
            }
            QTableWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            QHeaderView::section {
                background-color: #3498db;
                color: white;
                padding: 8px;
                border: none;
                font-weight: bold;
                font-size: 13px;
            }
            QLineEdit {
                padding: 8px;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                background-color: white;
                font-size: 13px;
                min-height: 40px; /* Increased height for input fields */
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
            QLabel {
                color: #2c3e50;
                font-weight: 600;
            }
            QFrame#infoFrame {
                background-color: #ecf0f1;
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                padding: 15px;
            }
            QLabel.infoLabel {
                font-weight: bold;
                padding: 8px;
                background-color: white;
                border-radius: 4px;
                border: 1px solid #dce4ee;
                min-height: 20px;
            }
        """)
        
        # DB
        try:
            self.db = Database()
        except ConnectionError as e:
            QMessageBox.critical(self, "Database Connection Error", f"❌ {e}")
            sys.exit(1) # Exit if no DB connection
            
        self.current_test_id = None # Store the TestID of the currently loaded test
        self.init_ui()
        
    def init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # === Search Section ===
        search_group = QGroupBox("Search Test")
        search_layout = QVBoxLayout(search_group) # Use QVBoxLayout for vertical stacking
        
        search_input_layout = QHBoxLayout() # For label, input, button side-by-side
        search_label = QLabel("Search Test by Name:")
        search_label.setFont(QFont("Arial", 10, QFont.Bold))
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter test name to search...")
        # Connect for dynamic search as user types
        self.search_input.textChanged.connect(self.filter_search_results)
        
        self.search_btn = QPushButton(" Search")
        self.search_btn.setObjectName("searchBtn")
        self.search_btn.setIcon(QIcon.fromTheme("edit-find"))
        self.search_btn.setMinimumHeight(45)
        # Also trigger search on button click (for explicit search)
        self.search_btn.clicked.connect(lambda: self.filter_search_results(self.search_input.text()))
        
        search_input_layout.addWidget(search_label)
        search_input_layout.addWidget(self.search_input)
        search_input_layout.addWidget(self.search_btn)
        search_layout.addLayout(search_input_layout)
        
        # New Table for Search Results
        self.search_results_table = QTableWidget()
        self.search_results_table.setColumnCount(3)
        self.search_results_table.setHorizontalHeaderLabels(["Test ID", "Test Name", "Report Heading"])
        self.search_results_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.search_results_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.search_results_table.setSelectionMode(QTableWidget.SingleSelection)
        # Connect double-click to load parameters for the selected test
        self.search_results_table.itemDoubleClicked.connect(self.select_test_from_search_results)
        self.search_results_table.setMinimumHeight(150) # Give it some initial height
        
        search_layout.addWidget(self.search_results_table)
        main_layout.addWidget(search_group)
        
        # === Selected Test Information ===
        info_frame = QFrame()
        info_frame.setObjectName("infoFrame")
        info_layout = QVBoxLayout(info_frame)
        
        info_title = QLabel("Selected Test Information")
        info_title.setFont(QFont("Arial", 12, QFont.Bold))
        info_title.setAlignment(Qt.AlignCenter)
        info_layout.addWidget(info_title)
        
        info_grid = QGridLayout()
        info_grid.addWidget(QLabel("Test Name:"), 0, 0)
        self.desc_label = QLabel("No test selected")
        self.desc_label.setObjectName("infoLabel")
        info_grid.addWidget(self.desc_label, 0, 1)
        
        info_grid.addWidget(QLabel("Report Heading:"), 1, 0)
        self.report_head_label = QLabel("No test selected")
        self.report_head_label.setObjectName("infoLabel")
        info_grid.addWidget(self.report_head_label, 1, 1)
        
        info_layout.addLayout(info_grid)
        main_layout.addWidget(info_frame)
        
        # === Test Parameters Table ===
        table_group = QGroupBox("Test Parameters (Double-click cells to edit)")
        table_layout = QVBoxLayout(table_group)
        
        self.test_table = QTableWidget()
        self.test_table.setColumnCount(9)
        self.test_table.setHorizontalHeaderLabels([
            "Test No", "Test ID", "Particulars", "Part Head No",
            "Part Head", "Result", "Units", "Male Range", "Female Range"
        ])
        self.test_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.test_table.setAlternatingRowColors(True)
        self.test_table.setEditTriggers(QTableWidget.DoubleClicked | QTableWidget.EditKeyPressed)
        
        table_layout.addWidget(self.test_table)
        main_layout.addWidget(table_group)
        
        # === Buttons for Table Actions ===
        btn_group = QGroupBox("Table Actions")
        btn_layout = QHBoxLayout(btn_group)
        
        self.add_row_btn = QPushButton(" Add New Row")
        self.add_row_btn.setObjectName("addBtn")
        self.add_row_btn.setIcon(QIcon.fromTheme("list-add"))
        self.add_row_btn.setMinimumHeight(45)
        self.add_row_btn.clicked.connect(self.add_row)
        
        self.remove_row_btn = QPushButton(" Remove Selected Row")
        self.remove_row_btn.setObjectName("removeBtn")
        self.remove_row_btn.setIcon(QIcon.fromTheme("list-remove"))
        self.remove_row_btn.setMinimumHeight(45)
        self.remove_row_btn.clicked.connect(self.remove_row)
        
        # Save button is now more prominent and separate
        self.save_btn = QPushButton(" Save Changes")
        self.save_btn.setObjectName("saveBtn")
        self.save_btn.setIcon(QIcon.fromTheme("document-save"))
        self.save_btn.setMinimumHeight(45)
        self.save_btn.clicked.connect(self.save_changes)
        
        btn_layout.addWidget(self.add_row_btn)
        btn_layout.addWidget(self.remove_row_btn)
        btn_layout.addStretch() # Pushes save button to the right
        btn_layout.addWidget(self.save_btn)
        
        main_layout.addWidget(btn_group)
        self.setLayout(main_layout)
    
    # ---------------- Functions ----------------
    def filter_search_results(self, text):
        """
        Dynamically filters and displays test results in self.search_results_table.
        """
        self.search_results_table.setRowCount(0) # Clear previous results
        if not text:
            return
            
        results = self.db.search_test(text.strip())
        self.search_results_table.setRowCount(len(results))
        for row_idx, test_data in enumerate(results):
            # test_data is (TestID, TestName, ReportHeading)
            self.search_results_table.setItem(row_idx, 0, QTableWidgetItem(str(test_data[0])))
            self.search_results_table.setItem(row_idx, 1, QTableWidgetItem(test_data[1]))
            self.search_results_table.setItem(row_idx, 2, QTableWidgetItem(test_data[2]))
            self.search_results_table.setRowHeight(row_idx, 30)
            
    def select_test_from_search_results(self):
        """
        Loads the parameters for the test selected (double-clicked) in the search results table.
        """
        selected_items = self.search_results_table.selectedItems()
        if not selected_items:
            return
            
        # Get data from the selected row
        row_index = selected_items[0].row()
        test_id = self.search_results_table.item(row_index, 0).text()
        test_name = self.search_results_table.item(row_index, 1).text()
        report_heading = self.search_results_table.item(row_index, 2).text()
        
        self.load_parameters_for_selected_test(test_id, test_name, report_heading)
        
    def load_parameters_for_selected_test(self, test_id, test_name=None, report_heading=None):
        """
        Loads the details and parameters for a specific test ID.
        """
        if not test_id:
            QMessageBox.warning(self, "Error", "⚠️ Invalid Test ID provided.")
            return
            
        self.current_test_id = test_id # Set the current test ID
        
        # If test_name or report_heading are not provided (e.g., when reloading after save)
        if test_name is None or report_heading is None:
            test_info = self.db.get_test_info_by_id(test_id)
            if test_info:
                test_name = test_info[0]
                report_heading = test_info[1]
            else:
                QMessageBox.warning(self, "Not Found", f"⚠️ Test ID {test_id} not found.")
                # Clear info and table if test not found
                self.desc_label.setText("No test selected")
                self.desc_label.setStyleSheet("color: #e74c3c;")
                self.report_head_label.setText("No test selected")
                self.report_head_label.setStyleSheet("color: #e74c3c;")
                self.test_table.setRowCount(0)
                self.current_test_id = None
                return
                
        # Update info labels
        self.desc_label.setText(test_name)
        self.desc_label.setStyleSheet("color: #27ae60;")  # Green for success
        self.report_head_label.setText(report_heading)
        self.report_head_label.setStyleSheet("color: #27ae60;")  # Green for success
        
        # Load parameters for the selected test
        rows = self.db.get_test_parameters(self.current_test_id)
        self.test_table.setRowCount(0) # Clear existing parameters
        for row_data in rows:
            row_pos = self.test_table.rowCount()
            self.test_table.insertRow(row_pos)
            for col, value in enumerate(row_data):
                self.test_table.setItem(row_pos, col, QTableWidgetItem(str(value)))
            self.test_table.setRowHeight(row_pos, 30)  # Consistent row height
    
    def add_row(self):
        """
        Adds a new empty row to the test parameters table, pre-filling Test ID and a default Test No.
        """
        if not self.current_test_id:
            QMessageBox.warning(self, "Error", "⚠️ Please select a test first before adding parameters.")
            return
            
        row_pos = self.test_table.rowCount()
        self.test_table.insertRow(row_pos)
        # Pre-fill TestNo (can be edited by user) and TestID
        self.test_table.setItem(row_pos, 0, QTableWidgetItem(str(row_pos + 1))) # Simple auto-increment
        self.test_table.setItem(row_pos, 1, QTableWidgetItem(str(self.current_test_id))) # Automatically set TestID
        # Fill other columns with empty items
        for col in range(self.test_table.columnCount()):
            if col not in [0, 1]: # Skip Test No and Test ID as they're already set
                self.test_table.setItem(row_pos, col, QTableWidgetItem(""))
        self.test_table.setRowHeight(row_pos, 30)  # Consistent row height
    
    def remove_row(self):
        """
        Removes selected rows from the test parameters table.
        """
        selected_rows = set()
        for item in self.test_table.selectedItems():
            selected_rows.add(item.row())
        
        if not selected_rows:
            QMessageBox.warning(self, "Selection Required", "⚠️ Please select at least one row to remove.")
            return
            
        # Store particulars of rows to be removed from DB
        particulars_to_delete_from_db = []
        for row in sorted(selected_rows, reverse=True):
            particulars_item = self.test_table.item(row, 2) # Assuming Particulars is column 2
            if particulars_item:
                particulars_to_delete_from_db.append(particulars_item.text())
            self.test_table.removeRow(row)
        # Remove from database immediately if needed, or handle in save_changes
        # For this implementation, we will let save_changes handle deletions based on UI state
        # after collecting current particulars.
        
    def save_changes(self):
        """
        Saves all changes (updates, inserts, and deletes) from the test parameters table to the database.
        """
        if not self.current_test_id:
            QMessageBox.warning(self, "Error", "⚠️ No test selected. Please select a test before saving.")
            return
        
        if self.test_table.rowCount() == 0:
            reply = QMessageBox.question(self, "Confirm Delete All",
                                       f"All parameters for Test ID {self.current_test_id} will be deleted from the database. Are you sure?",
                                       QMessageBox.Yes | QMessageBox.No)
            if reply == QMessageBox.No:
                return
            # If Yes, proceed to delete all existing parameters for this test ID and save no new ones
            
        # 1. Get existing particulars for the current_test_id from the database
        existing_particulars_in_db = set()
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT Particulars FROM EditsTest WHERE TestID = ?", self.current_test_id)
        for row_val in cursor.fetchall():
            existing_particulars_in_db.add(row_val[0])
            
        particulars_in_ui = set() # To track which particulars are currently in the UI table
        
        # 2. Iterate through UI table, save/update rows
        for row_idx in range(self.test_table.rowCount()):
            row_data = []
            for col_idx in range(self.test_table.columnCount()):
                item = self.test_table.item(row_idx, col_idx)
                value = item.text().strip() if item else ""
                row_data.append(value)
            
            # Basic validation for critical fields before saving
            if not row_data[1] or not row_data[2]: # TestID and Particulars are essential
                QMessageBox.warning(self, "Validation Error", f"⚠️ Row {row_idx+1}: 'Test ID' and 'Particulars' cannot be empty. Please correct and try again.")
                self.test_table.scrollToItem(self.test_table.item(row_idx, 2)) # Scroll to problematic cell
                return
                
            # Ensure TestID in the row matches the currently selected test ID
            if row_data[1] != str(self.current_test_id):
                # Optionally warn or auto-correct. Auto-correct is safer for data integrity.
                QMessageBox.information(self, "Data Correction",
                                        f"Row {row_idx+1}: 'Test ID' in table was '{row_data[1]}', "
                                        f"but corrected to current test ID '{self.current_test_id}'.")
                row_data[1] = str(self.current_test_id)
                self.test_table.setItem(row_idx, 1, QTableWidgetItem(str(self.current_test_id))) # Update UI cell
                
            self.db.save_edit_row(tuple(row_data))
            particulars_in_ui.add(row_data[2]) # Add current row's particular to the UI set
            
        # 3. Identify and delete rows from DB that were removed from the UI
        particulars_to_delete = existing_particulars_in_db - particulars_in_ui
        for particular in particulars_to_delete:
            self.db.delete_edit_row(self.current_test_id, particular)
        
        # Commit all changes after all operations are done
        self.db.conn.commit()
        QMessageBox.information(self, "Saved", "✅ Changes saved successfully!")
        
        # Reload parameters to show any auto-generated IDs or refreshed data
        self.load_parameters_for_selected_test(self.current_test_id)
    
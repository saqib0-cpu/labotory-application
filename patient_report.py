import sys
import pyodbc
import datetime
import os
import webbrowser
import base64
import json
from io import BytesIO
from PIL import Image
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QSizePolicy, QGroupBox, QGridLayout, QMessageBox,
    QAction, QScrollArea, QSplitter, QFrame
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QIcon
from db_connection import get_connection

def get_app_data_folder():
    home_dir = os.path.expanduser("~")
    app_data_dir = os.path.join(home_dir, "LaboratoryReceipts")
    if not os.path.exists(app_data_dir):
        os.makedirs(app_data_dir)
    return app_data_dir

def get_db_connection():
    try:
        # Updated to use the new signature
        conn, conn_type = get_connection()
        if conn is None:
            print("Failed to connect to the database.")
        return conn
    except Exception as e:
        QMessageBox.critical(None, "Database Error", f"❌ Could not connect to the database.\nPlease ensure SQL Server is running.\n\nError: {e}")
        return None

class ReportDatabase:
    def __init__(self):
        # Updated to use the new signature
        self.conn, self.conn_type = get_connection()
        if not self.conn:
            raise ConnectionError("Could not connect to database for Patient Report.")
        self._create_patient_test_results_table()
        
    def _create_patient_test_results_table(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='PatientTestResults' and xtype='U')
            CREATE TABLE PatientTestResults (
                PatientID INT NOT NULL, TestID VARCHAR(50) NOT NULL, Particulars NVARCHAR(500) NOT NULL,
                ResultValue NVARCHAR(MAX), Remarks NVARCHAR(MAX), Units NVARCHAR(50),
                MaleRange NVARCHAR(50), FemaleRange NVARCHAR(50),
                PRIMARY KEY (PatientID, TestID, Particulars),
                FOREIGN KEY (PatientID) REFERENCES Patients(PatientID) ON DELETE CASCADE
            )
        """)
        self.conn.commit()
        
    def search_patient(self, id_or_name):
        cursor = self.conn.cursor()
        try:
            patient_id = int(id_or_name)
            query = "SELECT PatientID, PatientName, Age, Gender, Phone, Address, ReferBy, ReceiptID, TestDate, Specimen FROM Patients WHERE PatientID = ?"
            cursor.execute(query, patient_id)
        except ValueError:
            query = "SELECT PatientID, PatientName, Age, Gender, Phone, Address, ReferBy, ReceiptID, TestDate, Specimen FROM Patients WHERE PatientName LIKE ?"
            cursor.execute(query, f"%{id_or_name}%")
        return cursor.fetchone()
        
    def get_patient_tests(self, patient_id):
        cursor = self.conn.cursor()
        query = "SELECT DISTINCT rt.TestID, t.TestName FROM ReceiptTests rt JOIN Tests t ON rt.TestID = t.TestID WHERE rt.PatientID = ? ORDER BY t.TestName"
        cursor.execute(query, patient_id)
        return cursor.fetchall()
        
    def get_test_template_parameters(self, test_id):
        cursor = self.conn.cursor()
        query = "SELECT Particulars, Result, Units, MaleRange, FemaleRange FROM EditsTest WHERE TestID = ? ORDER BY TestNo, PartHeadNo, Particulars"
        cursor.execute(query, test_id)
        return cursor.fetchall()
        
    def get_patient_specific_results(self, patient_id, test_id):
        cursor = self.conn.cursor()
        query = "SELECT Particulars, ResultValue, Remarks, Units, MaleRange, FemaleRange FROM PatientTestResults WHERE PatientID = ? AND TestID = ?"
        cursor.execute(query, patient_id, test_id)
        return {row[0]: row[1:] for row in cursor.fetchall()}
        
    def save_patient_test_result(self, patient_id, test_id, particulars, result_value, remarks, units, male_range, female_range):
        cursor = self.conn.cursor()
        query = """
            MERGE PatientTestResults AS target USING (VALUES (?, ?, ?, ?, ?, ?, ?, ?)) AS source (PatientID, TestID, Particulars, ResultValue, Remarks, Units, MaleRange, FemaleRange)
            ON target.PatientID = source.PatientID AND target.TestID = source.TestID AND target.Particulars = source.Particulars
            WHEN MATCHED THEN UPDATE SET ResultValue = source.ResultValue, Remarks = source.Remarks, Units = source.Units, MaleRange = source.MaleRange, FemaleRange = source.FemaleRange
            WHEN NOT MATCHED THEN INSERT (PatientID, TestID, Particulars, ResultValue, Remarks, Units, MaleRange, FemaleRange)
            VALUES (source.PatientID, source.TestID, source.Particulars, source.ResultValue, source.Remarks, source.Units, source.MaleRange, source.FemaleRange);
        """
        cursor.execute(query, patient_id, test_id, particulars, result_value, remarks, units, male_range, female_range)
        
    def delete_patient_test_result(self, patient_id, test_id, particulars):
        cursor = self.conn.cursor()
        query = "DELETE FROM PatientTestResults WHERE PatientID = ? AND TestID = ? AND Particulars = ?"
        cursor.execute(query, patient_id, test_id, particulars)

class PatientReportWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Patient Report")
        self.setMinimumSize(800, 600)  # Reduced minimum size for better responsiveness
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        try:
            self.db = ReportDatabase()
        except ConnectionError:
            sys.exit(1)
            
        self.settings = {}
        self.load_settings()
        self.current_patient_id = None
        self.current_patient_data = None
        self.current_selected_test_id = None
        
        # Responsive stylesheet
        self.setStyleSheet("""
            QWidget { 
                font-family: 'Segoe UI', Arial; 
                background-color: #f5f7fa; 
                font-size: 12px;
            }
            QGroupBox { 
                font-weight: bold; 
                font-size: 13px; 
                border: 2px solid #3498db; 
                border-radius: 8px; 
                margin-top: 10px; 
                padding: 10px; 
                background-color: white; 
                color: #2c3e50; 
            }
            QGroupBox::title { 
                subcontrol-origin: margin; 
                left: 10px; 
                padding: 0 5px; 
                background-color: white; 
                color: #3498db; 
            }
            QLineEdit { 
                padding: 6px; 
                border: 1px solid #bdc3c7; 
                border-radius: 4px; 
                background-color: #f8f9fa; 
                min-height: 30px; 
                font-size: 12px; 
            }
            QLineEdit:focus { 
                border: 2px solid #3498db; 
            }
            QPushButton { 
                padding: 6px 12px; 
                border-radius: 4px; 
                font-weight: bold; 
                font-size: 12px; 
                min-height: 30px; 
                color: white; 
                background-color: #3498db; 
            }
            QPushButton:hover { 
                background-color: #2980b9; 
            }
            QTableWidget { 
                border: 1px solid #bdc3c7; 
                gridline-color: #ecf0f1; 
                background-color: white; 
                alternate-background-color: #f8f9fa; 
                border-radius: 6px; 
                min-height: 150px;
            }
            QTableWidget::item:selected { 
                background-color: #3498db; 
                color: white; 
            }
            QHeaderView::section { 
                background-color: #3498db; 
                color: white; 
                padding: 4px; 
                border: none; 
                font-weight: bold; 
                font-size: 11px; 
            }
            QLabel { 
                color: #2c3e50; 
                font-weight: 600; 
                font-size: 12px;
            }
            QLabel[objectName^="display_label"] { 
                font-weight: normal; 
                background-color: #ecf0f1; 
                border: 1px solid #d0d0d0; 
                border-radius: 4px; 
                padding: 4px 6px; 
                font-size: 11px;
            }
        """)
        
        self.init_ui()
        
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
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # Create a splitter for left and right columns
        splitter = QSplitter(Qt.Horizontal)
        splitter.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Left Column
        left_widget = QWidget()
        left_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        left_layout = QVBoxLayout(left_widget)
        left_layout.setSpacing(15)
        
        # Search Group
        search_group = QGroupBox("Search Patient")
        search_layout = QVBoxLayout(search_group)
        search_input_layout = QHBoxLayout()
        self.id_input = QLineEdit()
        self.id_input.setPlaceholderText("Enter patient ID or Name...")
        self.search_btn = QPushButton("Search")
        self.search_btn.setIcon(QIcon.fromTheme("edit-find"))
        self.search_btn.clicked.connect(self.search_patient_and_load_tests)
        search_input_layout.addWidget(QLabel("Patient ID / Name:"))
        search_input_layout.addWidget(self.id_input)
        search_input_layout.addWidget(self.search_btn)
        search_layout.addLayout(search_input_layout)
        left_layout.addWidget(search_group)
        
        # Patient Details Group
        patient_group = QGroupBox("Patient Details")
        patient_layout = QGridLayout(patient_group)
        patient_layout.setSpacing(8)
        
        # Create display labels
        self.name_display_label = QLabel("No patient selected")
        self.age_display_label = QLabel("N/A")
        self.gender_display_label = QLabel("N/A")
        self.phone_display_label = QLabel("N/A")
        self.address_display_label = QLabel("N/A")
        self.referer_display_label = QLabel("N/A")
        self.receipt_id_display_label = QLabel("N/A")
        self.receipt_date_display_label = QLabel("N/A")
        self.specimen_display_label = QLabel("N/A")
        
        # Configure display labels
        labels = [self.name_display_label, self.age_display_label, self.gender_display_label, 
                 self.phone_display_label, self.address_display_label, self.referer_display_label, 
                 self.receipt_id_display_label, self.receipt_date_display_label, self.specimen_display_label]
        
        for i, lbl in enumerate(labels):
            lbl.setObjectName(f"display_label_{i}")
            lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
            lbl.setWordWrap(True)
        
        # Add labels to grid
        patient_layout.addWidget(QLabel("Full Name:"), 0, 0)
        patient_layout.addWidget(self.name_display_label, 0, 1)
        patient_layout.addWidget(QLabel("Age:"), 1, 0)
        patient_layout.addWidget(self.age_display_label, 1, 1)
        patient_layout.addWidget(QLabel("Gender:"), 2, 0)
        patient_layout.addWidget(self.gender_display_label, 2, 1)
        patient_layout.addWidget(QLabel("Phone:"), 3, 0)
        patient_layout.addWidget(self.phone_display_label, 3, 1)
        patient_layout.addWidget(QLabel("Address:"), 4, 0)
        patient_layout.addWidget(self.address_display_label, 4, 1)
        patient_layout.addWidget(QLabel("Referer:"), 5, 0)
        patient_layout.addWidget(self.referer_display_label, 5, 1)
        patient_layout.addWidget(QLabel("Receipt ID:"), 6, 0)
        patient_layout.addWidget(self.receipt_id_display_label, 6, 1)
        patient_layout.addWidget(QLabel("Receipt Date:"), 7, 0)
        patient_layout.addWidget(self.receipt_date_display_label, 7, 1)
        patient_layout.addWidget(QLabel("Specimen:"), 8, 0)
        patient_layout.addWidget(self.specimen_display_label, 8, 1)
        
        left_layout.addWidget(patient_group)
        
        # Patient Tests Group
        tests_group = QGroupBox("Patient's Tests")
        tests_layout = QVBoxLayout(tests_group)
        self.patient_tests_table = QTableWidget()
        self.patient_tests_table.setColumnCount(2)
        self.patient_tests_table.setHorizontalHeaderLabels(["Test ID", "Test Name"])
        self.patient_tests_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.patient_tests_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.patient_tests_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.patient_tests_table.setSelectionMode(QTableWidget.SingleSelection)
        self.patient_tests_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.patient_tests_table.cellClicked.connect(self.load_report_for_selected_test)
        tests_layout.addWidget(self.patient_tests_table)
        left_layout.addWidget(tests_group)
        
        # Add stretch to left layout
        left_layout.addStretch()
        
        # Add left widget to splitter
        splitter.addWidget(left_widget)
        
        # Right Column
        right_widget = QWidget()
        right_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        right_layout = QVBoxLayout(right_widget)
        right_layout.setSpacing(15)
        
        # Report Editor Group
        report_group = QGroupBox("Report Editor")
        report_layout = QVBoxLayout(report_group)
        
        # Report buttons
        report_buttons_layout = QHBoxLayout()
        self.add_report_row_btn = QPushButton("Add Row")
        self.add_report_row_btn.clicked.connect(self.add_report_row)
        self.remove_report_row_btn = QPushButton("Remove Row")
        self.remove_report_row_btn.clicked.connect(self.remove_report_row)
        self.save_report_btn = QPushButton("Save Report")
        self.save_report_btn.clicked.connect(self.save_report)
        
        report_buttons_layout.addWidget(self.add_report_row_btn)
        report_buttons_layout.addWidget(self.remove_report_row_btn)
        report_buttons_layout.addStretch()
        report_buttons_layout.addWidget(self.save_report_btn)
        report_layout.addLayout(report_buttons_layout)
        
        # Report table
        self.report_table = QTableWidget()
        self.report_table.setColumnCount(6)
        self.report_table.setHorizontalHeaderLabels(["Particulars", "Result", "Units", "Male Range", "Female Range", "Remarks"])
        self.report_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.report_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.report_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.report_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.report_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.report_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch)
        self.report_table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        report_layout.addWidget(self.report_table)
        
        right_layout.addWidget(report_group)
        
        # Bottom buttons
        bottom_buttons_layout = QHBoxLayout()
        bottom_buttons_layout.addStretch()
        self.print_btn = QPushButton("Print Report")
        self.print_btn.clicked.connect(self.print_report)
        self.close_btn = QPushButton("Close")
        self.close_btn.clicked.connect(self.close)
        bottom_buttons_layout.addWidget(self.print_btn)
        bottom_buttons_layout.addWidget(self.close_btn)
        right_layout.addLayout(bottom_buttons_layout)
        
        # Add right widget to splitter
        splitter.addWidget(right_widget)
        
        # Set splitter sizes (40% left, 60% right)
        splitter.setSizes([400, 600])
        
        # Add splitter to main layout
        main_layout.addWidget(splitter)
        
        # Set the main container as the scroll area's widget
        scroll.setWidget(main_container)
        
        # Create a layout for the window and add the scroll area
        window_layout = QVBoxLayout(self)
        window_layout.setContentsMargins(0, 0, 0, 0)
        window_layout.addWidget(scroll)
    
    def load_settings(self):
        default_settings = {
            'hospital_name': 'GLOBAL HEART CARE AND GENERAL HOSPITAL',
            'address': 'Bypass road,Opposite Gul Tower Timergara and Deen petrol pump.',
            'phone': '0318-419 5431',
            'email': '',
            'website': '',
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
    
    def search_patient_and_load_tests(self):
        search_term = self.id_input.text().strip()
        if not search_term:
            return
            
        data = self.db.search_patient(search_term)
        if data:
            keys = ["PatientID", "PatientName", "Age", "Gender", "Phone", "Address", "ReferBy", "ReceiptID", "TestDate", "Specimen"]
            self.current_patient_data = dict(zip(keys, data))
            self.current_patient_id = self.current_patient_data["PatientID"]
            
            self.name_display_label.setText(self.current_patient_data["PatientName"])
            self.age_display_label.setText(str(self.current_patient_data["Age"] or "N/A"))
            self.gender_display_label.setText(self.current_patient_data["Gender"] or "N/A")
            self.phone_display_label.setText(self.current_patient_data["Phone"] or "N/A")
            self.address_display_label.setText(self.current_patient_data["Address"] or "N/A")
            self.referer_display_label.setText(self.current_patient_data["ReferBy"] or "N/A")
            self.receipt_id_display_label.setText(self.current_patient_data["ReceiptID"] or "N/A")
            
            date = self.current_patient_data["TestDate"]
            self.receipt_date_display_label.setText(date.strftime("%d-%b-%Y") if isinstance(date, datetime.date) else str(date or "N/A"))
            self.specimen_display_label.setText(self.current_patient_data["Specimen"] or "N/A")
            
            self.load_patient_receipt_tests(self.current_patient_id)
        else:
            QMessageBox.information(self, "Not Found", "⚠️ No patient found.")
            self.clear_patient_details()
    
    def clear_patient_details(self):
        self.name_display_label.setText("No patient selected")
        self.age_display_label.setText("N/A")
        self.gender_display_label.setText("N/A")
        self.phone_display_label.setText("N/A")
        self.address_display_label.setText("N/A")
        self.referer_display_label.setText("N/A")
        self.receipt_id_display_label.setText("N/A")
        self.receipt_date_display_label.setText("N/A")
        self.specimen_display_label.setText("N/A")
        self.patient_tests_table.setRowCount(0)
        self.report_table.setRowCount(0)
        self.current_patient_id = None
        self.current_patient_data = None
        self.current_selected_test_id = None
    
    def load_patient_receipt_tests(self, patient_id):
        self.patient_tests_table.setRowCount(0)
        tests = self.db.get_patient_tests(patient_id)
        if tests:
            self.patient_tests_table.setRowCount(len(tests))
            for row, data in enumerate(tests):
                self.patient_tests_table.setItem(row, 0, QTableWidgetItem(str(data[0])))
                self.patient_tests_table.setItem(row, 1, QTableWidgetItem(data[1]))
        self.report_table.setRowCount(0)
        self.current_selected_test_id = None
    
    def load_report_for_selected_test(self, row, column):
        if not self.current_patient_id:
            return
            
        self.current_selected_test_id = self.patient_tests_table.item(row, 0).text()
        self.report_table.setRowCount(0)
        
        data = self._get_test_report_data(self.current_patient_id, self.current_selected_test_id, "")
        self.report_table.setRowCount(len(data))
        for r, row_data in enumerate(data):
            for c, val in enumerate(row_data):
                self.report_table.setItem(r, c, QTableWidgetItem(str(val)))
    
    def add_report_row(self):
        if not self.current_selected_test_id:
            return
        row = self.report_table.rowCount()
        self.report_table.insertRow(row)
    
    def remove_report_row(self):
        selected = self.report_table.selectionModel().selectedRows()
        if not selected:
            return
        for index in sorted(selected, reverse=True):
            self.report_table.removeRow(index.row())
    
    def save_report(self):
        if not self.current_patient_id or not self.current_selected_test_id:
            return
        
        db_particulars = set(self.db.get_patient_specific_results(self.current_patient_id, self.current_selected_test_id).keys())
        ui_particulars = set()
        
        for row in range(self.report_table.rowCount()):
            p = self.report_table.item(row, 0).text().strip() if self.report_table.item(row, 0) else ""
            if not p:
                continue
            ui_particulars.add(p)
            self.db.save_patient_test_result(
                self.current_patient_id, self.current_selected_test_id, p,
                self.report_table.item(row, 1).text() if self.report_table.item(row, 1) else "",
                self.report_table.item(row, 5).text() if self.report_table.item(row, 5) else "",
                self.report_table.item(row, 2).text() if self.report_table.item(row, 2) else "",
                self.report_table.item(row, 3).text() if self.report_table.item(row, 3) else "",
                self.report_table.item(row, 4).text() if self.report_table.item(row, 4) else ""
            )
        
        for p_to_delete in (db_particulars - ui_particulars):
            self.db.delete_patient_test_result(self.current_patient_id, self.current_selected_test_id, p_to_delete)
            
        self.db.conn.commit()
        QMessageBox.information(self, "Saved", "✅ Report saved successfully!")
    
    def _get_test_report_data(self, patient_id, test_id, test_name):
        template = self.db.get_test_template_parameters(test_id)
        results = self.db.get_patient_specific_results(patient_id, test_id)
        combined = []
        template_particulars = {p[0] for p in template}
        
        for p, res, u, mr, fr in template:
            if p in results:
                res_val, rem, u_res, mr_res, fr_res = results[p]
                combined.append([p, res_val or res, u_res or u, mr_res or mr, fr_res or fr, rem or ""])
            else:
                combined.append([p, res, u, mr, fr, ""])
        
        for p, data in results.items():
            if p not in template_particulars:
                combined.append([p, data[0] or "", data[2] or "", data[3] or "", data[4] or "", data[1] or ""])
        
        return combined
    
    def print_report(self):
        if not self.current_patient_id:
            QMessageBox.warning(self, "Print Error", "⚠️ Please select a patient.")
            return
            
        try:
            tests = self.db.get_patient_tests(self.current_patient_id)
            if not tests:
                QMessageBox.information(self, "No Tests", "⚠️ No tests to print.")
                return
                
            logo_base64 = None
            path = self.settings.get('logo_path')
            if path and os.path.exists(path):
                try:
                    with Image.open(path) as img:
                        img.thumbnail((180, 70), Image.LANCZOS)
                        buf = BytesIO()
                        img.save(buf, format="PNG")
                        logo_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
                except Exception as e:
                    print(f"Logo error: {e}")
            
            html = f'<!DOCTYPE html><html><head><title>Patient Report</title>{self.get_print_style()}</head><body>'
            if self.settings.get("show_watermark"):
                html += f'<div class="watermark">{self.settings["hospital_name"]}</div>'
            html += f'<div class="report-container">{self.get_print_header(logo_base64)}<div class="content">{self.get_print_body(tests)}</div>{self.get_print_footer()}</div></body></html>'
            
            path = os.path.join(get_app_data_folder(), 'patient_full_report.html')
            with open(path, 'w', encoding='utf-8') as f:
                f.write(html)
            webbrowser.open('file://' + os.path.realpath(path))
        except Exception as e:
            QMessageBox.critical(self, "Printing Error", f"❌ Could not generate report: {e}")
    
    def get_print_style(self):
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
        max-width: 820px; 
        margin: 20px auto 40px auto; /* top + bottom spacing */
        background: #fff; 
        border: 1px solid #ddd; 
        padding-bottom: 20px; /* breathing space bottom */
    }
    /* ---------------- HEADER ---------------- */
    .header { 
        padding: 12px 18px; 
        border-bottom: 2px solid #3498db; 
        display: flex; 
        justify-content: space-between; 
        align-items: center; 
        background: #fafafa;
    }
    .logo-container { flex: 1; }
    .logo-container.left { text-align: left; }
    .logo-container.right { text-align: right; }
    .logo { max-height: 50px; max-width: 150px; }
    .hospital-info { flex: 3; text-align: center; }
    .hospital-name { font-size: 15pt; font-weight: 700; color: #2c3e50; margin: 0; letter-spacing: 0.5px; }
    .hospital-contact { font-size: 9pt; margin: 2px 0; font-weight: 500; color: #444; }
    /* ---------------- CONTENT ---------------- */
    .content { padding: 10px 18px; }
    .mrno { 
        font-size: 9pt; 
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
        padding: 6px 10px; 
        font-size: 8pt; 
        background: #fafafa; 
        border: 1px solid #eee; 
        border-radius: 4px;
        margin-bottom: 18px; /* spacing before test section */
    }
    .patient-info-grid div { padding: 1px; }
    .patient-info-grid strong { color: #34495e; }
    hr.separator { 
        border: 0; 
        border-top: 1px dashed #bbb; 
        margin: 8px 0; 
    }
    .test-title { 
    font-size: 10.5pt; 
    font-weight: 700; 
    color: #34495e; 
    text-align: left;   /* changed from center → left */
    padding: 5px 8px; 
    margin: 12px 0; 
    background: #ecf5fc; 
    border-left: 3px solid #3498db;  /* left accent for style */
    border-radius: 3px;
}

    /* ---------------- TABLE ---------------- */
    .report-table { 
        width: 100%; 
        border-collapse: collapse; 
        margin-bottom: 12px; 
        font-size: 8pt; 
    }
    .report-table th, 
    .report-table td { 
        border: 1px solid #ddd; 
        padding: 4px 6px; 
        text-align: left; 
    }
    .report-table th { 
        background-color: #f0f0f0; 
        font-weight: 700; 
        font-size: 8pt; 
        color: #2c3e50;
    }
    .report-table .group-header { 
        background-color: #f8f9fa; 
        font-weight: 700; 
    }
    .report-table .remarks { 
        font-style: italic; 
        color: #555; 
        background-color: #fdfdfd; 
    }
    /* ---------------- FOOTER ---------------- */
    .footer { 
        padding: 12px; 
        background: #f8f9fa; 
        border-top: 2px solid #3498db; 
        font-size: 7.8pt; 
        text-align: center; 
        margin-top: 20px;
    }
    .footer p { margin: 3px 0; }
    .footer .signatures { 
        display: flex; 
        justify-content: space-around; 
        margin-top: 12px; 
        padding-top: 8px; 
        border-top: 1px solid #ddd; 
    }
    .footer .signature-block { 
        text-align: center; 
        font-size: 8pt; 
    }
    /* ---------------- WATERMARK ---------------- */
    .watermark { 
        position: fixed; 
        top: 50%; 
        left: 50%; 
        transform: translate(-50%, -50%) rotate(-45deg); 
        font-size: 90px; 
        color: rgba(0,0,0,0.04); 
        z-index: -1; 
        white-space: nowrap; 
        font-weight: 700; 
    }
    /* ---------------- PRINT ---------------- */
    @media print { 
        body { background: none; } 
        .report-container { box-shadow: none; border: none; margin-bottom: 40px; } 
        .header { border-bottom: 1px solid #333; background: none; }
        .footer { border-top: 1px solid #333; background: none; }
        .watermark { font-size: 100px; }
    }
</style>
        """
    
    def get_print_header(self, logo_base64):
        if not self.settings.get("show_header"):
            return ""
        p = self.current_patient_data
        date_str = p.get('TestDate').strftime('%d-%b-%Y') if isinstance(p.get('TestDate'), datetime.date) else str(p.get('TestDate', 'N/A'))
        logo_html = f'<img src="data:image/png;base64,{logo_base64}" class="logo">' if logo_base64 else ''
        return f"""
        <div class="header">
            <div class="logo-container left">{logo_html}</div>
            <div class="hospital-info">
                <h1 class="hospital-name">{self.settings.get('hospital_name', '')}</h1>
                <p class="hospital-contact">{self.settings.get('address', '')}</p>
                <p class="hospital-contact">Ph: {self.settings.get('phone', '')} | Email: {self.settings.get('email', '')} | Web: {self.settings.get('website', '')}</p>
            </div>
            <div class="logo-container right">{logo_html}</div>
        </div>
        <div class="content" style="padding-bottom:0;">
            <div class="patient-info-grid">
                <div><strong>Patient Name:</strong> {p.get('PatientName', 'N/A')}</div>
                <div><strong>Age/Sex:</strong> {p.get('Age', 'N/A')} Yrs / {p.get('Gender', 'N/A')}</div>
                <div><strong>Receipt Date:</strong> {date_str}</div>
                <div><strong>Report Date:</strong> {QDate.currentDate().toString('dd-MMM-yyyy')}</div>
                <div><strong>Referer:</strong> {p.get('ReferBy', 'N/A')}</div>
                <div><strong>MR No:</strong> {p.get('PatientID', 'N/A')}</div>
                <div><strong>Specimen:</strong> {p.get('Specimen', 'N/A')}</div>
                <div><strong>Phone:</strong> {p.get('Phone', 'N/A')}</div>
            </div>
            <hr class="separator">
        </div>"""
    
    def get_print_body(self, tests):
        html = []
        gender = str(self.current_patient_data.get('Gender', '')).lower()
        for id, name in tests:
            html.append(f'<h3 class="test-title">{name.upper()}</h3>')
            data = self._get_test_report_data(self.current_patient_id, id, name)
            if not data:
                continue
                
            has_units = any(str(r[2] or '').strip() for r in data)
            has_ranges = any(str(r[3] or '').strip() or str(r[4] or '').strip() for r in data)
            
            html.append('<table class="report-table"><thead><tr><th>Particulars</th><th>Result</th>')
            if has_units:
                html.append('<th>Units</th>')
            if has_ranges:
                html.append('<th>Reference Range</th>')
            html.append('</tr></thead><tbody>')
            
            for row in data:
                p, res, u, mr, fr, rem = [str(item or '').strip() for item in row]
                if p and not any([res, u, mr, fr]):
                    colspan = 2 + has_units + has_ranges
                    html.append(f'<tr><td colspan="{colspan}" class="group-header">{p.upper()}</td></tr>')
                    continue
                    
                ref = fr if gender == 'female' and fr else mr
                html.append(f'<tr><td>{p}</td><td><strong>{res}</strong></td>')
                if has_units:
                    html.append(f'<td>{u}</td>')
                if has_ranges:
                    html.append(f'<td>{ref}</td>')
                html.append('</tr>')
                
                if rem:
                    colspan = 2 + has_units + has_ranges
                    html.append(f'<tr><td colspan="{colspan}" class="remarks"><em><strong>Comments:</strong> {rem}</em></td></tr>')
                    
            html.append('</tbody></table>')
        return "".join(html)
    
    def get_print_footer(self):
        if not self.settings.get("show_footer"):
            return ""
        return f"""
        <div class="footer">
            <p>Note: This is a digitally verified report and does not require a signature.</p>
            <div class="signatures">
                <div class="signature-block"><p><strong>Sohail Ahmad</strong></p><p>BS (MLT) M Phil HCHM<br>KMU Peshawar</p></div>
                <div class="signature-block"><p><strong>Ayaz ur Rahman</strong></p><p>BS (MLT)<br>Iqra National University</p></div>
                <div class="signature-block"><p><strong>Ghufran ullah</strong></p><p>DML (Technology)<br>Khyber Institute Of Medical Science</p></div>
            </div>
            <p style="margin-top: 8px;">Generated on {datetime.datetime.now().strftime("%B %d, %Y at %I:%M %p")}</p>
        </div>"""
    
   
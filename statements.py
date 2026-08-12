from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QDateEdit, QApplication,
    QGroupBox, QFrame, QGridLayout, QHeaderView, QMessageBox, QScrollArea,
    QSizePolicy, QSplitter
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QIcon, QColor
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

class StatementsWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Financial Statements Management")
        self.setMinimumSize(800, 600)  # Reduced minimum size for better responsiveness
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Apply modern styling matching PatientViewForm and PatientReceiptWindow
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
            QPushButton#searchBtn {
                background-color: #2ecc71;
            }
            QPushButton#searchBtn:hover {
                background-color: #27ae60;
            }
            QPushButton#exportBtn {
                background-color: #9b59b6;
            }
            QPushButton#exportBtn:hover {
                background-color: #8e44ad;
            }
            QPushButton#printBtn {
                background-color: #f39c12;
            }
            QPushButton#printBtn:hover {
                background-color: #d35400;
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
            QLineEdit, QDateEdit {
                padding: 6px;
                border: 1px solid #d0d0d0;
                border-radius: 6px;
                background-color: white;
                font-size: 13px;
                min-height: 30px;
            }
            QLineEdit:focus, QDateEdit:focus {
                border: 2px solid #3498db;
            }
            QLabel {
                color: #2c3e50;
                font-weight: 600;
                font-size: 13px;
            }
            QFrame#summaryFrame {
                background-color: #ecf0f1;
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                padding: 15px;
            }
            QLabel.summaryLabel {
                font-weight: bold;
                padding: 6px;
                background-color: white;
                border-radius: 4px;
                border: 1px solid #dce4ee;
                min-height: 20px;
                font-size: 12px;
            }
            QLabel.positive {
                color: #27ae60;
            }
            QLabel.negative {
                color: #e74c3c;
            }
            QLabel.neutral {
                color: #3498db;
            }
        """)
        
        self.init_ui()
        self.load_initial_data()
        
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
      
        # === Filter Section ===
        filter_group = QGroupBox("Search & Filter")
        filter_layout = QVBoxLayout(filter_group)
        filter_layout.setSpacing(12)
        
        # Search row
        search_layout = QHBoxLayout()
        search_label = QLabel("Search Patient ID / MR No:")
        search_label.setFont(QFont("Arial", 10, QFont.Bold))
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter patient ID or name...")
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        search_layout.addStretch()
        
        # Date row
        date_layout = QHBoxLayout()
        date_layout.addWidget(QLabel("From Date:"))
        
        self.from_date = QDateEdit()
        self.from_date.setCalendarPopup(True)
        self.from_date.setDate(QDate.currentDate().addDays(-30))
        
        date_layout.addWidget(self.from_date)
        date_layout.addWidget(QLabel("To Date:"))
        
        self.to_date = QDateEdit()
        self.to_date.setCalendarPopup(True)
        self.to_date.setDate(QDate.currentDate())
        
        date_layout.addWidget(self.to_date)
        date_layout.addStretch()
        
        # Button row
        btn_layout = QHBoxLayout()
        self.search_btn = QPushButton(" Search Records")
        self.search_btn.setObjectName("searchBtn")
        self.search_btn.setIcon(QIcon.fromTheme("edit-find"))
        self.search_btn.clicked.connect(self.search_records)
        
        self.export_btn = QPushButton(" Export to Excel")
        self.export_btn.setObjectName("exportBtn")
        self.export_btn.setIcon(QIcon.fromTheme("document-save-as"))
        self.export_btn.clicked.connect(self.export_to_excel)
        
        self.print_btn = QPushButton(" Print Statement")
        self.print_btn.setObjectName("printBtn")
        self.print_btn.setIcon(QIcon.fromTheme("document-print"))
        self.print_btn.clicked.connect(self.print_statement)
        
        btn_layout.addWidget(self.search_btn)
        btn_layout.addWidget(self.export_btn)
        btn_layout.addWidget(self.print_btn)
        btn_layout.addStretch()
        
        filter_layout.addLayout(search_layout)
        filter_layout.addLayout(date_layout)
        filter_layout.addLayout(btn_layout)
        main_layout.addWidget(filter_group)
        
        # === Statements Table ===
        table_group = QGroupBox("Financial Statements")
        table_layout = QVBoxLayout(table_group)
        
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "MR No", "Patient Name", "Receipt Date", "Subtotal",
            "Discounts", "Net Amount", "Paid", "Dues", "Refer By"
        ])
        
        # Set column resize policies for better responsiveness
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)  # MR No
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)            # Patient Name
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Receipt Date
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Subtotal
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)  # Discounts
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)  # Net Amount
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeToContents)  # Paid
        self.table.horizontalHeader().setSectionResizeMode(7, QHeaderView.ResizeToContents)  # Dues
        self.table.horizontalHeader().setSectionResizeMode(8, QHeaderView.Stretch)            # Refer By
        
        self.table.setAlternatingRowColors(True)
        self.table.setSortingEnabled(True)
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        table_layout.addWidget(self.table)
        main_layout.addWidget(table_group)
        
        # === Summary Section ===
        summary_frame = QFrame()
        summary_frame.setObjectName("summaryFrame")
        summary_layout = QGridLayout(summary_frame)
        summary_layout.setSpacing(10)
        
        summary_title = QLabel("Financial Summary")
        summary_title.setFont(QFont("Arial", 12, QFont.Bold))
        summary_title.setAlignment(Qt.AlignCenter)
        summary_layout.addWidget(summary_title, 0, 0, 1, 4)
        
        summary_layout.addWidget(QLabel("Total Patients:"), 1, 0)
        self.total_patients_label = QLabel("0")
        self.total_patients_label.setObjectName("summaryLabel neutral")
        summary_layout.addWidget(self.total_patients_label, 1, 1)
        
        summary_layout.addWidget(QLabel("Total Subtotal:"), 1, 2)
        self.total_subtotal_label = QLabel("0.00")
        self.total_subtotal_label.setObjectName("summaryLabel neutral")
        summary_layout.addWidget(self.total_subtotal_label, 1, 3)
        
        summary_layout.addWidget(QLabel("Total Discounts:"), 2, 0)
        self.total_discount_label = QLabel("0.00")
        self.total_discount_label.setObjectName("summaryLabel positive")
        summary_layout.addWidget(self.total_discount_label, 2, 1)
        
        summary_layout.addWidget(QLabel("Total Net Amount:"), 2, 2)
        self.total_net_label = QLabel("0.00")
        self.total_net_label.setObjectName("summaryLabel neutral")
        summary_layout.addWidget(self.total_net_label, 2, 3)
        
        summary_layout.addWidget(QLabel("Total Paid:"), 3, 0)
        self.total_paid_label = QLabel("0.00")
        self.total_paid_label.setObjectName("summaryLabel positive")
        summary_layout.addWidget(self.total_paid_label, 3, 1)
        
        summary_layout.addWidget(QLabel("Total Dues:"), 3, 2)
        self.total_dues_label = QLabel("0.00")
        self.total_dues_label.setObjectName("summaryLabel negative")
        summary_layout.addWidget(self.total_dues_label, 3, 3)
        
        main_layout.addWidget(summary_frame)
        
        # Set the main container as the scroll area's widget
        scroll.setWidget(main_container)
        
        # Create a layout for the window and add the scroll area
        window_layout = QVBoxLayout(self)
        window_layout.setContentsMargins(0, 0, 0, 0)
        window_layout.addWidget(scroll)
    
    def load_initial_data(self):
        """Load initial data from database"""
        try:
            # Updated to use the new signature
            conn, conn_type = get_connection()
            if not conn:
                QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
                return
                
            cursor = conn.cursor()
            
            # Set default date range (last 30 days)
            from_date = QDate.currentDate().addDays(-30).toString("yyyy-MM-dd")
            to_date = QDate.currentDate().toString("yyyy-MM-dd")
            
            # Query to get financial statements from Patients table
            cursor.execute("""
                SELECT 
                    p.PatientID AS MR_No,
                    p.PatientName,
                    p.TestDate AS ReceiptDate,
                    p.TotalAmount AS Subtotal,
                    0 AS Discounts,  -- Always 0
                    p.TotalAmount AS NetAmount,  -- Same as subtotal since discount is 0
                    p.TotalAmount AS Paid,  -- Assuming full payment
                    0 AS Dues,  -- No dues since full payment
                    p.ReferBy
                FROM Patients p
                WHERE p.TestDate BETWEEN ? AND ?
                ORDER BY p.TestDate DESC
            """, (from_date, to_date))
            
            rows = cursor.fetchall()
            conn.close()
            
            # Convert to list of dictionaries
            self.records = []
            for row in rows:
                self.records.append({
                    "mr_no": row[0],
                    "name": row[1],
                    "date": row[2].strftime("%Y-%m-%d") if row[2] else "",
                    "subtotal": float(row[3]) if row[3] is not None else 0.0,
                    "discount": 0.0,  # Always 0
                    "net": float(row[5]) if row[5] is not None else 0.0,
                    "paid": float(row[6]) if row[6] is not None else 0.0,
                    "dues": 0.0,  # Always 0
                    "refer": row[8] if row[8] else ""
                })
            
            self.load_table(self.records)
            
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Error loading financial statements: {str(e)}")
    
    def load_table(self, data):
        self.table.setRowCount(len(data))
        total_patients = len(data)
        total_subtotal = total_discount = total_net = total_paid = total_dues = 0
        
        for row, rec in enumerate(data):
            self.table.setItem(row, 0, QTableWidgetItem(rec["mr_no"]))
            self.table.setItem(row, 1, QTableWidgetItem(rec["name"]))
            self.table.setItem(row, 2, QTableWidgetItem(rec["date"]))
            
            # Format currency values
            self.table.setItem(row, 3, QTableWidgetItem(f"{rec['subtotal']:,.2f}"))
            self.table.setItem(row, 4, QTableWidgetItem(f"{rec['discount']:,.2f}"))  # Always 0
            self.table.setItem(row, 5, QTableWidgetItem(f"{rec['net']:,.2f}"))
            self.table.setItem(row, 6, QTableWidgetItem(f"{rec['paid']:,.2f}"))
            
            # Color code dues (always green since dues are 0)
            dues_item = QTableWidgetItem(f"{rec['dues']:,.2f}")
            dues_item.setForeground(QColor('#27ae60'))  # Green for no dues
            self.table.setItem(row, 7, dues_item)
            
            self.table.setItem(row, 8, QTableWidgetItem(rec["refer"]))
            
            # Set row height
            self.table.setRowHeight(row, 30)
            
            # Update totals
            total_subtotal += rec["subtotal"]
            total_discount += rec["discount"]  # Always 0
            total_net += rec["net"]
            total_paid += rec["paid"]
            total_dues += rec["dues"]  # Always 0
        
        # Update summary labels
        self.total_patients_label.setText(f"{total_patients}")
        self.total_subtotal_label.setText(f"{total_subtotal:,.2f}")
        self.total_discount_label.setText(f"{total_discount:,.2f}")  # Always 0
        self.total_net_label.setText(f"{total_net:,.2f}")
        self.total_paid_label.setText(f"{total_paid:,.2f}")
        self.total_dues_label.setText(f"{total_dues:,.2f}")  # Always 0
    
    def search_records(self):
        search_text = self.search_input.text().strip().lower()
        from_date = self.from_date.date().toString("yyyy-MM-dd")
        to_date = self.to_date.date().toString("yyyy-MM-dd")
        
        try:
            # Updated to use the new signature
            conn, conn_type = get_connection()
            if not conn:
                QMessageBox.critical(self, "Database Error", "❌ Failed to connect to database.")
                return
                
            cursor = conn.cursor()
            
            # Build query with filters
            query = """
                SELECT 
                    p.PatientID AS MR_No,
                    p.PatientName,
                    p.TestDate AS ReceiptDate,
                    p.TotalAmount AS Subtotal,
                    0 AS Discounts,  -- Always 0
                    p.TotalAmount AS NetAmount,  -- Same as subtotal since discount is 0
                    p.TotalAmount AS Paid,  -- Assuming full payment
                    0 AS Dues,  -- No dues since full payment
                    p.ReferBy
                FROM Patients p
                WHERE p.TestDate BETWEEN ? AND ?
            """
            
            params = [from_date, to_date]
            
            if search_text:
                query += " AND (LOWER(p.PatientID) LIKE ? OR LOWER(p.PatientName) LIKE ?)"
                params.extend([f"%{search_text}%", f"%{search_text}%"])
            
            query += " ORDER BY p.TestDate DESC"
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            
            # Convert to list of dictionaries
            filtered_records = []
            for row in rows:
                filtered_records.append({
                    "mr_no": row[0],
                    "name": row[1],
                    "date": row[2].strftime("%Y-%m-%d") if row[2] else "",
                    "subtotal": float(row[3]) if row[3] is not None else 0.0,
                    "discount": 0.0,  # Always 0
                    "net": float(row[5]) if row[5] is not None else 0.0,
                    "paid": float(row[6]) if row[6] is not None else 0.0,
                    "dues": 0.0,  # Always 0
                    "refer": row[8] if row[8] else ""
                })
            
            self.load_table(filtered_records)
            
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"❌ Error searching financial statements: {str(e)}")
    
    def export_to_excel(self):
        """Export the table data to Excel"""
        if self.table.rowCount() == 0:
            QMessageBox.warning(self, "No Data", "⚠️ No records to export.")
            return
            
        try:
            import pandas as pd
            
            # Get data from table
            data = []
            for row in range(self.table.rowCount()):
                row_data = []
                for col in range(self.table.columnCount()):
                    item = self.table.item(row, col)
                    row_data.append(item.text() if item else "")
                data.append(row_data)
            
            # Create DataFrame
            columns = [self.table.horizontalHeaderItem(col).text() for col in range(self.table.columnCount())]
            df = pd.DataFrame(data, columns=columns)
            
            # Save to Excel
            from_date = self.from_date.date().toString("yyyy-MM-dd")
            to_date = self.to_date.date().toString("yyyy-MM-dd")
            filename = f"Financial_Statements_{from_date}_to_{to_date}.xlsx"
            df.to_excel(filename, index=False)
            
            QMessageBox.information(self, "Export Successful", f"✅ Data exported to {filename}")
            
        except ImportError:
            QMessageBox.warning(self, "Missing Library", "⚠️ Please install pandas to export to Excel.")
        except Exception as e:
            QMessageBox.critical(self, "Export Error", f"❌ Error exporting to Excel: {str(e)}")
    
    def print_statement(self):
        """Print the financial statement"""
        if self.table.rowCount() == 0:
            QMessageBox.warning(self, "No Data", "⚠️ No records to print.")
            return
            
        try:
            from PyQt5.QtPrintSupport import QPrinter, QPrintDialog, QPainter
            
            # Create a printer object
            printer = QPrinter(QPrinter.HighResolution)
            dialog = QPrintDialog(printer, self)
            
            if dialog.exec_() == QPrintDialog.Accepted:
                painter = QPainter(printer)
                
                # Calculate scaling factor
                xscale = printer.pageRect().width() / self.table.width()
                yscale = printer.pageRect().height() / self.table.height()
                scale = min(xscale, yscale)
                
                painter.scale(scale, scale)
                
                # Render the table
                self.table.render(painter)
                
                painter.end()
                
                QMessageBox.information(self, "Print Successful", "✅ Financial statement printed successfully.")
                
        except Exception as e:
            QMessageBox.critical(self, "Print Error", f"❌ Error printing statement: {str(e)}")
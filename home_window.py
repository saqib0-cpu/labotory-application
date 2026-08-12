from PyQt5.QtWidgets import (
    QWidget, QFrame, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QGridLayout,
    QScrollArea, QSizePolicy, QGroupBox, QApplication, QDesktopWidget, QSizePolicy
)
from PyQt5.QtChart import QValueAxis
from PyQt5.QtCore import Qt, QDate, QRectF, QSize, QMargins, QTimer
from PyQt5.QtGui import QFont, QColor, QPixmap, QPainter, QPen
from PyQt5.QtChart import QChart, QChartView, QLineSeries, QValueAxis, QBarSeries, QBarSet, QBarCategoryAxis
import pyodbc
import sys
import os
# Assume these are defined in separate files as per original context
from patient_receipt import PatientReceiptWindow
from patient_report import PatientReportWindow
from add_new_test import AddNewTestWindow
from test_remarks import TestRemarksWindow
from edit_test import EditTestWindow
from test_charges import TestChargesWindow
from statements import StatementsWindow
from patients_view import PatientsViewWindow
from settings import SettingsWindow
from backup_window import BackupWindow
# Chatbot import replaced with lazy loading
from db_connection import get_connection
# Database connection function
def get_db_connection():
    try:
        conn, conn_type = get_connection()  # Updated to use the new signature
        if conn is None:
            print("Failed to connect to the database.")
        return conn
    except Exception as e:
        print(f"Database connection error: {e}")
        return None
# Custom Widget for Circular Progress Indicator
class CircularProgressIndicator(QWidget):
    def __init__(self, parent=None, value=0, max_value=100, bar_color="#3498db", text_color="#2c3e50"):
        super().__init__(parent)
        self._value = value
        self._max_value = max_value
        self._bar_color = QColor(bar_color)
        self._text_color = QColor(text_color)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)  # Make responsive
        self.setMinimumSize(40, 40)  # Adjusted size for smaller circle
        
    def set_value(self, value):
        if self._value != value:
            self._value = value
            self.update()  # Trigger repaint
            
    def set_bar_color(self, color):
        if self._bar_color != QColor(color):
            self._bar_color = QColor(color)
            self.update()
            
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Calculate the size for the circle based on widget size
        size = min(self.width(), self.height())
        rect = QRectF(2, 2, size - 4, size - 4)  # Adjust for pen width
        
        # Draw background circle (light grey track)
        pen = QPen(QColor("#e0e0e0"), 3)  # Thinner pen for the track
        painter.setPen(pen)
        painter.drawEllipse(rect)
        
        # Draw progress arc
        pen = QPen(self._bar_color, 3)  # Thinner pen for progress, themed color
        painter.setPen(pen)
        start_angle = 90 * 16  # Start from top (90 degrees)
        span_angle = int((float(self._value) / self._max_value) * 360 * 16)  # Full circle is 360*16
        painter.drawArc(rect, start_angle, -span_angle)  # Negative for clockwise
        
        # Draw text in the center
        painter.setPen(QPen(self._text_color))
        font = QFont("Arial", min(8, int(size/5)))  # Responsive font size
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignCenter, str(self._value))
        
        painter.end()
class HomeWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lab Management System - Dashboard")
        
        # Set minimum size but allow expansion
        self.setMinimumSize(1024, 768)  # More standard minimum size
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Store screen dimensions for responsive calculations
        self.screen_geometry = QApplication.primaryScreen().availableGeometry()
        
        # Center the window on the screen
        self.center_window()
        
        # Initialize responsive variables
        self.BOX_HEIGHT = self.calculate_box_height()
        self.font_sizes = self.calculate_font_sizes()
        
        self.init_ui()
        
        # Timer to handle window resize events with a delay
        self.resize_timer = QTimer()
        self.resize_timer.setSingleShot(True)
        self.resize_timer.timeout.connect(self.handle_resize)
        
    def center_window(self):
        """Center the window on the screen"""
        frame_geometry = self.frameGeometry()
        center_point = QDesktopWidget().availableGeometry().center()
        frame_geometry.moveCenter(center_point)
        self.move(frame_geometry.topLeft())
        
    def calculate_box_height(self):
        """Calculate responsive box height based on screen size"""
        screen_height = self.screen_geometry.height()
        # Scale box height based on screen resolution
        if screen_height <= 768:
            return 120  # Smaller for low resolution
        elif screen_height <= 1080:
            return 140  # Standard for 1080p
        else:
            return 160  # Larger for high resolution
            
    def calculate_font_sizes(self):
        """Calculate responsive font sizes based on screen size"""
        screen_height = self.screen_geometry.height()
        if screen_height <= 768:
            return {
                "sidebar_button": 14,
                "sidebar_title": 14,
                "card_title": 11,
                "card_value": 18,
                "group_title": 14,
            }
        elif screen_height <= 1080:
            return {
                "sidebar_button": 16,
                "sidebar_title": 16,
                "card_title": 12,
                "card_value": 20,
                "group_title": 16,
            }
        else:
            return {
                "sidebar_button": 18,
                "sidebar_title": 18,
                "card_title": 14,
                "card_value": 24,
                "group_title": 18,
            }
            
    def resizeEvent(self, event):
        """Handle window resize events with a delay to avoid excessive updates"""
        super().resizeEvent(event)
        self.resize_timer.start(100)  # Wait 100ms after resize stops
        
    def handle_resize(self):
        """Update responsive elements after window resize"""
        # Update chart if it exists
        if hasattr(self, 'chart_view') and self.chart_view:
            self.update_chart_size()
            
    def update_chart_size(self):
        """Update chart size based on current window dimensions"""
        # Adjust chart margins and font sizes based on current window size
        chart_width = self.width() - 100  # Account for margins
        if chart_width < 600:
            # Small window - reduce complexity
            if hasattr(self, 'chart') and self.chart:
                axisX = self.chart.axes(Qt.Horizontal)[0]
                axisY = self.chart.axes(Qt.Vertical)[0]
                axisX.setLabelsFont(QFont("Arial", 8))
                axisY.setLabelsFont(QFont("Arial", 8))
                axisY.setTitleFont(QFont("Arial", 9))
        else:
            # Normal/large window - use standard sizes
            if hasattr(self, 'chart') and self.chart:
                axisX = self.chart.axes(Qt.Horizontal)[0]
                axisY = self.chart.axes(Qt.Vertical)[0]
                axisX.setLabelsFont(QFont("Arial", 10))
                axisY.setLabelsFont(QFont("Arial", 10))
                axisY.setTitleFont(QFont("Arial", 12))
        
    def init_ui(self):
        self.main_layout = QHBoxLayout()
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # Sidebar
        self.sidebar = self.create_sidebar()
        self.main_layout.addWidget(self.sidebar)
        
        # Content area
        self.content_area = QFrame()
        self.content_layout = QVBoxLayout()
        self.content_area.setLayout(self.content_layout)
        self.main_layout.addWidget(self.content_area, 1)  # Content area expands
        
        self.setLayout(self.main_layout)
        
        # Show default dashboard
        self.show_dashboard()
        
    # -------------------- Sidebar --------------------
    def create_sidebar(self):
        sidebar = QFrame()
        
        # Make sidebar width responsive to screen size
        screen_width = self.screen_geometry.width()
        if screen_width <= 1366:
            sidebar_width = 220
        elif screen_width <= 1920:
            sidebar_width = 250
        else:
            sidebar_width = 280
            
        sidebar.setFixedWidth(sidebar_width)
        sidebar.setStyleSheet("background-color: #2c3e50;")  # Original sidebar color
        sidebar.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)  # Fixed width, expand height
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Logo and title at the top
        logo_widget = QWidget()
        logo_widget.setStyleSheet("background-color: #2c3e50;")  # Original blue color
        logo_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        logo_layout = QVBoxLayout(logo_widget)
        logo_layout.setContentsMargins(15, 15, 15, 25)  # Increased margins
        logo_layout.setSpacing(15)  # Add spacing between elements
        
        # Create a circular container for the logo
        logo_container = QWidget()
        logo_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        # Responsive logo container size
        if self.screen_geometry.height() <= 768:
            logo_container.setFixedHeight(120)
        else:
            logo_container.setFixedHeight(150)
            
        logo_container.setStyleSheet("""
            QWidget {
                background-color: #2c3e50;  /* Same as sidebar top color */
                border-radius: 60px;  /* Half of width/height to make it circular */
                border: 3px solid white;
            }
        """)
        logo_container_layout = QVBoxLayout(logo_container)
        logo_container_layout.setContentsMargins(10, 10, 10, 10)  # Padding inside the circle
        logo_container_layout.setAlignment(Qt.AlignCenter)
        
        # Create a laboratory logo (using a placeholder image or text)
        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignCenter)
        logo_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        # Try to load a logo image if available, otherwise use text
        logo_path = "lab_logo.png"  # Replace with your logo path
        if os.path.exists(logo_path):
            pixmap = QPixmap(logo_path)
            # Responsive logo sizing
            if self.screen_geometry.height() <= 768:
                scaled_pixmap = pixmap.scaled(60, 60, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            else:
                scaled_pixmap = pixmap.scaled(80, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            logo_label.setPixmap(scaled_pixmap)
        else:
            # Create a stylish text logo if image is not available
            logo_label.setText("🔬")
            logo_label.setStyleSheet(f"""
                QLabel {{
                    color: white;
                    font-size: {'40px' if self.screen_geometry.height() <= 768 else '60px'};
                    font-weight: bold;
                }}
            """)
        logo_container_layout.addWidget(logo_label)
        logo_layout.addWidget(logo_container, alignment=Qt.AlignCenter)
        
        # Add app name below logo
        app_name = QLabel("Laboratory Management System")
        app_name.setAlignment(Qt.AlignCenter)
        app_name.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        app_name.setStyleSheet(f"""
            QLabel {{
                color: white;
                font-size: {self.font_sizes['sidebar_title']}px;
                font-weight: bold;
                padding: 10px;
            }}
        """)
        app_name.setWordWrap(True)
        logo_layout.addWidget(app_name)
        
        layout.addWidget(logo_widget)
        
        # Buttons - keeping the original style
        menu_items = [
            ("📊 Dashboard", self.show_dashboard),
            ("👥 Patient Receipt", self.show_patient_receipt),
            ("📄 Patient Report", self.show_patient_report),
            ("➕ Add New Test", self.show_add_test),
            ("📝 Test Remarks", self.show_test_remarks),
            ("✏️ Edit Test", self.show_edit_test),
            ("💰 Test Charges", self.show_test_charges),
            ("🧪 Statements", self.show_statements),
            ("👥 Patients View", self.show_patients_view),
            ("💾 Backup & Restore", self.show_backup),
            ("🤖 Saqib Team Help", self.show_chatbot),
            ("⚙️ Settings", self.show_settings),
        ]
        
        for text, callback in menu_items:
            btn = QPushButton(text)
            
            # Responsive button height
            if self.screen_geometry.height() <= 768:
                btn.setFixedHeight(50)
            else:
                btn.setFixedHeight(60)
                
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            btn.setStyleSheet(f"""
                QPushButton {{
                    text-align: left;
                    padding-left: 30px;
                    color: #ecf0f1;
                    background-color: transparent;
                    font-size: {self.font_sizes['sidebar_button']}px;
                    border: none;
                }}
                QPushButton:hover {{
                    background-color: #34495e;
                }}
            """)
            btn.clicked.connect(callback)
            layout.addWidget(btn)
            
        layout.addStretch()
        
        # Version info - keeping original style
        version_widget = QWidget()
        version_widget.setStyleSheet("background-color: #34495e;")
        version_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        version_layout = QVBoxLayout(version_widget)
        version_layout.setContentsMargins(10, 10, 10, 10)
        
        version_label = QLabel("v1.0.0")
        version_label.setAlignment(Qt.AlignCenter)
        version_label.setStyleSheet("color: #ecf0f1; font-size: 12px;")
        version_layout.addWidget(version_label)
        
        layout.addWidget(version_widget)
        
        sidebar.setLayout(layout)
        return sidebar
        
    # -------------------- Content Area --------------------
    def clear_content(self):
        # Reset chart references to avoid accessing deleted objects
        self.chart = None
        self.chart_view = None
        for i in reversed(range(self.content_layout.count())):
            widget = self.content_layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
                
    def show_dashboard(self):
        self.clear_content()
        
        # Create a scroll area for the dashboard
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        # Create a container widget for the dashboard
        dashboard_widget = QWidget()
        dashboard_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        dashboard_layout = QVBoxLayout(dashboard_widget)
        dashboard_layout.setSpacing(20)  # Spacing between major sections
        dashboard_layout.setContentsMargins(20, 20, 20, 20)  # Margins
        
        # Fetch statistics from database
        stats = self.fetch_dashboard_stats()
        
        # Create a single QGroupBox to hold both rows of statistic cards
        all_stats_group = QGroupBox("Dashboard Overview")
        all_stats_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        all_stats_group.setStyleSheet(f"""
            QGroupBox {{
                font-weight: bold;
                font-size: {self.font_sizes['group_title']}px;
                border: 2px solid #3498db;
                border-radius: 10px;
                margin-top: 15px;
                padding-top: 20px;
                background-color: white;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 20px;
                padding: 0 15px 0 15px;
                background-color: white;
                color: #3498db;
            }}
        """)
        
        # Layout for all stat cards inside the group box
        all_stats_layout = QVBoxLayout(all_stats_group)
        all_stats_layout.setSpacing(15)  # Spacing between the two rows of cards
        
        # First row of statistics (Key Metrics)
        stats_layout1 = QHBoxLayout()
        stats_layout1.setSpacing(10)  # Spacing between individual cards
        
        # (top_title, main_value_prefix, main_value_number, main_value_suffix, card_accent_color, circle_progress_value)
        stats_cards1_data = [
            ("Total Income", "📊", f"{stats['total_income']:,}", "", "#3498db", 70),
            ("Monthly Income", "💰", f"{stats['monthly_income']:,}", "", "#2ecc71", 65),
            ("Today Income", "💵", f"{stats['today_income']:,}", "", "#9b59b6", 75),
            ("Tests Performed", "🔬", f"{stats['tests_performed']}", "", "#e74c3c", 80),
        ]
        
        for top_title, main_value_prefix, main_value_number, main_value_suffix, card_accent_color, circle_progress_value in stats_cards1_data:
            card = self.create_stat_card_like_reference(top_title, main_value_prefix, main_value_number, main_value_suffix, card_accent_color, circle_progress_value)
            stats_layout1.addWidget(card)
        
        # Set stretch factors for equal distribution
        for i in range(stats_layout1.count()):
            stats_layout1.setStretch(i, 1)
            
        all_stats_layout.addLayout(stats_layout1)
        
        # Second row of statistics (Patient & Test Overview)
        stats_layout2 = QHBoxLayout()
        stats_layout2.setSpacing(10)  # Spacing between individual cards
        
        # (top_title, main_value_prefix, main_value_number, main_value_suffix, card_accent_color, circle_progress_value)
        stats_cards2_data = [
            ("Total Patients", "👥", f"{stats['total_patients']}", "", "#f39c12", 55),
            ("Monthly Patients", "🧑‍🤝‍🧑", f"{stats['monthly_patients']}", "", "#1abc9c", 60),
            ("Today Patients", "🧑‍🦽", f"{stats['today_patients']}", "", "#34495e", 45),
            ("Tests Available", "🧪", f"{stats['tests_available']}", "", "#16a085", 85),
        ]
        
        for top_title, main_value_prefix, main_value_number, main_value_suffix, card_accent_color, circle_progress_value in stats_cards2_data:
            card = self.create_stat_card_like_reference(top_title, main_value_prefix, main_value_number, main_value_suffix, card_accent_color, circle_progress_value)
            stats_layout2.addWidget(card)
            
        # Set stretch factors for equal distribution
        for i in range(stats_layout2.count()):
            stats_layout2.setStretch(i, 1)
            
        all_stats_layout.addLayout(stats_layout2)
        
        dashboard_layout.addWidget(all_stats_group)
        
        # Create chart section
        chart_group = QGroupBox("Monthly Income Chart")
        chart_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        chart_group.setStyleSheet(f"""
            QGroupBox {{
                font-weight: bold;
                font-size: {self.font_sizes['group_title']}px;
                border: 2px solid #3498db;
                border-radius: 10px;
                margin-top: 15px;
                padding-top: 20px;
                background-color: white;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 20px;
                padding: 0 15px 0 15px;
                background-color: white;
                color: #3498db;
            }}
        """)
        
        chart_layout = QVBoxLayout()
        
        # Create the chart with Y-axis limited to 0-100000
        chart_view = self.create_monthly_income_chart()
        chart_layout.addWidget(chart_view)
        
        chart_group.setLayout(chart_layout)
        dashboard_layout.addWidget(chart_group)
        
        # Set the dashboard widget as the scroll area's widget
        scroll.setWidget(dashboard_widget)
        self.content_layout.addWidget(scroll)
        
    def create_stat_card_like_reference(self, top_title, main_value_prefix, main_value_number, main_value_suffix, card_accent_color, circle_progress_value):
        """
        Creates a statistic card widget styled like the new reference image.
        """
        card = QFrame()
        
        card.setFixedHeight(self.BOX_HEIGHT)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 8px;
                border: 1px solid #f0f0f0;
                padding: 0px;
                /* box-shadow: 0px 2px 5px rgba(0, 0, 0, 0.05); <-- REMOVE THIS LINE */
            }}
            QFrame:hover {{
                border: 1px solid {card_accent_color};
            }}
        """)
        
        main_card_layout = QVBoxLayout(card)
        main_card_layout.setContentsMargins(0, 0, 0, 0)
        main_card_layout.setSpacing(0)
        
        # Top Title Label
        title_label = QLabel(top_title)
        title_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        title_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        title_label.setStyleSheet(f"""
            QLabel {{
                color: #888888;
                font-size: {self.font_sizes['card_title']}px;
                font-weight: 500;
                padding: 12px 12px 5px 12px;
            }}
        """)
        main_card_layout.addWidget(title_label)
        
        # Middle Content Layout (Value + Circular Progress)
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(12, 0, 12, 8)
        content_layout.setSpacing(8)
        content_layout.setAlignment(Qt.AlignVCenter)
        
        # Main Value Display
        value_widget = QWidget()
        value_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        value_layout = QHBoxLayout(value_widget)
        value_layout.setContentsMargins(0, 0, 0, 0)
        value_layout.setSpacing(5)
        value_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        
        # Prefix (arrow)
        if main_value_prefix:
            prefix_label = QLabel(main_value_prefix)
            prefix_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
            prefix_label.setStyleSheet(f"font-size: {self.font_sizes['card_value']-2}px; font-weight: bold; color: {card_accent_color};")
            value_layout.addWidget(prefix_label)
        # Number
        number_label = QLabel(main_value_number)
        number_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        number_label.setStyleSheet(f"font-size: {self.font_sizes['card_value']}px; font-weight: bold; color: #333333;")
        value_layout.addWidget(number_label)
        # Suffix (%)
        if main_value_suffix:
            suffix_label = QLabel(main_value_suffix)
            suffix_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
            suffix_label.setStyleSheet(f"font-size: {self.font_sizes['card_value']-4}px; color: #888888;")
            value_layout.addWidget(suffix_label)
            
        value_layout.addStretch()
        
        content_layout.addWidget(value_widget)
        
        # Circular Progress Indicator
        progress_indicator = CircularProgressIndicator(self, value=circle_progress_value, bar_color=card_accent_color)
        content_layout.addWidget(progress_indicator)
        
        main_card_layout.addLayout(content_layout)
        main_card_layout.addStretch()
        
        # Bottom Accent Line
        bottom_line = QFrame()
        bottom_line.setFixedHeight(4)
        bottom_line.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        bottom_line.setStyleSheet(f"background-color: {card_accent_color}; border-bottom-left-radius: 8px; border-bottom-right-radius: 8px;")
        main_card_layout.addWidget(bottom_line)
        
        return card
        
    def fetch_dashboard_stats(self):
        """Fetch dashboard statistics from the database."""
        stats = {
            'total_income': 0,
            'monthly_income': 0,
            'today_income': 0,
            'tests_performed': 0,
            'total_patients': 0,
            'monthly_patients': 0,
            'today_patients': 0,
            'tests_available': 0
        }
        
        try:
            conn, conn_type = get_connection()  # Updated to use the new signature
            if not conn:
                return stats
                
            cursor = conn.cursor()
            
            # Get total income
            cursor.execute("SELECT ISNULL(SUM(TotalAmount), 0) FROM Patients")
            stats['total_income'] = cursor.fetchone()[0] or 0
            
            # Get monthly income
            current_month = QDate.currentDate().toString("yyyy-MM")
            cursor.execute("""
                SELECT ISNULL(SUM(TotalAmount), 0) 
                FROM Patients 
                WHERE FORMAT(TestDate, 'yyyy-MM') = ?
            """, (current_month,))
            stats['monthly_income'] = cursor.fetchone()[0] or 0
            
            # Get today income
            today = QDate.currentDate().toString("yyyy-MM-dd")
            cursor.execute("""
                SELECT ISNULL(SUM(TotalAmount), 0) 
                FROM Patients 
                WHERE TestDate = ?
            """, (today,))
            stats['today_income'] = cursor.fetchone()[0] or 0
            
            # Get total tests performed
            cursor.execute("SELECT COUNT(*) FROM ReceiptTests")
            stats['tests_performed'] = cursor.fetchone()[0] or 0
            
            # Get total patients
            cursor.execute("SELECT COUNT(*) FROM Patients")
            stats['total_patients'] = cursor.fetchone()[0] or 0
            
            # Get monthly patients
            cursor.execute("""
                SELECT COUNT(*) 
                FROM Patients 
                WHERE FORMAT(TestDate, 'yyyy-MM') = ?
            """, (current_month,))
            stats['monthly_patients'] = cursor.fetchone()[0] or 0
            
            # Get today patients
            cursor.execute("""
                SELECT COUNT(*) 
                FROM Patients 
                WHERE TestDate = ?
            """, (today,))
            stats['today_patients'] = cursor.fetchone()[0] or 0
            
            # Get tests available
            cursor.execute("SELECT COUNT(*) FROM Tests")
            stats['tests_available'] = cursor.fetchone()[0] or 0
            
            conn.close()
            
        except Exception as e:
            print(f"Error fetching dashboard stats: {e}")
            
        return stats
        
    def create_monthly_income_chart(self):
        """Create a chart showing monthly income with Y-axis limited to 0-100000."""
        # Create a chart view
        chart_view = QChartView()
        chart_view.setRenderHint(QPainter.Antialiasing)
        
        # Responsive chart height
        if self.screen_geometry.height() <= 768:
            chart_view.setMinimumHeight(250)
        else:
            chart_view.setMinimumHeight(300)
            
        chart_view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        chart_view.setStyleSheet("border: none;")
        
        # Create a chart
        chart = QChart()
        chart.setTitle("")
        chart.setAnimationOptions(QChart.SeriesAnimations)
        
        # Set chart margins to zero to maximize plotting area
        chart.setContentsMargins(0, 0, 0, 0)
        if chart.layout():
            chart.layout().setContentsMargins(0, 0, 0, 0)
        
        # Hide the chart legend
        chart.legend().setVisible(False)
        
        # Get current month data
        current_month = QDate.currentDate().month()
        current_year = QDate.currentDate().year()
        
        # Get days in current month
        days_in_month = QDate.currentDate().daysInMonth()
        
        # Initialize data for each day
        daily_income = [0] * days_in_month
        
        try:
            conn, conn_type = get_connection()  # Updated to use the new signature
            if conn:
                cursor = conn.cursor()
                
                # Get daily income for current month
                cursor.execute("""
                    SELECT DAY(TestDate) as Day, SUM(TotalAmount) as Income
                    FROM Patients
                    WHERE MONTH(TestDate) = ? AND YEAR(TestDate) = ?
                    GROUP BY DAY(TestDate)
                    ORDER BY DAY(TestDate)
                """, (current_month, current_year))
                
                rows = cursor.fetchall()
                for row in rows:
                    day = row[0]
                    income = row[1] or 0
                    if 1 <= day <= days_in_month:
                        daily_income[day - 1] = float(income)
                
                conn.close()
                
        except Exception as e:
            print(f"Error fetching chart data: {e}")
        
        # Create a bar series
        series = QBarSeries()
        bar_set = QBarSet("")
        
        # Convert to float values for charting
        float_income = [float(val) for val in daily_income]
        bar_set.append(float_income)
        series.append(bar_set)
        
        # Add series to the chart
        chart.addSeries(series)
        
        # Create axes
        categories = [str(day) for day in range(1, days_in_month + 1)]
        axisX = QBarCategoryAxis()
        axisX.append(categories)
        axisX.setLabelsFont(QFont("Arial", 8))
        axisX.setGridLineVisible(True)
        
        chart.addAxis(axisX, Qt.AlignBottom)
        series.attachAxis(axisX)
        
        axisY = QValueAxis()
        axisY.setTitleText("Income (PKR)")
        axisY.setTitleFont(QFont("Arial", 10))
        axisY.setLabelsFont(QFont("Arial", 8))
        axisY.setRange(0, 100000)  # Limit Y-axis to 0-100000
        axisY.setGridLineVisible(True)
        
        # Set specific tick format
        axisY.setTickCount(11)
        axisY.setLabelFormat("%.0f")
        
        chart.addAxis(axisY, Qt.AlignLeft)
        series.attachAxis(axisY)
        
        # Set the chart to the view
        chart_view.setChart(chart)
        
        # Store chart reference for responsive updates
        self.chart_view = chart_view
        self.chart = chart
        
        return chart_view
        
    # -------------------- Master-Page Content Load --------------------
    def show_patient_receipt(self):
        self.clear_content()
        widget = PatientReceiptWindow()
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(widget)
        
    def show_patient_report(self):
        self.clear_content()
        widget = PatientReportWindow()
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(widget)
        
    def show_add_test(self):
        self.clear_content()
        widget = AddNewTestWindow()
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(widget)
        
    def show_test_remarks(self):
        self.clear_content()
        widget = TestRemarksWindow()
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(widget)
        
    def show_edit_test(self):
        self.clear_content()
        widget = EditTestWindow()
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(widget)
        
    def show_test_charges(self):
        self.clear_content()
        widget = TestChargesWindow()
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(widget)
        
    def show_statements(self):
        self.clear_content()
        widget = StatementsWindow()
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(widget)
        
    def show_patients_view(self):
        self.clear_content()
        widget = PatientsViewWindow()
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(widget)
        
    def show_settings(self):
        self.clear_content()
        widget = SettingsWindow()
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(widget)
        
    def show_backup(self):
        self.clear_content()
        widget = BackupWindow()
        widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(widget)
        
    def show_chatbot(self):
        self.clear_content()
        from chatbot_window import SimulatedMainWindow, PersonalAIChatbot
        from PyQt5.QtWidgets import QSplitter
        
        splitter = QSplitter(Qt.Horizontal)
        sim_window = SimulatedMainWindow()
        ai_assistant = PersonalAIChatbot(sim_window)
        
        splitter.addWidget(sim_window)
        splitter.addWidget(ai_assistant)
        splitter.setSizes([800, 500])
        splitter.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.content_layout.addWidget(splitter)
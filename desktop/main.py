import sys
import requests
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QFileDialog, 
                             QStackedWidget, QTableWidget, QTableWidgetItem, QListWidget, QMessageBox,
                             QFrame, QGridLayout, QHeaderView, QSizePolicy, QSpacerItem, QSplitter,
                             QDialog, QLineEdit)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QIcon, QFont, QColor

API_BASE = "http://localhost:8000/api"

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Login - ChemViz Pro")
        self.setFixedSize(300, 200)
        self.setStyleSheet("background-color: #2b2b2b; color: white;")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        lbl = QLabel("Please Sign In")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(lbl)
        
        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Username")
        self.user_input.setStyleSheet("padding: 8px; border: 1px solid #4a4a4a; border-radius: 4px; background: #3c3c3c;")
        layout.addWidget(self.user_input)
        
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Password")
        self.pass_input.setEchoMode(QLineEdit.Password)
        self.pass_input.setStyleSheet("padding: 8px; border: 1px solid #4a4a4a; border-radius: 4px; background: #3c3c3c;")
        layout.addWidget(self.pass_input)
        
        btn_login = QPushButton("Login")
        btn_login.setCursor(Qt.PointingHandCursor)
        btn_login.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6; 
                color: white; 
                padding: 8px; 
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #2563eb; }
        """)
        btn_login.clicked.connect(self.check_login)
        layout.addWidget(btn_login)
        
    def check_login(self):
        self.username = self.user_input.text()
        self.password = self.pass_input.text()
        
        if not self.username or not self.password:
            QMessageBox.warning(self, "Error", "Please enter both username and password")
            return
            
        self.accept()

class MetricCard(QFrame):
    def __init__(self, title, initial_value="0"):
        super().__init__()
        self.setProperty("class", "card")
        self.setLayout(QVBoxLayout())
        
        title_lbl = QLabel(title)
        title_lbl.setProperty("class", "card-title")
        self.layout().addWidget(title_lbl)
        
        self.value_lbl = QLabel(initial_value)
        self.value_lbl.setProperty("class", "card-value")
        self.layout().addWidget(self.value_lbl)
        
        self.setFixedHeight(120)

    def set_value(self, value):
        self.value_lbl.setText(str(value))

class MainWindow(QMainWindow):
    def __init__(self, username, password):
        super().__init__()
        self.auth = (username, password)
        
        self.setWindowTitle("Chemical Equipment Visualizer (Desktop)")
        self.setGeometry(100, 100, 1200, 800)
        
        # Load Stylesheet
        import os
        base_path = os.path.dirname(__file__)
        try:
            style_path = os.path.join(base_path, "styles.qss")
            with open(style_path, "r") as f:
                self.setStyleSheet(f.read())
        except FileNotFoundError:
            print(f"Warning: styles.qss not found at {style_path}")

        # Set Window Icon
        logo_path = os.path.join(base_path, "logo.png")
        self.setWindowIcon(QIcon(logo_path))

        # Main Layout (Sidebar + Content)
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.setup_sidebar()
        main_layout.addWidget(self.sidebar_frame)

        # Content Area
        self.pages = QStackedWidget()
        main_layout.addWidget(self.pages)
        
        # Initialize Pages
        self.setup_dashboard_page()
        self.setup_history_page()
        
        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.history_page)

        # Default Page
        self.btn_dashboard.setChecked(True)
        self.pages.setCurrentWidget(self.dashboard_page)
        self.selected_file_path = None
        self.current_dataset_id = None
        
        # Attempt to load recent history on startup
        self.refresh_history()

    def setup_sidebar(self):
        self.sidebar_frame = QFrame()
        self.sidebar_frame.setProperty("id", "sidebar")
        self.sidebar_frame.setFixedWidth(250)
        
        layout = QVBoxLayout(self.sidebar_frame)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(10)
        
        # Title with Logo using QHBoxLayout
        import os
        base_path = os.path.dirname(__file__)
        logo_path = os.path.join(base_path, "logo.png")

        title_container = QWidget()
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(20, 0, 0, 20)
        
        logo_lbl = QLabel()
        logo_pixmap = QIcon(logo_path).pixmap(32, 32)
        logo_lbl.setPixmap(logo_pixmap)
        title_layout.addWidget(logo_lbl)
        
        app_title = QLabel("ChemViz Pro")
        app_title.setStyleSheet("color: white; font-size: 20px; font-weight: bold;")
        title_layout.addWidget(app_title)
        
        title_layout.addStretch()
        layout.addWidget(title_container)

        # Buttons
        self.btn_dashboard = self.create_sidebar_btn("Dashboard")
        self.btn_dashboard.clicked.connect(lambda: self.switch_page(0))
        layout.addWidget(self.btn_dashboard)

        self.btn_history = self.create_sidebar_btn("History")
        self.btn_history.clicked.connect(lambda: self.switch_page(1))
        layout.addWidget(self.btn_history)
        
        layout.addStretch()
        
        # Logout / Exit
        btn_exit = QPushButton("Exit")
        btn_exit.setStyleSheet("color: #ff6b6b; background: transparent; text-align: left; padding: 10px 20px; font-size: 14px; font-weight: bold;")
        btn_exit.setCursor(Qt.PointingHandCursor)
        btn_exit.clicked.connect(self.close)
        layout.addWidget(btn_exit)

    def create_sidebar_btn(self, text):
        btn = QPushButton(text)
        btn.setCheckable(True)
        btn.setAutoExclusive(True)
        btn.setProperty("class", "sidebar-btn")
        btn.setCursor(Qt.PointingHandCursor)
        return btn

    def switch_page(self, index):
        self.pages.setCurrentIndex(index)
        if index == 1:
            self.refresh_history()

    def setup_dashboard_page(self):
        self.dashboard_page = QWidget()
        layout = QVBoxLayout(self.dashboard_page)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Header
        header_layout = QHBoxLayout()
        page_title = QLabel("Dashboard")
        page_title.setStyleSheet("font-size: 24px; font-weight: bold; color: white;")
        header_layout.addWidget(page_title)
        
        self.btn_pdf = QPushButton("Export PDF")
        self.btn_pdf.setStyleSheet("background-color: #4b5563; color: white; padding: 6px 12px; border-radius: 4px;")
        self.btn_pdf.setCursor(Qt.PointingHandCursor)
        self.btn_pdf.setVisible(False)
        self.btn_pdf.clicked.connect(self.download_pdf)
        header_layout.addWidget(self.btn_pdf)
        
        header_layout.addStretch()
        
        self.file_label = QLabel("No file selected")
        self.file_label.setStyleSheet("color: #a0a0a0; margin-right: 10px;")
        header_layout.addWidget(self.file_label)
        
        select_btn = QPushButton("Select CSV")
        select_btn.setProperty("class", "secondary-btn")
        select_btn.setCursor(Qt.PointingHandCursor)
        select_btn.clicked.connect(self.select_file)
        header_layout.addWidget(select_btn)
        
        upload_btn = QPushButton("Upload")
        upload_btn.setProperty("class", "primary-btn")
        upload_btn.setCursor(Qt.PointingHandCursor)
        upload_btn.clicked.connect(self.upload_file)
        header_layout.addWidget(upload_btn)
        
        layout.addLayout(header_layout)

        # Metrics Grid
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(20)
        self.card_total = MetricCard("Total Equipment")
        self.card_flow = MetricCard("Avg Flowrate")
        self.card_pressure = MetricCard("Avg Pressure")
        self.card_temp = MetricCard("Avg Temperature")
        
        metrics_layout.addWidget(self.card_total)
        metrics_layout.addWidget(self.card_flow)
        metrics_layout.addWidget(self.card_pressure)
        metrics_layout.addWidget(self.card_temp)
        layout.addLayout(metrics_layout)

        # Split View for Chart and Table
        splitter = QSplitter(Qt.Horizontal)
        
        # Chart Container
        chart_container = QFrame()
        chart_container.setProperty("class", "card")
        chart_layout = QVBoxLayout(chart_container)
        
        self.figure = Figure(figsize=(5, 4), dpi=100)
        self.figure.patch.set_facecolor('#3c3c3c') # Match card bg
        self.canvas = FigureCanvas(self.figure)
        chart_layout.addWidget(self.canvas)
        
        splitter.addWidget(chart_container)

        # Table Container
        table_container = QFrame()
        table_container.setProperty("class", "card")
        table_layout = QVBoxLayout(table_container)
        
        self.table = QTableWidget()
        self.table.setAlternatingRowColors(False)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        table_layout.addWidget(self.table)
        
        splitter.addWidget(table_container)
        
        # Set initial sizes
        splitter.setSizes([600, 400])
        
        layout.addWidget(splitter)


    def setup_history_page(self):
        self.history_page = QWidget()
        layout = QVBoxLayout(self.history_page)
        layout.setContentsMargins(30, 30, 30, 30)

        title = QLabel("Upload History")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: white; margin-bottom: 20px;")
        layout.addWidget(title)

        self.history_list = QListWidget()
        self.history_list.setStyleSheet("background-color: #3c3c3c; border-radius: 8px; border: none; font-size: 16px; padding: 10px;")
        self.history_list.itemClicked.connect(self.load_history_item)
        layout.addWidget(self.history_list)

        refresh_btn = QPushButton("Refresh List")
        refresh_btn.setProperty("class", "secondary-btn")
        refresh_btn.setFixedWidth(150)
        refresh_btn.clicked.connect(self.refresh_history)
        layout.addWidget(refresh_btn)

    def select_file(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'Open file', '', "CSV files (*.csv)")
        if fname:
            self.selected_file_path = fname
            self.file_label.setText(fname.split('/')[-1])

    def upload_file(self):
        if not self.selected_file_path:
            QMessageBox.warning(self, "Error", "Please select a file first.")
            return

        try:
            files = {'file': open(self.selected_file_path, 'rb')}
            response = requests.post(f"{API_BASE}/upload/", files=files, auth=self.auth)
            if response.status_code == 201:
                data = response.json()
                self.load_data(data['id'])
                QMessageBox.information(self, "Success", "File uploaded successfully!")
            else:
                QMessageBox.critical(self, "Error", f"Upload failed: {response.text}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Connection error: {e}")

    def load_data(self, dataset_id):
        try:
            summary = requests.get(f"{API_BASE}/summary/{dataset_id}/", auth=self.auth).json()
            self.update_metrics(summary)
            self.update_chart(summary)

            rows = requests.get(f"{API_BASE}/data/{dataset_id}/", auth=self.auth).json()
            self.update_table(rows)
            
            self.current_dataset_id = dataset_id
            self.btn_pdf.setVisible(True)
            
        except Exception as e:
            print(f"Error loading data: {e}")

    def update_metrics(self, summary):
        self.card_total.set_value(summary['total_count'])
        self.card_flow.set_value(f"{summary['average_metrics']['flowrate']:.2f}")
        self.card_pressure.set_value(f"{summary['average_metrics']['pressure']:.2f}")
        self.card_temp.set_value(f"{summary['average_metrics']['temperature']:.2f}")

    def update_chart(self, summary):
        self.figure.clear()
        
        # Dark Theme Styling for Matplotlib
        plt.style.use('dark_background')
        
        ax = self.figure.add_subplot(111)
        ax.set_facecolor('#3c3c3c') # Match card bg
        
        types = [d['equipment_type'] for d in summary['type_distribution']]
        counts = [d['count'] for d in summary['type_distribution']]
        
        bars = ax.bar(types, counts, color='#3b82f6')
        
        ax.set_title("Equipment Type Distribution", color='white', fontsize=12, pad=20)
        ax.set_ylabel("Count", color='#a0a0a0')
        ax.tick_params(colors='#a0a0a0')
        ax.spines['bottom'].set_color('#4a4a4a')
        ax.spines['top'].set_color('none') 
        ax.spines['right'].set_color('none')
        ax.spines['left'].set_color('#4a4a4a')
        
        self.figure.subplots_adjust(bottom=0.2)
        self.canvas.draw()

    def update_table(self, rows):
        self.table.setRowCount(len(rows))
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Type", "Flow", "Pressure", "Temp"])
        
        for i, row in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(row['equipment_name']))
            self.table.setItem(i, 1, QTableWidgetItem(row['equipment_type']))
            self.table.setItem(i, 2, QTableWidgetItem(str(row['flowrate'])))
            self.table.setItem(i, 3, QTableWidgetItem(str(row['pressure'])))
            self.table.setItem(i, 4, QTableWidgetItem(str(row['temperature'])))
            
            # Text Color
            for j in range(5):
                item = self.table.item(i, j)
                item.setForeground(QColor("#e0e0e0"))

    def refresh_history(self):
        self.history_list.clear()
        try:
            response = requests.get(f"{API_BASE}/history/", auth=self.auth)
            if response.status_code == 200:
                history = response.json()
                for item in history:
                    self.history_list.addItem(f"{item['id']}: {item['filename']} ({item['uploaded_at']})")
            elif response.status_code == 401:
                 # Should not happen typically if login succeeded
                 print("Authentication failed during refresh")
        except Exception as e:
            print(f"Error fetching history: {e}")

    def load_history_item(self, item):
        dataset_id = item.text().split(":")[0]
        self.load_data(dataset_id)
        self.btn_dashboard.setChecked(True)
        self.switch_page(0)

    def download_pdf(self):
        if not self.current_dataset_id:
            return
            
        fname, _ = QFileDialog.getSaveFileName(self, 'Save PDF', f'report_{self.current_dataset_id}.pdf', "PDF files (*.pdf)")
        if fname:
            try:
                response = requests.get(f"{API_BASE}/report/{self.current_dataset_id}/", auth=self.auth)
                if response.status_code == 200:
                    with open(fname, 'wb') as f:
                        f.write(response.content)
                    QMessageBox.information(self, "Success", "PDF Report saved successfully!")
                else:
                    QMessageBox.critical(self, "Error", "Failed to generate report")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Download error: {e}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    
    # Login Dialog Loop
    login = LoginDialog()
    if login.exec_() == QDialog.Accepted:
        window = MainWindow(login.username, login.password)
        window.show()
        sys.exit(app.exec_())
    else:
        sys.exit(0)

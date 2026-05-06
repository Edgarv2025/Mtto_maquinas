from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QStackedWidget
from PyQt5.QtCore import Qt
from .machines_view import MachinesView

class MainWindow(QMainWindow):
    def __init__(self, current_user):
        super().__init__()
        self.current_user = current_user
        self.setWindowTitle(f"ERP Mantenimiento - {self.current_user.role.value.capitalize()}")
        self.resize(1024, 768)
        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)

        # Sidebar
        sidebar = QWidget()
        sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout()
        sidebar.setLayout(sidebar_layout)

        import os
        from PyQt5.QtGui import QPixmap
        logo_lbl = QLabel()
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'images', 'logo.png')
        if os.path.exists(logo_path):
            pix = QPixmap(logo_path).scaled(180, 100, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            logo_lbl.setPixmap(pix)
            logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            sidebar_layout.addWidget(logo_lbl)

        user_info = QLabel(f"Usuario: {self.current_user.username}\nRol: {self.current_user.role.value}")
        user_info.setStyleSheet("font-size: 14px; margin-bottom: 20px;")
        sidebar_layout.addWidget(user_info)

        self.btn_dashboard = QPushButton("Dashboard")
        self.btn_machines = QPushButton("Máquinas")
        self.btn_maintenance = QPushButton("Mantenimiento")
        self.btn_reports = QPushButton("Reportes")

        # Basic styling for sidebar buttons
        btn_style = "text-align: left; padding: 10px; font-size: 14px;"
        self.btn_dashboard.setStyleSheet(btn_style)
        self.btn_machines.setStyleSheet(btn_style)
        self.btn_maintenance.setStyleSheet(btn_style)
        self.btn_reports.setStyleSheet(btn_style)

        sidebar_layout.addWidget(self.btn_dashboard)
        sidebar_layout.addWidget(self.btn_machines)
        sidebar_layout.addWidget(self.btn_maintenance)
        sidebar_layout.addWidget(self.btn_reports)
        sidebar_layout.addStretch()

        # Content Area
        self.content_area = QStackedWidget()
        
        from .dashboard_view import DashboardView
        self.dashboard_view = DashboardView()
        
        self.machines_view = MachinesView()
        
        from .maintenance_view import MaintenanceView
        self.maintenance_view = MaintenanceView()
        
        from .reports_view import ReportsView
        self.reports_view = ReportsView()

        self.content_area.addWidget(self.dashboard_view)     # Index 0
        self.content_area.addWidget(self.machines_view) # Index 1
        self.content_area.addWidget(self.maintenance_view) # Index 2
        self.content_area.addWidget(self.reports_view) # Index 3

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.content_area)

        # Connect signals
        self.btn_dashboard.clicked.connect(lambda: self.content_area.setCurrentIndex(0))
        self.btn_machines.clicked.connect(lambda: self.content_area.setCurrentIndex(1))
        self.btn_maintenance.clicked.connect(lambda: self.content_area.setCurrentIndex(2))
        self.btn_reports.clicked.connect(lambda: self.content_area.setCurrentIndex(3))
        
        # Conectar clic de reportes y dashboard para que recarguen
        self.btn_reports.clicked.connect(self.reports_view.load_machines)
        self.btn_dashboard.clicked.connect(self.dashboard_view.load_data)
        
        # Conectar clics del dashboard
        self.dashboard_view.navigate_signal.connect(self.content_area.setCurrentIndex)

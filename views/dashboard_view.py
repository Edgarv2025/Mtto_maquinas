from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout
from PyQt5.QtCore import Qt, pyqtSignal
from database.database import SessionLocal
from database.models import Machine, MaintenanceRecord, MaintenanceType, Activity

class DashboardCard(QFrame):
    clicked = pyqtSignal()
    
    def __init__(self, title, value, color):
        super().__init__()
        self.setStyleSheet(f"background-color: {color}; border-radius: 10px; padding: 20px;")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        layout = QVBoxLayout()
        
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("font-size: 16px; color: white; font-weight: bold;")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        lbl_value = QLabel(str(value))
        lbl_value.setStyleSheet("font-size: 36px; color: white; font-weight: bold;")
        lbl_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(lbl_title)
        layout.addWidget(lbl_value)
        self.setLayout(layout)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
            super().mousePressEvent(event)

class DashboardView(QWidget):
    navigate_signal = pyqtSignal(int)
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        title = QLabel("Dashboard - Resumen General")
        title.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 20px; color: #333;")
        self.layout.addWidget(title)

        self.grid = QGridLayout()
        self.grid.setSpacing(20)
        self.layout.addLayout(self.grid)
        self.layout.addStretch()

    def load_data(self):
        # Limpiar grid anterior si existe
        for i in reversed(range(self.grid.count())): 
            widget_to_remove = self.grid.itemAt(i).widget()
            if widget_to_remove:
                widget_to_remove.setParent(None)

        db = SessionLocal()
        total_machines = db.query(Machine).count()
        total_prev = db.query(MaintenanceRecord).filter(MaintenanceRecord.type == MaintenanceType.PREVENTIVO).count()
        total_corr = db.query(MaintenanceRecord).filter(MaintenanceRecord.type == MaintenanceType.CORRECTIVO).count()
        
        # Calcular preventivos vencidos o próximos
        activities = db.query(Activity).join(Machine).all()
        pending_count = 0
        for act in activities:
            m = act.machine
            count_done = sum(1 for r in m.maintenance_records for log in r.activities_done if log.description == act.description)
            next_due = (count_done + 1) * act.frequency_hours
            if (next_due - m.accumulated_hours) <= 150:
                pending_count += 1
                
        db.close()

        c1 = DashboardCard("Total Máquinas", total_machines, "#2d89ef") # Azul
        c1.clicked.connect(lambda: self.navigate_signal.emit(1))
        
        c2 = DashboardCard("Alertas Mantenimiento", pending_count, "#e65100") # Naranja oscuro
        c2.clicked.connect(lambda: self.navigate_signal.emit(2))
        
        c3 = DashboardCard("Historial Preventivos", total_prev, "#00a300") # Verde
        c3.clicked.connect(lambda: self.navigate_signal.emit(3))
        
        c4 = DashboardCard("Historial Correctivos", total_corr, "#b91d47") # Rojo/Vino
        c4.clicked.connect(lambda: self.navigate_signal.emit(3))

        self.grid.addWidget(c1, 0, 0)
        self.grid.addWidget(c2, 0, 1)
        self.grid.addWidget(c3, 1, 0)
        self.grid.addWidget(c4, 1, 1)

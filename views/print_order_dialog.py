from PyQt5.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLineEdit, QListWidget, QListWidgetItem, QPushButton, QMessageBox, QLabel
from PyQt5.QtCore import Qt
from database.database import SessionLocal
from database.models import Machine, ServiceOrder

class PrintOrderDialog(QDialog):
    def __init__(self, machine_id):
        super().__init__()
        self.machine_id = machine_id
        self.selected_activity_ids = []
        self.custom_hours = None
        self.generated_order_id = None
        
        self.setWindowTitle("Configurar Orden de Trabajo")
        self.setMinimumSize(400, 350)
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        form = QFormLayout()
        self.input_hours = QLineEdit()
        form.addRow("Horas a reportar:", self.input_hours)
        layout.addLayout(form)
        
        lbl = QLabel("Seleccione las actividades a imprimir:")
        layout.addWidget(lbl)
        
        self.list_activities = QListWidget()
        layout.addWidget(self.list_activities)
        
        self.btn_print = QPushButton("Continuar e Imprimir")
        self.btn_print.clicked.connect(self.accept_print)
        layout.addWidget(self.btn_print)

    def load_data(self):
        db = SessionLocal()
        machine = db.query(Machine).filter(Machine.id == self.machine_id).first()
        if machine:
            self.input_hours.setText(str(machine.accumulated_hours))
            for act in machine.activities:
                item = QListWidgetItem(f"{act.description} ({act.frequency_hours}h)")
                item.setData(Qt.UserRole, act.id)
                item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                item.setCheckState(Qt.Checked) # Check all by default
                self.list_activities.addItem(item)
        db.close()

    def accept_print(self):
        try:
            self.custom_hours = float(self.input_hours.text())
        except ValueError:
            QMessageBox.warning(self, "Error", "Las horas deben ser numéricas.")
            return
            
        self.selected_activity_ids = []
        for i in range(self.list_activities.count()):
            item = self.list_activities.item(i)
            if item.checkState() == Qt.Checked:
                self.selected_activity_ids.append(item.data(Qt.UserRole))
                
        if not self.selected_activity_ids:
            QMessageBox.warning(self, "Error", "Debe seleccionar al menos una actividad.")
            return
            
        db = SessionLocal()
        try:
            order = ServiceOrder(machine_id=self.machine_id)
            db.add(order)
            db.commit()
            self.generated_order_id = order.id
        finally:
            db.close()
            
        self.accept()

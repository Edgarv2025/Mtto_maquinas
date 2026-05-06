from PyQt5.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QComboBox, QLineEdit, QTextEdit, QPushButton, QMessageBox, QListWidget, QListWidgetItem
from PyQt5.QtCore import Qt
from datetime import datetime
from database.database import SessionLocal
from database.models import Machine, Activity, MaintenanceRecord, MaintenanceType, MaintenanceActivityLog

class MaintenanceExecutionDialog(QDialog):
    def __init__(self, user_id=1, preselected_machine=None, preselected_activity=None):
        super().__init__()
        self.user_id = user_id
        self.preselected_machine = preselected_machine
        self.preselected_activity = preselected_activity
        self.setWindowTitle("Registrar Mantenimiento")
        self.setMinimumSize(400, 500)
        self.setup_ui()
        self.load_machines()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        form = QFormLayout()

        self.cb_machine = QComboBox()
        self.cb_machine.currentIndexChanged.connect(self.load_activities)
        form.addRow("Máquina:", self.cb_machine)

        self.cb_type = QComboBox()
        self.cb_type.addItems(["Preventivo", "Correctivo"])
        self.cb_type.currentIndexChanged.connect(self.toggle_activity_field)
        form.addRow("Tipo:", self.cb_type)

        self.input_order_number = QLineEdit()
        self.input_order_number.setPlaceholderText("Ej: 1 (Opcional)")
        form.addRow("Orden de Trabajo No.:", self.input_order_number)

        self.list_activities = QListWidget()
        self.list_activities.setMinimumHeight(100)
        form.addRow("Actividades (Preventivo):", self.list_activities)

        self.input_custom_activity = QLineEdit()
        self.input_custom_activity.setVisible(False)
        form.addRow("Descripción Daño (Correctivo):", self.input_custom_activity)

        self.input_hours_taken = QLineEdit()
        self.input_hours_taken.setPlaceholderText("Ej: 120")
        form.addRow("Tiempo invertido (Minutos):", self.input_hours_taken)
        
        self.input_new_machine_hours = QLineEdit()
        self.input_new_machine_hours.setPlaceholderText("Opcional, actualiza el horómetro")
        form.addRow("Horas actuales de la máquina:", self.input_new_machine_hours)

        self.input_obs = QTextEdit()
        form.addRow("Observaciones:", self.input_obs)

        layout.addLayout(form)

        btn_save = QPushButton("Registrar Mantenimiento")
        btn_save.clicked.connect(self.save_record)
        layout.addWidget(btn_save)

    def toggle_activity_field(self):
        is_correctivo = self.cb_type.currentText() == "Correctivo"
        self.list_activities.setVisible(not is_correctivo)
        self.input_custom_activity.setVisible(is_correctivo)

    def load_machines(self):
        db = SessionLocal()
        machines = db.query(Machine).all()
        for i, m in enumerate(machines):
            self.cb_machine.addItem(f"{m.internal_id} - {m.description}", m.id)
            if self.preselected_machine and m.id == self.preselected_machine:
                self.cb_machine.setCurrentIndex(i)
        db.close()

    def load_activities(self):
        self.list_activities.clear()
        machine_id = self.cb_machine.currentData()
        if not machine_id:
            return
            
        db = SessionLocal()
        activities = db.query(Activity).filter(Activity.machine_id == machine_id).all()
        for a in activities:
            item = QListWidgetItem(a.description)
            item.setData(Qt.UserRole, a.id)
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            
            if self.preselected_activity and a.id == self.preselected_activity:
                item.setCheckState(Qt.Checked)
            else:
                item.setCheckState(Qt.Unchecked)
                
            self.list_activities.addItem(item)
        
        machine = db.query(Machine).filter(Machine.id == machine_id).first()
        if machine:
            self.input_new_machine_hours.setText(str(machine.accumulated_hours))
            
        db.close()

    def save_record(self):
        db = SessionLocal()
        try:
            machine_id = self.cb_machine.currentData()
            m_type = MaintenanceType.CORRECTIVO if self.cb_type.currentText() == "Correctivo" else MaintenanceType.PREVENTIVO
            
            # Actualizar horas si es necesario
            new_hours_text = self.input_new_machine_hours.text()
            if new_hours_text:
                machine = db.query(Machine).filter(Machine.id == machine_id).first()
                machine.accumulated_hours = float(new_hours_text)
            
            record = MaintenanceRecord(
                machine_id=machine_id,
                type=m_type,
                user_id_created=self.user_id,
                start_time=datetime.utcnow(),
                observations=self.input_obs.toPlainText(),
                order_number=self.input_order_number.text().strip() or None
            )
            db.add(record)
            db.flush() # Para obtener el ID

            try:
                mins = int(self.input_hours_taken.text())
            except:
                mins = 0

            if m_type == MaintenanceType.CORRECTIVO:
                act_desc = self.input_custom_activity.text()
                log = MaintenanceActivityLog(
                    record_id=record.id,
                    description=act_desc or "Sin descripción",
                    user_id_executed=self.user_id,
                    time_taken_minutes=mins
                )
                db.add(log)
            else:
                checked_items = []
                for i in range(self.list_activities.count()):
                    item = self.list_activities.item(i)
                    if item.checkState() == Qt.Checked:
                        checked_items.append(item.text())
                
                if not checked_items:
                    raise Exception("Debe seleccionar al menos una actividad preventiva.")
                    
                mins_per_act = mins // max(1, len(checked_items))
                for desc in checked_items:
                    log = MaintenanceActivityLog(
                        record_id=record.id,
                        description=desc,
                        user_id_executed=self.user_id,
                        time_taken_minutes=mins_per_act
                    )
                    db.add(log)

            db.commit()
            
            QMessageBox.information(self, "Éxito", "Mantenimiento registrado correctamente.")
            self.accept()
        except Exception as e:
            db.rollback()
            QMessageBox.critical(self, "Error", str(e))
        finally:
            db.close()

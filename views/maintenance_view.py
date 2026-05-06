from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView, QLabel, QHBoxLayout, QPushButton
from PyQt5.QtGui import QColor, QBrush, QFont
from database.database import SessionLocal
from database.models import Machine, Activity

class MaintenanceView(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        title = QLabel("Cronograma de Mantenimientos Preventivos")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title)

        toolbar = QHBoxLayout()
        self.btn_register = QPushButton("Ejecutar Mantenimiento Seleccionado")
        toolbar.addWidget(self.btn_register)
        
        self.btn_print = QPushButton("Imprimir Orden Seleccionada")
        toolbar.addWidget(self.btn_print)
        
        self.btn_refresh = QPushButton("Actualizar")
        toolbar.addWidget(self.btn_refresh)
        toolbar.addStretch()
        layout.addLayout(toolbar)

        self.btn_register.clicked.connect(self.open_execution_dialog)
        self.btn_print.clicked.connect(self.print_selected_format)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setColumnHidden(0, True)
        self.table.setColumnHidden(1, True)
        self.table.setHorizontalHeaderLabels(["M_ID", "A_ID", "Máquina", "Actividad", "Frecuencia (h)", "Horas Máquina actual", "Próximo Mantenimiento (Horas faltantes)"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)

        layout.addWidget(self.table)
        
        self.btn_refresh.clicked.connect(self.load_data)

    def load_data(self):
        db = SessionLocal()
        activities = db.query(Activity).join(Machine).all()
        
        self.table.setRowCount(len(activities))
        for row, act in enumerate(activities):
            m = act.machine
            self.table.setItem(row, 0, QTableWidgetItem(str(m.id)))
            self.table.setItem(row, 1, QTableWidgetItem(str(act.id)))
            self.table.setItem(row, 2, QTableWidgetItem(m.internal_id))
            self.table.setItem(row, 3, QTableWidgetItem(act.description))
            self.table.setItem(row, 4, QTableWidgetItem(f"{act.frequency_hours} h"))
            self.table.setItem(row, 5, QTableWidgetItem(f"{m.accumulated_hours} h"))
            
            # Calculation based on real records
            count_done = sum(1 for r in m.maintenance_records for log in r.activities_done if log.description == act.description)
            next_due = (count_done + 1) * act.frequency_hours
            
            hours_left = next_due - m.accumulated_hours
            item_due = QTableWidgetItem(f"Hacer a las {next_due} h (Faltan {hours_left} h)")
            
            if hours_left <= 50:
                item_due.setForeground(QBrush(QColor("#d32f2f")))
                font = QFont()
                font.setBold(True)
                item_due.setFont(font)
            elif hours_left <= 150:
                item_due.setForeground(QBrush(QColor("#e65100")))
                font = QFont()
                font.setBold(True)
                item_due.setFont(font)
                
            self.table.setItem(row, 6, item_due)

        db.close()

    def open_execution_dialog(self):
        from .maintenance_execution_dialog import MaintenanceExecutionDialog
        selected = self.table.selectedItems()
        m_id = None
        a_id = None
        if selected:
            m_id = int(self.table.item(selected[0].row(), 0).text())
            a_id = int(self.table.item(selected[0].row(), 1).text())
            
        dlg = MaintenanceExecutionDialog(preselected_machine=m_id, preselected_activity=a_id)
        if dlg.exec_():
            self.load_data()

    def print_selected_format(self):
        from PyQt5.QtWidgets import QMessageBox, QFileDialog
        import os
        from utils.pdf_generator import generate_preventative_format
        from .print_order_dialog import PrintOrderDialog

        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Atención", "Debe seleccionar un mantenimiento del cronograma.")
            return
            
        machine_id = int(self.table.item(selected[0].row(), 0).text())
        
        # Abrir el dialogo de configuracion
        dlg = PrintOrderDialog(machine_id)
        if dlg.exec_():
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            docs_dir = os.path.join(base_dir, "Documentos", "Formatos_Preventivos")
            os.makedirs(docs_dir, exist_ok=True)
            default_path = os.path.join(docs_dir, f"Orden_Trabajo_MQ{machine_id}.pdf")
                
            file_path, _ = QFileDialog.getSaveFileName(self, "Guardar Orden de Trabajo", default_path, "PDF Files (*.pdf)")
            if file_path:
                if generate_preventative_format(machine_id, file_path, dlg.custom_hours, dlg.selected_activity_ids, dlg.generated_order_id):
                    QMessageBox.information(self, "Éxito", "Orden impresa correctamente.\n" + file_path)
                    os.startfile(file_path)
                else:
                    QMessageBox.critical(self, "Error", "No se pudo generar el documento.")

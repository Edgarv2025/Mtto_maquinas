from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel, QHBoxLayout, QMessageBox, QFileDialog, QComboBox
from PyQt5.QtCore import Qt
import os
from database.database import SessionLocal
from database.models import Machine
from utils.pdf_generator import generate_preventative_format, generate_hours_report

class ReportsView(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        title = QLabel("Módulo de Reportes e Impresión")
        title.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 20px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Sección: Formatos de Mantenimiento Preventivo
        sec1 = QLabel("1. Imprimir Formato de Mantenimiento Preventivo")
        sec1.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 20px;")
        layout.addWidget(sec1)

        h_layout1 = QHBoxLayout()
        self.cb_machines = QComboBox()
        self.load_machines()
        h_layout1.addWidget(self.cb_machines)
        
        self.btn_print_format = QPushButton("Generar PDF Formato")
        self.btn_print_format.clicked.connect(self.print_format)
        h_layout1.addWidget(self.btn_print_format)
        layout.addLayout(h_layout1)

        # Sección: Informe General de Horas
        sec2 = QLabel("2. Generar Informe General de Horas Intervenidas")
        sec2.setStyleSheet("font-size: 16px; font-weight: bold; margin-top: 30px;")
        layout.addWidget(sec2)

        self.btn_history = QPushButton("Generar Historial Completo (Máquina Seleccionada)")
        self.btn_history.clicked.connect(self.print_history_report)
        layout.addWidget(self.btn_history)

        self.btn_hours = QPushButton("Generar Informe General de Máquinas")
        self.btn_hours.clicked.connect(self.print_hours_report)
        layout.addWidget(self.btn_hours)

        self.btn_corrective = QPushButton("Generar Informe Mantenimientos Correctivos")
        self.btn_corrective.clicked.connect(self.print_corrective_report)
        layout.addWidget(self.btn_corrective)

        layout.addStretch()

    def print_corrective_report(self):
        import os
        from datetime import datetime
        from utils.pdf_generator import generate_corrective_report
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        docs_dir = os.path.join(base_dir, "Documentos", "Informes_Generales")
        os.makedirs(docs_dir, exist_ok=True)
        date_str = datetime.now().strftime("%Y%m%d")
        default_path = os.path.join(docs_dir, f"Informe_Correctivos_{date_str}.pdf")
        
        file_path, _ = QFileDialog.getSaveFileName(self, "Guardar Informe", default_path, "PDF Files (*.pdf)")
        if file_path:
            if generate_corrective_report(file_path):
                QMessageBox.information(self, "Éxito", "PDF generado correctamente.\n" + file_path)
                os.startfile(file_path)
            else:
                QMessageBox.critical(self, "Error", "No se pudo generar el documento.")

    def load_machines(self):
        db = SessionLocal()
        machines = db.query(Machine).all()
        self.cb_machines.clear()
        for m in machines:
            self.cb_machines.addItem(f"{m.internal_id} - {m.description}", m.id)
        db.close()

    def print_history_report(self):
        machine_id = self.cb_machines.currentData()
        if not machine_id:
            QMessageBox.warning(self, "Error", "Seleccione una máquina")
            return
            
        import os
        from utils.pdf_generator import generate_machine_history_report
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        docs_dir = os.path.join(base_dir, "Documentos", "Informes_Historial")
        os.makedirs(docs_dir, exist_ok=True)
        default_path = os.path.join(docs_dir, f"Historial_Completo_MQ{machine_id}.pdf")
            
        file_path, _ = QFileDialog.getSaveFileName(self, "Guardar Historial", default_path, "PDF Files (*.pdf)")
        if file_path:
            if generate_machine_history_report(machine_id, file_path):
                QMessageBox.information(self, "Éxito", "PDF generado correctamente.\n" + file_path)
                os.startfile(file_path)
            else:
                QMessageBox.critical(self, "Error", "No se pudo generar el documento.")

    def print_format(self):
        machine_id = self.cb_machines.currentData()
        if not machine_id:
            QMessageBox.warning(self, "Error", "Seleccione una máquina")
            return
            
        from .print_order_dialog import PrintOrderDialog
        dlg = PrintOrderDialog(machine_id)
        if dlg.exec_():
            import os
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            docs_dir = os.path.join(base_dir, "Documentos", "Formatos_Preventivos")
            os.makedirs(docs_dir, exist_ok=True)
            default_path = os.path.join(docs_dir, f"Formato_Preventivo_MQ{machine_id}.pdf")
                
            file_path, _ = QFileDialog.getSaveFileName(self, "Guardar Formato", default_path, "PDF Files (*.pdf)")
            if file_path:
                if generate_preventative_format(machine_id, file_path, dlg.custom_hours, dlg.selected_activity_ids, dlg.generated_order_id):
                    QMessageBox.information(self, "Éxito", "PDF generado correctamente.\n" + file_path)
                    os.startfile(file_path) # Abre el PDF automáticamente
                else:
                    QMessageBox.critical(self, "Error", "No se pudo generar el documento.")

    def print_hours_report(self):
        import os
        from datetime import datetime
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        docs_dir = os.path.join(base_dir, "Documentos", "Informes_Generales")
        os.makedirs(docs_dir, exist_ok=True)
        date_str = datetime.now().strftime("%Y%m%d")
        default_path = os.path.join(docs_dir, f"Informe_Horas_{date_str}.pdf")
        
        file_path, _ = QFileDialog.getSaveFileName(self, "Guardar Informe", default_path, "PDF Files (*.pdf)")
        if file_path:
            if generate_hours_report(file_path):
                QMessageBox.information(self, "Éxito", "PDF generado correctamente.\n" + file_path)
                os.startfile(file_path)
            else:
                QMessageBox.critical(self, "Error", "No se pudo generar el documento.")

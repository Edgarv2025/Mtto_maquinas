from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox
from database.database import SessionLocal
from database.models import Machine
from .machine_dialog import MachineDialog

class MachinesView(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        toolbar = QHBoxLayout()
        self.btn_new = QPushButton("Nueva Máquina")
        self.btn_edit = QPushButton("Editar / Ver Hoja de Vida")
        self.btn_delete = QPushButton("Eliminar")
        self.btn_refresh = QPushButton("Actualizar Tabla")
        
        toolbar.addWidget(self.btn_new)
        toolbar.addWidget(self.btn_edit)
        toolbar.addWidget(self.btn_delete)
        toolbar.addWidget(self.btn_refresh)
        toolbar.addStretch()
        
        layout.addLayout(toolbar)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["ID BD", "Código Interno", "Descripción", "Referencia", "Marca", "Horas Acumuladas"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        layout.addWidget(self.table)

        # Conectar señales
        self.btn_new.clicked.connect(self.new_machine)
        self.btn_edit.clicked.connect(self.edit_machine)
        self.btn_delete.clicked.connect(self.delete_machine)
        self.btn_refresh.clicked.connect(self.load_data)

    def load_data(self):
        db = SessionLocal()
        machines = db.query(Machine).all()
        db.close()

        self.table.setRowCount(len(machines))
        for row, m in enumerate(machines):
            self.table.setItem(row, 0, QTableWidgetItem(str(m.id)))
            self.table.setItem(row, 1, QTableWidgetItem(m.internal_id))
            self.table.setItem(row, 2, QTableWidgetItem(m.description))
            self.table.setItem(row, 3, QTableWidgetItem(m.reference or ""))
            self.table.setItem(row, 4, QTableWidgetItem(m.brand or ""))
            self.table.setItem(row, 5, QTableWidgetItem(f"{m.accumulated_hours} h"))

    def new_machine(self):
        dlg = MachineDialog()
        if dlg.exec_():
            self.load_data()

    def edit_machine(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "Atención", "Seleccione una máquina primero.")
            return
        row = selected[0].row()
        machine_id = int(self.table.item(row, 0).text())
        dlg = MachineDialog(machine_id)
        if dlg.exec_():
            self.load_data()

    def delete_machine(self):
        selected = self.table.selectedItems()
        if not selected:
            return
        row = selected[0].row()
        machine_id = int(self.table.item(row, 0).text())
        
        reply = QMessageBox.question(self, "Confirmar", "¿Eliminar máquina permanentemente?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            db = SessionLocal()
            m = db.query(Machine).filter(Machine.id == machine_id).first()
            if m:
                db.delete(m)
                db.commit()
            db.close()
            self.load_data()

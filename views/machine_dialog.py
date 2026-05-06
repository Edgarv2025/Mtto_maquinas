from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, QPushButton, QLabel, QMessageBox, QTabWidget, QWidget, QTableWidget, QTableWidgetItem, QHeaderView, QFileDialog, QScrollArea
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import Qt
from database.database import SessionLocal
from database.models import Machine, Activity, MaintenanceRecord, MachineImage
import shutil
import os

class MachineDialog(QDialog):
    def __init__(self, machine_id=None):
        super().__init__()
        self.machine_id = machine_id
        self.temp_images = [] # Rutas temporales de imagenes añadidas antes de guardar
        
        self.setWindowTitle("Hoja de Vida de Máquina" if machine_id else "Nueva Máquina")
        self.setMinimumSize(700, 500)
        self.setup_ui()
        if self.machine_id:
            self.load_machine_data()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # 1. Pestaña Datos Básicos
        self.tab_basic = QWidget()
        self.tabs.addTab(self.tab_basic, "Datos Básicos")
        form = QFormLayout()
        self.tab_basic.setLayout(form)

        self.input_internal_id = QLineEdit()
        self.input_desc = QLineEdit()
        self.input_ref = QLineEdit()
        self.input_brand = QLineEdit()
        self.input_location = QLineEdit()
        self.input_hours = QLineEdit()

        form.addRow("ID Interno:", self.input_internal_id)
        form.addRow("Descripción:", self.input_desc)
        form.addRow("Referencia:", self.input_ref)
        form.addRow("Marca:", self.input_brand)
        form.addRow("Ubicación:", self.input_location)
        form.addRow("Horas Acumuladas:", self.input_hours)

        btn_save = QPushButton("Guardar Datos")
        btn_save.clicked.connect(self.save_machine)
        form.addRow(btn_save)

        # 2. Pestaña Fotografías (Disponible al crear)
        self.tab_images = QWidget()
        self.tabs.addTab(self.tab_images, "Fotografías")
        img_main_layout = QVBoxLayout()
        self.tab_images.setLayout(img_main_layout)
        
        self.btn_add_image = QPushButton("Añadir Fotografía")
        self.btn_add_image.clicked.connect(self.add_image)
        img_main_layout.addWidget(self.btn_add_image)
        
        self.img_scroll = QScrollArea()
        self.img_scroll.setWidgetResizable(True)
        self.img_container = QWidget()
        self.img_layout = QHBoxLayout() 
        self.img_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.img_container.setLayout(self.img_layout)
        self.img_scroll.setWidget(self.img_container)
        img_main_layout.addWidget(self.img_scroll)

        # 3 y 4. Pestañas de Actividades e Historial (Solo si existe la máquina)
        if self.machine_id:
            self.tab_activities = QWidget()
            self.tabs.addTab(self.tab_activities, "Actividades Prev.")
            act_layout = QVBoxLayout()
            self.tab_activities.setLayout(act_layout)

            act_form_layout = QHBoxLayout()
            self.input_act_desc = QLineEdit()
            self.input_act_desc.setPlaceholderText("Descripción de la actividad")
            self.input_act_freq = QLineEdit()
            self.input_act_freq.setPlaceholderText("Frecuencia (ej: 500)")
            
            self.btn_add_act = QPushButton("Añadir")
            self.btn_add_act.clicked.connect(self.add_activity)
            
            self.btn_update_act = QPushButton("Actualizar")
            self.btn_update_act.clicked.connect(self.update_activity)
            self.btn_update_act.setEnabled(False)

            self.btn_del_act = QPushButton("Eliminar")
            self.btn_del_act.clicked.connect(self.delete_activity)
            self.btn_del_act.setEnabled(False)
            
            act_form_layout.addWidget(self.input_act_desc)
            act_form_layout.addWidget(self.input_act_freq)
            act_form_layout.addWidget(self.btn_add_act)
            act_form_layout.addWidget(self.btn_update_act)
            act_form_layout.addWidget(self.btn_del_act)
            act_layout.addLayout(act_form_layout)

            self.act_table = QTableWidget(0, 3)
            self.act_table.setColumnHidden(0, True) # Ocultar ID
            self.act_table.setHorizontalHeaderLabels(["ID", "Descripción de Actividad", "Frecuencia (Horas)"])
            self.act_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self.act_table.setSelectionBehavior(QTableWidget.SelectRows)
            self.act_table.setEditTriggers(QTableWidget.NoEditTriggers)
            self.act_table.itemSelectionChanged.connect(self.on_act_selected)
            act_layout.addWidget(self.act_table)

            self.tab_history = QWidget()
            self.tabs.addTab(self.tab_history, "Historial Mantenimiento")
            hist_layout = QVBoxLayout()
            self.tab_history.setLayout(hist_layout)

            self.hist_table = QTableWidget(0, 5)
            self.hist_table.setHorizontalHeaderLabels(["Fecha", "Orden No.", "Tipo", "Observaciones", "Técnico ID"])
            self.hist_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            hist_layout.addWidget(self.hist_table)

    def render_images(self, image_paths):
        # Limpiar layout
        for i in reversed(range(self.img_layout.count())): 
            widget_to_remove = self.img_layout.itemAt(i).widget()
            if widget_to_remove:
                widget_to_remove.setParent(None)
                
        for path in image_paths:
            lbl = QLabel()
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                lbl.setPixmap(pixmap)
                lbl.setStyleSheet("border: 2px solid #ccc; border-radius: 5px; margin: 5px;")
            else:
                lbl.setText("Imagen no encontrada")
            self.img_layout.addWidget(lbl)

    def load_machine_data(self):
        db = SessionLocal()
        machine = db.query(Machine).filter(Machine.id == self.machine_id).first()
        if machine:
            self.input_internal_id.setText(machine.internal_id)
            self.input_desc.setText(machine.description)
            self.input_ref.setText(machine.reference or "")
            self.input_brand.setText(machine.brand or "")
            self.input_location.setText(machine.location or "")
            self.input_hours.setText(str(machine.accumulated_hours))

            # Cargar actividades
            self.act_table.setRowCount(len(machine.activities))
            for row, act in enumerate(machine.activities):
                self.act_table.setItem(row, 0, QTableWidgetItem(str(act.id)))
                self.act_table.setItem(row, 1, QTableWidgetItem(act.description))
                self.act_table.setItem(row, 2, QTableWidgetItem(f"{act.frequency_hours}"))
            self.act_table.clearSelection()

            # Cargar historial
            self.hist_table.setRowCount(len(machine.maintenance_records))
            for row, rec in enumerate(machine.maintenance_records):
                self.hist_table.setItem(row, 0, QTableWidgetItem(rec.start_time.strftime("%Y-%m-%d")))
                self.hist_table.setItem(row, 1, QTableWidgetItem(rec.order_number or "N/A"))
                self.hist_table.setItem(row, 2, QTableWidgetItem(rec.type.value.upper()))
                self.hist_table.setItem(row, 3, QTableWidgetItem(rec.observations or ""))
                self.hist_table.setItem(row, 4, QTableWidgetItem(str(rec.user_id_created)))

            # Cargar imagenes desde DB + temporales
            all_images = [img.image_path for img in machine.images] + self.temp_images
            self.render_images(all_images)

        db.close()

    def add_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Seleccionar Imagen", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.temp_images.append(file_path)
            if self.machine_id:
                # Si ya existe, recargar para mostrarla junto con las de la DB
                self.load_machine_data()
            else:
                # Si es nueva, solo mostramos las temporales
                self.render_images(self.temp_images)

    def on_act_selected(self):
        selected = self.act_table.selectedItems()
        if selected:
            self.btn_update_act.setEnabled(True)
            self.btn_del_act.setEnabled(True)
            self.btn_add_act.setEnabled(False)
            row = selected[0].row()
            self.input_act_desc.setText(self.act_table.item(row, 1).text())
            self.input_act_freq.setText(self.act_table.item(row, 2).text())
        else:
            self.btn_update_act.setEnabled(False)
            self.btn_del_act.setEnabled(False)
            self.btn_add_act.setEnabled(True)
            self.input_act_desc.clear()
            self.input_act_freq.clear()

    def update_activity(self):
        selected = self.act_table.selectedItems()
        if not selected: return
        act_id = int(self.act_table.item(selected[0].row(), 0).text())
        
        desc = self.input_act_desc.text().strip()
        freq = self.input_act_freq.text().strip()
        if not desc or not freq:
            QMessageBox.warning(self, "Error", "Debe llenar descripción y frecuencia")
            return
        try:
            freq_val = float(freq)
        except:
            QMessageBox.warning(self, "Error", "La frecuencia debe ser un número")
            return
            
        db = SessionLocal()
        act = db.query(Activity).filter(Activity.id == act_id).first()
        if act:
            act.description = desc
            act.frequency_hours = freq_val
            db.commit()
        db.close()
        self.load_machine_data()

    def delete_activity(self):
        selected = self.act_table.selectedItems()
        if not selected: return
        act_id = int(self.act_table.item(selected[0].row(), 0).text())
        
        reply = QMessageBox.question(self, "Confirmar", "¿Eliminar actividad?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            db = SessionLocal()
            act = db.query(Activity).filter(Activity.id == act_id).first()
            if act:
                db.delete(act)
                db.commit()
            db.close()
            self.load_machine_data()

    def add_activity(self):
        desc = self.input_act_desc.text().strip()
        freq = self.input_act_freq.text().strip()
        if not desc or not freq:
            QMessageBox.warning(self, "Error", "Debe llenar descripción y frecuencia")
            return
        try:
            freq_val = float(freq)
        except:
            QMessageBox.warning(self, "Error", "La frecuencia debe ser un número")
            return
            
        db = SessionLocal()
        new_act = Activity(machine_id=self.machine_id, description=desc, frequency_hours=freq_val)
        db.add(new_act)
        db.commit()
        db.close()
        
        self.input_act_desc.clear()
        self.input_act_freq.clear()
        self.load_machine_data()

    def save_machine(self):
        db = SessionLocal()
        try:
            if self.machine_id:
                machine = db.query(Machine).filter(Machine.id == self.machine_id).first()
            else:
                machine = Machine()
                db.add(machine)

            machine.internal_id = self.input_internal_id.text()
            machine.description = self.input_desc.text()
            machine.reference = self.input_ref.text()
            machine.brand = self.input_brand.text()
            machine.location = self.input_location.text()
            try:
                machine.accumulated_hours = float(self.input_hours.text())
            except:
                machine.accumulated_hours = 0.0

            db.flush() # Obtener ID para la máquina nueva
            
            # Guardar imagenes temporales
            if self.temp_images:
                dest_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'images')
                os.makedirs(dest_dir, exist_ok=True)
                for tmp_path in self.temp_images:
                    filename = os.path.basename(tmp_path)
                    dest_path = os.path.join(dest_dir, f"m{machine.id}_{filename}")
                    shutil.copy(tmp_path, dest_path)
                    
                    new_img = MachineImage(machine_id=machine.id, image_path=dest_path)
                    db.add(new_img)
                
                self.temp_images = [] # Limpiar temporales
                
            db.commit()
            QMessageBox.information(self, "Éxito", "Máquina guardada correctamente")
            self.accept()
        except Exception as e:
            db.rollback()
            QMessageBox.critical(self, "Error", f"Error al guardar: {str(e)}")
        finally:
            db.close()

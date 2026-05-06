import os
from PyQt5.QtGui import QTextDocument
from PyQt5.QtPrintSupport import QPrinter
from PyQt5.QtCore import QSizeF
from database.database import SessionLocal
from database.models import Machine, Activity, MaintenanceRecord, MaintenanceActivityLog

def generate_preventative_format(machine_id, output_path, custom_hours=None, selected_activity_ids=None, order_id=None):
    db = SessionLocal()
    machine = db.query(Machine).filter(Machine.id == machine_id).first()
    
    if not machine:
        db.close()
        return False

    activities_html = ""
    acts = machine.activities
    if selected_activity_ids is not None:
        acts = [a for a in acts if a.id in selected_activity_ids]
        
    for act in acts:
        activities_html += f"<tr><td>{act.description}</td><td>{act.frequency_hours} h</td><td></td><td></td><td></td></tr>"

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    logo_path = os.path.join(base_dir, 'assets', 'images', 'logo.png')
    logo_html = ""
    if os.path.exists(logo_path):
        logo_url = f"file:///{logo_path.replace(os.sep, '/')}"
        logo_html = f'<div style="text-align: center; margin-bottom: 20px;"><img src="{logo_url}" width="200" /></div>'

    hours_display = custom_hours if custom_hours is not None else machine.accumulated_hours
    order_text = f"<h2 style='color: #2d89ef;'>Orden de Trabajo No. {order_id}</h2>" if order_id else ""

    html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; }}
            h1, h2 {{ text-align: center; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            th, td {{ border: 1px solid black; padding: 8px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        {logo_html}
        <h1>FORMATO DE MANTENIMIENTO PREVENTIVO</h1>
        {order_text}
        <h2>Máquina: {machine.internal_id} - {machine.description}</h2>
        <p><strong>Referencia:</strong> {machine.reference} &nbsp;&nbsp;&nbsp; <strong>Marca:</strong> {machine.brand}</p>
        <p><strong>Ubicación:</strong> {machine.location} &nbsp;&nbsp;&nbsp; <strong>Horas Actuales:</strong> {hours_display}</p>
        
        <table>
            <tr>
                <th>Actividad a Realizar</th>
                <th>Frecuencia (Horas)</th>
                <th>Realizado (Sí/No)</th>
                <th>Técnico Responsable</th>
                <th>Observaciones</th>
            </tr>
            {activities_html}
        </table>
        
        <br><br>
        <p><strong>Firma del Técnico:</strong> ___________________________</p>
        <p><strong>Firma del Supervisor:</strong> ___________________________</p>
        <p><strong>Fecha de Ejecución:</strong> ___________________________</p>
    </body>
    </html>
    """
    db.close()

    doc = QTextDocument()
    doc.setHtml(html)
    printer = QPrinter()
    printer.setOutputFormat(QPrinter.PdfFormat)
    printer.setOutputFileName(output_path)
    # A4 size
    printer.setPaperSize(QPrinter.A4)
    doc.print_(printer)
    return True

def generate_hours_report(output_path):
    db = SessionLocal()
    machines = db.query(Machine).all()
    
    html_content = ""
    for m in machines:
        records = db.query(MaintenanceRecord).filter(MaintenanceRecord.machine_id == m.id).order_by(MaintenanceRecord.start_time.desc()).all()
        total_mins = sum(log.time_taken_minutes or 0 for r in records for log in r.activities_done)
        
        executed_html = ""
        for r in records:
            r_mins = sum(log.time_taken_minutes or 0 for log in r.activities_done)
            cumplio = "Sí" if r.type.value == "preventivo" else "N/A"
            order = r.order_number if r.order_number else "-"
            executed_html += f"<tr><td>{r.start_time.strftime('%Y-%m-%d')}</td><td>{order}</td><td>{r.type.value.upper()}</td><td>{r_mins/60.0:.2f} h</td><td>{cumplio}</td></tr>"
            
        pending_html = ""
        for act in m.activities:
            count_done = sum(1 for r in m.maintenance_records for log in r.activities_done if log.description == act.description)
            next_due = (count_done + 1) * act.frequency_hours
            hours_left = next_due - m.accumulated_hours
            if hours_left <= 150:
                color = "red" if hours_left <= 50 else "#e65100"
                pending_html += f"<tr><td>{act.description}</td><td>{act.frequency_hours} h</td><td style='color:{color}; font-weight:bold;'>Faltan {hours_left} h</td></tr>"
        
        html_content += f"""
        <div style="page-break-inside: avoid;">
            <hr>
            <h3>Máquina: {m.internal_id} - {m.description}</h3>
            <p><strong>Horas Actuales de Uso:</strong> {m.accumulated_hours} h &nbsp;&nbsp;&nbsp; <strong>Tiempo Total Invertido:</strong> {total_mins/60.0:.2f} h</p>
            
            <h4>Mantenimientos Ejecutados</h4>
            <table>
                <tr><th>Fecha</th><th>Orden No.</th><th>Tipo</th><th>Tiempo Invertido</th><th>Cumplió Cronograma</th></tr>
                {executed_html if executed_html else "<tr><td colspan='5'>No hay mantenimientos registrados</td></tr>"}
            </table>
            
            <h4>Mantenimientos Pendientes (Próximos a Vencer)</h4>
            <table>
                <tr><th>Actividad</th><th>Frecuencia</th><th>Estado</th></tr>
                {pending_html if pending_html else "<tr><td colspan='3'>No hay mantenimientos próximos en alerta</td></tr>"}
            </table>
            <br>
        </div>
        """

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    logo_path = os.path.join(base_dir, 'assets', 'images', 'logo.png')
    logo_html = ""
    if os.path.exists(logo_path):
        logo_url = f"file:///{logo_path.replace(os.sep, '/')}"
        logo_html = f'<div style="text-align: center; margin-bottom: 20px;"><img src="{logo_url}" width="200" /></div>'

    html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; font-size: 12px; }}
            h1 {{ text-align: center; font-size: 18px; }}
            h3 {{ color: #2d89ef; font-size: 16px; margin-bottom: 5px; }}
            h4 {{ margin-bottom: 5px; font-size: 14px; color: #333; }}
            table {{ width: 100%; border-collapse: collapse; margin-bottom: 15px; font-size: 11px; }}
            th, td {{ border: 1px solid #ddd; padding: 6px; text-align: left; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        {logo_html}
        <h1>INFORME GENERAL DEL ESTADO DE MÁQUINAS</h1>
        <p style="text-align: right;">Fecha de Emisión: {os.popen("date /t").read().strip() if os.name == "nt" else ""}</p>
        {html_content}
    </body>
    </html>
    """
    db.close()

    doc = QTextDocument()
    doc.setHtml(html)
    printer = QPrinter()
    printer.setOutputFormat(QPrinter.PdfFormat)
    printer.setOutputFileName(output_path)
    printer.setPaperSize(QPrinter.A4)
    doc.print_(printer)
    return True

def generate_machine_history_report(machine_id, output_path):
    db = SessionLocal()
    m = db.query(Machine).filter(Machine.id == machine_id).first()
    if not m:
        db.close()
        return False
        
    records = db.query(MaintenanceRecord).filter(MaintenanceRecord.machine_id == m.id).order_by(MaintenanceRecord.start_time.desc()).all()
    
    rows_html = ""
    for r in records:
        acts = "<br>".join([f"- {log.description} ({log.time_taken_minutes or 0}m)" for log in r.activities_done])
        obs = r.observations or "Ninguna"
        order = r.order_number or "N/A"
        rows_html += f"""
        <tr>
            <td>{r.start_time.strftime('%Y-%m-%d')}</td>
            <td>{order}</td>
            <td>{r.type.value.upper()}</td>
            <td>{acts if acts else 'Ninguna'}</td>
            <td>{obs}</td>
            <td>{r.user_creator.username if r.user_creator else 'Sistema'}</td>
        </tr>
        """

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    logo_path = os.path.join(base_dir, 'assets', 'images', 'logo.png')
    logo_html = ""
    if os.path.exists(logo_path):
        logo_url = f"file:///{logo_path.replace(os.sep, '/')}"
        logo_html = f'<div style="text-align: center; margin-bottom: 20px;"><img src="{logo_url}" width="200" /></div>'

    html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; font-size: 12px; }}
            h1, h2 {{ text-align: center; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; font-size: 11px; }}
            th, td {{ border: 1px solid black; padding: 6px; text-align: left; vertical-align: top; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        {logo_html}
        <h1>HISTORIAL COMPLETO DE MANTENIMIENTO</h1>
        <h2>Máquina: {m.internal_id} - {m.description}</h2>
        <p><strong>Ubicación:</strong> {m.location} &nbsp;&nbsp;&nbsp; <strong>Horas Actuales:</strong> {m.accumulated_hours}</p>
        
        <table>
            <tr>
                <th width="10%">Fecha</th>
                <th width="10%">Orden No.</th>
                <th width="10%">Tipo</th>
                <th width="30%">Actividades (Minutos)</th>
                <th width="30%">Observaciones</th>
                <th width="10%">Registró</th>
            </tr>
            {rows_html if rows_html else "<tr><td colspan='6' style='text-align:center;'>No hay historial registrado</td></tr>"}
        </table>
    </body>
    </html>
    """
    db.close()

    doc = QTextDocument()
    doc.setHtml(html)
    printer = QPrinter()
    printer.setOutputFormat(QPrinter.PdfFormat)
    printer.setOutputFileName(output_path)
    printer.setPaperSize(QPrinter.A4)
    doc.print_(printer)
    return True

def generate_corrective_report(output_path):
    db = SessionLocal()
    records = db.query(MaintenanceRecord).filter(MaintenanceRecord.type == MaintenanceType.CORRECTIVO).order_by(MaintenanceRecord.start_time.desc()).all()
    
    rows_html = ""
    for r in records:
        m = r.machine
        acts = "<br>".join([f"- {log.description} ({log.time_taken_minutes or 0}m)" for log in r.activities_done])
        total_mins = sum(log.time_taken_minutes or 0 for log in r.activities_done)
        obs = r.observations or "Ninguna"
        order = r.order_number or "N/A"
        
        rows_html += f"""
        <tr>
            <td>{r.start_time.strftime('%Y-%m-%d %H:%M')}</td>
            <td>{order}</td>
            <td>{m.internal_id}</td>
            <td>{acts if acts else 'Ninguna'}</td>
            <td>{obs}</td>
            <td>{total_mins / 60.0:.2f} h</td>
            <td>{r.user_creator.username if r.user_creator else 'Sistema'}</td>
        </tr>
        """

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    logo_path = os.path.join(base_dir, 'assets', 'images', 'logo.png')
    logo_html = ""
    if os.path.exists(logo_path):
        logo_url = f"file:///{logo_path.replace(os.sep, '/')}"
        logo_html = f'<div style="text-align: center; margin-bottom: 20px;"><img src="{logo_url}" width="200" /></div>'

    html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; font-size: 12px; }}
            h1 {{ text-align: center; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; font-size: 11px; }}
            th, td {{ border: 1px solid black; padding: 6px; text-align: left; vertical-align: top; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        {logo_html}
        <h1>INFORME DE MANTENIMIENTOS CORRECTIVOS</h1>
        
        <table>
            <tr>
                <th width="10%">Fecha</th>
                <th width="10%">Orden No.</th>
                <th width="10%">Máquina</th>
                <th width="25%">Actividad / Daño</th>
                <th width="25%">Observaciones</th>
                <th width="10%">Tiempo Inv.</th>
                <th width="10%">Registró</th>
            </tr>
            {rows_html if rows_html else "<tr><td colspan='7' style='text-align:center;'>No hay correctivos registrados</td></tr>"}
        </table>
    </body>
    </html>
    """
    db.close()

    doc = QTextDocument()
    doc.setHtml(html)
    printer = QPrinter()
    printer.setOutputFormat(QPrinter.PdfFormat)
    printer.setOutputFileName(output_path)
    printer.setPaperSize(QPrinter.A4)
    doc.print_(printer)
    return True

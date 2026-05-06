from database.database import SessionLocal, init_db
from database.models import Machine, Activity, MaintenanceRecord, MaintenanceType, RoleEnum, User
from controllers.auth import hash_password
from datetime import datetime, timedelta

def seed_database():
    init_db()
    db = SessionLocal()

    # Verificar si ya hay máquinas para no duplicar
    if db.query(Machine).first():
        print("La base de datos ya contiene datos.")
        db.close()
        return

    # Crear usuarios de prueba si no existen (además de admin)
    if not db.query(User).filter(User.username == "jefe").first():
        jefe = User(username="jefe", password_hash=hash_password("123"), role=RoleEnum.JEFE)
        db.add(jefe)
    if not db.query(User).filter(User.username == "operario").first():
        operario = User(username="operario", password_hash=hash_password("123"), role=RoleEnum.OPERARIO)
        db.add(operario)

    # Crear máquinas de ejemplo
    maquina1 = Machine(
        internal_id="MQ-001",
        description="Torno CNC XYZ",
        reference="CNC-2000",
        brand="Haas",
        location="Sección Mecanizado",
        accumulated_hours=1250.5
    )
    maquina2 = Machine(
        internal_id="MQ-002",
        description="Prensa Hidráulica 50T",
        reference="PH-50",
        brand="Bosh",
        location="Sección Ensamblaje",
        accumulated_hours=340.0
    )
    
    db.add(maquina1)
    db.add(maquina2)
    db.commit()

    # Actividades Preventivas
    act1 = Activity(machine_id=maquina1.id, description="Cambio de aceite hidráulico", frequency_hours=500.0)
    act2 = Activity(machine_id=maquina1.id, description="Revisión de correas y poleas", frequency_hours=250.0)
    act3 = Activity(machine_id=maquina2.id, description="Calibración de presión", frequency_hours=100.0)
    
    db.add_all([act1, act2, act3])
    db.commit()

    # Registro de mantenimiento pasado (Ejemplo)
    record1 = MaintenanceRecord(
        machine_id=maquina1.id,
        type=MaintenanceType.PREVENTIVO,
        user_id_created=1, # asumiendo que admin es id 1
        start_time=datetime.utcnow() - timedelta(days=5),
        end_time=datetime.utcnow() - timedelta(days=4, hours=22),
        observations="Se realizó cambio de aceite sin novedades."
    )
    db.add(record1)
    db.commit()

    print("Datos de ejemplo insertados exitosamente.")
    db.close()

if __name__ == "__main__":
    seed_database()

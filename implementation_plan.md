# Plan de Implementación: Software de Mantenimiento de Maquinaria Industrial

Este documento describe la arquitectura y los pasos para construir el sistema de escritorio para gestión de mantenimiento industrial, cumpliendo con los requisitos solicitados.

## User Review Required

> [!IMPORTANT]  
> **Aprobación del Framework y Base de Datos:**
> Propongo utilizar **PyQt6** como framework para la interfaz gráfica por su gran soporte para tablas complejas, diseño moderno (mediante QSS o temas) y **excelente capacidad para generar PDFs e imprimir documentos** (requisito crítico para los formatos de mantenimiento). 
> Para la base de datos local, utilizaremos **SQLite** junto con **SQLAlchemy** (ORM) para manejar las relaciones fácilmente.
>
> ¿Estás de acuerdo con el uso de PyQt6 y SQLite?

## Open Questions

> [!NOTE]
> 1. ¿Deseas que el sistema calcule las horas de uso de la máquina de forma automática basándose en un registro diario de encendido/apagado, o el operario ingresará las horas acumuladas manualmente?
> 2. ¿El sistema se ejecutará en una sola computadora o se planea colocar la base de datos en una carpeta compartida en red local para que varios equipos accedan simultáneamente?

## Proposed Changes

### Arquitectura y Estructura del Proyecto

Se creará la siguiente estructura en la carpeta `c:\Users\lmoreno\Documents\Mtto_maquinas`:

```text
Mtto_maquinas/
├── main.py                 # Punto de entrada de la aplicación
├── requirements.txt        # Dependencias del proyecto
├── database/
│   ├── database.py         # Conexión a SQLite y sesión de SQLAlchemy
│   └── models.py           # Definición de tablas (Usuarios, Máquinas, etc.)
├── controllers/            # Lógica de negocio
│   ├── auth.py             # Autenticación y roles
│   ├── machines.py         # Gestión de máquinas e imágenes
│   └── maintenance.py      # Cronogramas y ejecución de mantenimientos
├── views/                  # Interfaz Gráfica (PyQt6)
│   ├── login_view.py       # Pantalla de acceso
│   ├── main_window.py      # Contenedor principal con navegación
│   ├── machines_view.py    # CRUD y Hoja de Vida de máquinas
│   └── maintenance_view.py # Preventivo, correctivo y reportes
├── utils/
│   ├── pdf_generator.py    # Lógica para imprimir formatos y reportes
│   └── theme.py            # Estilos modernos e intuitivos (Dark Mode/Glassmorphism)
└── assets/                 # Imágenes de máquinas y logos
```

### Modelos de Base de Datos (SQLite)

- **User**: `id`, `username`, `password_hash`, `role` (Admin, Jefe, Operario)
- **Machine**: `id`, `description`, `reference`, `brand`, `location`, `accumulated_hours`
- **MachineImage**: `id`, `machine_id`, `image_path` (Máx 10 por máquina)
- **Activity**: `id`, `machine_id`, `description`, `frequency_hours`
- **MaintenanceRecord**: `id`, `type` (Preventivo/Correctivo), `machine_id`, `user_id_created`, `start_time`, `end_time`, `observations`
- **MaintenanceActivityLog**: `id`, `record_id`, `activity_id`, `user_id_executed`, `time_taken`
- **MaintenanceMaterial**: `id`, `record_id`, `description`, `quantity`

### Flujo de la Interfaz

1. **Login:** Validación de credenciales.
2. **Dashboard:** 
   - *Admin/Jefe:* Resumen de máquinas, mantenimientos pendientes (alertas), y generación de reportes.
   - *Operario:* Vista simplificada de sus tareas asignadas o cronograma del día.
3. **Módulo Máquinas:** Registro de equipos con carrusel de hasta 10 imágenes. Vista detallada de "Hoja de Vida".
4. **Módulo Mantenimiento:** 
   - *Preventivo:* Lista de actividades y cálculo del próximo mantenimiento.
   - *Correctivo:* Formulario de registro rápido de daños, repuestos y tiempos.
6. **Módulo Reportes:** Visualización y exportación a PDF de estadísticas y formatos en blanco.

### Mejoras Adicionales Implementadas (05-05-2026)

1. **Tema Claro y Diseño Mejorado**: Se migró a un tema claro moderno ("light" mode) con acentos azules usando `pyqtdarktheme` para facilitar la lectura en entornos industriales. Se ajustaron los colores de alertas dinámicas en las tablas.
2. **Dashboard Funcional e Interactivo**: Se desarrolló una vista principal (`DashboardView`) con tarjetas indicadoras (KPIs) que ahora son **clickeables**, redirigiendo al usuario a los módulos correspondientes (Máquinas, Cronograma, o Reportes).
3. **Gestor Visual de Imágenes y Branding**: 
   - Galería visual interactiva (`QScrollArea` con miniaturas `QPixmap`) en la Hoja de Vida.
   - Inclusión de logotipo global (`assets/images/logo.png`) en el Login y Menú Lateral para reforzar identidad corporativa.
4. **Flujo de Mantenimiento Integral**:
   - **Gestión de Actividades**: CRUD completo de los cronogramas recomendados en horas.
   - **Órdenes de Trabajo Personalizadas**: Diálogo interactivo al imprimir formatos que permite modificar horas y seleccionar/deseleccionar actividades específicas.
   - **Consecutivos Automáticos**: Generación automática de "Orden de Servicio No. X" al imprimir formatos, guardándose en base de datos (`ServiceOrder`) para mantener la trazabilidad.
   - **Ejecución Asistida**: El botón de "Ejecutar" en el cronograma pre-selecciona automáticamente la máquina y actividad correspondiente en el formulario. Adicionalmente permite capturar el número de orden ejecutado (`order_number`).
5. **Auditoría y Reportes Avanzados**:
   - **Carpetas Ordenadas**: Autogeneración de directorios `Documentos/Formatos_Preventivos` y `Documentos/Informes_Historial` para guardar los PDFs de forma categorizada.
   - **Informe General Exhaustivo**: El informe ahora consolida por máquina los mantenimientos ejecutados (tiempos, órdenes, si cumplió cronograma) y las alertas de mantenimientos pendientes.
   - **Historial Completo**: Nuevo reporte PDF que funciona como hoja de vida impresa, listando observaciones, actividades punto por punto, minutos invertidos y técnico responsable.

### Credenciales por Defecto (Sistema)

Al inicializar la base de datos por primera vez, el sistema crea un usuario administrador por defecto:
- **Usuario:** `admin`
- **Contraseña:** `admin123`
- **Rol:** Admin

## Verification Plan & Despliegue

### Instrucciones de Despliegue Local (Pruebas)

Para ejecutar el proyecto en tu entorno local:

1. Asegúrate de estar en la carpeta raíz del proyecto: `c:\Users\lmoreno\Documents\Mtto_maquinas`
2. Instala las dependencias si no lo has hecho (ej: `pip install pyqt5 PyQtDarkTheme sqlalchemy`)
3. Asegúrate de tener una imagen llamada `logo.png` en `assets/images/` para visualizar la marca completa.
4. Ejecuta el punto de entrada principal:
   ```bash
   python main.py
   ```
5. La base de datos local `mtto_maquinas.db` se creará o actualizará automáticamente en la raíz.

### Automated Tests
- Validar la inicialización y creación del archivo `database.db`.
- Validar el correcto hasheo de contraseñas de usuarios.

### Manual Verification
- Iniciar sesión con diferentes roles y confirmar que las vistas cambien.
- Crear una máquina con imágenes y actividades.
- Registrar un mantenimiento preventivo y verificar que se actualicen las horas acumuladas y el próximo aviso de la máquina.
- Generar un reporte en PDF y confirmar que el diseño sea adecuado para impresión.

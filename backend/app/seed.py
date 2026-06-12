from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from app.models.user import User
from app.models.project import Project
from app.models.task import Task, Comment
from app.models.machine import Machine, MachinePart
from app.models.course import Course, CourseContent
from app.models.exam import Exam, ExamQuestion
from app.models.maintenance import Maintenance
from app.services.auth_service import hash_password


def seed_database(db: Session):
    """Create initial demo data if it doesn't exist."""
    
    # Check if admin already exists
    existing_admin = db.query(User).filter(User.email == "admin@kanbanmql.com").first()
    if existing_admin:
        return  # Already seeded
    
    # ── USERS ──
    demo_users = [
        {"email": "admin@kanbanmql.com", "full_name": "Administrador Sistema", "password": "admin123", "role": "admin"},
        {"email": "direccion@kanbanmql.com", "full_name": "María García López", "password": "direccion123", "role": "direccion"},
        {"email": "tecnico@kanbanmql.com", "full_name": "Carlos Rodríguez Martín", "password": "tecnico123", "role": "tecnico"},
        {"email": "tecnico2@kanbanmql.com", "full_name": "Ana Fernández Ruiz", "password": "tecnico123", "role": "tecnico"},
        {"email": "cliente@kanbanmql.com", "full_name": "Industrias Martínez S.L.", "password": "cliente123", "role": "cliente"},
        {"email": "operario@kanbanmql.com", "full_name": "Pedro Sánchez Gómez", "password": "operario123", "role": "operario"},
        {"email": "operario2@kanbanmql.com", "full_name": "Laura Díaz Torres", "password": "operario123", "role": "operario"},
    ]
    
    users = {}
    for user_data in demo_users:
        user = User(
            email=user_data["email"],
            full_name=user_data["full_name"],
            hashed_password=hash_password(user_data["password"]),
            role=user_data["role"],
        )
        db.add(user)
        db.flush()
        users[user_data["role"] + ("2" if user_data["role"] + "2" in user_data["email"] else "")] = user

    admin = users["admin"]
    tecnico = users["tecnico"]
    tecnico2 = users["tecnico2"]
    cliente = users["cliente"]
    operario = users["operario"]

    # ── MACHINES ──
    machine1 = Machine(
        name="Centro de Mecanizado CNC-500",
        model="CNC-500X",
        serial_number="SN-2024-001",
        manufacturer="MQL Industrial",
        description="Centro de mecanizado de 5 ejes con control numérico para piezas de alta precisión. Incluye cambiador automático de herramientas de 30 posiciones.",
    )
    machine2 = Machine(
        name="Torno CNC TC-200",
        model="TC-200",
        serial_number="SN-2024-002",
        manufacturer="MQL Industrial",
        description="Torno de control numérico para piezas cilíndricas de hasta 200mm de diámetro. Alta velocidad de corte y precisión micrométrica.",
    )
    db.add_all([machine1, machine2])
    db.flush()

    # Machine parts
    parts_data = [
        (machine1.id, "Husillo Principal", "Husillo de alta velocidad 12.000 RPM. Requiere lubricación cada 500h de funcionamiento."),
        (machine1.id, "Cambiador de Herramientas", "Sistema ATC de 30 posiciones con cambio en 1.5s. Verificar sensores semanalmente."),
        (machine1.id, "Mesa de Trabajo", "Mesa de 500x400mm con ranuras en T. Capacidad de carga 300kg."),
        (machine1.id, "Sistema de Refrigeración", "Circuito de refrigerante con depósito de 120L. Cambiar filtros mensualmente."),
        (machine1.id, "Panel de Control", "Panel CNC Siemens Sinumerik 840D. Incluye pantalla táctil 15 pulgadas."),
        (machine2.id, "Cabezal", "Cabezal con motor de 15kW. Rango de velocidades 50-4500 RPM."),
        (machine2.id, "Contrapunto", "Contrapunto con desplazamiento automático de 100mm."),
        (machine2.id, "Torreta de Herramientas", "Torreta de 12 posiciones con cambio rápido."),
    ]
    parts = []
    for mid, name, desc in parts_data:
        part = MachinePart(machine_id=mid, name=name, description=desc)
        db.add(part)
        parts.append(part)
    db.flush()

    # ── PROJECTS ──
    now = datetime.now(timezone.utc)

    project1 = Project(
        name="Instalación Línea CNC Nave 3",
        description="Instalación completa del centro de mecanizado CNC-500 en la nave 3 de Industrias Martínez. Incluye cimentación, anclaje, conexiones eléctricas y neumáticas, puesta en marcha y formación del personal.",
        client_id=cliente.id,
        location="Nave 3 - Pol. Ind. Norte, Madrid",
        machine_type="CNC 5 ejes",
        status="activo",
    )
    project2 = Project(
        name="Mantenimiento Preventivo Línea 1",
        description="Revisión completa y mantenimiento preventivo programado del torno TC-200 de la línea de producción 1.",
        client_id=cliente.id,
        location="Línea 1 - Planta Barcelona",
        machine_type="Torno CNC",
        status="activo",
    )
    db.add_all([project1, project2])
    db.flush()

    # Assign technicians
    project1.technicians.extend([tecnico, tecnico2])
    project2.technicians.append(tecnico)

    # ── TASKS ──
    tasks_data = [
        # Project 1 tasks
        (project1.id, "Verificar cimentación y suelo", "Comprobar que la superficie cumple con las especificaciones de carga y nivelación.", "completado", "alta", 0),
        (project1.id, "Instalar bancada y anclajes", "Colocar la bancada de la máquina y realizar los anclajes químicos según plano.", "completado", "urgente", 1),
        (project1.id, "Conexiones eléctricas trifásicas", "Instalación del cuadro eléctrico y tendido de manguera trifásica 380V/50A.", "instalacion", "alta", 0),
        (project1.id, "Conexión neumática", "Instalación de tubería de aire comprimido 6 bar con filtro regulador.", "instalacion", "media", 1),
        (project1.id, "Montaje del cambiador de herramientas", "Instalar y calibrar el ATC de 30 posiciones.", "preparacion", "alta", 0),
        (project1.id, "Instalación del sistema de refrigeración", "Montar circuito de refrigerante, depósito y conectar bombas.", "preparacion", "media", 1),
        (project1.id, "Calibración de ejes", "Calibración de los 5 ejes con interferómetro láser.", "pendiente", "urgente", 0),
        (project1.id, "Pruebas de mecanizado", "Realizar piezas de prueba según protocolo de aceptación.", "pendiente", "alta", 1),
        (project1.id, "Formación de operarios", "Curso de 40h para 2 operarios en manejo del CNC-500.", "pendiente", "media", 2),
        (project1.id, "Documentación y entrega", "Preparar dossier técnico, acta de recepción y garantía.", "pendiente", "baja", 3),
        # Project 2 tasks
        (project2.id, "Inspección visual general", "Revisión visual del estado general de la máquina, husillos, guías y protecciones.", "completado", "media", 0),
        (project2.id, "Cambio de aceite del cabezal", "Drenaje y sustitución del aceite del cabezal. Usar aceite ISO VG 68.", "pruebas", "alta", 0),
        (project2.id, "Verificar holguras de guías", "Medir holguras en guías lineales con comparador. Tolerancia: 0.01mm.", "instalacion", "alta", 0),
        (project2.id, "Sustitución de correas", "Cambiar correas de transmisión del cabezal principal.", "pendiente", "media", 0),
        (project2.id, "Test de posicionamiento", "Verificar precisión de posicionamiento de la torreta.", "pendiente", "alta", 1),
    ]

    task_objects = []
    for pid, title, desc, column, priority, pos in tasks_data:
        t = Task(title=title, description=desc, project_id=pid, column=column, priority=priority, position=pos)
        db.add(t)
        task_objects.append(t)
    db.flush()

    # Assign technicians to some tasks
    task_objects[2].technicians.append(tecnico)   # Conexiones eléctricas
    task_objects[3].technicians.append(tecnico2)  # Conexión neumática
    task_objects[4].technicians.extend([tecnico, tecnico2])  # Cambiador herramientas

    # ── COMMENTS ──
    comments_data = [
        (task_objects[0].id, tecnico.id, "Cimentación revisada. Suelo nivelado con tolerancia de 0.05mm/m. Apto para instalación."),
        (task_objects[1].id, tecnico.id, "Bancada instalada. 8 anclajes químicos M16 realizados. Curado completo en 24h."),
        (task_objects[1].id, tecnico2.id, "Verificado par de apriete de todos los anclajes. Correcto."),
        (task_objects[2].id, tecnico.id, "Cuadro eléctrico montado. Pendiente la acometida de la compañía."),
        (task_objects[11].id, tecnico.id, "Aceite drenado, 4.5L. Se aprecia ligera presencia de partículas metálicas. Analizar."),
    ]
    for tid, uid, content in comments_data:
        db.add(Comment(task_id=tid, user_id=uid, content=content))

    # ── COURSES ──
    course1 = Course(
        title="Seguridad en Máquinas CNC",
        description="Curso obligatorio de seguridad para operarios de centros de mecanizado CNC. Cubre EPIs, protocolos de emergencia, riesgos mecánicos y eléctricos.",
        course_type="formacion",
        machine_id=machine1.id,
    )
    course2 = Course(
        title="Operación del Centro CNC-500",
        description="Curso completo de operación del centro de mecanizado CNC-500X. Desde el encendido hasta la programación de piezas complejas.",
        course_type="formacion",
        machine_id=machine1.id,
    )
    course3 = Course(
        title="Guía del Husillo Principal",
        description="Documentación informativa sobre el husillo principal del CNC-500. Especificaciones técnicas, mantenimiento y resolución de problemas.",
        course_type="informativo",
        machine_id=machine1.id,
        machine_part_id=parts[0].id,
    )
    db.add_all([course1, course2, course3])
    db.flush()

    # Course contents
    contents_data = [
        (course1.id, "Equipos de Protección Individual", "Los EPIs obligatorios para trabajar con máquinas CNC son:\n\n• Gafas de protección anti-impacto EN 166\n• Calzado de seguridad con puntera de acero\n• Guantes de protección mecánica (NO usar cerca de piezas en rotación)\n• Protección auditiva si el nivel supera 85dB\n• Ropa de trabajo ajustada sin elementos colgantes", 0),
        (course1.id, "Riesgos Mecánicos", "Los principales riesgos mecánicos en un centro CNC son:\n\n1. Atrapamiento por piezas en rotación\n2. Proyección de virutas a alta velocidad\n3. Cortes por herramientas y aristas vivas\n4. Aplastamiento durante carga/descarga de piezas\n\nSiempre verificar que las protecciones están cerradas antes de iniciar ciclo.", 1),
        (course1.id, "Protocolo de Emergencia", "En caso de emergencia:\n\n1. Pulsar la SETA DE EMERGENCIA (roja)\n2. No intentar frenar piezas en rotación\n3. Avisar al responsable de taller\n4. Si hay herido: no mover, llamar al 112\n5. Conocer la ubicación del extintor más cercano\n\nRevisar el plan de evacuación de la nave trimestralmente.", 2),
        (course2.id, "Encendido y Referenciado", "Procedimiento de encendido:\n\n1. Verificar que no hay obstáculos en la zona de trabajo\n2. Conectar el interruptor general\n3. Esperar el arranque del sistema de control (aprox. 30s)\n4. Realizar el referenciado de los 5 ejes: Menú → Máquina → Referenciar\n5. Verificar presiones: neumática >5 bar, hidráulica según manómetro", 0),
        (course2.id, "Carga de Herramientas", "Para cargar herramientas en el cambiador ATC:\n\n1. Seleccionar modo MDI\n2. Abrir puerta del ATC\n3. Insertar herramienta en la posición correspondiente\n4. Registrar en la tabla de herramientas: longitud, diámetro, tipo\n5. Cerrar puerta ATC\n6. Verificar con un cambio de herramienta en vacío", 1),
        (course2.id, "Programación Básica", "El CNC-500 utiliza código ISO (G-code):\n\n• G00 - Movimiento rápido\n• G01 - Interpolación lineal\n• G02/G03 - Interpolación circular\n• G28 - Retorno a referencia\n• M03/M04 - Husillo CW/CCW\n• M06 - Cambio de herramienta\n• M08/M09 - Refrigerante ON/OFF\n\nSiempre simular el programa antes de ejecutar en pieza real.", 2),
        (course3.id, "Especificaciones Técnicas", "Husillo principal CNC-500:\n\n• Velocidad máxima: 12.000 RPM\n• Potencia: 22kW continuo / 30kW pico\n• Par máximo: 140 Nm\n• Cono: ISO 40 (BT40)\n• Sistema de sujeción: tirante neumático\n• Lubricación: aceite-aire\n• Rodamientos: cerámicos P4", 0),
        (course3.id, "Mantenimiento del Husillo", "Intervalos de mantenimiento:\n\n• Cada 500h: verificar presión del aire de lubricación\n• Cada 1000h: cambio de filtro del sistema aceite-aire\n• Cada 2000h: inspección de vibraciones con acelerómetro\n• Cada 5000h: revisión completa por servicio técnico\n\nTemperatura de alarma: >65°C en carcasa", 1),
    ]
    for cid, title, text, pos in contents_data:
        db.add(CourseContent(course_id=cid, title=title, content_text=text, position=pos))

    # ── EXAMS ──
    exam1 = Exam(title="Examen de Seguridad CNC", course_id=course1.id, passing_score=70)
    exam2 = Exam(title="Examen de Operación CNC-500", course_id=course2.id, passing_score=80)
    db.add_all([exam1, exam2])
    db.flush()

    # Exam questions
    questions_data = [
        (exam1.id, "¿Cuál de los siguientes EPIs NO se debe usar cerca de piezas en rotación?", "Gafas de protección", "Guantes de protección mecánica", "Calzado de seguridad", "Protección auditiva", "b", 0),
        (exam1.id, "¿Qué es lo primero que debes hacer en caso de emergencia?", "Llamar al 112", "Avisar al responsable", "Pulsar la seta de emergencia", "Intentar frenar la máquina", "c", 1),
        (exam1.id, "¿A partir de qué nivel de ruido es obligatoria la protección auditiva?", "70 dB", "75 dB", "80 dB", "85 dB", "d", 2),
        (exam1.id, "¿Qué tipo de ropa se debe usar al trabajar con CNC?", "Ropa holgada para comodidad", "Ropa ajustada sin elementos colgantes", "Cualquier ropa con chaleco reflectante", "No hay requisitos específicos", "b", 3),
        (exam1.id, "¿Con qué frecuencia se debe revisar el plan de evacuación?", "Anualmente", "Semestralmente", "Trimestralmente", "Mensualmente", "c", 4),
        (exam2.id, "¿Cuál es el primer paso al encender el CNC-500?", "Referenciar los ejes", "Verificar que no hay obstáculos", "Conectar el refrigerante", "Cargar el programa", "b", 0),
        (exam2.id, "¿Qué código G se utiliza para movimiento rápido?", "G01", "G00", "G02", "G28", "b", 1),
        (exam2.id, "¿Cuántas posiciones tiene el cambiador ATC?", "20", "25", "30", "40", "c", 2),
        (exam2.id, "¿Qué presión neumática mínima se requiere?", "3 bar", "4 bar", "5 bar", "6 bar", "c", 3),
        (exam2.id, "¿Qué código M activa el refrigerante?", "M03", "M06", "M08", "M30", "c", 4),
    ]
    for eid, q, a, b, c, d, correct, pos in questions_data:
        db.add(ExamQuestion(exam_id=eid, question_text=q, option_a=a, option_b=b, option_c=c, option_d=d, correct_option=correct, position=pos))

    # ── MAINTENANCES ──
    maint_data = [
        (machine1.id, "Cambio de aceite del husillo", "Cambiar aceite del sistema de lubricación aceite-aire del husillo principal. Usar aceite ISO VG 32.", "mensual"),
        (machine1.id, "Limpieza de filtros de refrigerante", "Limpiar o sustituir los filtros del circuito de refrigeración. Verificar nivel del depósito.", "semanal"),
        (machine1.id, "Verificación de presiones", "Comprobar presión neumática (>5 bar), hidráulica y del sistema de sujeción de herramientas.", "diario"),
        (machine1.id, "Calibración de ejes anual", "Calibración completa de los 5 ejes con interferómetro láser. Requiere servicio técnico.", "anual"),
        (machine2.id, "Cambio de aceite del cabezal", "Drenaje y sustitución del aceite del cabezal. Usar aceite ISO VG 68.", "mensual"),
        (machine2.id, "Verificar tensión de correas", "Comprobar tensión de las correas de transmisión del cabezal. Sustituir si presentan grietas.", "trimestral"),
    ]
    next_week = now + timedelta(days=7)
    for mid, title, desc, freq in maint_data:
        db.add(Maintenance(
            machine_id=mid, title=title, description=desc,
            frequency=freq, next_due=next_week,
        ))

    db.commit()
    
    print("✅ Base de datos inicializada con datos demo completos")
    print("   Usuarios:")
    for u in demo_users:
        print(f"   - {u['role']:12s} → {u['email']} / {u['password']}")
    print(f"   Máquinas: 2 | Partes: {len(parts_data)}")
    print(f"   Proyectos: 2 | Tareas: {len(tasks_data)} | Comentarios: {len(comments_data)}")
    print(f"   Cursos: 3 | Exámenes: 2 | Preguntas: {len(questions_data)}")
    print(f"   Mantenimientos: {len(maint_data)}")

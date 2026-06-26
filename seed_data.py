"""
Script para insertar datos ficticios coherentes en la base de datos MongoDB.
Ejecutar con: python manage.py shell < seed_data.py
"""
import os
import sys
import django
from datetime import datetime, timedelta, date
from decimal import Decimal
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.utils import timezone
from apps.accounts.models import User
from apps.clients.models import Client
from apps.profiles.models import Profile, ProfileStatusHistory
from apps.candidates.models import Candidate, CandidateProfile, CandidateDocument
from apps.evaluations.models import EvaluationTemplate, EvaluationQuestion, CandidateEvaluation, EvaluationAnswer
from apps.documents.models import DocumentTemplate, GeneratedDocument
from apps.ai_services.models import AIAnalysisHistory, CVAnalysis, CandidateProfileMatching
from apps.notifications.models import NotificationTemplate, Notification, NotificationPreference

now = timezone.now()

print("=" * 60)
print("INSERTANDO DATOS FICTICIOS COHERENTES")
print("=" * 60)

# ============================================================
# 1. USUARIOS
# ============================================================
print("\n[1/10] Creando usuarios...")

director = User.objects.filter(email='director@local.dev').first()
supervisor = User.objects.filter(email='supervisor@local.dev').first()
admin_user = User.objects.filter(email='admin@local.dev').first()

# Crear supervisor adicional
sup2, _ = User.objects.get_or_create(
    email='supervisor2@local.dev',
    defaults={
        'first_name': 'Leonardo',
        'last_name': 'Hernandez',
        'role': 'director',
        'phone': '+52 720 429 2027',
        'is_active': True,
    }
)
if _:
    sup2.set_password('admin123')
    sup2.save()

sup3, _ = User.objects.get_or_create(
    email='supervisor3@local.dev',
    defaults={
        'first_name': 'Carlos',
        'last_name': 'Ramírez',
        'role': 'supervisor',
        'phone': '+52 81 3456 7890',
        'is_active': True,
    }
)
if _:
    sup3.set_password('admin123')
    sup3.save()

supervisors = [supervisor, sup2, sup3]
all_users = [director, supervisor, sup2, sup3]

print(f"  -> Usuarios listos: {User.objects.count()} total")

# ============================================================
# 2. CLIENTES
# ============================================================
print("\n[2/10] Creando clientes...")

clients_data = [
    {
        'company_name': 'TechNova Solutions S.A. de C.V.',
        'rfc': 'TNS210415ABC',
        'industry': 'Tecnología de la Información',
        'website': 'https://technova.mx',
        'contact_name': 'Alejandro Fuentes',
        'contact_email': 'afuentes@technova.mx',
        'contact_phone': '+52 55 1234 5678',
        'contact_position': 'Director de Recursos Humanos',
        'address_street': 'Av. Paseo de la Reforma 505, Piso 12',
        'address_city': 'Ciudad de México',
        'address_state': 'CDMX',
        'address_zip': '06500',
        'notes': 'Cliente premium. Solicitan perfiles tech senior. Contrato anual.',
    },
    {
        'company_name': 'Grupo Industrial Monterrey S.A.',
        'rfc': 'GIM190820DEF',
        'industry': 'Manufactura',
        'website': 'https://grupoim.com.mx',
        'contact_name': 'María Elena Garza',
        'contact_email': 'megarza@grupoim.com.mx',
        'contact_phone': '+52 81 8765 4321',
        'contact_position': 'Gerente de Talento',
        'address_street': 'Blvd. Antonio L. Rodríguez 2500',
        'address_city': 'Monterrey',
        'address_state': 'Nuevo León',
        'address_zip': '64650',
        'notes': 'Expansión a nueva planta en 2026. Necesitan perfiles de ingeniería y manufactura.',
    },
    {
        'company_name': 'Farmacéutica del Bajío S.A. de C.V.',
        'rfc': 'FDB150312GHI',
        'industry': 'Farmacéutica',
        'website': 'https://farmabajio.com',
        'contact_name': 'Dr. Roberto Medina',
        'contact_email': 'rmedina@farmabajio.com',
        'contact_phone': '+52 477 123 4567',
        'contact_position': 'Director General',
        'address_street': 'Blvd. Campestre 301, Col. Jardines del Moral',
        'address_city': 'León',
        'address_state': 'Guanajuato',
        'address_zip': '37160',
        'notes': 'Buscan perfiles regulatorios y de calidad. Estándares muy altos.',
    },
    {
        'company_name': 'Logística Integral del Sureste S.A.',
        'rfc': 'LIS180605JKL',
        'industry': 'Logística y Transporte',
        'website': 'https://logisureste.mx',
        'contact_name': 'Carmen Velázquez',
        'contact_email': 'cvelazquez@logisureste.mx',
        'contact_phone': '+52 999 876 5432',
        'contact_position': 'Coordinadora de RRHH',
        'address_street': 'Calle 60 No. 345 x 23 y 25, Centro',
        'address_city': 'Mérida',
        'address_state': 'Yucatán',
        'address_zip': '97000',
        'notes': 'Crecimiento acelerado. Abriendo centros de distribución en Cancún y Villahermosa.',
    },
    {
        'company_name': 'FinServ Capital S.A.P.I. de C.V.',
        'rfc': 'FSC200901MNO',
        'industry': 'Servicios Financieros',
        'website': 'https://finservcapital.mx',
        'contact_name': 'Ing. Patricia Domínguez',
        'contact_email': 'pdominguez@finserv.mx',
        'contact_phone': '+52 33 4567 8901',
        'contact_position': 'VP de Operaciones',
        'address_street': 'Av. Américas 1536, Col. Country Club',
        'address_city': 'Guadalajara',
        'address_state': 'Jalisco',
        'address_zip': '44637',
        'notes': 'Fintech en expansión. Buscan talento en data science, compliance y desarrollo.',
    },
]

clients = []
for i, cd in enumerate(clients_data):
    client, created = Client.objects.get_or_create(
        rfc=cd['rfc'],
        defaults={
            **cd,
            'assigned_to': supervisors[i % len(supervisors)],
            'created_by': director,
            'is_active': True,
        }
    )
    clients.append(client)
    if created:
        print(f"  -> Creado: {client.company_name}")

# ============================================================
# 3. PERFILES DE RECLUTAMIENTO (posiciones)
# ============================================================
print("\n[3/10] Creando perfiles de reclutamiento...")

profiles_data = [
    # TechNova - 3 posiciones
    {
        'client': clients[0],
        'position_title': 'Desarrollador Full Stack Senior',
        'position_description': 'Buscamos un desarrollador Full Stack Senior con experiencia en React, Node.js y bases de datos NoSQL. El candidato liderará el desarrollo de nuestra plataforma SaaS de gestión empresarial, trabajando con un equipo de 8 desarrolladores. Se requiere experiencia en arquitectura de microservicios y CI/CD.',
        'department': 'Ingeniería de Software',
        'location_city': 'Ciudad de México',
        'location_state': 'CDMX',
        'is_remote': False,
        'is_hybrid': True,
        'salary_min': Decimal('55000.00'),
        'salary_max': Decimal('75000.00'),
        'education_level': 'Licenciatura en Ingeniería de Software o afín',
        'years_experience': 5,
        'age_min': 28,
        'age_max': 45,
        'technical_skills': ['React', 'Node.js', 'TypeScript', 'MongoDB', 'Docker', 'AWS', 'Git', 'REST APIs', 'GraphQL'],
        'soft_skills': ['Liderazgo técnico', 'Comunicación efectiva', 'Trabajo en equipo', 'Resolución de problemas'],
        'languages': [{'language': 'Inglés', 'level': 'Avanzado'}, {'language': 'Español', 'level': 'Nativo'}],
        'benefits': 'Seguro de gastos médicos mayores, vales de despensa, home office 2 días, bono trimestral por objetivos, capacitación continua, horario flexible.',
        'status': 'in_progress',
        'priority': 'high',
        'number_of_positions': 2,
        'desired_start_date': date(2026, 5, 1),
        'deadline': date(2026, 4, 15),
    },
    {
        'client': clients[0],
        'position_title': 'Data Engineer',
        'position_description': 'Responsable de diseñar, construir y mantener pipelines de datos escalables. Trabajará con grandes volúmenes de datos (Big Data) para generar insights de negocio. Experiencia en ETL, data warehousing y herramientas de visualización.',
        'department': 'Data & Analytics',
        'location_city': 'Ciudad de México',
        'location_state': 'CDMX',
        'is_remote': True,
        'is_hybrid': False,
        'salary_min': Decimal('50000.00'),
        'salary_max': Decimal('70000.00'),
        'education_level': 'Licenciatura en Ciencias de la Computación, Matemáticas o afín',
        'years_experience': 3,
        'technical_skills': ['Python', 'Apache Spark', 'Airflow', 'SQL', 'AWS Glue', 'Redshift', 'Kafka', 'Terraform'],
        'soft_skills': ['Pensamiento analítico', 'Autogestión', 'Documentación'],
        'languages': [{'language': 'Inglés', 'level': 'Intermedio-Avanzado'}, {'language': 'Español', 'level': 'Nativo'}],
        'benefits': '100% remoto, seguro médico, bono anual, equipo de trabajo, coworking opcional.',
        'status': 'candidates_found',
        'priority': 'medium',
        'number_of_positions': 1,
        'desired_start_date': date(2026, 5, 15),
        'deadline': date(2026, 4, 30),
    },
    {
        'client': clients[0],
        'position_title': 'QA Automation Lead',
        'position_description': 'Líder de automatización de pruebas. Definir estrategia de testing, implementar frameworks de automatización y coordinar equipo de QA. Experiencia con Selenium, Cypress, y pipelines CI/CD.',
        'department': 'Quality Assurance',
        'location_city': 'Ciudad de México',
        'location_state': 'CDMX',
        'is_hybrid': True,
        'salary_min': Decimal('45000.00'),
        'salary_max': Decimal('60000.00'),
        'education_level': 'Licenciatura en Sistemas o afín',
        'years_experience': 4,
        'technical_skills': ['Selenium', 'Cypress', 'Jest', 'Jenkins', 'Python', 'JavaScript', 'API Testing', 'Performance Testing'],
        'soft_skills': ['Liderazgo', 'Atención al detalle', 'Comunicación'],
        'languages': [{'language': 'Inglés', 'level': 'Intermedio'}, {'language': 'Español', 'level': 'Nativo'}],
        'benefits': 'Seguro médico, vales de despensa, home office 3 días, certificaciones pagadas.',
        'status': 'approved',
        'priority': 'medium',
        'number_of_positions': 1,
        'deadline': date(2026, 5, 30),
    },
    # Grupo Industrial Monterrey - 2 posiciones
    {
        'client': clients[1],
        'position_title': 'Gerente de Planta',
        'position_description': 'Gerente para nueva planta de manufactura automotriz. Responsable de la operación completa: producción, calidad, mantenimiento, seguridad y gestión de personal (200+ operadores). Experiencia indispensable en industria automotriz Tier 1.',
        'department': 'Operaciones',
        'location_city': 'Saltillo',
        'location_state': 'Coahuila',
        'salary_min': Decimal('90000.00'),
        'salary_max': Decimal('130000.00'),
        'education_level': 'Ingeniería Industrial o Mecánica, MBA deseable',
        'years_experience': 10,
        'age_min': 35,
        'age_max': 55,
        'technical_skills': ['Lean Manufacturing', 'Six Sigma', 'IATF 16949', 'SAP', 'TPM', 'Kaizen', 'APQP', 'PPAP'],
        'soft_skills': ['Liderazgo estratégico', 'Gestión de equipos', 'Negociación', 'Toma de decisiones bajo presión'],
        'languages': [{'language': 'Inglés', 'level': 'Avanzado'}, {'language': 'Español', 'level': 'Nativo'}],
        'benefits': 'Auto utilitario, bono anual 3 meses, seguro médico premium, relocation package, SGMM familia, plan de pensiones.',
        'status': 'in_interview',
        'service_type': 'specialized',
        'priority': 'urgent',
        'number_of_positions': 1,
        'desired_start_date': date(2026, 6, 1),
        'deadline': date(2026, 4, 30),
    },
    {
        'client': clients[1],
        'position_title': 'Ingeniero de Calidad Sr.',
        'position_description': 'Ingeniero de calidad senior para asegurar estándares automotrices. Responsable de auditorías, gestión de no conformidades, AMEF, planes de control y relación con clientes para resolución de reclamaciones.',
        'department': 'Calidad',
        'location_city': 'Monterrey',
        'location_state': 'Nuevo León',
        'salary_min': Decimal('40000.00'),
        'salary_max': Decimal('55000.00'),
        'education_level': 'Ingeniería Industrial, Mecánica o afín',
        'years_experience': 5,
        'technical_skills': ['IATF 16949', 'Core Tools', 'AMEF', 'SPC', 'MSA', 'Minitab', 'SAP QM', '8D Problem Solving'],
        'soft_skills': ['Orientación a resultados', 'Comunicación con clientes', 'Análisis de datos'],
        'languages': [{'language': 'Inglés', 'level': 'Avanzado'}, {'language': 'Español', 'level': 'Nativo'}],
        'benefits': 'Seguro médico, vales de despensa, bono por desempeño, transporte.',
        'status': 'in_progress',
        'priority': 'high',
        'number_of_positions': 2,
        'deadline': date(2026, 5, 15),
    },
    # Farmacéutica del Bajío - 2 posiciones
    {
        'client': clients[2],
        'position_title': 'Gerente de Asuntos Regulatorios',
        'position_description': 'Responsable de la estrategia regulatoria ante COFEPRIS para registros sanitarios de medicamentos genéricos y patentes. Gestión de expedientes, renovaciones, y cumplimiento normativo NOM-059, NOM-164.',
        'department': 'Asuntos Regulatorios',
        'location_city': 'León',
        'location_state': 'Guanajuato',
        'salary_min': Decimal('60000.00'),
        'salary_max': Decimal('85000.00'),
        'education_level': 'Químico Farmacéutico Biólogo o afín, Maestría deseable',
        'years_experience': 8,
        'technical_skills': ['Registros COFEPRIS', 'NOM-059', 'NOM-164', 'ICH Guidelines', 'CTD/eCTD', 'GMP', 'Farmacovigilancia'],
        'soft_skills': ['Negociación', 'Gestión de proyectos', 'Atención al detalle', 'Comunicación con autoridades'],
        'languages': [{'language': 'Inglés', 'level': 'Avanzado'}, {'language': 'Español', 'level': 'Nativo'}],
        'benefits': 'Seguro médico premium, bono anual, auto utilitario, comedor subsidiado.',
        'status': 'in_evaluation',
        'service_type': 'specialized',
        'priority': 'high',
        'number_of_positions': 1,
        'desired_start_date': date(2026, 6, 15),
        'deadline': date(2026, 5, 30),
    },
    {
        'client': clients[2],
        'position_title': 'Analista de Control de Calidad',
        'position_description': 'Analista para laboratorio de control de calidad farmacéutico. Realización de pruebas fisicoquímicas y microbiológicas de materias primas y producto terminado. Manejo de HPLC, GC, UV-Vis y espectrofotometría.',
        'department': 'Control de Calidad',
        'location_city': 'León',
        'location_state': 'Guanajuato',
        'salary_min': Decimal('18000.00'),
        'salary_max': Decimal('25000.00'),
        'education_level': 'Químico, QFB o Ingeniero Químico',
        'years_experience': 2,
        'technical_skills': ['HPLC', 'GC', 'UV-Vis', 'Microbiología', 'LIMS', 'NOM-059', 'Farmacopea USP/FEUM'],
        'soft_skills': ['Meticulosidad', 'Trabajo en equipo', 'Documentación'],
        'languages': [{'language': 'Inglés', 'level': 'Intermedio'}, {'language': 'Español', 'level': 'Nativo'}],
        'benefits': 'Seguro médico, transporte, comedor, bono trimestral.',
        'status': 'in_progress',
        'priority': 'medium',
        'number_of_positions': 3,
        'deadline': date(2026, 5, 15),
    },
    # Logística del Sureste - 1 posición
    {
        'client': clients[3],
        'position_title': 'Director de Operaciones Logísticas',
        'position_description': 'Director para supervisar todas las operaciones logísticas en la región Sureste. Gestión de 3 centros de distribución, flotilla de 50+ unidades, y equipo de 150 personas. KPIs de entrega, costos y satisfacción del cliente.',
        'department': 'Dirección de Operaciones',
        'location_city': 'Mérida',
        'location_state': 'Yucatán',
        'salary_min': Decimal('80000.00'),
        'salary_max': Decimal('110000.00'),
        'education_level': 'Ingeniería Industrial o Logística, MBA deseable',
        'years_experience': 12,
        'technical_skills': ['WMS', 'TMS', 'SAP MM', 'Last Mile Delivery', 'Fleet Management', 'KPI Dashboard', 'Power BI'],
        'soft_skills': ['Liderazgo ejecutivo', 'Visión estratégica', 'Gestión del cambio', 'Orientación al cliente'],
        'languages': [{'language': 'Inglés', 'level': 'Avanzado'}, {'language': 'Español', 'level': 'Nativo'}],
        'benefits': 'Auto ejecutivo, bono anual 4 meses, stock options, seguro premium, relocation.',
        'status': 'finalists',
        'service_type': 'specialized',
        'priority': 'urgent',
        'number_of_positions': 1,
        'desired_start_date': date(2026, 5, 1),
        'deadline': date(2026, 4, 20),
    },
    # FinServ Capital - 2 posiciones
    {
        'client': clients[4],
        'position_title': 'Data Scientist Senior',
        'position_description': 'Científico de datos senior para modelos de scoring crediticio y detección de fraude. Implementación de modelos ML en producción, análisis predictivo y reporting ejecutivo. Experiencia en sector financiero indispensable.',
        'department': 'Data Science',
        'location_city': 'Guadalajara',
        'location_state': 'Jalisco',
        'is_remote': True,
        'salary_min': Decimal('60000.00'),
        'salary_max': Decimal('85000.00'),
        'education_level': 'Maestría en Ciencias de Datos, Estadística, Matemáticas o afín',
        'years_experience': 5,
        'technical_skills': ['Python', 'TensorFlow', 'Scikit-learn', 'SQL', 'PySpark', 'MLflow', 'Docker', 'Credit Scoring', 'Fraud Detection'],
        'soft_skills': ['Comunicación de resultados', 'Pensamiento crítico', 'Storytelling con datos'],
        'languages': [{'language': 'Inglés', 'level': 'Avanzado'}, {'language': 'Español', 'level': 'Nativo'}],
        'benefits': '100% remoto, seguro médico, bono variable, equipo de cómputo, capacitaciones.',
        'status': 'in_progress',
        'priority': 'high',
        'number_of_positions': 1,
        'desired_start_date': date(2026, 5, 15),
        'deadline': date(2026, 5, 1),
    },
    {
        'client': clients[4],
        'position_title': 'Compliance Officer',
        'position_description': 'Oficial de cumplimiento normativo para fintech. Responsable de PLD/FT, regulación CNBV/CONDUSEF, políticas KYC/AML, y reportes regulatorios. Experiencia en instituciones financieras reguladas.',
        'department': 'Compliance',
        'location_city': 'Guadalajara',
        'location_state': 'Jalisco',
        'is_hybrid': True,
        'salary_min': Decimal('50000.00'),
        'salary_max': Decimal('70000.00'),
        'education_level': 'Derecho, Finanzas o afín con certificación PLD',
        'years_experience': 6,
        'technical_skills': ['PLD/FT', 'KYC/AML', 'Regulación CNBV', 'CONDUSEF', 'Gestión de riesgos', 'Auditorías regulatorias'],
        'soft_skills': ['Ética profesional', 'Atención al detalle', 'Comunicación con reguladores', 'Gestión documental'],
        'languages': [{'language': 'Inglés', 'level': 'Avanzado'}, {'language': 'Español', 'level': 'Nativo'}],
        'benefits': 'Seguro médico, bono semestral, home office 2 días, capacitación continua.',
        'status': 'approved',
        'priority': 'medium',
        'number_of_positions': 1,
        'deadline': date(2026, 6, 15),
    },
]

profiles = []
for pd_item in profiles_data:
    sup = supervisors[profiles_data.index(pd_item) % len(supervisors)]
    profile, created = Profile.objects.get_or_create(
        client=pd_item['client'],
        position_title=pd_item['position_title'],
        defaults={
            **pd_item,
            'assigned_to': sup,
            'created_by': director,
            'salary_period': 'mensual',
            'salary_currency': 'MXN',
        }
    )
    profiles.append(profile)
    if created:
        print(f"  -> {profile.position_title} ({profile.client.company_name})")

        # Crear historial de status coherente
        status_flow = {
            'draft': ['draft'],
            'pending': ['draft', 'pending'],
            'approved': ['draft', 'pending', 'approved'],
            'in_progress': ['draft', 'pending', 'approved', 'in_progress'],
            'candidates_found': ['draft', 'pending', 'approved', 'in_progress', 'candidates_found'],
            'in_evaluation': ['draft', 'pending', 'approved', 'in_progress', 'candidates_found', 'in_evaluation'],
            'in_interview': ['draft', 'pending', 'approved', 'in_progress', 'candidates_found', 'in_evaluation', 'in_interview'],
            'finalists': ['draft', 'pending', 'approved', 'in_progress', 'candidates_found', 'in_evaluation', 'in_interview', 'finalists'],
            'completed': ['draft', 'pending', 'approved', 'in_progress', 'candidates_found', 'in_evaluation', 'in_interview', 'finalists', 'completed'],
        }
        flow = status_flow.get(pd_item['status'], ['draft'])
        base_time = now - timedelta(days=len(flow) * 5)
        for j in range(len(flow) - 1):
            ProfileStatusHistory.objects.create(
                profile=profile,
                from_status=flow[j],
                to_status=flow[j + 1],
                changed_by=director,
                notes=f'Cambio de status automático',
                timestamp=base_time + timedelta(days=(j + 1) * 5),
            )

print(f"  -> Perfiles creados: {Profile.objects.count()} total")

# ============================================================
# 4. CANDIDATOS
# ============================================================
print("\n[4/10] Creando candidatos...")

candidates_data = [
    # Candidatos Tech
    {
        'first_name': 'Jorge',
        'last_name': 'Herrera Castillo',
        'email': 'jorge.herrera@gmail.com',
        'phone': '+52 55 9012 3456',
        'city': 'Ciudad de México',
        'state': 'CDMX',
        'current_position': 'Full Stack Developer',
        'current_company': 'Globant México',
        'years_of_experience': 6,
        'education_level': 'Licenciatura en Ingeniería en Computación',
        'university': 'UNAM - Facultad de Ingeniería',
        'degree': 'Ing. en Computación',
        'skills': ['React', 'Node.js', 'TypeScript', 'PostgreSQL', 'MongoDB', 'Docker', 'AWS', 'Git', 'Scrum'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Avanzado C1'}],
        'salary_expectation_min': Decimal('55000.00'),
        'salary_expectation_max': Decimal('70000.00'),
        'status': 'interview',
        'source': 'LinkedIn',
        'linkedin_url': 'https://linkedin.com/in/jorgeherrera',
        'github_url': 'https://github.com/jorgeherrera',
        'work_history': [
            {'company': 'Globant México', 'position': 'Full Stack Developer', 'start': '2023-01', 'end': 'actual', 'description': 'Desarrollo de plataformas SaaS con React y Node.js'},
            {'company': 'Wizeline', 'position': 'Software Engineer', 'start': '2020-06', 'end': '2022-12', 'description': 'Desarrollo backend con Python/Django y frontend con React'},
        ],
    },
    {
        'first_name': 'Ana Sofía',
        'last_name': 'López Martínez',
        'email': 'anasofia.lopez@outlook.com',
        'phone': '+52 55 7890 1234',
        'city': 'Ciudad de México',
        'state': 'CDMX',
        'current_position': 'Senior Frontend Engineer',
        'current_company': 'Mercado Libre',
        'years_of_experience': 7,
        'education_level': 'Maestría en Ciencias Computacionales',
        'university': 'Tec de Monterrey',
        'degree': 'MCC',
        'skills': ['React', 'Next.js', 'TypeScript', 'GraphQL', 'Node.js', 'AWS', 'Docker', 'Kubernetes'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Avanzado C2'}, {'language': 'Portugués', 'level': 'Básico'}],
        'salary_expectation_min': Decimal('65000.00'),
        'salary_expectation_max': Decimal('80000.00'),
        'status': 'qualified',
        'source': 'Referencia interna',
        'linkedin_url': 'https://linkedin.com/in/anasofialopez',
        'work_history': [
            {'company': 'Mercado Libre', 'position': 'Senior Frontend Engineer', 'start': '2022-03', 'end': 'actual', 'description': 'Arquitectura frontend de checkout y pagos'},
            {'company': 'Clip', 'position': 'Frontend Developer', 'start': '2019-08', 'end': '2022-02', 'description': 'Dashboard de comerciantes y reportes'},
        ],
    },
    {
        'first_name': 'Ricardo',
        'last_name': 'Sánchez Flores',
        'email': 'ricardo.sanchez.dev@gmail.com',
        'phone': '+52 33 5678 9012',
        'city': 'Guadalajara',
        'state': 'Jalisco',
        'current_position': 'Data Engineer',
        'current_company': 'Oracle',
        'years_of_experience': 4,
        'education_level': 'Licenciatura en Matemáticas Aplicadas',
        'university': 'Universidad de Guadalajara',
        'degree': 'Lic. Matemáticas Aplicadas',
        'skills': ['Python', 'Apache Spark', 'Airflow', 'SQL', 'AWS', 'Kafka', 'Terraform', 'Snowflake'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Avanzado B2'}],
        'salary_expectation_min': Decimal('50000.00'),
        'salary_expectation_max': Decimal('65000.00'),
        'status': 'screening',
        'source': 'Indeed',
        'work_history': [
            {'company': 'Oracle', 'position': 'Data Engineer', 'start': '2023-06', 'end': 'actual', 'description': 'Pipelines ETL con Spark y Airflow'},
            {'company': 'Tata Consultancy', 'position': 'Jr. Data Analyst', 'start': '2021-01', 'end': '2023-05', 'description': 'Análisis de datos y reportes Power BI'},
        ],
    },
    # Candidatos industriales
    {
        'first_name': 'Miguel Ángel',
        'last_name': 'Torres Gutiérrez',
        'email': 'matorres@protonmail.com',
        'phone': '+52 81 2345 6789',
        'city': 'Monterrey',
        'state': 'Nuevo León',
        'current_position': 'Subdirector de Planta',
        'current_company': 'Nemak S.A.',
        'years_of_experience': 15,
        'education_level': 'MBA + Ingeniería Mecánica',
        'university': 'ITESM Campus Monterrey',
        'degree': 'Ing. Mecánico Administrador / MBA',
        'skills': ['Lean Manufacturing', 'Six Sigma Black Belt', 'IATF 16949', 'SAP', 'TPM', 'APQP', 'Gestión P&L'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Avanzado C1'}, {'language': 'Alemán', 'level': 'Básico'}],
        'salary_expectation_min': Decimal('100000.00'),
        'salary_expectation_max': Decimal('130000.00'),
        'status': 'interview',
        'source': 'Headhunting directo',
        'linkedin_url': 'https://linkedin.com/in/miguelatorres',
        'work_history': [
            {'company': 'Nemak S.A.', 'position': 'Subdirector de Planta', 'start': '2021-01', 'end': 'actual', 'description': 'Gestión de planta con 300 empleados, producción de componentes de aluminio'},
            {'company': 'Magna International', 'position': 'Gerente de Producción', 'start': '2016-03', 'end': '2020-12', 'description': 'Líneas de ensamble, mejora continua, reducción de scrap 40%'},
            {'company': 'Continental', 'position': 'Ing. de Manufactura Sr.', 'start': '2011-06', 'end': '2016-02', 'description': 'Implementación de celdas de manufactura y lean manufacturing'},
        ],
    },
    {
        'first_name': 'Fernanda',
        'last_name': 'Ríos Navarro',
        'email': 'fernanda.rios@yahoo.com',
        'phone': '+52 81 3456 7890',
        'city': 'San Pedro Garza García',
        'state': 'Nuevo León',
        'current_position': 'Gerente de Calidad',
        'current_company': 'Metalsa',
        'years_of_experience': 7,
        'education_level': 'Ingeniería Industrial',
        'university': 'Universidad Autónoma de Nuevo León',
        'degree': 'Ing. Industrial',
        'skills': ['IATF 16949', 'Core Tools', 'AMEF', 'SPC', 'Auditorías', 'Minitab', 'SAP QM', '8D', 'VDA 6.3'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Avanzado'}],
        'salary_expectation_min': Decimal('45000.00'),
        'salary_expectation_max': Decimal('55000.00'),
        'status': 'qualified',
        'source': 'LinkedIn',
        'work_history': [
            {'company': 'Metalsa', 'position': 'Gerente de Calidad', 'start': '2022-08', 'end': 'actual', 'description': 'Gestión del sistema de calidad IATF, auditorías internas y externas'},
            {'company': 'Martinrea', 'position': 'Ing. de Calidad Sr.', 'start': '2019-03', 'end': '2022-07', 'description': 'Gestión de reclamaciones, 8D, AMEF'},
        ],
    },
    # Candidatos farmacéuticos
    {
        'first_name': 'Gabriela',
        'last_name': 'Mendoza Arriaga',
        'email': 'gmendoza.farma@gmail.com',
        'phone': '+52 477 234 5678',
        'city': 'León',
        'state': 'Guanajuato',
        'current_position': 'Gerente de Asuntos Regulatorios',
        'current_company': 'Laboratorios Sophia',
        'years_of_experience': 10,
        'education_level': 'Maestría en Ciencias Farmacéuticas',
        'university': 'Universidad de Guanajuato',
        'degree': 'QFB / M.C. Farmacéuticas',
        'skills': ['COFEPRIS', 'NOM-059', 'NOM-164', 'ICH', 'CTD', 'GMP', 'Farmacovigilancia', 'Registros sanitarios'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Avanzado'}],
        'salary_expectation_min': Decimal('65000.00'),
        'salary_expectation_max': Decimal('85000.00'),
        'status': 'interview',
        'source': 'Red de contactos farmacéuticos',
        'work_history': [
            {'company': 'Laboratorios Sophia', 'position': 'Gerente de Asuntos Regulatorios', 'start': '2020-01', 'end': 'actual', 'description': '30+ registros sanitarios gestionados, cero observaciones en últimas 3 auditorías'},
            {'company': 'Liomont', 'position': 'Coordinadora Regulatoria', 'start': '2016-06', 'end': '2019-12', 'description': 'Gestión de expedientes ante COFEPRIS para biosimilares'},
        ],
    },
    {
        'first_name': 'Luis Enrique',
        'last_name': 'Vargas Peña',
        'email': 'luisenrique.vp@gmail.com',
        'phone': '+52 477 345 6789',
        'city': 'Irapuato',
        'state': 'Guanajuato',
        'current_position': 'Analista de Control de Calidad',
        'current_company': 'PiSA Farmacéutica',
        'years_of_experience': 3,
        'education_level': 'Químico Farmacéutico Biólogo',
        'university': 'Universidad de La Salle Bajío',
        'degree': 'QFB',
        'skills': ['HPLC', 'GC', 'UV-Vis', 'Microbiología', 'LIMS', 'Validación analítica', 'Farmacopea USP', 'FEUM'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Intermedio B1'}],
        'salary_expectation_min': Decimal('20000.00'),
        'salary_expectation_max': Decimal('25000.00'),
        'status': 'new',
        'source': 'Portal OCC',
        'work_history': [
            {'company': 'PiSA Farmacéutica', 'position': 'Analista de CC', 'start': '2023-09', 'end': 'actual', 'description': 'Análisis fisicoquímicos de producto terminado, manejo de HPLC Waters'},
        ],
    },
    # Candidatos logística/operaciones
    {
        'first_name': 'Eduardo',
        'last_name': 'Castañeda Ruiz',
        'email': 'ecastaneda.log@gmail.com',
        'phone': '+52 999 456 7890',
        'city': 'Mérida',
        'state': 'Yucatán',
        'current_position': 'Director Regional de Logística',
        'current_company': 'DHL Supply Chain',
        'years_of_experience': 14,
        'education_level': 'MBA + Ing. Industrial',
        'university': 'IPADE Business School / ITESM',
        'degree': 'Ing. Industrial / MBA',
        'skills': ['WMS', 'TMS', 'SAP MM', 'Last Mile', 'Fleet Management', 'Power BI', 'S&OP', 'CEDIS Management'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Avanzado C1'}, {'language': 'Francés', 'level': 'Intermedio'}],
        'salary_expectation_min': Decimal('90000.00'),
        'salary_expectation_max': Decimal('115000.00'),
        'status': 'offer',
        'source': 'Headhunting directo',
        'linkedin_url': 'https://linkedin.com/in/ecastaneda',
        'work_history': [
            {'company': 'DHL Supply Chain', 'position': 'Director Regional', 'start': '2019-03', 'end': 'actual', 'description': 'Gestión de 5 CEDIS, 200+ colaboradores, $50M USD en operación'},
            {'company': 'FedEx México', 'position': 'Gerente de Operaciones', 'start': '2014-01', 'end': '2019-02', 'description': 'Operaciones última milla Sureste, 98% de entregas a tiempo'},
        ],
    },
    # Candidatos fintech
    {
        'first_name': 'Diana',
        'last_name': 'Salazar Aguilar',
        'email': 'diana.salazar.ds@gmail.com',
        'phone': '+52 33 6789 0123',
        'city': 'Guadalajara',
        'state': 'Jalisco',
        'current_position': 'Data Scientist',
        'current_company': 'Kavak',
        'years_of_experience': 5,
        'education_level': 'Maestría en Estadística Aplicada',
        'university': 'CIMAT',
        'degree': 'M.C. Estadística',
        'skills': ['Python', 'TensorFlow', 'PyTorch', 'Scikit-learn', 'SQL', 'PySpark', 'MLflow', 'Credit Scoring', 'A/B Testing'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Avanzado C1'}],
        'salary_expectation_min': Decimal('60000.00'),
        'salary_expectation_max': Decimal('80000.00'),
        'status': 'screening',
        'source': 'LinkedIn',
        'github_url': 'https://github.com/dianasalazar',
        'work_history': [
            {'company': 'Kavak', 'position': 'Data Scientist', 'start': '2022-06', 'end': 'actual', 'description': 'Modelos de pricing, fraud detection, customer segmentation'},
            {'company': 'BBVA México', 'position': 'Analista de Riesgos', 'start': '2021-01', 'end': '2022-05', 'description': 'Modelos de scoring crediticio, análisis de cartera'},
        ],
    },
    {
        'first_name': 'Arturo',
        'last_name': 'Delgado Navarro',
        'email': 'arturo.delgado.compliance@gmail.com',
        'phone': '+52 33 7890 1234',
        'city': 'Zapopan',
        'state': 'Jalisco',
        'current_position': 'Oficial de Cumplimiento',
        'current_company': 'Konfío',
        'years_of_experience': 7,
        'education_level': 'Licenciatura en Derecho, Certificación PLD/FT',
        'university': 'Universidad Panamericana',
        'degree': 'Lic. Derecho',
        'skills': ['PLD/FT', 'KYC/AML', 'CNBV', 'CONDUSEF', 'Gestión de riesgos', 'Auditorías', 'Marco regulatorio fintech'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Avanzado'}],
        'salary_expectation_min': Decimal('55000.00'),
        'salary_expectation_max': Decimal('70000.00'),
        'status': 'new',
        'source': 'Referencia',
        'linkedin_url': 'https://linkedin.com/in/arturodelgado',
        'work_history': [
            {'company': 'Konfío', 'position': 'Oficial de Cumplimiento', 'start': '2021-09', 'end': 'actual', 'description': 'Implementación programa PLD/FT, reportes a CNBV, KYC automatizado'},
            {'company': 'Banregio', 'position': 'Analista PLD Senior', 'start': '2019-01', 'end': '2021-08', 'description': 'Monitoreo transaccional, reportes de operaciones inusuales'},
        ],
    },
    # Más candidatos tech
    {
        'first_name': 'Valeria',
        'last_name': 'Ortiz Bernal',
        'email': 'valeria.ortiz.qa@gmail.com',
        'phone': '+52 55 8901 2345',
        'city': 'Querétaro',
        'state': 'Querétaro',
        'current_position': 'QA Lead',
        'current_company': 'Softtek',
        'years_of_experience': 5,
        'education_level': 'Ingeniería en Sistemas Computacionales',
        'university': 'ITESM Campus Querétaro',
        'degree': 'ISC',
        'skills': ['Selenium', 'Cypress', 'Jest', 'Jenkins', 'Python', 'JavaScript', 'Postman', 'JMeter', 'ISTQB'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Avanzado B2'}],
        'salary_expectation_min': Decimal('45000.00'),
        'salary_expectation_max': Decimal('55000.00'),
        'status': 'screening',
        'source': 'Indeed',
        'work_history': [
            {'company': 'Softtek', 'position': 'QA Lead', 'start': '2022-01', 'end': 'actual', 'description': 'Liderazgo de equipo QA, frameworks de automatización Cypress'},
            {'company': 'Accenture', 'position': 'QA Engineer', 'start': '2020-03', 'end': '2021-12', 'description': 'Automatización con Selenium, testing de APIs REST'},
        ],
    },
    {
        'first_name': 'Sebastián',
        'last_name': 'Morales Cruz',
        'email': 'sebastian.morales@live.com',
        'phone': '+52 55 0123 4567',
        'city': 'Ciudad de México',
        'state': 'CDMX',
        'current_position': 'Ingeniero de Calidad',
        'current_company': 'Ternium',
        'years_of_experience': 5,
        'education_level': 'Ingeniería Mecánica',
        'university': 'IPN - ESIME',
        'degree': 'Ing. Mecánico',
        'skills': ['IATF 16949', 'SPC', 'MSA', 'AMEF', 'SAP QM', 'Minitab', '8D', 'Auditorías VDA'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Intermedio-Avanzado'}],
        'salary_expectation_min': Decimal('38000.00'),
        'salary_expectation_max': Decimal('50000.00'),
        'status': 'new',
        'source': 'OCC Mundial',
        'work_history': [
            {'company': 'Ternium', 'position': 'Ing. de Calidad', 'start': '2023-01', 'end': 'actual', 'description': 'Control de calidad en líneas de galvanizado'},
            {'company': 'Bosch', 'position': 'Ing. de Calidad Jr.', 'start': '2021-06', 'end': '2022-12', 'description': 'Inspección, SPC, atención a reclamaciones'},
        ],
    },
    {
        'first_name': 'Mariana',
        'last_name': 'Jiménez Ochoa',
        'email': 'mariana.jimenez.qfb@gmail.com',
        'phone': '+52 477 567 8901',
        'city': 'Celaya',
        'state': 'Guanajuato',
        'current_position': 'Analista QC',
        'current_company': 'Laboratorios Silanes',
        'years_of_experience': 2,
        'education_level': 'Químico Farmacéutico Biólogo',
        'university': 'Universidad de Guanajuato',
        'degree': 'QFB',
        'skills': ['HPLC', 'Espectrofotometría UV-Vis', 'Microbiología', 'NOM-059', 'LIMS', 'Validación', 'GC'],
        'languages': [{'language': 'Español', 'level': 'Nativo'}, {'language': 'Inglés', 'level': 'Intermedio B1'}],
        'salary_expectation_min': Decimal('17000.00'),
        'salary_expectation_max': Decimal('23000.00'),
        'status': 'new',
        'source': 'Bolsa universitaria',
        'work_history': [
            {'company': 'Laboratorios Silanes', 'position': 'Analista QC', 'start': '2024-03', 'end': 'actual', 'description': 'Análisis de materias primas y producto terminado por HPLC y UV-Vis'},
        ],
    },
]

candidates = []
for cd in candidates_data:
    cand, created = Candidate.objects.get_or_create(
        email=cd['email'],
        defaults={
            **{k: v for k, v in cd.items() if k not in ['email']},
            'assigned_to': random.choice(supervisors),
            'created_by': director,
        }
    )
    candidates.append(cand)
    if created:
        print(f"  -> {cand.first_name} {cand.last_name} ({cand.current_position})")

print(f"  -> Candidatos: {Candidate.objects.count()} total")

# ============================================================
# 5. ASIGNACIONES CANDIDATO-PERFIL (Aplicaciones)
# ============================================================
print("\n[5/10] Creando aplicaciones candidato-perfil...")

# Mapeo coherente: qué candidato aplica a qué perfil
assignments = [
    # Full Stack Senior (profiles[0]) - Jorge y Ana Sofía
    {'candidate': candidates[0], 'profile': profiles[0], 'status': 'interview_scheduled', 'match_percentage': 88, 'overall_rating': Decimal('4.20')},
    {'candidate': candidates[1], 'profile': profiles[0], 'status': 'shortlisted', 'match_percentage': 92, 'overall_rating': Decimal('4.50')},
    # Data Engineer (profiles[1]) - Ricardo
    {'candidate': candidates[2], 'profile': profiles[1], 'status': 'screening', 'match_percentage': 78, 'overall_rating': None},
    # QA Lead (profiles[2]) - Valeria
    {'candidate': candidates[10], 'profile': profiles[2], 'status': 'applied', 'match_percentage': 85, 'overall_rating': None},
    # Gerente de Planta (profiles[3]) - Miguel Ángel
    {'candidate': candidates[3], 'profile': profiles[3], 'status': 'interviewed', 'match_percentage': 94, 'overall_rating': Decimal('4.70')},
    # Ing. Calidad Sr. (profiles[4]) - Fernanda y Sebastián
    {'candidate': candidates[4], 'profile': profiles[4], 'status': 'shortlisted', 'match_percentage': 90, 'overall_rating': Decimal('4.30')},
    {'candidate': candidates[11], 'profile': profiles[4], 'status': 'screening', 'match_percentage': 72, 'overall_rating': None},
    # Gerente Regulatorio (profiles[5]) - Gabriela
    {'candidate': candidates[5], 'profile': profiles[5], 'status': 'interviewed', 'match_percentage': 95, 'overall_rating': Decimal('4.80')},
    # Analista QC (profiles[6]) - Luis Enrique y Mariana
    {'candidate': candidates[6], 'profile': profiles[6], 'status': 'applied', 'match_percentage': 80, 'overall_rating': None},
    {'candidate': candidates[12], 'profile': profiles[6], 'status': 'applied', 'match_percentage': 76, 'overall_rating': None},
    # Director Logística (profiles[7]) - Eduardo
    {'candidate': candidates[7], 'profile': profiles[7], 'status': 'offered', 'match_percentage': 96, 'overall_rating': Decimal('4.90')},
    # Data Scientist (profiles[8]) - Diana
    {'candidate': candidates[8], 'profile': profiles[8], 'status': 'screening', 'match_percentage': 87, 'overall_rating': None},
    # Compliance Officer (profiles[9]) - Arturo
    {'candidate': candidates[9], 'profile': profiles[9], 'status': 'applied', 'match_percentage': 83, 'overall_rating': None},
    # Cross-aplicaciones (candidatos que aplican a múltiples perfiles)
    {'candidate': candidates[0], 'profile': profiles[1], 'status': 'applied', 'match_percentage': 65, 'overall_rating': None},  # Jorge tb aplica a Data Engineer
    {'candidate': candidates[1], 'profile': profiles[8], 'status': 'applied', 'match_percentage': 60, 'overall_rating': None},  # Ana Sofía tb aplica a Data Scientist
]

for a in assignments:
    cp_data = {
        'status': a['status'],
        'match_percentage': a['match_percentage'],
        'overall_rating': a.get('overall_rating'),
    }
    if a['status'] in ('interview_scheduled', 'interviewed'):
        cp_data['interview_date'] = now - timedelta(days=random.randint(1, 10))
    if a['status'] == 'offered':
        cp_data['offer_date'] = now - timedelta(days=2)

    cp, created = CandidateProfile.objects.get_or_create(
        candidate=a['candidate'],
        profile=a['profile'],
        defaults=cp_data,
    )
    if created:
        print(f"  -> {a['candidate'].first_name} → {a['profile'].position_title} [{a['status']}]")

print(f"  -> Aplicaciones: {CandidateProfile.objects.count()} total")

# ============================================================
# 6. PLANTILLAS DE EVALUACIÓN Y EVALUACIONES
# ============================================================
print("\n[6/10] Creando evaluaciones...")

# Plantilla técnica para Full Stack
eval_template_tech, _ = EvaluationTemplate.objects.get_or_create(
    title='Evaluación Técnica - Desarrollo Full Stack',
    defaults={
        'description': 'Evaluación de conocimientos técnicos para desarrolladores Full Stack. Cubre arquitectura, frameworks frontend/backend, bases de datos y buenas prácticas.',
        'category': 'technical',
        'duration_minutes': 90,
        'passing_score': Decimal('70.00'),
        'is_active': True,
        'created_by': director,
        'profile': profiles[0],
    }
)

# Preguntas para evaluación tech
tech_questions = [
    {'question_text': '¿Cuál es la diferencia principal entre Server-Side Rendering (SSR) y Client-Side Rendering (CSR) en React? ¿En qué casos usarías cada uno?', 'question_type': 'long_text', 'points': Decimal('10.00'), 'order': 1},
    {'question_text': '¿Qué es un closure en JavaScript?', 'question_type': 'short_text', 'points': Decimal('5.00'), 'order': 2},
    {'question_text': 'En una arquitectura de microservicios, ¿cuál patrón resuelve mejor la consistencia de datos distribuidos?', 'question_type': 'multiple_choice', 'options': ['Two-Phase Commit', 'Saga Pattern', 'Event Sourcing', 'CQRS'], 'correct_answer': 'Saga Pattern', 'points': Decimal('5.00'), 'order': 3},
    {'question_text': 'Escribe una función que reciba un array de objetos {name, age} y retorne los nombres de las personas mayores de 25, ordenados alfabéticamente.', 'question_type': 'code', 'points': Decimal('15.00'), 'order': 4},
    {'question_text': '¿Cuándo usarías un índice compuesto vs índices simples en MongoDB?', 'question_type': 'long_text', 'points': Decimal('10.00'), 'order': 5},
    {'question_text': 'Docker permite crear máquinas virtuales completas', 'question_type': 'true_false', 'correct_answer': 'Falso', 'points': Decimal('3.00'), 'order': 6},
    {'question_text': 'Califica tu nivel de dominio en TypeScript', 'question_type': 'scale', 'points': Decimal('2.00'), 'order': 7},
    {'question_text': 'Describe tu experiencia implementando CI/CD pipelines. ¿Qué herramientas has usado y qué retos enfrentaste?', 'question_type': 'essay', 'points': Decimal('10.00'), 'order': 8},
]

if _:  # template was created
    for q in tech_questions:
        EvaluationQuestion.objects.create(template=eval_template_tech, **q)

# Plantilla conductual
eval_template_behav, _ = EvaluationTemplate.objects.get_or_create(
    title='Evaluación Conductual - Liderazgo y Gestión',
    defaults={
        'description': 'Evaluación de competencias conductuales para posiciones de liderazgo. Incluye escenarios situacionales, toma de decisiones y gestión de equipos.',
        'category': 'behavioral',
        'duration_minutes': 60,
        'passing_score': Decimal('75.00'),
        'is_active': True,
        'created_by': director,
    }
)

behav_questions = [
    {'question_text': 'Describe una situación donde tuviste que manejar un conflicto entre miembros de tu equipo. ¿Qué hiciste y cuál fue el resultado?', 'question_type': 'essay', 'points': Decimal('15.00'), 'order': 1},
    {'question_text': 'Tu equipo tiene un deadline crítico pero un miembro clave se reporta enfermo. ¿Cómo priorizas y redistribuyes el trabajo?', 'question_type': 'long_text', 'points': Decimal('15.00'), 'order': 2},
    {'question_text': 'Califica la importancia de la delegación efectiva en el liderazgo', 'question_type': 'rating', 'points': Decimal('5.00'), 'order': 3},
    {'question_text': '¿Cuál consideras tu mayor logro profesional en gestión de equipos?', 'question_type': 'essay', 'points': Decimal('15.00'), 'order': 4},
]

if _:
    for q in behav_questions:
        EvaluationQuestion.objects.create(template=eval_template_behav, **q)

# Plantilla cultural fit
eval_template_cultural, _ = EvaluationTemplate.objects.get_or_create(
    title='Evaluación de Ajuste Cultural',
    defaults={
        'description': 'Evaluación para determinar el ajuste cultural del candidato con la organización y el equipo de trabajo.',
        'category': 'cultural_fit',
        'duration_minutes': 30,
        'passing_score': Decimal('65.00'),
        'is_active': True,
        'created_by': director,
    }
)

# Asignar evaluaciones a candidatos
evaluations_data = [
    # Jorge - eval técnica (completada, buen score)
    {
        'template': eval_template_tech,
        'candidate': candidates[0],
        'status': 'completed',
        'auto_score': Decimal('82.50'),
        'final_score': Decimal('85.00'),
        'manual_score': Decimal('87.50'),
        'passed': True,
        'time_taken_minutes': 75,
        'evaluator_comments': 'Excelente dominio de React y Node.js. Buena comprensión de arquitectura de microservicios. Área de oportunidad en DevOps.',
    },
    # Ana Sofía - eval técnica (completada, score excelente)
    {
        'template': eval_template_tech,
        'candidate': candidates[1],
        'status': 'reviewed',
        'auto_score': Decimal('91.00'),
        'final_score': Decimal('93.00'),
        'manual_score': Decimal('95.00'),
        'passed': True,
        'time_taken_minutes': 65,
        'evaluator_comments': 'Perfil destacado. Dominio profundo de TypeScript y arquitectura frontend. Experiencia sólida en equipos de alto rendimiento.',
    },
    # Miguel Ángel - eval conductual (completada)
    {
        'template': eval_template_behav,
        'candidate': candidates[3],
        'status': 'reviewed',
        'auto_score': Decimal('88.00'),
        'final_score': Decimal('90.00'),
        'manual_score': Decimal('92.00'),
        'passed': True,
        'time_taken_minutes': 50,
        'evaluator_comments': 'Liderazgo excepcional. Experiencia comprobada en gestión de plantas grandes. Visión estratégica clara.',
    },
    # Gabriela - eval cultural (en progreso)
    {
        'template': eval_template_cultural,
        'candidate': candidates[5],
        'status': 'in_progress',
        'auto_score': None,
        'final_score': None,
        'passed': None,
    },
    # Fernanda - eval pendiente
    {
        'template': eval_template_behav,
        'candidate': candidates[4],
        'status': 'pending',
    },
    # Eduardo - eval conductual completada
    {
        'template': eval_template_behav,
        'candidate': candidates[7],
        'status': 'reviewed',
        'auto_score': Decimal('92.00'),
        'final_score': Decimal('94.00'),
        'manual_score': Decimal('96.00'),
        'passed': True,
        'time_taken_minutes': 55,
        'evaluator_comments': 'Candidato excepcional para dirección. Track record impecable en operaciones logísticas a gran escala.',
    },
]

for ev_data in evaluations_data:
    template = ev_data.pop('template')
    candidate = ev_data.pop('candidate')
    ce, created = CandidateEvaluation.objects.get_or_create(
        template=template,
        candidate=candidate,
        defaults={
            **ev_data,
            'assigned_by': director,
            'reviewed_by': supervisor if ev_data.get('status') == 'reviewed' else None,
            'started_at': now - timedelta(days=5) if ev_data.get('status') != 'pending' else None,
            'completed_at': now - timedelta(days=3) if ev_data.get('status') in ('completed', 'reviewed') else None,
            'reviewed_at': now - timedelta(days=1) if ev_data.get('status') == 'reviewed' else None,
            'expires_at': now + timedelta(days=7),
        }
    )
    if created:
        print(f"  -> Eval: {candidate.first_name} - {template.title[:40]} [{ev_data.get('status', 'pending')}]")

print(f"  -> Evaluaciones: {CandidateEvaluation.objects.count()} total")

# ============================================================
# 7. PLANTILLAS DE DOCUMENTOS Y DOCUMENTOS GENERADOS
# ============================================================
print("\n[7/10] Creando documentos...")

# Plantillas
templates_data = [
    {
        'name': 'Reporte Estándar de Perfil',
        'description': 'Plantilla para generar reportes de perfil de reclutamiento para clientes',
        'document_type': 'profile',
        'header_text': 'Bausen Reclutamiento - Reporte de Perfil',
        'footer_text': 'Confidencial - Bausen Reclutamiento © 2026',
        'is_default': True,
        'sections': [
            {'title': 'Información del Puesto', 'fields': ['position_title', 'department', 'location']},
            {'title': 'Requisitos', 'fields': ['education', 'experience', 'skills']},
            {'title': 'Compensación', 'fields': ['salary_range', 'benefits']},
            {'title': 'Candidatos Asignados', 'fields': ['candidates_list', 'match_scores']},
        ],
    },
    {
        'name': 'Reporte Individual de Candidato',
        'description': 'Reporte completo del candidato con evaluaciones y matching',
        'document_type': 'candidate_report',
        'header_text': 'Bausen Reclutamiento - Reporte de Candidato',
        'footer_text': 'Confidencial - Bausen Reclutamiento © 2026',
        'is_default': True,
        'sections': [
            {'title': 'Datos Personales', 'fields': ['name', 'contact', 'location']},
            {'title': 'Experiencia Profesional', 'fields': ['work_history', 'current_position']},
            {'title': 'Formación Académica', 'fields': ['education', 'certifications']},
            {'title': 'Evaluaciones', 'fields': ['scores', 'feedback']},
            {'title': 'Análisis de Compatibilidad', 'fields': ['match_score', 'strengths', 'gaps']},
        ],
    },
    {
        'name': 'Comparación de Candidatos',
        'description': 'Comparativa lado a lado de candidatos para un perfil',
        'document_type': 'comparison',
        'header_text': 'Bausen Reclutamiento - Comparación de Candidatos',
        'footer_text': 'Confidencial © 2026',
        'is_default': True,
        'sections': [
            {'title': 'Resumen Comparativo', 'fields': ['comparison_table']},
            {'title': 'Análisis de Fortalezas', 'fields': ['strengths_comparison']},
            {'title': 'Recomendación', 'fields': ['recommendation_text']},
        ],
    },
    {
        'name': 'Reporte Final de Proceso',
        'description': 'Reporte final de cierre de proceso de reclutamiento',
        'document_type': 'final_report',
        'header_text': 'Bausen Reclutamiento - Reporte Final',
        'footer_text': 'Confidencial © 2026',
        'is_default': True,
    },
    {
        'name': 'Reporte para Cliente',
        'description': 'Reporte ejecutivo del proceso para presentar al cliente',
        'document_type': 'client_report',
        'header_text': 'Bausen Reclutamiento',
        'footer_text': 'Confidencial © 2026',
        'is_default': True,
    },
]

doc_templates = []
for td in templates_data:
    dt, created = DocumentTemplate.objects.get_or_create(
        name=td['name'],
        defaults={**td, 'created_by': director}
    )
    doc_templates.append(dt)
    if created:
        print(f"  -> Plantilla: {dt.name}")

# Documentos generados
gen_docs_data = [
    {'title': f'Reporte - {profiles[0].position_title}', 'template': doc_templates[0], 'profile': profiles[0], 'status': 'completed', 'generation_time': 2.5, 'download_count': 3},
    {'title': f'Reporte - {candidates[0].first_name} {candidates[0].last_name}', 'template': doc_templates[1], 'profile': profiles[0], 'candidate': candidates[0], 'status': 'completed', 'generation_time': 1.8, 'download_count': 2},
    {'title': f'Reporte - {candidates[1].first_name} {candidates[1].last_name}', 'template': doc_templates[1], 'profile': profiles[0], 'candidate': candidates[1], 'status': 'completed', 'generation_time': 1.9, 'download_count': 1},
    {'title': f'Comparación Candidatos - {profiles[3].position_title}', 'template': doc_templates[2], 'profile': profiles[3], 'status': 'completed', 'generation_time': 3.2, 'download_count': 5},
    {'title': f'Reporte Cliente - {clients[3].company_name}', 'template': doc_templates[4], 'profile': profiles[7], 'status': 'completed', 'generation_time': 2.1, 'download_count': 2},
    {'title': f'Reporte - {candidates[7].first_name} {candidates[7].last_name}', 'template': doc_templates[1], 'profile': profiles[7], 'candidate': candidates[7], 'status': 'generating'},
]

for gd in gen_docs_data:
    GeneratedDocument.objects.get_or_create(
        title=gd['title'],
        defaults={**gd, 'generated_by': director}
    )

print(f"  -> Documentos generados: {GeneratedDocument.objects.count()} total")

# ============================================================
# 8. AI ANALYSES & MATCHING
# ============================================================
print("\n[8/10] Creando análisis de IA y matchings...")

# CV Analyses
cv_analyses_data = [
    {
        'candidate': candidates[0],
        'status': 'completed',
        'ai_summary': 'Desarrollador Full Stack con 6 años de experiencia. Fortalezas en React y Node.js. Ha trabajado en empresas de tecnología reconocidas (Globant, Wizeline). Perfil sólido para posiciones senior.',
        'strengths': ['Experiencia en empresas tier-1', 'Stack moderno (React/Node)', 'Metodologías ágiles', 'Trabajo remoto efectivo'],
        'weaknesses': ['Sin experiencia en liderazgo formal de equipos', 'Poca experiencia con GCP'],
        'recommended_positions': ['Full Stack Senior', 'Tech Lead', 'Software Architect'],
        'confidence_score': 0.92,
        'processing_time': 4.5,
    },
    {
        'candidate': candidates[1],
        'status': 'completed',
        'ai_summary': 'Ingeniera de software senior con maestría y 7 años de experiencia. Especialista en frontend con dominio de React/Next.js. Experiencia en Mercado Libre la posiciona fuerte para roles de arquitectura frontend.',
        'strengths': ['Maestría en CS', 'Experiencia en Mercado Libre', 'Dominio TypeScript avanzado', 'Trilingüe'],
        'weaknesses': ['Salary expectations altas', 'Perfil más frontend que fullstack'],
        'recommended_positions': ['Frontend Architect', 'Full Stack Senior', 'Engineering Manager'],
        'confidence_score': 0.95,
        'processing_time': 3.8,
    },
    {
        'candidate': candidates[3],
        'status': 'completed',
        'ai_summary': 'Ejecutivo de manufactura con 15 años de trayectoria en automotriz Tier 1. MBA + Ing. Mecánica. Six Sigma Black Belt. Perfil ideal para gerencia/dirección de planta.',
        'strengths': ['15 años en automotriz Tier 1', 'MBA', 'Six Sigma BB', 'Experiencia con 300+ empleados', 'Resultados medibles en KPIs'],
        'weaknesses': ['Salary expectations en rango alto', 'Posible resistencia a relocation'],
        'recommended_positions': ['Director de Planta', 'VP de Operaciones', 'Gerente de Manufactura'],
        'confidence_score': 0.97,
        'processing_time': 5.2,
    },
    {
        'candidate': candidates[7],
        'status': 'completed',
        'ai_summary': 'Director de logística con 14 años en operaciones de cadena de suministro. Experiencia en DHL y FedEx. MBA de IPADE. Perfil de alto nivel para dirección de operaciones logísticas.',
        'strengths': ['Experiencia DHL/FedEx', 'MBA IPADE', 'Gestión $50M USD', 'Trilingüe', 'KPIs de excelencia (98%+ entregas)'],
        'weaknesses': ['Costo elevado', 'Podría estar sobrecalificado para operaciones medianas'],
        'recommended_positions': ['Director de Operaciones', 'VP Supply Chain', 'COO'],
        'confidence_score': 0.96,
        'processing_time': 4.1,
    },
]

# Limpiar análisis previos para evitar duplicados
CVAnalysis.objects.all().delete()

for cv_data in cv_analyses_data:
    candidate = cv_data.pop('candidate')
    CVAnalysis.objects.get_or_create(
        candidate=candidate,
        defaults={
            **cv_data,
            'analysis_method': 'claude_ai',
            'created_by': director,
            'completed_at': now - timedelta(days=random.randint(2, 15)),
        }
    )

# Matching results
matchings_data = [
    {'candidate': candidates[0], 'profile': profiles[0], 'overall_score': 88, 'technical_skills_score': 90, 'soft_skills_score': 82, 'experience_score': 85, 'education_score': 80, 'location_score': 100, 'salary_score': 92,
     'matching_analysis': 'Excelente match técnico. Domina el stack requerido (React, Node.js, MongoDB). La experiencia de 6 años cumple con los 5 requeridos. El rango salarial está alineado. Área de oportunidad: no tiene experiencia formal como lead.',
     'strengths': ['Stack técnico alineado', 'Experiencia en empresas similares', 'Ubicación compatible', 'Expectativa salarial en rango'],
     'gaps': ['Sin experiencia como tech lead', 'No ha trabajado con GraphQL'],
     'recommendations': 'Candidato recomendado. Programar entrevista técnica y evaluar potencial de liderazgo.'},
    {'candidate': candidates[1], 'profile': profiles[0], 'overall_score': 92, 'technical_skills_score': 95, 'soft_skills_score': 88, 'experience_score': 90, 'education_score': 95, 'location_score': 100, 'salary_score': 78,
     'matching_analysis': 'Match excepcional. Supera requisitos técnicos con maestría. Experiencia en Mercado Libre demuestra capacidad en sistemas de alto tráfico. Único punto: expectativa salarial ligeramente arriba del rango.',
     'strengths': ['Maestría relevante', 'Experiencia enterprise', 'Dominio TypeScript/GraphQL', 'Perfil CDMX'],
     'gaps': ['Expectativa salarial 5-10K sobre rango máximo'],
     'recommendations': 'Candidata top. Negociar salario considerando su perfil premium. Priorizar para entrevista.'},
    {'candidate': candidates[3], 'profile': profiles[3], 'overall_score': 94, 'technical_skills_score': 96, 'soft_skills_score': 92, 'experience_score': 98, 'education_score': 95, 'location_score': 85, 'salary_score': 90,
     'matching_analysis': 'Candidato ideal para la posición de Gerente de Planta. 15 años en automotriz Tier 1, Six Sigma BB, MBA. Supera ampliamente los requisitos de experiencia. Perfil alineado con las necesidades de la nueva planta.',
     'strengths': ['Trayectoria de 15 años en sector', 'Six Sigma Black Belt', 'Gestión de 300+ personas', 'Resultados cuantificables'],
     'gaps': ['Actualmente en Monterrey, requiere relocation a Saltillo', 'Experiencia en aluminio, no en el giro específico del cliente'],
     'recommendations': 'Candidato prioritario. Ofrecer paquete de relocation competitivo. Avanzar a oferta.'},
    {'candidate': candidates[7], 'profile': profiles[7], 'overall_score': 96, 'technical_skills_score': 94, 'soft_skills_score': 95, 'experience_score': 98, 'education_score': 92, 'location_score': 100, 'salary_score': 88,
     'matching_analysis': 'Match excepcional. Director en DHL con 14 años, conoce la región Sureste perfectamente (ya reside en Mérida). MBA de IPADE. Gestión de operaciones de $50M USD supera con creces el scope de la posición.',
     'strengths': ['Ya reside en Mérida', 'Experiencia en DHL/FedEx', 'MBA IPADE', 'Gestión $50M+', 'KPIs de excelencia'],
     'gaps': ['Pacakge salarial cerca del tope', 'Podría buscar posición ejecutiva mayor a mediano plazo'],
     'recommendations': 'CANDIDATO FINALISTA RECOMENDADO. Extender oferta inmediatamente. Incluir plan de crecimiento a VP para retención.'},
    {'candidate': candidates[5], 'profile': profiles[5], 'overall_score': 95, 'technical_skills_score': 97, 'soft_skills_score': 90, 'experience_score': 96, 'education_score': 95, 'location_score': 100, 'salary_score': 88,
     'matching_analysis': 'Perfil regulatorio excepcional. 10 años en sector farmacéutico con experiencia directa en COFEPRIS. Maestría en Farmacéuticas. Ha gestionado 30+ registros sanitarios exitosamente.',
     'strengths': ['10 años en regulatorio farmacéutico', 'Maestría en Farmacéuticas', '30+ registros COFEPRIS', 'Ubicación en León (local)', 'Cero observaciones en auditorías'],
     'gaps': ['Expectativa salarial alineada pero cerca del máximo', 'Experiencia principalmente en genéricos'],
     'recommendations': 'Candidata ideal. Agenda reunión con Director General para entrevista final.'},
    {'candidate': candidates[8], 'profile': profiles[8], 'overall_score': 87, 'technical_skills_score': 90, 'soft_skills_score': 80, 'experience_score': 85, 'education_score': 92, 'location_score': 100, 'salary_score': 90,
     'matching_analysis': 'Buena candidata para Data Scientist Senior. Maestría en Estadística de CIMAT (institución top). Experiencia en credit scoring en BBVA relevante para fintech. Stack técnico alineado.',
     'strengths': ['Maestría CIMAT', 'Experiencia en credit scoring (BBVA)', 'Stack ML completo', 'Ubicación Guadalajara'],
     'gaps': ['Experiencia de 5 años (cumple pero no excede)', 'Fraud detection limitada a Kavak'],
     'recommendations': 'Avanzar a entrevista técnica. Evaluar depth en modelos de scoring crediticio.'},
]

for m_data in matchings_data:
    CandidateProfileMatching.objects.get_or_create(
        candidate=m_data.pop('candidate'),
        profile=m_data.pop('profile'),
        defaults={**m_data, 'analysis_method': 'claude_ai', 'confidence_score': random.uniform(0.85, 0.98), 'created_by': director}
    )

# AI Analysis History
for cand_idx, profile_idx, analysis_type in [(0, 0, 'candidate_matching'), (1, 0, 'candidate_matching'), (3, 3, 'candidate_matching'), (0, None, 'cv_parsing'), (1, None, 'cv_parsing'), (3, None, 'cv_parsing'), (7, None, 'cv_parsing')]:
    AIAnalysisHistory.objects.create(
        analysis_type=analysis_type,
        profile=profiles[profile_idx] if profile_idx is not None else None,
        candidate=candidates[cand_idx],
        input_data={'candidate_id': str(candidates[cand_idx].id), 'profile_id': str(profiles[profile_idx].id) if profile_idx is not None else None},
        output_data={'score': random.randint(80, 98), 'analysis': 'Análisis completado exitosamente'},
        tokens_used=random.randint(1500, 4000),
        processing_time=random.uniform(2.0, 8.0),
        model_used='claude-3-opus-20240229',
        success=True,
        created_by=director,
    )

print(f"  -> CV Analyses: {CVAnalysis.objects.count()}")
print(f"  -> Matchings: {CandidateProfileMatching.objects.count()}")
print(f"  -> AI History: {AIAnalysisHistory.objects.count()}")

# ============================================================
# 9. NOTIFICACIONES
# ============================================================
print("\n[9/10] Creando notificaciones...")

notifications_data = [
    {'recipient': director, 'title': 'Nuevo candidato asignado', 'message': f'Jorge Herrera Castillo ha sido asignado al perfil "Desarrollador Full Stack Senior" para TechNova Solutions.', 'priority': 'normal', 'status': 'read'},
    {'recipient': director, 'title': 'Evaluación completada', 'message': f'Ana Sofía López Martínez completó la evaluación técnica con un score de 93%. Revisión pendiente.', 'priority': 'high', 'status': 'read'},
    {'recipient': director, 'title': 'Candidato finalista - Oferta pendiente', 'message': f'Eduardo Castañeda Ruiz ha pasado a etapa de finalista para Director de Operaciones en Logística Integral del Sureste. Se requiere aprobar la oferta.', 'priority': 'urgent', 'status': 'sent'},
    {'recipient': director, 'title': 'Deadline próximo', 'message': f'El perfil "Gerente de Planta" para Grupo Industrial Monterrey vence el 30 de abril. Hay 1 candidato en entrevistas.', 'priority': 'high', 'status': 'sent'},
    {'recipient': supervisor, 'title': 'Nuevo perfil asignado', 'message': f'Se te ha asignado el perfil "Desarrollador Full Stack Senior" para TechNova Solutions. Prioridad: Alta.', 'priority': 'normal', 'status': 'read'},
    {'recipient': supervisor, 'title': 'CV recibido para revisión', 'message': f'Ricardo Sánchez Flores aplicó al perfil "Data Engineer". Por favor revisa su CV y programa screening.', 'priority': 'normal', 'status': 'sent'},
    {'recipient': sup2, 'title': 'Recordatorio de entrevista', 'message': f'Mañana a las 10:00 AM tienes agendada entrevista con Gabriela Mendoza para la posición de Gerente de Asuntos Regulatorios.', 'priority': 'high', 'status': 'sent'},
    {'recipient': sup2, 'title': 'Evaluación pendiente de revisión', 'message': f'La evaluación conductual de Fernanda Ríos ha sido asignada y está pendiente de completar. Fecha límite: 7 días.', 'priority': 'normal', 'status': 'pending'},
    {'recipient': sup3, 'title': 'Nuevo cliente asignado', 'message': f'Se te asignó el cliente Farmacéutica del Bajío. Contacto: Dr. Roberto Medina. Por favor agenda reunión de kick-off.', 'priority': 'normal', 'status': 'read'},
    {'recipient': director, 'title': 'Reporte mensual disponible', 'message': 'El reporte consolidado de marzo 2026 está disponible. Resumen: 10 perfiles activos, 13 candidatos en proceso, 6 evaluaciones realizadas.', 'priority': 'low', 'status': 'pending'},
    {'recipient': director, 'title': 'Matching completado por IA', 'message': f'Se completó el matching de Diana Salazar con Data Scientist Senior (FinServ Capital). Score: 87%. Ver detalles.', 'priority': 'normal', 'status': 'sent'},
    {'recipient': supervisor, 'title': 'Candidato retirado', 'message': 'Un candidato se retiró del proceso de QA Automation Lead. Se recomienda buscar reemplazos.', 'priority': 'high', 'status': 'pending'},
]

for n_data in notifications_data:
    Notification.objects.create(
        **n_data,
        notification_type='in_app',
        read_at=now - timedelta(hours=random.randint(1, 48)) if n_data['status'] == 'read' else None,
        sent_at=now - timedelta(hours=random.randint(1, 72)) if n_data['status'] in ('sent', 'read') else None,
    )

# Preferencias de notificación
for user in all_users:
    NotificationPreference.objects.get_or_create(
        user=user,
        defaults={
            'email_notifications_enabled': True,
            'in_app_notifications_enabled': True,
        }
    )

print(f"  -> Notificaciones: {Notification.objects.count()}")
print(f"  -> Preferencias: {NotificationPreference.objects.count()}")

# ============================================================
# 10. RESUMEN FINAL
# ============================================================
print("\n[10/10] Verificación final...")
print("=" * 60)
print(f"  Usuarios:           {User.objects.count()}")
print(f"  Clientes:           {Client.objects.count()}")
print(f"  Perfiles:           {Profile.objects.count()}")
print(f"  Candidatos:         {Candidate.objects.count()}")
print(f"  Aplicaciones:       {CandidateProfile.objects.count()}")
print(f"  Eval. Templates:    {EvaluationTemplate.objects.count()}")
print(f"  Eval. Preguntas:    {EvaluationQuestion.objects.count()}")
print(f"  Evaluaciones:       {CandidateEvaluation.objects.count()}")
print(f"  Doc. Templates:     {DocumentTemplate.objects.count()}")
print(f"  Docs Generados:     {GeneratedDocument.objects.count()}")
print(f"  CV Analyses:        {CVAnalysis.objects.count()}")
print(f"  Matchings:          {CandidateProfileMatching.objects.count()}")
print(f"  AI History:         {AIAnalysisHistory.objects.count()}")
print(f"  Notificaciones:     {Notification.objects.count()}")
print(f"  Notif. Prefs:       {NotificationPreference.objects.count()}")
print("=" * 60)
print("[OK] DATOS FICTICIOS INSERTADOS EXITOSAMENTE")
print("=" * 60)

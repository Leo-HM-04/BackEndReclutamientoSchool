# -*- coding: utf-8 -*-
"""
Repara los datos con '??' en MongoDB actualizando los registros
con los valores correctos (con acentos) desde las listas de seed.
"""
import os
import sys
import django
from datetime import date
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.clients.models import Client
from apps.profiles.models import Profile
from apps.candidates.models import Candidate

# ──────────────────────────────────────────────
# 1. CLIENTES  (clave: rfc)
# ──────────────────────────────────────────────
clients_fix = {
    'TNS210415ABC': {
        'company_name': 'TechNova Solutions S.A. de C.V.',
        'industry': 'Tecnología de la Información',
        'contact_name': 'Alejandro Fuentes',
        'contact_position': 'Director de Recursos Humanos',
        'address_street': 'Av. Paseo de la Reforma 505, Piso 12',
        'address_city': 'Ciudad de México',
        'address_state': 'CDMX',
        'notes': 'Cliente premium. Solicitan perfiles tech senior. Contrato anual.',
    },
    'GIM190820DEF': {
        'company_name': 'Grupo Industrial Monterrey S.A.',
        'industry': 'Manufactura',
        'contact_name': 'María Elena Garza',
        'contact_position': 'Gerente de Talento',
        'address_street': 'Blvd. Antonio L. Rodríguez 2500',
        'address_city': 'Monterrey',
        'address_state': 'Nuevo León',
        'notes': 'Expansión a nueva planta en 2026. Necesitan perfiles de ingeniería y manufactura.',
    },
    'FDB150312GHI': {
        'company_name': 'Farmacéutica del Bajío S.A. de C.V.',
        'industry': 'Farmacéutica',
        'contact_name': 'Dr. Roberto Medina',
        'contact_position': 'Director General',
        'address_street': 'Blvd. Campestre 301, Col. Jardines del Moral',
        'address_city': 'León',
        'address_state': 'Guanajuato',
        'notes': 'Buscan perfiles regulatorios y de calidad. Estándares muy altos.',
    },
    'LIS180605JKL': {
        'company_name': 'Logística Integral del Sureste S.A.',
        'industry': 'Logística y Transporte',
        'contact_name': 'Carmen Velázquez',
        'contact_position': 'Coordinadora de RRHH',
        'address_street': 'Calle 60 No. 345 x 23 y 25, Centro',
        'address_city': 'Mérida',
        'address_state': 'Yucatán',
        'notes': 'Crecimiento acelerado. Abriendo centros de distribución en Cancún y Villahermosa.',
    },
    'FSC200901MNO': {
        'company_name': 'FinServ Capital S.A.P.I. de C.V.',
        'industry': 'Servicios Financieros',
        'contact_name': 'Ing. Patricia Domínguez',
        'contact_position': 'VP de Operaciones',
        'address_street': 'Av. Américas 1536, Col. Country Club',
        'address_city': 'Guadalajara',
        'address_state': 'Jalisco',
        'notes': 'Fintech en expansión. Buscan talento en data science, compliance y desarrollo.',
    },
}

print("-- Reparando Clientes --")
for rfc, fields in clients_fix.items():
    updated = Client.objects.filter(rfc=rfc).update(**fields)
    status = "OK" if updated else "no encontrado"
    print(f"  {rfc}: {status}")

# ──────────────────────────────────────────────
# 2. PERFILES  (clave: position_title aproximado con ??)
# ──────────────────────────────────────────────
# Mapa: fragmento identificable (sin acentos) → datos correctos
profiles_fix = [
    {
        'match_title': 'Desarrollador Full Stack Senior',
        'fields': {
            'position_title': 'Desarrollador Full Stack Senior',
            'position_description': 'Buscamos un desarrollador Full Stack Senior con experiencia en React, Node.js y bases de datos NoSQL. El candidato liderará el desarrollo de nuestra plataforma SaaS de gestión empresarial, trabajando con un equipo de 8 desarrolladores. Se requiere experiencia en arquitectura de microservicios y CI/CD.',
            'department': 'Ingeniería de Software',
            'education_level': 'Licenciatura en Ingeniería de Software o afín',
            'soft_skills': ['Liderazgo técnico', 'Comunicación efectiva', 'Trabajo en equipo', 'Resolución de problemas'],
            'benefits': 'Seguro de gastos médicos mayores, vales de despensa, home office 2 días, bono trimestral por objetivos, capacitación continua, horario flexible.',
        },
    },
    {
        'match_title': 'Data Engineer',
        'fields': {
            'position_title': 'Data Engineer',
            'position_description': 'Responsable de diseñar, construir y mantener pipelines de datos escalables. Trabajará con grandes volúmenes de datos (Big Data) para generar insights de negocio. Experiencia en ETL, data warehousing y herramientas de visualización.',
            'education_level': 'Licenciatura en Ciencias de la Computación, Matemáticas o afín',
            'soft_skills': ['Pensamiento analítico', 'Autogestión', 'Documentación'],
            'benefits': '100% remoto, seguro médico, bono anual, equipo de trabajo, coworking opcional.',
        },
    },
    {
        'match_title': 'QA Automation Lead',
        'fields': {
            'position_title': 'QA Automation Lead',
            'position_description': 'Líder de automatización de pruebas. Definir estrategia de testing, implementar frameworks de automatización y coordinar equipo de QA. Experiencia con Selenium, Cypress, y pipelines CI/CD.',
            'education_level': 'Licenciatura en Sistemas o afín',
            'soft_skills': ['Liderazgo', 'Atención al detalle', 'Comunicación'],
            'benefits': 'Seguro médico, vales de despensa, home office 3 días, certificaciones pagadas.',
        },
    },
    {
        'match_title': 'Gerente de Planta',
        'fields': {
            'position_title': 'Gerente de Planta',
            'position_description': 'Gerente para nueva planta de manufactura automotriz. Responsable de la operación completa: producción, calidad, mantenimiento, seguridad y gestión de personal (200+ operadores). Experiencia indispensable en industria automotriz Tier 1.',
            'education_level': 'Ingeniería Industrial o Mecánica, MBA deseable',
            'soft_skills': ['Liderazgo estratégico', 'Gestión de equipos', 'Negociación', 'Toma de decisiones bajo presión'],
            'benefits': 'Auto utilitario, bono anual 3 meses, seguro médico premium, relocation package, SGMM familia, plan de pensiones.',
        },
    },
    {
        'match_title': 'Ingeniero de Calidad Sr.',
        'fields': {
            'position_title': 'Ingeniero de Calidad Sr.',
            'position_description': 'Ingeniero de calidad senior para asegurar estándares automotrices. Responsable de auditorías, gestión de no conformidades, AMEF, planes de control y relación con clientes para resolución de reclamaciones.',
            'education_level': 'Ingeniería Industrial, Mecánica o afín',
            'soft_skills': ['Orientación a resultados', 'Comunicación con clientes', 'Análisis de datos'],
            'benefits': 'Seguro médico, vales de despensa, bono por desempeño, transporte.',
        },
    },
    {
        'match_title': 'Gerente de Asuntos Regulatorios',
        'fields': {
            'position_title': 'Gerente de Asuntos Regulatorios',
            'position_description': 'Responsable de la estrategia regulatoria ante COFEPRIS para registros sanitarios de medicamentos genéricos y patentes. Gestión de expedientes, renovaciones, y cumplimiento normativo NOM-059, NOM-164.',
            'department': 'Asuntos Regulatorios',
            'education_level': 'Químico Farmacéutico Biólogo o afín, Maestría deseable',
            'soft_skills': ['Negociación', 'Gestión de proyectos', 'Atención al detalle', 'Comunicación con autoridades'],
            'benefits': 'Seguro médico premium, bono anual, auto utilitario, comedor subsidiado.',
        },
    },
    {
        'match_title': 'Analista de Control de Calidad',
        'fields': {
            'position_title': 'Analista de Control de Calidad',
            'position_description': 'Analista para laboratorio de control de calidad farmacéutico. Realización de pruebas fisicoquímicas y microbiológicas de materias primas y producto terminado. Manejo de HPLC, GC, UV-Vis y espectrofotometría.',
            'education_level': 'Químico, QFB o Ingeniero Químico',
            'soft_skills': ['Meticulosidad', 'Trabajo en equipo', 'Documentación'],
            'benefits': 'Seguro médico, transporte, comedor, bono trimestral.',
        },
    },
    {
        'match_title': 'Director de Operaciones',
        'fields': {
            'position_title': 'Director de Operaciones Logísticas',
            'position_description': 'Director para supervisar todas las operaciones logísticas en la región Sureste. Gestión de 3 centros de distribución, flotilla de 50+ unidades, y equipo de 150 personas. KPIs de entrega, costos y satisfacción del cliente.',
            'department': 'Dirección de Operaciones',
            'education_level': 'Ingeniería Industrial o Logística, MBA deseable',
            'soft_skills': ['Liderazgo ejecutivo', 'Visión estratégica', 'Gestión del cambio', 'Orientación al cliente'],
            'benefits': 'Auto ejecutivo, bono anual 4 meses, stock options, seguro premium, relocation.',
        },
    },
    {
        'match_title': 'Data Scientist Senior',
        'fields': {
            'position_title': 'Data Scientist Senior',
            'position_description': 'Científico de datos senior para modelos de scoring crediticio y detección de fraude. Implementación de modelos ML en producción, análisis predictivo y reporting ejecutivo. Experiencia en sector financiero indispensable.',
            'education_level': 'Maestría en Ciencias de Datos, Estadística, Matemáticas o afín',
            'soft_skills': ['Comunicación de resultados', 'Pensamiento crítico', 'Storytelling con datos'],
            'benefits': '100% remoto, seguro médico, bono variable, equipo de cómputo, capacitaciones.',
        },
    },
    {
        'match_title': 'Compliance Officer',
        'fields': {
            'position_title': 'Compliance Officer',
            'position_description': 'Oficial de cumplimiento normativo para fintech. Responsable de PLD/FT, regulación CNBV/CONDUSEF, políticas KYC/AML, y reportes regulatorios. Experiencia en instituciones financieras reguladas.',
            'education_level': 'Derecho, Finanzas o afín con certificación PLD',
            'soft_skills': ['Ética profesional', 'Atención al detalle', 'Comunicación con reguladores', 'Gestión documental'],
            'benefits': 'Seguro médico, bono semestral, home office 2 días, capacitación continua.',
        },
    },
]

print("\n-- Reparando Perfiles --")
for item in profiles_fix:
    # Busca por fragmento del título (los ?? pueden estar en el stored value)
    qs = Profile.objects.filter(position_title__icontains=item['match_title'][:15])
    if not qs.exists():
        print(f"  no encontrado: {item['match_title']}")
        continue
    updated = qs.update(**item['fields'])
    print(f"  OK {item['fields']['position_title']} ({updated} registro/s)")

# ──────────────────────────────────────────────
# 3. CANDIDATOS  (clave: email — nombres/ciudades con acentos)
# ──────────────────────────────────────────────
candidates_fix = {
    'jorge.herrera@gmail.com': {
        'first_name': 'Jorge',
        'last_name': 'Herrera Castillo',
        'city': 'Ciudad de México',
        'state': 'CDMX',
        'current_position': 'Full Stack Developer',
        'current_company': 'Globant México',
        'education_level': 'Licenciatura en Ingeniería en Computación',
        'university': 'UNAM - Facultad de Ingeniería',
        'degree': 'Ing. en Computación',
    },
    'anasofia.lopez@outlook.com': {
        'first_name': 'Ana Sofía',
        'last_name': 'López Martínez',
        'city': 'Ciudad de México',
        'state': 'CDMX',
        'current_position': 'Senior Frontend Engineer',
        'current_company': 'Mercado Libre',
        'education_level': 'Maestría en Ciencias Computacionales',
        'university': 'Tec de Monterrey',
    },
    'ricardo.sanchez.dev@gmail.com': {
        'first_name': 'Ricardo',
        'last_name': 'Sánchez Flores',
        'city': 'Guadalajara',
        'state': 'Jalisco',
        'current_position': 'Data Engineer',
        'current_company': 'Oracle',
        'education_level': 'Licenciatura en Matemáticas Aplicadas',
        'university': 'Universidad de Guadalajara',
        'degree': 'Lic. Matemáticas Aplicadas',
    },
    'matorres@protonmail.com': {
        'first_name': 'Miguel Ángel',
        'last_name': 'Torres Gutiérrez',
        'city': 'Monterrey',
        'state': 'Nuevo León',
        'current_position': 'Subdirector de Planta',
        'current_company': 'Nemak S.A.',
        'education_level': 'MBA + Ingeniería Mecánica',
        'university': 'ITESM Campus Monterrey',
        'degree': 'Ing. Mecánico Administrador / MBA',
    },
    'fernanda.rios@yahoo.com': {
        'first_name': 'Fernanda',
        'last_name': 'Ríos Navarro',
        'city': 'San Pedro Garza García',
        'state': 'Nuevo León',
        'current_position': 'Gerente de Calidad',
        'current_company': 'Metalsa',
        'education_level': 'Ingeniería Industrial',
        'university': 'Universidad Autónoma de Nuevo León',
        'degree': 'Ing. Industrial',
    },
    'gmendoza.farma@gmail.com': {
        'first_name': 'Gabriela',
        'last_name': 'Mendoza Arriaga',
        'city': 'León',
        'state': 'Guanajuato',
        'current_position': 'Gerente de Asuntos Regulatorios',
        'current_company': 'Laboratorios Sophia',
        'education_level': 'Maestría en Ciencias Farmacéuticas',
        'university': 'Universidad de Guanajuato',
        'degree': 'QFB / M.C. Farmacéuticas',
    },
    'luisenrique.vp@gmail.com': {
        'first_name': 'Luis Enrique',
        'last_name': 'Vargas Peña',
        'city': 'Irapuato',
        'state': 'Guanajuato',
        'current_position': 'Analista de Control de Calidad',
        'current_company': 'PiSA Farmacéutica',
        'education_level': 'Químico Farmacéutico Biólogo',
        'university': 'Universidad de La Salle Bajío',
        'degree': 'QFB',
    },
    'ecastaneda.log@gmail.com': {
        'first_name': 'Eduardo',
        'last_name': 'Castañeda Ruiz',
        'city': 'Mérida',
        'state': 'Yucatán',
        'current_position': 'Director Regional de Logística',
        'current_company': 'DHL Supply Chain',
        'education_level': 'MBA + Ing. Industrial',
        'university': 'IPADE Business School / ITESM',
        'degree': 'Ing. Industrial / MBA',
    },
    'diana.salazar.ds@gmail.com': {
        'first_name': 'Diana',
        'last_name': 'Salazar Aguilar',
        'city': 'Guadalajara',
        'state': 'Jalisco',
        'current_position': 'Data Scientist',
        'current_company': 'Kavak',
        'education_level': 'Maestría en Estadística Aplicada',
        'university': 'CIMAT',
        'degree': 'M.C. Estadística',
    },
    'arturo.delgado.compliance@gmail.com': {
        'first_name': 'Arturo',
        'last_name': 'Delgado Navarro',
        'city': 'Zapopan',
        'state': 'Jalisco',
        'current_position': 'Oficial de Cumplimiento',
        'current_company': 'Konfío',
        'education_level': 'Licenciatura en Derecho, Certificación PLD/FT',
        'university': 'Universidad Panamericana',
        'degree': 'Lic. Derecho',
    },
    'valeria.ortiz.qa@gmail.com': {
        'first_name': 'Valeria',
        'last_name': 'Ortiz Bernal',
        'city': 'Querétaro',
        'state': 'Querétaro',
        'current_position': 'QA Lead',
        'current_company': 'Softtek',
        'education_level': 'Ingeniería en Sistemas Computacionales',
        'university': 'ITESM Campus Querétaro',
        'degree': 'ISC',
    },
    'sebastian.morales@live.com': {
        'first_name': 'Sebastián',
        'last_name': 'Morales Cruz',
        'city': 'Ciudad de México',
        'state': 'CDMX',
        'current_position': 'Ingeniero de Calidad',
        'current_company': 'Ternium',
        'education_level': 'Ingeniería Mecánica',
        'university': 'IPN - ESIME',
        'degree': 'Ing. Mecánico',
    },
    'mariana.jimenez.qfb@gmail.com': {
        'first_name': 'Mariana',
        'last_name': 'Jiménez Ochoa',
        'city': 'Celaya',
        'state': 'Guanajuato',
        'current_position': 'Analista QC',
        'current_company': 'Laboratorios Silanes',
        'education_level': 'Químico Farmacéutico Biólogo',
        'university': 'Universidad de Guanajuato',
        'degree': 'QFB',
    },
}

print("\n-- Reparando Candidatos --")
for email, fields in candidates_fix.items():
    updated = Candidate.objects.filter(email=email).update(**fields)
    status = "OK" if updated else "no encontrado"
    print(f"  {email}: {status}")

print("\nReparacion completada.")
print("\nVerificación rápida:")
for c in Client.objects.all():
    print(f"  {c.company_name} | {c.contact_name} | {c.industry}")

print("\nVerificación candidatos corregidos:")
for email in candidates_fix:
    candidate = Candidate.objects.filter(email=email).first()
    if candidate:
        print(f"  {candidate.email} | {candidate.first_name} {candidate.last_name}")

"""
Generador de PDF del Reporte Interno para adjuntar al correo semanal.
Replica el diseño exacto del frontend (jsPDF) usando ReportLab.
Incluye: KPIs, detalle de clientes, perfiles, candidatos, estancados.
"""

import base64
import logging
from io import BytesIO
from datetime import timedelta
from django.utils import timezone
from django.db.models import Count

logger = logging.getLogger(__name__)


# ════════════════════════════════════════════════════════════════════════════
# COLORES (mismos que el frontend)
# ════════════════════════════════════════════════════════════════════════════
class Colors:
    PRIMARY = (0, 51, 160)        # #0033A0
    PRIMARY_LT = (59, 130, 246)   # #3B82F6
    SUCCESS = (16, 185, 129)      # #10B981
    WARNING = (245, 158, 11)      # #F59E0B
    ERROR = (239, 68, 68)         # #EF4444
    PURPLE = (139, 92, 246)       # #8B5CF6
    ORANGE = (249, 115, 22)       # #F97316
    WHITE = (255, 255, 255)
    GRAY_900 = (17, 24, 39)
    GRAY_800 = (31, 41, 55)
    GRAY_700 = (55, 65, 81)
    GRAY_600 = (75, 85, 99)
    GRAY_500 = (107, 114, 128)
    GRAY_400 = (156, 163, 175)
    GRAY_300 = (209, 213, 219)
    GRAY_200 = (229, 231, 235)
    GRAY_100 = (243, 244, 246)
    GRAY_50 = (249, 250, 251)


def _status_color(status: str) -> tuple:
    """Color según el estado (igual que frontend)."""
    s = (status or '').lower()
    if 'complet' in s or s in ('hired', 'accepted'):
        return Colors.SUCCESS
    if s in ('cancelled', 'rejected'):
        return Colors.ERROR
    if s in ('pending', 'screening', 'new', 'applied'):
        return Colors.WARNING
    if 'interview' in s or s in ('shortlisted', 'finalists'):
        return Colors.PURPLE
    if 'offer' in s:
        return Colors.ORANGE
    if s in ('in_progress', 'approved', 'qualified'):
        return Colors.PRIMARY_LT
    return Colors.GRAY_500


def _status_label(status: str) -> str:
    """Etiqueta legible del estado."""
    labels = {
        'draft': 'Borrador', 'pending': 'Pendiente', 'approved': 'Aprobado',
        'in_progress': 'En Proceso', 'candidates_found': 'Candidatos', 'in_evaluation': 'Evaluación',
        'in_interview': 'Entrevistas', 'finalists': 'Finalistas', 'completed': 'Completado',
        'cancelled': 'Cancelado', 'new': 'Nuevo', 'screening': 'Revisión', 'qualified': 'Calificado',
        'shortlisted': 'Preselección', 'interview': 'Entrevista', 'interview_scheduled': 'Entrevista Prog.',
        'interviewed': 'Entrevistado', 'offer': 'Oferta', 'offered': 'Ofertado', 'hired': 'Contratado',
        'rejected': 'Rechazado', 'withdrawn': 'Retirado', 'applied': 'Aplicó', 'accepted': 'Aceptado',
    }
    return labels.get(status, status or 'N/A')


def generate_internal_report_pdf():
    """
    Genera el PDF del reporte interno con el mismo diseño del frontend.
    
    Returns:
        bytes: Contenido del PDF en bytes, o None si falla.
    """
    logger.warning("Generador backend de reporte interno deshabilitado. Usar generador de frontend vía /api/internal-report-pdf")
    return None

    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.lib.units import mm
        from reportlab.pdfgen import canvas as pdfcanvas
        from reportlab.platypus import (
            SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
        )
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
        from reportlab.lib.utils import ImageReader
        from reportlab.graphics.shapes import Drawing, Rect
        from reportlab.graphics import renderPDF

        from apps.profiles.models import Profile, ProfileStatusHistory
        from apps.candidates.models import Candidate, CandidateProfile
        from apps.clients.models import Client

        # Importar logo
        try:
            from apps.backups.pdf_assets import BAUSEN_LOGO_BASE64
        except ImportError:
            BAUSEN_LOGO_BASE64 = None

        today = timezone.now()
        fecha_gen = today.strftime('%d de %B de %Y').replace(
            'January', 'enero').replace('February', 'febrero').replace('March', 'marzo').replace(
            'April', 'abril').replace('May', 'mayo').replace('June', 'junio').replace(
            'July', 'julio').replace('August', 'agosto').replace('September', 'septiembre').replace(
            'October', 'octubre').replace('November', 'noviembre').replace('December', 'diciembre')

        # Decodificar logo
        logo_reader = None
        if BAUSEN_LOGO_BASE64:
            try:
                logo_data = BAUSEN_LOGO_BASE64.split(',')[1] if ',' in BAUSEN_LOGO_BASE64 else BAUSEN_LOGO_BASE64
                logo_bytes = base64.b64decode(logo_data)
                logo_reader = ImageReader(BytesIO(logo_bytes))
            except Exception:
                logo_reader = None

        # Colores ReportLab
        PRIMARY = colors.Color(Colors.PRIMARY[0]/255, Colors.PRIMARY[1]/255, Colors.PRIMARY[2]/255)
        PRIMARY_LT = colors.Color(Colors.PRIMARY_LT[0]/255, Colors.PRIMARY_LT[1]/255, Colors.PRIMARY_LT[2]/255)
        SUCCESS = colors.Color(Colors.SUCCESS[0]/255, Colors.SUCCESS[1]/255, Colors.SUCCESS[2]/255)
        WARNING = colors.Color(Colors.WARNING[0]/255, Colors.WARNING[1]/255, Colors.WARNING[2]/255)
        ERROR = colors.Color(Colors.ERROR[0]/255, Colors.ERROR[1]/255, Colors.ERROR[2]/255)
        PURPLE = colors.Color(Colors.PURPLE[0]/255, Colors.PURPLE[1]/255, Colors.PURPLE[2]/255)
        ORANGE = colors.Color(Colors.ORANGE[0]/255, Colors.ORANGE[1]/255, Colors.ORANGE[2]/255)
        GRAY_50 = colors.Color(Colors.GRAY_50[0]/255, Colors.GRAY_50[1]/255, Colors.GRAY_50[2]/255)
        GRAY_100 = colors.Color(Colors.GRAY_100[0]/255, Colors.GRAY_100[1]/255, Colors.GRAY_100[2]/255)
        GRAY_200 = colors.Color(Colors.GRAY_200[0]/255, Colors.GRAY_200[1]/255, Colors.GRAY_200[2]/255)
        GRAY_300 = colors.Color(Colors.GRAY_300[0]/255, Colors.GRAY_300[1]/255, Colors.GRAY_300[2]/255)
        GRAY_500 = colors.Color(Colors.GRAY_500[0]/255, Colors.GRAY_500[1]/255, Colors.GRAY_500[2]/255)
        GRAY_600 = colors.Color(Colors.GRAY_600[0]/255, Colors.GRAY_600[1]/255, Colors.GRAY_600[2]/255)
        GRAY_700 = colors.Color(Colors.GRAY_700[0]/255, Colors.GRAY_700[1]/255, Colors.GRAY_700[2]/255)
        GRAY_800 = colors.Color(Colors.GRAY_800[0]/255, Colors.GRAY_800[1]/255, Colors.GRAY_800[2]/255)
        GRAY_900 = colors.Color(Colors.GRAY_900[0]/255, Colors.GRAY_900[1]/255, Colors.GRAY_900[2]/255)

        page_width, page_height = letter
        MARGIN = 12 * mm
        HEADER_HEIGHT = 28 * mm
        FOOTER_HEIGHT = 10 * mm

        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=MARGIN,
            leftMargin=MARGIN,
            topMargin=HEADER_HEIGHT + 3 * mm,
            bottomMargin=FOOTER_HEIGHT + 3 * mm,
        )
        content_width = page_width - 2 * MARGIN

        # ═══════════════════════════════════════
        # CALLBACKS HEADER / FOOTER
        # ═══════════════════════════════════════
        page_info = {'page': 0}

        def _draw_header(canvas_obj, doc_obj):
            canvas_obj.saveState()
            # Fondo blanco
            canvas_obj.setFillColor(colors.white)
            canvas_obj.rect(0, page_height - HEADER_HEIGHT, page_width, HEADER_HEIGHT, fill=1, stroke=0)

            # Logo
            if logo_reader:
                try:
                    logo_h = 11 * mm
                    logo_w = logo_h * 3.46
                    canvas_obj.drawImage(logo_reader, MARGIN, page_height - 18 * mm, 
                                        width=logo_w, height=logo_h, mask='auto', preserveAspectRatio=True)
                except Exception:
                    canvas_obj.setFont('Helvetica-Bold', 14)
                    canvas_obj.setFillColor(PRIMARY)
                    canvas_obj.drawString(MARGIN, page_height - 14 * mm, 'BAUSEN')
            else:
                canvas_obj.setFont('Helvetica-Bold', 14)
                canvas_obj.setFillColor(PRIMARY)
                canvas_obj.drawString(MARGIN, page_height - 14 * mm, 'BAUSEN')

            # Título central
            canvas_obj.setFont('Helvetica-Bold', 14)
            canvas_obj.setFillColor(GRAY_900)
            canvas_obj.drawCentredString(page_width / 2, page_height - 11 * mm, 'REPORTE INTERNO')

            # Subtítulo
            canvas_obj.setFont('Helvetica', 8)
            canvas_obj.setFillColor(GRAY_600)
            canvas_obj.drawCentredString(page_width / 2, page_height - 16 * mm, 
                                        'Directores y Supervisores - Documento Confidencial')

            # Fecha
            canvas_obj.setFont('Helvetica', 7)
            canvas_obj.setFillColor(GRAY_500)
            canvas_obj.drawRightString(page_width - MARGIN, page_height - 22 * mm, fecha_gen)

            # Línea azul
            canvas_obj.setFillColor(PRIMARY)
            canvas_obj.rect(0, page_height - HEADER_HEIGHT, page_width, 1.5 * mm, fill=1, stroke=0)
            canvas_obj.restoreState()

        def _draw_footer(canvas_obj, doc_obj):
            page_info['page'] += 1
            canvas_obj.saveState()

            # Línea separadora
            canvas_obj.setStrokeColor(GRAY_300)
            canvas_obj.setLineWidth(0.3)
            canvas_obj.line(MARGIN, FOOTER_HEIGHT + 1 * mm, page_width - MARGIN, FOOTER_HEIGHT + 1 * mm)

            # Texto footer
            canvas_obj.setFont('Helvetica', 6)
            canvas_obj.setFillColor(GRAY_500)
            canvas_obj.drawString(MARGIN, FOOTER_HEIGHT - 3 * mm, 'BAUSEN | Sistema de Gestión de Talento')
            
            canvas_obj.setFont('Helvetica-Oblique', 6)
            canvas_obj.drawCentredString(page_width / 2, FOOTER_HEIGHT - 3 * mm, 
                                        'Documento confidencial - Solo para uso interno')

            canvas_obj.setFont('Helvetica', 6)
            canvas_obj.drawRightString(page_width - MARGIN, FOOTER_HEIGHT - 3 * mm, 
                                       f'Página {page_info["page"]}')
            canvas_obj.restoreState()

        def on_page(canvas_obj, doc_obj):
            _draw_header(canvas_obj, doc_obj)
            _draw_footer(canvas_obj, doc_obj)

        # ═══════════════════════════════════════
        # ESTILOS
        # ═══════════════════════════════════════
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(
            name='SectionTitle', 
            fontName='Helvetica-Bold', 
            fontSize=9, 
            textColor=colors.white,
            backColor=PRIMARY,
            spaceBefore=8,
            spaceAfter=3,
            leftIndent=4,
            rightIndent=4,
        ))
        styles.add(ParagraphStyle(name='CellText', fontSize=6.5, leading=8, textColor=GRAY_800))
        styles.add(ParagraphStyle(name='CellBold', fontSize=6.5, leading=8, fontName='Helvetica-Bold', textColor=GRAY_800))
        styles.add(ParagraphStyle(name='CellCenter', fontSize=6.5, leading=8, textColor=GRAY_800, alignment=TA_CENTER))
        styles.add(ParagraphStyle(name='KPIValue', fontSize=12, fontName='Helvetica-Bold', alignment=TA_CENTER))
        styles.add(ParagraphStyle(name='KPILabel', fontSize=5.5, fontName='Helvetica-Bold', textColor=GRAY_700, alignment=TA_CENTER))
        styles.add(ParagraphStyle(name='KPISub', fontSize=4.5, textColor=GRAY_500, alignment=TA_CENTER))
        styles.add(ParagraphStyle(name='SubSectionTitle', fontSize=7, fontName='Helvetica-Bold', textColor=GRAY_700, spaceBefore=6, spaceAfter=2))

        elements = []

        # ═══════════════════════════════════════
        # RECOPILAR DATOS
        # ═══════════════════════════════════════
        total_clients = Client.objects.filter(is_active=True).count()
        total_candidates = Candidate.objects.count()
        total_profiles = Profile.objects.count()
        completed_profiles = Profile.objects.filter(status=Profile.STATUS_COMPLETED).count()
        active_profiles = Profile.objects.exclude(
            status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
        ).count()
        hired_candidates = Candidate.objects.filter(status=Candidate.STATUS_HIRED).count()
        compliance_rate = round((completed_profiles / total_profiles * 100), 1) if total_profiles > 0 else 0

        # Perfiles por estado
        profiles_by_status = {}
        for item in Profile.objects.values('status').annotate(count=Count('id')):
            profiles_by_status[item['status']] = item['count']

        # Candidatos por estado
        candidates_by_status = {}
        for item in Candidate.objects.values('status').annotate(count=Count('id')):
            candidates_by_status[item['status']] = item['count']

        # ═══════════════════════════════════════
        # SECCIÓN: KPIs DASHBOARD (7 tarjetas)
        # ═══════════════════════════════════════
        kpi_items = [
            {'label': 'Clientes', 'value': str(total_clients), 'sub': 'Activos', 'color': SUCCESS},
            {'label': 'Perfiles', 'value': str(total_profiles), 'sub': 'Total', 'color': PRIMARY},
            {'label': 'Activos', 'value': str(active_profiles), 'sub': 'Perfiles', 'color': PRIMARY_LT},
            {'label': 'Completados', 'value': str(completed_profiles), 'sub': 'Perfiles', 'color': ORANGE},
            {'label': 'Candidatos', 'value': str(total_candidates), 'sub': 'Registrados', 'color': PURPLE},
            {'label': 'Contratados', 'value': str(hired_candidates), 'sub': 'Candidatos', 'color': SUCCESS},
            {'label': 'Cumplimiento', 'value': f'{compliance_rate}%', 'sub': 'Tasa global', 'color': WARNING},
        ]

        card_w = (content_width - 6 * 2.5 * mm) / 7
        kpi_row = []
        for kpi in kpi_items:
            # Crear celda con valor, label y sublabel
            cell_content = [
                Paragraph(f'<font color="{kpi["color"].hexval()}">{kpi["value"]}</font>', styles['KPIValue']),
                Paragraph(kpi['label'], styles['KPILabel']),
                Paragraph(kpi['sub'], styles['KPISub']),
            ]
            inner_table = Table([[c] for c in cell_content], colWidths=[card_w - 4 * mm])
            inner_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('TOPPADDING', (0, 0), (-1, -1), 2),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
            ]))
            kpi_row.append(inner_table)

        kpi_table = Table([kpi_row], colWidths=[card_w] * 7)
        kpi_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOX', (0, 0), (-1, -1), 0.3, GRAY_200),
            ('INNERGRID', (0, 0), (-1, -1), 0.3, GRAY_200),
            ('BACKGROUND', (0, 0), (-1, -1), colors.white),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(kpi_table)
        elements.append(Spacer(1, 5 * mm))

        # ═══════════════════════════════════════
        # SECCIÓN: RESUMEN POR ESTADOS (2 columnas)
        # ═══════════════════════════════════════
        def create_status_card(title, status_data, total):
            """Crea una mini-tabla con los estados."""
            rows = [[Paragraph(f'<b>{title}</b>', styles['SubSectionTitle'])]]
            sorted_items = sorted(status_data.items(), key=lambda x: x[1], reverse=True)[:6]
            for status, count in sorted_items:
                pct = round(count / total * 100, 1) if total > 0 else 0
                sc = _status_color(status)
                color_hex = '#{:02x}{:02x}{:02x}'.format(sc[0], sc[1], sc[2])
                rows.append([
                    Table([[
                        Paragraph(_status_label(status)[:15], styles['CellText']),
                        Paragraph(f'<b>{count}</b> ({pct}%)', styles['CellText']),
                    ]], colWidths=[(content_width/2 - 10*mm) * 0.5, (content_width/2 - 10*mm) * 0.5])
                ])
            tbl = Table(rows, colWidths=[content_width/2 - 6*mm])
            tbl.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), GRAY_50),
                ('BOX', (0, 0), (-1, -1), 0.3, GRAY_200),
                ('TOPPADDING', (0, 0), (-1, -1), 3),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
                ('LEFTPADDING', (0, 0), (-1, -1), 3),
            ]))
            return tbl

        status_row = [
            create_status_card('PERFILES POR ESTATUS', profiles_by_status, total_profiles),
            create_status_card('CANDIDATOS POR ESTATUS', candidates_by_status, total_candidates),
        ]
        status_table = Table([status_row], colWidths=[content_width/2 - 2*mm, content_width/2 - 2*mm])
        status_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        elements.append(status_table)
        elements.append(Spacer(1, 5 * mm))

        # ═══════════════════════════════════════
        # SECCIÓN: DETALLE DE CLIENTES
        # ═══════════════════════════════════════
        def section_header(text):
            """Crea un encabezado de sección estilo frontend."""
            return Table(
                [[Paragraph(text, styles['SectionTitle'])]],
                colWidths=[content_width],
                rowHeights=[7 * mm]
            )

        elements.append(section_header('DETALLE DE CLIENTES'))
        elements.append(Spacer(1, 1 * mm))

        clients_data = []
        for client in Client.objects.filter(is_active=True).order_by('company_name'):
            client_profiles = Profile.objects.filter(client=client)
            client_total = client_profiles.count()
            client_completed = client_profiles.filter(status=Profile.STATUS_COMPLETED).count()
            client_active = client_profiles.exclude(
                status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
            ).count()
            client_candidates = CandidateProfile.objects.filter(
                profile__client=client
            ).values('candidate').distinct().count()
            success_rate = round((client_completed / client_total * 100), 1) if client_total > 0 else 0
            clients_data.append({
                'company_name': client.company_name,
                'industry': client.industry or 'N/A',
                'total': client_total,
                'active': client_active,
                'completed': client_completed,
                'candidates': client_candidates,
                'rate': success_rate,
            })

        if clients_data:
            client_header = ['#', 'Empresa', 'Industria', 'Perfiles', 'Activos', 'Complet.', 'Candidatos', 'Éxito']
            client_rows = [client_header]
            for i, c in enumerate(clients_data, 1):
                client_rows.append([
                    str(i),
                    c['company_name'][:25],
                    c['industry'][:15],
                    str(c['total']),
                    str(c['active']),
                    str(c['completed']),
                    str(c['candidates']),
                    f"{c['rate']}%",
                ])
            
            col_widths = [8*mm, 45*mm, 30*mm, 18*mm, 18*mm, 18*mm, 22*mm, 18*mm]
            client_table = Table(client_rows, colWidths=col_widths)
            client_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 6.5),
                ('ALIGN', (0, 0), (0, -1), 'CENTER'),
                ('ALIGN', (3, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, GRAY_200),
                ('BOX', (0, 0), (-1, -1), 0.5, GRAY_300),
                ('TOPPADDING', (0, 0), (-1, -1), 2),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, GRAY_50]),
            ]))
            elements.append(client_table)
        elements.append(Spacer(1, 5 * mm))

        # ═══════════════════════════════════════
        # SECCIÓN: PERFILES DE RECLUTAMIENTO
        # ═══════════════════════════════════════
        elements.append(section_header('PERFILES DE RECLUTAMIENTO'))
        elements.append(Spacer(1, 1 * mm))

        profiles_data = []
        for profile in Profile.objects.select_related('client', 'assigned_to').order_by('-created_at')[:100]:
            days_remaining = None
            if profile.deadline:
                days_remaining = (profile.deadline - today.date()).days

            profile_apps = CandidateProfile.objects.filter(profile=profile)
            candidates_count = profile_apps.count()
            positions = profile.number_of_positions or 1
            accepted = profile_apps.filter(status='accepted').count()
            fulfillment_rate = round((accepted / positions * 100), 1) if positions > 0 else 0

            profiles_data.append({
                'title': profile.position_title,
                'client': profile.client.company_name,
                'status': profile.status,
                'status_display': profile.get_status_display(),
                'priority': profile.priority,
                'priority_display': profile.get_priority_display(),
                'candidates': candidates_count,
                'fulfillment': fulfillment_rate,
                'days_remaining': days_remaining,
                'assigned': profile.assigned_to.get_full_name() if profile.assigned_to else 'Sin asignar',
            })

        if profiles_data:
            profile_header = ['#', 'Posición', 'Cliente', 'Estatus', 'Prioridad', 'Cand.', 'Cumpl.', 'Resta', 'Supervisor']
            profile_rows = [profile_header]
            for i, p in enumerate(profiles_data, 1):
                days_str = f"{p['days_remaining']}d" if p['days_remaining'] is not None else '-'
                profile_rows.append([
                    str(i),
                    p['title'][:22],
                    p['client'][:18],
                    p['status_display'][:12],
                    p['priority_display'][:10],
                    str(p['candidates']),
                    f"{p['fulfillment']}%",
                    days_str,
                    p['assigned'][:15],
                ])

            col_widths = [8*mm, 38*mm, 32*mm, 22*mm, 18*mm, 12*mm, 14*mm, 14*mm, 28*mm]
            profile_table = Table(profile_rows, colWidths=col_widths)
            profile_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 6),
                ('ALIGN', (0, 0), (0, -1), 'CENTER'),
                ('ALIGN', (5, 0), (7, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, GRAY_200),
                ('BOX', (0, 0), (-1, -1), 0.5, GRAY_300),
                ('TOPPADDING', (0, 0), (-1, -1), 1.5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, GRAY_50]),
            ]))
            elements.append(profile_table)
        elements.append(Spacer(1, 5 * mm))

        # ═══════════════════════════════════════
        # SECCIÓN: CANDIDATOS
        # ═══════════════════════════════════════
        elements.append(section_header(f'CANDIDATOS ({CandidateProfile.objects.count()} registros)'))
        elements.append(Spacer(1, 1 * mm))

        candidates_list = []
        for cp in CandidateProfile.objects.select_related(
            'candidate', 'profile', 'profile__client'
        ).order_by('-applied_at')[:100]:
            candidates_list.append({
                'name': cp.candidate.full_name,
                'profile': cp.profile.position_title,
                'client': cp.profile.client.company_name,
                'status': cp.get_status_display(),
                'match': cp.match_percentage or 0,
                'exp': cp.candidate.years_of_experience,
                'date': cp.applied_at.strftime('%d/%m/%Y') if cp.applied_at else '',
            })

        if candidates_list:
            cand_header = ['#', 'Candidato', 'Perfil', 'Cliente', 'Estatus', 'Match', 'Exp.', 'Fecha']
            cand_rows = [cand_header]
            for i, c in enumerate(candidates_list, 1):
                cand_rows.append([
                    str(i),
                    c['name'][:20],
                    c['profile'][:20],
                    c['client'][:18],
                    c['status'][:12],
                    f"{c['match']}%",
                    str(c['exp']),
                    c['date'],
                ])

            col_widths = [8*mm, 34*mm, 34*mm, 30*mm, 24*mm, 14*mm, 12*mm, 22*mm]
            cand_table = Table(cand_rows, colWidths=col_widths)
            cand_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 5.5),
                ('ALIGN', (0, 0), (0, -1), 'CENTER'),
                ('ALIGN', (5, 0), (7, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, GRAY_200),
                ('BOX', (0, 0), (-1, -1), 0.5, GRAY_300),
                ('TOPPADDING', (0, 0), (-1, -1), 1.2),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 1.2),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, GRAY_50]),
            ]))
            elements.append(cand_table)
        elements.append(Spacer(1, 5 * mm))

        # ═══════════════════════════════════════
        # SECCIÓN: ALERTAS - PERFILES Y CLIENTES ESTANCADOS
        # ═══════════════════════════════════════
        elements.append(section_header('ALERTAS: PERFILES Y CLIENTES ESTANCADOS'))
        elements.append(Spacer(1, 1 * mm))

        # Perfiles estancados
        stale_threshold = today - timedelta(days=15)
        stalled_profiles_qs = Profile.objects.exclude(
            status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
        ).filter(updated_at__lte=stale_threshold).select_related('client', 'assigned_to')

        if stalled_profiles_qs.exists():
            elements.append(Paragraph(f'<b><font color="#{Colors.ERROR[0]:02x}{Colors.ERROR[1]:02x}{Colors.ERROR[2]:02x}">Perfiles sin movimiento ({stalled_profiles_qs.count()})</font></b>', styles['SubSectionTitle']))
            
            sp_header = ['Posición', 'Cliente', 'Estatus', 'Estancado', 'Fecha Límite', 'Días Retraso', 'Supervisor', 'Últ. Actualización']
            sp_rows = [sp_header]
            for profile in stalled_profiles_qs:
                days_stalled = (today - profile.updated_at).days
                days_overdue = 0
                if profile.deadline and profile.deadline < today.date():
                    days_overdue = (today.date() - profile.deadline).days
                sp_rows.append([
                    profile.position_title[:20],
                    profile.client.company_name[:15],
                    profile.get_status_display()[:12],
                    f'{days_stalled} días',
                    profile.deadline.strftime('%d/%m/%Y') if profile.deadline else 'Sin fecha',
                    f'{days_overdue} días' if days_overdue > 0 else '-',
                    (profile.assigned_to.get_full_name() if profile.assigned_to else 'Sin asignar')[:15],
                    profile.updated_at.strftime('%d/%m/%Y'),
                ])

            col_widths = [30*mm, 25*mm, 20*mm, 18*mm, 22*mm, 18*mm, 28*mm, 24*mm]
            sp_table = Table(sp_rows, colWidths=col_widths)
            sp_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), ERROR),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 5.5),
                ('ALIGN', (2, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, GRAY_200),
                ('BOX', (0, 0), (-1, -1), 0.5, GRAY_300),
                ('TOPPADDING', (0, 0), (-1, -1), 1.5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.Color(249/255, 240/255, 240/255)]),
            ]))
            elements.append(sp_table)
            elements.append(Spacer(1, 3 * mm))

        # Clientes sin actividad
        stalled_clients = []
        for client in Client.objects.filter(is_active=True):
            has_active = Profile.objects.filter(client=client).exclude(
                status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
            ).exists()
            if not has_active:
                last_profile = Profile.objects.filter(client=client).order_by('-created_at').first()
                stalled_clients.append({
                    'company_name': client.company_name,
                    'industry': client.industry or 'N/A',
                    'last_profile_date': last_profile.created_at.strftime('%d/%m/%Y') if last_profile else 'Sin perfiles',
                    'total_profiles': Profile.objects.filter(client=client).count(),
                })

        if stalled_clients:
            elements.append(Paragraph(f'<b><font color="#{Colors.WARNING[0]:02x}{Colors.WARNING[1]:02x}{Colors.WARNING[2]:02x}">Clientes sin perfiles activos ({len(stalled_clients)})</font></b>', styles['SubSectionTitle']))
            
            sc_header = ['Empresa', 'Industria', 'Total Perfiles', 'Último Perfil']
            sc_rows = [sc_header]
            for sc in stalled_clients:
                sc_rows.append([
                    sc['company_name'][:30],
                    sc['industry'][:20],
                    str(sc['total_profiles']),
                    sc['last_profile_date'],
                ])

            col_widths = [60*mm, 45*mm, 30*mm, 40*mm]
            sc_table = Table(sc_rows, colWidths=col_widths)
            sc_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), WARNING),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 6),
                ('ALIGN', (2, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, GRAY_200),
                ('BOX', (0, 0), (-1, -1), 0.5, GRAY_300),
                ('TOPPADDING', (0, 0), (-1, -1), 1.5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.Color(255/255, 251/255, 235/255)]),
            ]))
            elements.append(sc_table)

        if not stalled_profiles_qs.exists() and not stalled_clients:
            elements.append(Paragraph('No hay alertas de perfiles o clientes estancados. ¡Excelente!', styles['CellText']))

        # ═══════════════════════════════════════
        # CONSTRUIR PDF
        # ═══════════════════════════════════════
        doc.build(elements, onFirstPage=on_page, onLaterPages=on_page)
        pdf_bytes = buffer.getvalue()
        buffer.close()

        logger.info(f"PDF de reporte interno generado correctamente ({len(pdf_bytes)} bytes)")
        return pdf_bytes

    except Exception as e:
        logger.error(f"Error generando PDF del reporte interno: {e}")
        import traceback
        traceback.print_exc()
        return None

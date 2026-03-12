"""
Generador de PDF del Reporte Interno para adjuntar al correo semanal.
Usa ReportLab para generar un PDF profesional con KPIs, perfiles, candidatos,
perfiles estancados y clientes con peor tasa de cumplimiento.
"""

import base64
import logging
from io import BytesIO
from datetime import timedelta
from django.utils import timezone
from django.db.models import Count, Q

logger = logging.getLogger(__name__)


def generate_internal_report_pdf():
    """
    Genera el PDF del reporte interno con datos actualizados.
    
    Returns:
        bytes: Contenido del PDF en bytes, o None si falla.
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.lib.units import mm
        from reportlab.platypus import (
            SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
        )
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
        from reportlab.lib.utils import ImageReader

        from apps.profiles.models import Profile
        from apps.candidates.models import Candidate, CandidateProfile
        from apps.clients.models import Client

        # Importar logo
        try:
            from apps.backups.pdf_assets import BAUSEN_LOGO_BASE64
        except ImportError:
            BAUSEN_LOGO_BASE64 = None

        today = timezone.now()
        fecha_gen = today.strftime('%d/%m/%Y %H:%M')

        # Decodificar logo
        logo_reader = None
        if BAUSEN_LOGO_BASE64:
            try:
                logo_data = BAUSEN_LOGO_BASE64.split(',')[1] if ',' in BAUSEN_LOGO_BASE64 else BAUSEN_LOGO_BASE64
                logo_bytes = base64.b64decode(logo_data)
                logo_reader = ImageReader(BytesIO(logo_bytes))
            except Exception:
                logo_reader = None

        # Colores
        PRIMARY = colors.HexColor('#0033A0')
        SECONDARY = colors.HexColor('#2563EB')
        TEXT_COLOR = colors.HexColor('#1f2937')
        MUTED = colors.HexColor('#6b7280')
        BORDER = colors.HexColor('#e5e7eb')
        SUCCESS = colors.HexColor('#16a34a')
        WARNING = colors.HexColor('#ea580c')
        DANGER = colors.HexColor('#dc2626')

        page_width, page_height = letter
        HEADER_HEIGHT = 28 * mm
        FOOTER_HEIGHT = 14 * mm

        buffer = BytesIO()

        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=HEADER_HEIGHT + 5 * mm,
            bottomMargin=FOOTER_HEIGHT + 2 * mm,
        )

        # ═══════════════════════════════════════
        # HEADER / FOOTER callbacks
        # ═══════════════════════════════════════
        def _draw_header(canvas_obj, doc_obj):
            canvas_obj.saveState()
            canvas_obj.setFillColor(colors.white)
            canvas_obj.rect(0, page_height - HEADER_HEIGHT, page_width, HEADER_HEIGHT, fill=1, stroke=0)

            if logo_reader:
                try:
                    logo_h = 12 * mm
                    logo_w = logo_h * 3.46
                    logo_x = 18 * mm
                    logo_y = page_height - HEADER_HEIGHT + (HEADER_HEIGHT - logo_h) / 2
                    canvas_obj.drawImage(logo_reader, logo_x, logo_y, width=logo_w, height=logo_h, mask='auto', preserveAspectRatio=True)
                except Exception:
                    canvas_obj.setFont('Helvetica-Bold', 16)
                    canvas_obj.setFillColor(PRIMARY)
                    canvas_obj.drawString(18 * mm, page_height - HEADER_HEIGHT / 2 - 4, 'BAUSEN')
            else:
                canvas_obj.setFont('Helvetica-Bold', 16)
                canvas_obj.setFillColor(PRIMARY)
                canvas_obj.drawString(18 * mm, page_height - HEADER_HEIGHT / 2 - 4, 'BAUSEN')

            canvas_obj.setFont('Helvetica-Bold', 12)
            canvas_obj.setFillColor(TEXT_COLOR)
            canvas_obj.drawCentredString(page_width / 2, page_height - HEADER_HEIGHT / 2 - 3, 'REPORTE INTERNO SEMANAL')

            canvas_obj.setFont('Helvetica', 8)
            canvas_obj.setFillColor(MUTED)
            canvas_obj.drawRightString(page_width - 18 * mm, page_height - HEADER_HEIGHT / 2 - 3, fecha_gen)

            canvas_obj.setStrokeColor(PRIMARY)
            canvas_obj.setLineWidth(2)
            canvas_obj.line(0, page_height - HEADER_HEIGHT, page_width, page_height - HEADER_HEIGHT)
            canvas_obj.restoreState()

        def _draw_footer(canvas_obj, doc_obj):
            canvas_obj.saveState()
            canvas_obj.setStrokeColor(BORDER)
            canvas_obj.setLineWidth(0.5)
            canvas_obj.line(18 * mm, FOOTER_HEIGHT, page_width - 18 * mm, FOOTER_HEIGHT)

            canvas_obj.setFont('Helvetica', 7)
            canvas_obj.setFillColor(MUTED)
            canvas_obj.drawString(18 * mm, FOOTER_HEIGHT - 10, f'Reporte generado: {fecha_gen}')
            canvas_obj.drawRightString(page_width - 18 * mm, FOOTER_HEIGHT - 10, f'Página {canvas_obj.getPageNumber()}')
            canvas_obj.drawCentredString(page_width / 2, FOOTER_HEIGHT - 10, 'Bausen - Sistema de Reclutamiento')
            canvas_obj.restoreState()

        def on_page(canvas_obj, doc_obj):
            _draw_header(canvas_obj, doc_obj)
            _draw_footer(canvas_obj, doc_obj)

        # ═══════════════════════════════════════
        # ESTILOS
        # ═══════════════════════════════════════
        styles = getSampleStyleSheet()
        styles.add(ParagraphStyle(name='SectionTitle', parent=styles['Heading2'], textColor=PRIMARY, fontSize=14, spaceAfter=8, spaceBefore=16))
        styles.add(ParagraphStyle(name='CellText', parent=styles['Normal'], fontSize=8, leading=10))
        styles.add(ParagraphStyle(name='CellBold', parent=styles['Normal'], fontSize=8, leading=10, fontName='Helvetica-Bold'))
        styles.add(ParagraphStyle(name='KPIValue', fontSize=20, fontName='Helvetica-Bold', textColor=PRIMARY, alignment=TA_CENTER))
        styles.add(ParagraphStyle(name='KPILabel', fontSize=8, textColor=MUTED, alignment=TA_CENTER))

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

        # ═══════════════════════════════════════
        # SECCIÓN: KPIs
        # ═══════════════════════════════════════
        elements.append(Paragraph('Indicadores Clave (KPIs)', styles['SectionTitle']))

        kpi_data = [
            [
                Paragraph(f'{total_clients}', styles['KPIValue']),
                Paragraph(f'{total_profiles}', styles['KPIValue']),
                Paragraph(f'{active_profiles}', styles['KPIValue']),
                Paragraph(f'{total_candidates}', styles['KPIValue']),
            ],
            [
                Paragraph('Clientes Activos', styles['KPILabel']),
                Paragraph('Perfiles Totales', styles['KPILabel']),
                Paragraph('Perfiles Activos', styles['KPILabel']),
                Paragraph('Candidatos', styles['KPILabel']),
            ],
            [
                Paragraph(f'{completed_profiles}', styles['KPIValue']),
                Paragraph(f'{hired_candidates}', styles['KPIValue']),
                Paragraph(f'{compliance_rate}%', styles['KPIValue']),
                Paragraph('', styles['KPIValue']),
            ],
            [
                Paragraph('Completados', styles['KPILabel']),
                Paragraph('Contratados', styles['KPILabel']),
                Paragraph('Tasa Cumplimiento', styles['KPILabel']),
                Paragraph('', styles['KPILabel']),
            ],
        ]

        col_w = (page_width - 36 * mm) / 4
        kpi_table = Table(kpi_data, colWidths=[col_w] * 4)
        kpi_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('BOX', (0, 0), (-1, -1), 0.5, BORDER),
            ('INNERGRID', (0, 0), (-1, -1), 0.25, BORDER),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f0f7ff')),
            ('BACKGROUND', (0, 2), (-1, 2), colors.HexColor('#f0f7ff')),
        ]))
        elements.append(kpi_table)
        elements.append(Spacer(1, 12))

        # ═══════════════════════════════════════
        # SECCIÓN: Perfiles por Estatus
        # ═══════════════════════════════════════
        elements.append(Paragraph('Perfiles por Estatus', styles['SectionTitle']))

        status_header = [
            Paragraph('<b>Estatus</b>', styles['CellBold']),
            Paragraph('<b>Cantidad</b>', styles['CellBold']),
            Paragraph('<b>Porcentaje</b>', styles['CellBold']),
        ]
        status_rows = [status_header]
        for status_code, status_name in Profile.STATUS_CHOICES:
            count = Profile.objects.filter(status=status_code).count()
            if count > 0:
                pct = round(count / total_profiles * 100, 1) if total_profiles > 0 else 0
                status_rows.append([
                    Paragraph(status_name, styles['CellText']),
                    Paragraph(str(count), styles['CellText']),
                    Paragraph(f'{pct}%', styles['CellText']),
                ])

        if len(status_rows) > 1:
            status_table = Table(status_rows, colWidths=[200, 80, 80])
            status_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, BORDER),
                ('BOX', (0, 0), (-1, -1), 0.5, BORDER),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
            ]))
            elements.append(status_table)
        elements.append(Spacer(1, 12))

        # ═══════════════════════════════════════
        # SECCIÓN: Perfiles con Fecha Límite / Días Restantes
        # ═══════════════════════════════════════
        elements.append(Paragraph('Perfiles Activos - Días Restantes para Cumplir', styles['SectionTitle']))

        deadline_header = [
            Paragraph('<b>Perfil</b>', styles['CellBold']),
            Paragraph('<b>Cliente</b>', styles['CellBold']),
            Paragraph('<b>Estatus</b>', styles['CellBold']),
            Paragraph('<b>Fecha Límite</b>', styles['CellBold']),
            Paragraph('<b>Días Rest.</b>', styles['CellBold']),
            Paragraph('<b>Cumpl.</b>', styles['CellBold']),
        ]
        deadline_rows = [deadline_header]

        active_with_deadline = Profile.objects.exclude(
            status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
        ).filter(deadline__isnull=False).select_related('client').order_by('deadline')

        for profile in active_with_deadline:
            days_rem = (profile.deadline - today.date()).days
            positions = profile.number_of_positions or 1
            accepted = CandidateProfile.objects.filter(profile=profile, status='accepted').count()
            fulfillment = round((accepted / positions * 100), 1) if positions > 0 else 0

            deadline_rows.append([
                Paragraph(profile.position_title[:35], styles['CellText']),
                Paragraph(profile.client.company_name[:25], styles['CellText']),
                Paragraph(profile.get_status_display(), styles['CellText']),
                Paragraph(profile.deadline.strftime('%d/%m/%Y'), styles['CellText']),
                Paragraph(str(days_rem), styles['CellText']),
                Paragraph(f'{fulfillment}%', styles['CellText']),
            ])

        if len(deadline_rows) > 1:
            deadline_table = Table(deadline_rows, colWidths=[120, 90, 75, 70, 50, 50])
            deadline_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (3, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, BORDER),
                ('BOX', (0, 0), (-1, -1), 0.5, BORDER),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
            ]))
            elements.append(deadline_table)
        else:
            elements.append(Paragraph('No hay perfiles activos con fecha límite asignada.', styles['CellText']))
        elements.append(Spacer(1, 12))

        # ═══════════════════════════════════════
        # SECCIÓN: Peor Tasa de Cumplimiento (Clientes)
        # ═══════════════════════════════════════
        elements.append(Paragraph('Clientes con Menor Tasa de Cumplimiento', styles['SectionTitle']))

        worst_clients_data = []
        for client in Client.objects.filter(is_active=True):
            client_profiles = Profile.objects.filter(client=client)
            client_total = client_profiles.count()
            if client_total == 0:
                continue
            client_completed = client_profiles.filter(status=Profile.STATUS_COMPLETED).count()
            success_rate = round((client_completed / client_total * 100), 1)
            client_active = client_profiles.exclude(
                status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
            ).count()
            worst_clients_data.append({
                'company_name': client.company_name,
                'total': client_total,
                'completed': client_completed,
                'active': client_active,
                'rate': success_rate,
            })

        worst_clients_data.sort(key=lambda x: x['rate'])
        worst_clients_data = worst_clients_data[:10]

        if worst_clients_data:
            wc_header = [
                Paragraph('<b>Cliente</b>', styles['CellBold']),
                Paragraph('<b>Perfiles</b>', styles['CellBold']),
                Paragraph('<b>Activos</b>', styles['CellBold']),
                Paragraph('<b>Completados</b>', styles['CellBold']),
                Paragraph('<b>Tasa</b>', styles['CellBold']),
            ]
            wc_rows = [wc_header]
            for wc in worst_clients_data:
                wc_rows.append([
                    Paragraph(wc['company_name'][:30], styles['CellText']),
                    Paragraph(str(wc['total']), styles['CellText']),
                    Paragraph(str(wc['active']), styles['CellText']),
                    Paragraph(str(wc['completed']), styles['CellText']),
                    Paragraph(f"{wc['rate']}%", styles['CellText']),
                ])
            wc_table = Table(wc_rows, colWidths=[150, 70, 70, 80, 60])
            wc_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, BORDER),
                ('BOX', (0, 0), (-1, -1), 0.5, BORDER),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
            ]))
            elements.append(wc_table)
        else:
            elements.append(Paragraph('No hay datos de clientes disponibles.', styles['CellText']))
        elements.append(Spacer(1, 12))

        # ═══════════════════════════════════════
        # SECCIÓN: Perfiles Estancados
        # ═══════════════════════════════════════
        elements.append(Paragraph('Perfiles Estancados (sin cambios en 15+ días)', styles['SectionTitle']))

        stale_threshold = today - timedelta(days=15)
        stalled_profiles_qs = Profile.objects.exclude(
            status__in=[Profile.STATUS_COMPLETED, Profile.STATUS_CANCELLED]
        ).filter(updated_at__lte=stale_threshold).select_related('client', 'assigned_to')

        if stalled_profiles_qs.exists():
            sp_header = [
                Paragraph('<b>Perfil</b>', styles['CellBold']),
                Paragraph('<b>Cliente</b>', styles['CellBold']),
                Paragraph('<b>Estatus</b>', styles['CellBold']),
                Paragraph('<b>Días Estancado</b>', styles['CellBold']),
                Paragraph('<b>Fecha Límite</b>', styles['CellBold']),
                Paragraph('<b>Días Vencido</b>', styles['CellBold']),
            ]
            sp_rows = [sp_header]
            for profile in stalled_profiles_qs:
                days_stalled = (today - profile.updated_at).days
                days_overdue = 0
                if profile.deadline and profile.deadline < today.date():
                    days_overdue = (today.date() - profile.deadline).days

                sp_rows.append([
                    Paragraph(profile.position_title[:30], styles['CellText']),
                    Paragraph(profile.client.company_name[:25], styles['CellText']),
                    Paragraph(profile.get_status_display(), styles['CellText']),
                    Paragraph(str(days_stalled), styles['CellText']),
                    Paragraph(profile.deadline.strftime('%d/%m/%Y') if profile.deadline else 'N/A', styles['CellText']),
                    Paragraph(str(days_overdue) if days_overdue > 0 else '-', styles['CellText']),
                ])

            sp_table = Table(sp_rows, colWidths=[110, 90, 75, 60, 70, 55])
            sp_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), WARNING),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (2, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, BORDER),
                ('BOX', (0, 0), (-1, -1), 0.5, BORDER),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#fff7ed')]),
            ]))
            elements.append(sp_table)
        else:
            elements.append(Paragraph('No hay perfiles estancados. ¡Excelente!', styles['CellText']))
        elements.append(Spacer(1, 12))

        # ═══════════════════════════════════════
        # SECCIÓN: Clientes sin actividad
        # ═══════════════════════════════════════
        elements.append(Paragraph('Clientes sin Perfiles Activos', styles['SectionTitle']))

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
            sc_header = [
                Paragraph('<b>Cliente</b>', styles['CellBold']),
                Paragraph('<b>Industria</b>', styles['CellBold']),
                Paragraph('<b>Último Perfil</b>', styles['CellBold']),
                Paragraph('<b>Total Perfiles</b>', styles['CellBold']),
            ]
            sc_rows = [sc_header]
            for sc in stalled_clients:
                sc_rows.append([
                    Paragraph(sc['company_name'][:30], styles['CellText']),
                    Paragraph(sc['industry'][:20], styles['CellText']),
                    Paragraph(sc['last_profile_date'], styles['CellText']),
                    Paragraph(str(sc['total_profiles']), styles['CellText']),
                ])

            sc_table = Table(sc_rows, colWidths=[150, 110, 90, 80])
            sc_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), MUTED),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (2, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('INNERGRID', (0, 0), (-1, -1), 0.25, BORDER),
                ('BOX', (0, 0), (-1, -1), 0.5, BORDER),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
            ]))
            elements.append(sc_table)
        else:
            elements.append(Paragraph('Todos los clientes tienen perfiles activos.', styles['CellText']))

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

"""
Servicio de exportacion de respaldos a Excel y PDF
"""
import os
import tempfile
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from .models import BackupLog
from .services import _get_table_stats


def _safe(value):
    """Convierte ObjectId / tipos no-Excel a str. Devuelve None si el valor es None."""
    if value is None:
        return None
    # bson.ObjectId — y cualquier otro tipo que no sea int/float/str/bool/None
    if not isinstance(value, (int, float, str, bool)):
        return str(value)
    return value


# ═══════════════════════════════════════════════════════════════
# EXPORTACION A EXCEL
# ═══════════════════════════════════════════════════════════════

HEADER_FILL = PatternFill(start_color='1F4E79', end_color='1F4E79', fill_type='solid')
HEADER_FONT = Font(color='FFFFFF', bold=True, size=11)
HEADER_ALIGNMENT = Alignment(horizontal='center', vertical='center')
THIN_BORDER = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin'),
)


def _style_header_row(ws, row_num=1):
    """Aplica estilos a la fila de encabezado"""
    for cell in ws[row_num]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = HEADER_ALIGNMENT
        cell.border = THIN_BORDER


def _auto_width(ws):
    """Ajusta automaticamente el ancho de columnas"""
    for col in ws.columns:
        max_len = 0
        col_letter = col[0].column_letter
        for cell in col:
            if cell.value:
                max_len = max(max_len, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = min(max_len + 3, 50)


def _add_filters(ws):
    """Agrega filtros automaticos"""
    ws.auto_filter.ref = ws.dimensions


def export_backup_to_excel(backup: BackupLog) -> str:
    """
    Genera un archivo Excel con informacion del respaldo.
    Retorna la ruta del archivo temporal generado.
    """
    wb = Workbook()

    # ────────────────────────────────────────────────────
    # HOJA 1: Resumen del respaldo
    # ────────────────────────────────────────────────────
    ws = wb.active
    ws.title = 'Resumen'
    ws.append(['Campo', 'Valor'])
    _style_header_row(ws)

    duration = backup.duration_display
    data = [
        ['ID Respaldo', _safe(backup.id)],
        ['Tipo', backup.get_backup_type_display()],
        ['Operacion', backup.get_operation_display()],
        ['Estado', backup.get_status_display()],
        ['Fecha Inicio', backup.started_at.strftime('%Y-%m-%d %H:%M:%S') if backup.started_at else 'N/A'],
        ['Fecha Fin', backup.finished_at.strftime('%Y-%m-%d %H:%M:%S') if backup.finished_at else 'N/A'],
        ['Duracion', duration],
        ['Tamano', backup.size_display],
        ['Tamano (bytes)', backup.size_bytes],
        ['Hash SHA-256', backup.hash_sha256 or 'N/A'],
        ['Tablas', backup.tables_count or 'N/A'],
        ['Registros', backup.records_count or 'N/A'],
        ['Archivo', backup.file_name],
        ['Ejecutado por', backup.executed_by.get_full_name() if backup.executed_by else 'N/A'],
        ['Observaciones', backup.notes or ''],
        ['Error', backup.error_message or ''],
    ]
    for row in data:
        ws.append(row)
    _auto_width(ws)

    # ────────────────────────────────────────────────────
    # HOJA 2: Estadisticas por tabla
    # ────────────────────────────────────────────────────
    ws2 = wb.create_sheet('Tablas')
    ws2.append(['Tabla', 'Registros', 'Tamano Total (bytes)', 'Tamano'])
    _style_header_row(ws2)

    try:
        stats = _get_table_stats()
        for t in stats:
            size_bytes = t['total_size']
            if size_bytes < 1024:
                size_str = f"{size_bytes} B"
            elif size_bytes < 1024 * 1024:
                size_str = f"{size_bytes / 1024:.1f} KB"
            else:
                size_str = f"{size_bytes / (1024 * 1024):.2f} MB"
            ws2.append([t['table_name'], t['row_count'], size_bytes, size_str])
    except Exception:
        ws2.append(['Error al obtener estadisticas', '', '', ''])

    _auto_width(ws2)
    _add_filters(ws2)

    # ────────────────────────────────────────────────────
    # HOJA 3: Usuarios del sistema
    # ────────────────────────────────────────────────────
    ws3 = wb.create_sheet('Usuarios')
    ws3.append(['ID', 'Nombre', 'Email', 'Rol', 'Activo', 'Fecha Creacion'])
    _style_header_row(ws3)

    try:
        from apps.accounts.models import User
        for user in User.objects.all().order_by('id'):
            ws3.append([
                _safe(user.id),
                user.get_full_name(),
                user.email,
                user.role,
                'Si' if user.is_active else 'No',
                user.date_joined.strftime('%Y-%m-%d %H:%M:%S') if user.date_joined else 'N/A',
            ])
    except Exception as e:
        ws3.append(['Error al obtener usuarios', str(e), '', '', '', ''])

    _auto_width(ws3)
    _add_filters(ws3)

    # ────────────────────────────────────────────────────
    # HOJA 4: Perfiles
    # ────────────────────────────────────────────────────
    ws4 = wb.create_sheet('Perfiles')
    ws4.append(['ID', 'Titulo', 'Cliente', 'Estado', 'Creado'])
    _style_header_row(ws4)

    try:
        from apps.profiles.models import Profile
        for profile in Profile.objects.select_related('client').all().order_by('-id'):
            ws4.append([
                _safe(profile.id),
                profile.position_title or 'Sin titulo',
                profile.client.company_name if profile.client else 'N/A',
                profile.get_status_display(),
                profile.created_at.strftime('%Y-%m-%d %H:%M:%S') if profile.created_at else 'N/A',
            ])
    except Exception as e:
        ws4.append(['Error al obtener perfiles', str(e), '', '', ''])

    _auto_width(ws4)
    _add_filters(ws4)

    # ────────────────────────────────────────────────────
    # HOJA 5: Candidatos
    # ────────────────────────────────────────────────────
    ws5 = wb.create_sheet('Candidatos')
    ws5.append(['ID', 'Nombre', 'Email', 'Telefono', 'Estado', 'Creado'])
    _style_header_row(ws5)

    try:
        from apps.candidates.models import Candidate
        for candidate in Candidate.objects.all().order_by('-id'):
            ws5.append([
                _safe(candidate.id),
                f"{candidate.first_name} {candidate.last_name}",
                candidate.email or 'N/A',
                candidate.phone or 'N/A',
                candidate.status,
                candidate.created_at.strftime('%Y-%m-%d %H:%M:%S') if candidate.created_at else 'N/A',
            ])
    except Exception as e:
        ws5.append(['Error al obtener candidatos', str(e), '', '', '', ''])

    _auto_width(ws5)
    _add_filters(ws5)

    # ────────────────────────────────────────────────────
    # HOJA 6: Clientes
    # ────────────────────────────────────────────────────
    ws6 = wb.create_sheet('Clientes')
    ws6.append(['ID', 'Empresa', 'RFC', 'Industria', 'Contacto', 'Email', 'Telefono', 'Ciudad', 'Estado', 'Creado'])
    _style_header_row(ws6)

    try:
        from apps.clients.models import Client
        for client in Client.objects.all().order_by('-id'):
            ws6.append([
                _safe(client.id),
                client.company_name,
                client.rfc or 'N/A',
                client.industry or 'N/A',
                client.contact_name or 'N/A',
                client.contact_email or 'N/A',
                client.contact_phone or 'N/A',
                client.address_city or 'N/A',
                client.address_state or 'N/A',
                client.created_at.strftime('%Y-%m-%d %H:%M:%S') if client.created_at else 'N/A',
            ])
    except Exception as e:
        ws6.append(['Error al obtener clientes', str(e), '', '', '', '', '', '', '', ''])

    _auto_width(ws6)
    _add_filters(ws6)

    # ────────────────────────────────────────────────────
    # HOJA 7: Historial de respaldos
    # ────────────────────────────────────────────────────
    ws7 = wb.create_sheet('Historial Respaldos')
    ws7.append(['ID', 'Tipo', 'Operacion', 'Estado', 'Tamano', 'Inicio', 'Fin', 'Usuario'])
    _style_header_row(ws7)

    for bk in BackupLog.objects.select_related('executed_by').order_by('-started_at')[:200]:
        ws7.append([
            _safe(bk.id),
            bk.get_backup_type_display(),
            bk.get_operation_display(),
            bk.get_status_display(),
            bk.size_display,
            bk.started_at.strftime('%Y-%m-%d %H:%M:%S') if bk.started_at else '',
            bk.finished_at.strftime('%Y-%m-%d %H:%M:%S') if bk.finished_at else '',
            bk.executed_by.get_full_name() if bk.executed_by else 'N/A',
        ])

    _auto_width(ws7)
    _add_filters(ws7)

    # Guardar
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx')
    wb.save(tmp.name)
    tmp.close()
    return tmp.name


# ═══════════════════════════════════════════════════════════════
# EXPORTACION A PDF  (reportlab con diseño profesional Bechapra)
# ═══════════════════════════════════════════════════════════════

def export_backup_to_pdf(backup: BackupLog) -> str:
    """
    Genera un reporte PDF profesional del respaldo con diseño Bechapra.
    Incluye: logo Bausen en header de cada página, marca de agua Bechapra,
    portada profesional, resumen ejecutivo, KPIs, estadísticas por tabla,
    y tablas de datos de todas las entidades del sistema.
    Retorna la ruta del archivo temporal.
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.lib.units import inch, mm
        from reportlab.platypus import (
            SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer,
            PageBreak, KeepTogether, Image
        )
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
        from reportlab.pdfgen import canvas
        from reportlab.lib.utils import ImageReader
        import base64
        from io import BytesIO
    except ImportError:
        raise ImportError(
            "reportlab no esta instalado. Ejecuta: pip install reportlab"
        )

    # Importar assets (logo y marca de agua)
    try:
        from apps.backups.pdf_assets import BAUSEN_LOGO_BASE64, BECHAPRA_WATERMARK_BASE64
    except ImportError:
        BAUSEN_LOGO_BASE64 = None
        BECHAPRA_WATERMARK_BASE64 = None

    # Decodificar logo para uso en canvas
    logo_reader = None
    if BAUSEN_LOGO_BASE64:
        try:
            logo_data = BAUSEN_LOGO_BASE64.split(',')[1] if ',' in BAUSEN_LOGO_BASE64 else BAUSEN_LOGO_BASE64
            logo_bytes = base64.b64decode(logo_data)
            logo_reader = ImageReader(BytesIO(logo_bytes))
        except Exception:
            logo_reader = None

    # Decodificar marca de agua
    watermark_reader = None
    if BECHAPRA_WATERMARK_BASE64:
        try:
            wm_data = BECHAPRA_WATERMARK_BASE64.split(',')[1] if ',' in BECHAPRA_WATERMARK_BASE64 else BECHAPRA_WATERMARK_BASE64
            wm_bytes = base64.b64decode(wm_data)
            watermark_reader = ImageReader(BytesIO(wm_bytes))
        except Exception:
            watermark_reader = None

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')

    # Colores Bechapra
    PRIMARY_COLOR = colors.HexColor('#0033A0')
    SECONDARY_COLOR = colors.HexColor('#2563EB')
    ACCENT_COLOR = colors.HexColor('#06b6d4')
    TEXT_COLOR = colors.HexColor('#1f2937')
    MUTED_COLOR = colors.HexColor('#6b7280')
    BG_COLOR = colors.HexColor('#f8fafc')
    BORDER_COLOR = colors.HexColor('#e5e7eb')
    ACCENT_ORANGE = colors.HexColor('#FF6B00')

    HEADER_HEIGHT = 28 * mm  # Altura del header con logo
    FOOTER_HEIGHT = 18 * mm  # Altura del footer

    page_width, page_height = letter

    # Configuración del documento con márgenes adaptados al header/footer
    doc = SimpleDocTemplate(
        tmp.name,
        pagesize=letter,
        rightMargin=20*mm,
        leftMargin=20*mm,
        topMargin=HEADER_HEIGHT + 5*mm,
        bottomMargin=FOOTER_HEIGHT + 2*mm,
    )

    fecha_gen = datetime.now().strftime('%d/%m/%Y %H:%M')

    # ═══════════════════════════════════════════════════════════════
    # FUNCIONES DE HEADER / FOOTER / WATERMARK (canvas callbacks)
    # ═══════════════════════════════════════════════════════════════

    def _draw_watermark(canvas_obj):
        """Dibuja la marca de agua Bechapra centrada al fondo"""
        if not watermark_reader:
            return
        try:
            wm_width = page_width * 0.75
            wm_height = wm_width  # cuadrada aproximada
            x_pos = (page_width - wm_width) / 2 - 20
            y_pos = page_height - wm_height + 10

            canvas_obj.saveState()
            canvas_obj.setFillAlpha(0.04)  # 4% opacidad
            canvas_obj.drawImage(
                watermark_reader,
                x_pos, y_pos,
                width=wm_width,
                height=wm_height,
                mask='auto',
                preserveAspectRatio=True
            )
            canvas_obj.setFillAlpha(1.0)
            canvas_obj.restoreState()
        except Exception:
            pass

    def _draw_header(canvas_obj):
        """
        Header estilo dashboard en CADA página:
        Logo Bausen (izquierda) | Título (centro) | Fecha (derecha)
        Línea azul de acento debajo.
        """
        canvas_obj.saveState()

        # Fondo blanco del header
        canvas_obj.setFillColor(colors.white)
        canvas_obj.rect(0, page_height - HEADER_HEIGHT, page_width, HEADER_HEIGHT, fill=1, stroke=0)

        # Logo Bausen (izquierda)
        if logo_reader:
            try:
                logo_h = 14 * mm
                logo_w = logo_h * 3.46  # ratio del logo Bausen
                logo_x = 20 * mm
                logo_y = page_height - HEADER_HEIGHT + (HEADER_HEIGHT - logo_h) / 2
                canvas_obj.drawImage(
                    logo_reader,
                    logo_x, logo_y,
                    width=logo_w,
                    height=logo_h,
                    mask='auto',
                    preserveAspectRatio=True
                )
            except Exception:
                # Fallback: texto BAUSEN
                canvas_obj.setFont('Helvetica-Bold', 18)
                canvas_obj.setFillColor(PRIMARY_COLOR)
                canvas_obj.drawString(20*mm, page_height - HEADER_HEIGHT/2 - 4, 'BAUSEN')
        else:
            canvas_obj.setFont('Helvetica-Bold', 18)
            canvas_obj.setFillColor(PRIMARY_COLOR)
            canvas_obj.drawString(20*mm, page_height - HEADER_HEIGHT/2 - 4, 'BAUSEN')

        # Título centrado
        canvas_obj.setFont('Helvetica-Bold', 14)
        canvas_obj.setFillColor(TEXT_COLOR)
        canvas_obj.drawCentredString(
            page_width / 2,
            page_height - HEADER_HEIGHT/2 - 3,
            'REPORTE DE RESPALDO'
        )

        # Fecha (derecha)
        canvas_obj.setFont('Helvetica', 9)
        canvas_obj.setFillColor(MUTED_COLOR)
        canvas_obj.drawRightString(
            page_width - 20*mm,
            page_height - HEADER_HEIGHT/2 - 3,
            fecha_gen
        )

        # Línea azul de acento debajo del header
        canvas_obj.setStrokeColor(PRIMARY_COLOR)
        canvas_obj.setLineWidth(2)
        canvas_obj.line(0, page_height - HEADER_HEIGHT, page_width, page_height - HEADER_HEIGHT)

        canvas_obj.restoreState()

    def _draw_footer(canvas_obj):
        """Footer con separador, info del respaldo y número de página"""
        canvas_obj.saveState()

        # Línea separadora
        canvas_obj.setStrokeColor(BORDER_COLOR)
        canvas_obj.setLineWidth(0.5)
        canvas_obj.line(20*mm, FOOTER_HEIGHT, page_width - 20*mm, FOOTER_HEIGHT)

        canvas_obj.setFont('Helvetica', 8)
        canvas_obj.setFillColor(MUTED_COLOR)

        # Texto izquierdo
        canvas_obj.drawString(
            20*mm, FOOTER_HEIGHT - 4*mm,
            f'Respaldo #{backup.id} | {backup.get_backup_type_display()} | {backup.size_display}'
        )

        # Centro
        canvas_obj.drawCentredString(
            page_width / 2, FOOTER_HEIGHT - 4*mm,
            'BAUSEN - Sistema de Reclutamiento'
        )

        # Número de página derecho
        page_num = canvas_obj.getPageNumber()
        canvas_obj.drawRightString(
            page_width - 20*mm, FOOTER_HEIGHT - 4*mm,
            f'Página {page_num}'
        )

        canvas_obj.restoreState()

    def on_every_page(canvas_obj, doc_obj):
        """Callback para TODAS las páginas: watermark + header + footer"""
        _draw_watermark(canvas_obj)
        _draw_header(canvas_obj)
        _draw_footer(canvas_obj)

    # ═══════════════════════════════════════════════════════════════
    # ESTILOS DE PÁRRAFO
    # ═══════════════════════════════════════════════════════════════
    styles = getSampleStyleSheet()

    section_title_style = ParagraphStyle(
        'SectionTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=PRIMARY_COLOR,
        spaceAfter=4,
        spaceBefore=12,
        fontName='Helvetica-Bold',
    )

    section_subtitle_style = ParagraphStyle(
        'SectionSubtitle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=MUTED_COLOR,
        spaceAfter=14,
        fontName='Helvetica',
    )

    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        textColor=TEXT_COLOR,
        fontName='Helvetica',
        leading=14,
    )

    elements = []

    # ═══════════════════════════════════════════════════════════════
    # PORTADA PROFESIONAL
    # ═══════════════════════════════════════════════════════════════

    # Espacio para que la portada se centre verticalmente
    elements.append(Spacer(1, 60))

    # Logo grande en la portada
    if BAUSEN_LOGO_BASE64:
        try:
            logo_data = BAUSEN_LOGO_BASE64.split(',')[1] if ',' in BAUSEN_LOGO_BASE64 else BAUSEN_LOGO_BASE64
            logo_bytes = base64.b64decode(logo_data)
            logo_img = Image(BytesIO(logo_bytes))
            logo_img.drawHeight = 1.8*inch
            logo_img.drawWidth = 4.2*inch
            logo_img.hAlign = 'CENTER'

            # Card container para el logo
            logo_container = Table([[logo_img]], colWidths=[5*inch], rowHeights=[2.4*inch])
            logo_container.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, -1), colors.white),
                ('BOX', (0, 0), (-1, -1), 2, BORDER_COLOR),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('LEFTPADDING', (0, 0), (-1, -1), 15),
                ('RIGHTPADDING', (0, 0), (-1, -1), 15),
                ('TOPPADDING', (0, 0), (-1, -1), 15),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 15),
            ]))
            elements.append(logo_container)
            elements.append(Spacer(1, 30))
        except Exception:
            elements.append(Paragraph(
                '<font size=44 color="#0033A0"><b>BAUSEN</b></font>',
                ParagraphStyle('logo_text', alignment=TA_CENTER)
            ))
            elements.append(Spacer(1, 20))

    # Título principal de la portada
    elements.append(Paragraph(
        '<font size=34 color="#0033A0"><b>REPORTE DE</b></font>',
        ParagraphStyle('cover_title1', alignment=TA_CENTER)
    ))
    elements.append(Paragraph(
        '<font size=28 color="#2563EB"><b>RESPALDO DE BASE DE DATOS</b></font>',
        ParagraphStyle('cover_title2', alignment=TA_CENTER, spaceAfter=30)
    ))

    # Línea decorativa naranja
    line_data = [['']]
    line_table = Table(line_data, colWidths=[3*inch], rowHeights=[3])
    line_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), ACCENT_ORANGE),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    elements.append(line_table)
    elements.append(Spacer(1, 30))

    # KPI cards de la portada
    estado_color = '#10b981' if backup.status == 'success' else '#ef4444'
    kpi_data = [[
        Paragraph(f'<font size=8 color="#6b7280">ID RESPALDO</font><br/><font size=16 color="#0033A0"><b>#{backup.id}</b></font>', ParagraphStyle('kpi', alignment=TA_CENTER)),
        Paragraph(f'<font size=8 color="#6b7280">TIPO</font><br/><font size=12 color="#1f2937"><b>{backup.get_backup_type_display()}</b></font>', ParagraphStyle('kpi', alignment=TA_CENTER)),
        Paragraph(f'<font size=8 color="#6b7280">ESTADO</font><br/><font size=12 color="{estado_color}"><b>{backup.get_status_display()}</b></font>', ParagraphStyle('kpi', alignment=TA_CENTER)),
        Paragraph(f'<font size=8 color="#6b7280">TAMAÑO</font><br/><font size=12 color="#1f2937"><b>{backup.size_display}</b></font>', ParagraphStyle('kpi', alignment=TA_CENTER)),
    ]]
    kpi_table = Table(kpi_data, colWidths=[1.6*inch, 1.6*inch, 1.6*inch, 1.6*inch])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), BG_COLOR),
        ('BOX', (0, 0), (-1, -1), 1, BORDER_COLOR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
    ]))
    elements.append(kpi_table)
    elements.append(Spacer(1, 30))

    # Metadatos de la portada
    elements.append(Paragraph(
        f'<font size=10 color="#6b7280">Generado: {datetime.now().strftime("%d de %B de %Y - %H:%M")}</font>',
        ParagraphStyle('cover_date', alignment=TA_CENTER)
    ))
    elements.append(Spacer(1, 8))
    ejecutor = backup.executed_by.get_full_name() if backup.executed_by else 'Sistema'
    elements.append(Paragraph(
        f'<font size=10 color="#6b7280">Ejecutado por: {ejecutor}</font>',
        ParagraphStyle('cover_exec', alignment=TA_CENTER)
    ))
    elements.append(Spacer(1, 40))
    elements.append(Paragraph(
        '<font size=8 color="#9ca3af">Sistema de Reclutamiento v1.0 • Powered by Django & Bausen</font>',
        ParagraphStyle('cover_version', alignment=TA_CENTER)
    ))

    elements.append(PageBreak())

    # ═══════════════════════════════════════════════════════════════
    # RESUMEN EJECUTIVO
    # ═══════════════════════════════════════════════════════════════

    elements.append(Paragraph('RESUMEN EJECUTIVO', section_title_style))
    elements.append(Paragraph(
        'Información general del respaldo de base de datos',
        section_subtitle_style
    ))

    elements.append(Paragraph(
        f'Este documento contiene el reporte detallado del respaldo #{backup.id} '
        f'realizado el {backup.started_at.strftime("%d/%m/%Y a las %H:%M:%S") if backup.started_at else "N/A"}. '
        'Incluye información general, estadísticas por tabla y registros de las principales entidades del sistema.',
        normal_style
    ))
    elements.append(Spacer(1, 10))

    # Tabla de información general
    info_data = [
        ['Campo', 'Valor'],
        ['ID del Respaldo', str(backup.id)],
        ['Tipo de Respaldo', backup.get_backup_type_display()],
        ['Operación', backup.get_operation_display()],
        ['Estado', backup.get_status_display()],
        ['Fecha de Inicio', backup.started_at.strftime('%d/%m/%Y %H:%M:%S') if backup.started_at else 'N/A'],
        ['Fecha de Finalización', backup.finished_at.strftime('%d/%m/%Y %H:%M:%S') if backup.finished_at else 'N/A'],
        ['Duración', backup.duration_display],
        ['Tamaño del Archivo', backup.size_display],
        ['Nombre del Archivo', backup.file_name or 'N/A'],
        ['Total de Tablas', str(backup.tables_count) if backup.tables_count else 'N/A'],
        ['Total de Registros', str(backup.records_count) if backup.records_count else 'N/A'],
        ['Hash SHA-256', (backup.hash_sha256[:48] + '...' if backup.hash_sha256 and len(backup.hash_sha256) > 48 else backup.hash_sha256) or 'N/A'],
        ['Ejecutado por', backup.executed_by.get_full_name() if backup.executed_by else 'Sistema'],
        ['Notas', backup.notes or 'Sin observaciones'],
    ]

    info_table = Table(info_data, colWidths=[2.5*inch, 4.5*inch])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('BACKGROUND', (0, 1), (0, -1), BG_COLOR),
        ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 1), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 1), (1, -1), 'LEFT'),
        ('TEXTCOLOR', (0, 1), (-1, -1), TEXT_COLOR),
        ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_COLOR]),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(info_table)

    elements.append(PageBreak())

    # ═══════════════════════════════════════════════════════════════
    # ESTADÍSTICAS POR TABLA
    # ═══════════════════════════════════════════════════════════════

    elements.append(Paragraph('ESTADÍSTICAS POR TABLA', section_title_style))
    elements.append(Paragraph(
        'Detalle de tamaño y registros por tabla en la base de datos',
        section_subtitle_style
    ))

    try:
        stats = _get_table_stats()
        stats_data = [['Tabla', 'Registros', 'Tamaño (bytes)', 'Tamaño']]

        for t in stats:
            sz = t['total_size']
            if sz < 1024:
                size_str = f"{sz} B"
            elif sz < 1024 * 1024:
                size_str = f"{sz / 1024:.1f} KB"
            else:
                size_str = f"{sz / (1024 * 1024):.2f} MB"

            stats_data.append([
                t['table_name'],
                f"{t['row_count']:,}",
                f"{sz:,}",
                size_str
            ])

        stats_table = Table(stats_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), PRIMARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_COLOR]),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(stats_table)
    except Exception as e:
        elements.append(Paragraph(
            f'<font color="red">Error al obtener estadísticas: {str(e)}</font>',
            normal_style
        ))

    elements.append(PageBreak())

    # ═══════════════════════════════════════════════════════════════
    # HELPER: Crear encabezados de módulo
    # ═══════════════════════════════════════════════════════════════
    def _module_header(title):
        """Crea el banner azul del módulo con icono unicode"""
        header_data = [[title]]
        header = Table(header_data, colWidths=[7*inch])
        header.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), PRIMARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ]))
        return header

    def _styled_table(data, col_widths):
        """Crea una tabla de datos con estilo consistente"""
        t = Table(data, colWidths=col_widths)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), SECONDARY_COLOR),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('GRID', (0, 0), (-1, -1), 0.5, BORDER_COLOR),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, BG_COLOR]),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ]))
        return t

    # ═══════════════════════════════════════════════════════════════
    # MÓDULO: USUARIOS DEL SISTEMA
    # ═══════════════════════════════════════════════════════════════

    elements.append(Spacer(1, 5))
    elements.append(_module_header('USUARIOS DEL SISTEMA'))
    elements.append(Spacer(1, 10))

    try:
        from apps.accounts.models import User
        users = User.objects.all().order_by('id')[:100]

        if users.exists():
            users_data = [['ID', 'Nombre Completo', 'Email', 'Rol', 'Activo', 'Fecha Registro']]

            for user in users:
                users_data.append([
                    str(user.id),
                    user.get_full_name() or 'Sin nombre',
                    user.email,
                    user.role.upper(),
                    'Si' if user.is_active else 'No',
                    user.date_joined.strftime('%d/%m/%Y') if user.date_joined else 'N/A',
                ])

            elements.append(_styled_table(
                users_data,
                [0.5*inch, 1.8*inch, 2*inch, 0.8*inch, 0.6*inch, 1.3*inch]
            ))
        else:
            elements.append(Paragraph('No hay usuarios registrados.', normal_style))
    except Exception as e:
        elements.append(Paragraph(
            f'<font color="red">Error al obtener usuarios: {str(e)}</font>',
            normal_style
        ))

    elements.append(PageBreak())

    # ═══════════════════════════════════════════════════════════════
    # MÓDULO: PERFILES DE RECLUTAMIENTO
    # ═══════════════════════════════════════════════════════════════

    elements.append(_module_header('PERFILES DE RECLUTAMIENTO'))
    elements.append(Spacer(1, 10))

    try:
        from apps.profiles.models import Profile
        profiles = Profile.objects.select_related('client', 'created_by').all().order_by('-id')[:100]

        if profiles.exists():
            profiles_data = [['ID', 'Puesto', 'Cliente', 'Estado', 'Creado por', 'Fecha']]

            for profile in profiles:
                profiles_data.append([
                    str(profile.id),
                    profile.position_title or 'Sin titulo',
                    profile.client.company_name if profile.client else 'N/A',
                    profile.get_status_display(),
                    profile.created_by.get_full_name() if profile.created_by else 'N/A',
                    profile.created_at.strftime('%d/%m/%Y') if profile.created_at else 'N/A',
                ])

            elements.append(_styled_table(
                profiles_data,
                [0.5*inch, 1.8*inch, 1.5*inch, 1.2*inch, 1.2*inch, 0.8*inch]
            ))
        else:
            elements.append(Paragraph('No hay perfiles registrados.', normal_style))
    except Exception as e:
        elements.append(Paragraph(
            f'<font color="red">Error al obtener perfiles: {str(e)}</font>',
            normal_style
        ))

    elements.append(PageBreak())

    # ═══════════════════════════════════════════════════════════════
    # MÓDULO: CANDIDATOS
    # ═══════════════════════════════════════════════════════════════

    elements.append(_module_header('CANDIDATOS'))
    elements.append(Spacer(1, 10))

    try:
        from apps.candidates.models import Candidate
        candidates = Candidate.objects.all().order_by('-id')[:100]

        if candidates.exists():
            cand_data = [['ID', 'Nombre Completo', 'Email', 'Telefono', 'Estado', 'Fecha']]

            for c in candidates:
                cand_data.append([
                    str(c.id),
                    f"{c.first_name} {c.last_name}",
                    c.email or 'N/A',
                    c.phone or 'N/A',
                    c.status,
                    c.created_at.strftime('%d/%m/%Y') if c.created_at else 'N/A',
                ])

            elements.append(_styled_table(
                cand_data,
                [0.5*inch, 1.8*inch, 1.8*inch, 1.2*inch, 1*inch, 0.7*inch]
            ))
        else:
            elements.append(Paragraph('No hay candidatos registrados.', normal_style))
    except Exception as e:
        elements.append(Paragraph(
            f'<font color="red">Error al obtener candidatos: {str(e)}</font>',
            normal_style
        ))

    elements.append(PageBreak())

    # ═══════════════════════════════════════════════════════════════
    # MÓDULO: CLIENTES
    # ═══════════════════════════════════════════════════════════════

    elements.append(_module_header('CLIENTES'))
    elements.append(Spacer(1, 10))

    try:
        from apps.clients.models import Client
        clients = Client.objects.all().order_by('-id')[:100]

        if clients.exists():
            clients_data = [['ID', 'Empresa', 'RFC', 'Contacto', 'Telefono', 'Fecha']]

            for client in clients:
                clients_data.append([
                    str(client.id),
                    client.company_name,
                    client.rfc or 'N/A',
                    client.contact_name or 'N/A',
                    client.contact_phone or 'N/A',
                    client.created_at.strftime('%d/%m/%Y') if client.created_at else 'N/A',
                ])

            elements.append(_styled_table(
                clients_data,
                [0.5*inch, 1.8*inch, 1.2*inch, 1.5*inch, 1.2*inch, 0.8*inch]
            ))
        else:
            elements.append(Paragraph('No hay clientes registrados.', normal_style))
    except Exception as e:
        elements.append(Paragraph(
            f'<font color="red">Error al obtener clientes: {str(e)}</font>',
            normal_style
        ))

    elements.append(PageBreak())

    # ═══════════════════════════════════════════════════════════════
    # MÓDULO: HISTORIAL DE RESPALDOS
    # ═══════════════════════════════════════════════════════════════

    elements.append(_module_header('HISTORIAL DE RESPALDOS'))
    elements.append(Spacer(1, 10))

    try:
        backups_list = BackupLog.objects.select_related('executed_by').order_by('-started_at')[:50]

        if backups_list.exists():
            backups_data = [['ID', 'Tipo', 'Operacion', 'Estado', 'Tamano', 'Fecha', 'Usuario']]

            for bk in backups_list:
                backups_data.append([
                    str(bk.id),
                    bk.get_backup_type_display(),
                    bk.get_operation_display(),
                    bk.get_status_display(),
                    bk.size_display,
                    bk.started_at.strftime('%d/%m/%Y %H:%M') if bk.started_at else 'N/A',
                    bk.executed_by.get_full_name() if bk.executed_by else 'Sistema',
                ])

            elements.append(_styled_table(
                backups_data,
                [0.4*inch, 1*inch, 1*inch, 1*inch, 0.8*inch, 1.3*inch, 1.5*inch]
            ))
        else:
            elements.append(Paragraph('No hay historial de respaldos.', normal_style))
    except Exception as e:
        elements.append(Paragraph(
            f'<font color="red">Error al obtener historial: {str(e)}</font>',
            normal_style
        ))

    # ═══════════════════════════════════════════════════════════════
    # CONSTRUIR EL PDF
    # ═══════════════════════════════════════════════════════════════

    doc.build(elements, onFirstPage=on_every_page, onLaterPages=on_every_page)

    return tmp.name


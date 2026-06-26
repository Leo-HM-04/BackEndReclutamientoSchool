import logging

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import CandidateDocument, CandidateProfessionalLicenseVerification

logger = logging.getLogger(__name__)


@receiver(post_save, sender=CandidateDocument)
def bootstrap_professional_license_verification(sender, instance, created, **kwargs):
    """
    Crea el esqueleto de verificación cuando se sube una cédula profesional.

    No ejecuta OCR ni consulta externa todavía; solo deja persistido el estado
    inicial para que las siguientes fases trabajen sobre una entidad estable.
    """
    if instance.document_type != CandidateDocument.DOCUMENT_TYPE_CEDULA_PROFESIONAL:
        return

    verification, was_created = CandidateProfessionalLicenseVerification.objects.get_or_create(
        document=instance,
        defaults={
            'candidate': instance.candidate,
            'status': CandidateProfessionalLicenseVerification.STATUS_PENDING,
            'source_system': CandidateProfessionalLicenseVerification.SOURCE_SEP_RNP,
            'evidence_summary': (
                'Registro inicial creado al subir la cédula profesional. '
                'Pendiente extracción OCR específica y consulta oficial SEP.'
            ),
            'comparison_summary': {
                'bootstrap_source': 'candidate_document_post_save',
                'document_type': instance.document_type,
                'document_id': str(instance.id),
            },
        },
    )

    updates = []
    if verification.candidate_id != instance.candidate_id:
        verification.candidate = instance.candidate
        updates.append('candidate')

    if updates:
        verification.save(update_fields=updates)

    if was_created:
        def enqueue_extraction() -> None:
            from .professional_license_service import extract_professional_license_data
            from .tasks import extract_professional_license_data_task

            try:
                task = extract_professional_license_data_task.delay(verification.pk)
                comparison_summary = dict(verification.comparison_summary or {})
                comparison_summary['ocr_task_id'] = task.id
                comparison_summary['ocr_task_name'] = extract_professional_license_data_task.name
                verification.status = CandidateProfessionalLicenseVerification.STATUS_QUEUED
                verification.comparison_summary = comparison_summary
                verification.evidence_summary = (
                    'Registro inicial creado al subir la cédula profesional. '
                    'OCR específico en cola para preparar la verificación oficial SEP.'
                )
                verification.save(update_fields=['status', 'comparison_summary', 'evidence_summary', 'updated_at'])
            except Exception:
                logger.exception(
                    'No se pudo encolar extracción de cédula; se ejecutará de forma síncrona. '
                    'document_id=%s verification_id=%s',
                    instance.id,
                    verification.pk,
                )
                extract_professional_license_data(verification.pk)

        transaction.on_commit(enqueue_extraction)
        logger.info(
            'Bootstrap de verificación de cédula creado: document_id=%s candidate_id=%s',
            instance.id,
            instance.candidate_id,
        )
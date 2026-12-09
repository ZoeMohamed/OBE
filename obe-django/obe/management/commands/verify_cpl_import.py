import hashlib
from decimal import Decimal
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from obe.models import (
    ImportedCourseResult, ImportedCplMeasurement, ImportedCplSource,
    ImportedDataset,
)


TOLERANCE = Decimal('.000001')


class Command(BaseCommand):
    help = 'Verifikasi checksum, jumlah baris, dan hitung ulang semua hasil CPL impor dari tabel sumber DB.'

    def add_arguments(self, parser):
        parser.add_argument('--dataset', help='ID dataset; default dataset Active terbaru')
        parser.add_argument('--path', help='opsional: cocokkan checksum dengan file workbook')

    def handle(self, *args, **options):
        qs=ImportedDataset.objects.all().order_by('-imported_at')
        dataset=(qs.filter(pk=options['dataset']).first() if options['dataset']
                 else qs.filter(status='Active').first())
        if dataset is None:
            raise CommandError('Dataset impor tidak ditemukan.')
        if options['path']:
            path=Path(options['path']).expanduser().resolve()
            if not path.is_file():
                raise CommandError(f'File tidak ditemukan: {path}')
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            if digest!=dataset.source_sha256:
                raise CommandError(f'Checksum berbeda: file={digest}, database={dataset.source_sha256}')

        errors=[]
        measurements=(ImportedCplMeasurement.objects.filter(dataset=dataset)
            .select_related('student','cpl','period'))
        checked=0
        for measurement in measurements.iterator(chunk_size=500):
            sources=list(ImportedCplSource.objects.filter(measurement=measurement)
                .select_related('course_result','course_map'))
            if not sources:
                errors.append(f'{measurement.id}: tidak memiliki sumber')
                continue
            measured=sum((item.course_map.raw_weight for item in sources),Decimal('0'))
            points=sum((
                item.course_result.final_score*item.course_map.raw_weight/Decimal('100')
                for item in sources
            ),Decimal('0'))
            value=points/measured*Decimal('100')
            coverage=measured/measurement.expected_weight*Decimal('100')
            comparisons={
                'measured_weight':(measured,measurement.measured_weight),
                'weighted_points':(points,measurement.weighted_points),
                'value':(value,measurement.value),
                'coverage_percent':(coverage,measurement.coverage_percent),
            }
            for label,(actual,stored) in comparisons.items():
                if abs(actual-stored)>TOLERANCE:
                    errors.append(f'{measurement.id} {label}: hitung={actual}, simpan={stored}')
            for source in sources:
                coefficient=(source.course_map.raw_weight/measured)
                contribution=source.course_result.final_score*coefficient
                if abs(coefficient-source.coefficient)>TOLERANCE:
                    errors.append(
                        f'{source.id} coefficient: hitung={coefficient}, simpan={source.coefficient}'
                    )
                if abs(contribution-source.contribution)>TOLERANCE:
                    errors.append(
                        f'{source.id} contribution: hitung={contribution}, simpan={source.contribution}'
                    )
            checked+=1
        if errors:
            preview='\n'.join(errors[:20])
            raise CommandError(f'{len(errors)} inkonsistensi ditemukan:\n{preview}')
        result_count=ImportedCourseResult.objects.filter(dataset=dataset).count()
        source_count=ImportedCplSource.objects.filter(measurement__dataset=dataset).count()
        self.stdout.write(self.style.SUCCESS(
            f'VALID: {dataset.id} · checksum={dataset.source_sha256} · '
            f'{result_count} nilai MK · {checked} hasil CPL · {source_count} sumber.'
        ))

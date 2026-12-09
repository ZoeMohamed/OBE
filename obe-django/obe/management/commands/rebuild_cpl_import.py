from decimal import Decimal, ROUND_HALF_UP

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from obe.models import ImportedCplMeasurement, ImportedCplSource, ImportedDataset


Q8 = Decimal('.00000001')


class Command(BaseCommand):
    help = 'Hitung ulang hasil dataset impor dari nilai MK dan mapping MK→CPL di database.'

    def add_arguments(self, parser):
        parser.add_argument('--dataset', help='ID dataset; default dataset Active terbaru')

    @transaction.atomic
    def handle(self, *args, **options):
        datasets=ImportedDataset.objects.all().order_by('-imported_at')
        dataset=(datasets.filter(pk=options['dataset']).first() if options['dataset']
                 else datasets.filter(status='Active').first())
        if dataset is None:
            raise CommandError('Dataset impor tidak ditemukan.')

        measurements=list(ImportedCplMeasurement.objects.filter(dataset=dataset))
        sources=list(ImportedCplSource.objects.filter(
            measurement__dataset=dataset,
        ).select_related('measurement','course_result','course_map'))
        by_measurement={}
        for source in sources:
            by_measurement.setdefault(source.measurement_id,[]).append(source)

        for measurement in measurements:
            items=by_measurement.get(measurement.id,[])
            if not items:
                raise CommandError(f'{measurement.id} tidak memiliki sumber.')
            measured=sum((item.course_map.raw_weight for item in items),Decimal('0'))
            points=sum((
                item.course_result.final_score*item.course_map.raw_weight/Decimal('100')
                for item in items
            ),Decimal('0'))
            expected=measurement.expected_weight
            measurement.weighted_points=points.quantize(Q8,rounding=ROUND_HALF_UP)
            measurement.measured_weight=measured.quantize(Q8,rounding=ROUND_HALF_UP)
            measurement.value=(points/measured*Decimal('100')).quantize(
                Q8,rounding=ROUND_HALF_UP,
            )
            measurement.coverage_percent=(measured/expected*Decimal('100')).quantize(
                Q8,rounding=ROUND_HALF_UP,
            )
            measurement.status=('Achieved' if measurement.value>=measurement.threshold
                                else 'Not Achieved')
            for source in items:
                source.coefficient=(source.course_map.raw_weight/measured).quantize(
                    Q8,rounding=ROUND_HALF_UP,
                )
                source.contribution=(
                    source.course_result.final_score*source.coefficient
                ).quantize(Q8,rounding=ROUND_HALF_UP)

        ImportedCplMeasurement.objects.bulk_update(
            measurements,
            ['weighted_points','measured_weight','value','coverage_percent','status'],
            batch_size=1000,
        )
        ImportedCplSource.objects.bulk_update(
            sources,['coefficient','contribution'],batch_size=1000,
        )
        self.stdout.write(self.style.SUCCESS(
            f'REBUILT: {dataset.id} · {len(measurements)} hasil CPL · '
            f'{len(sources)} sumber.'
        ))

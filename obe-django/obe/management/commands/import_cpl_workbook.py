from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError

from obe.importers import import_cpl_workbook, parse_cpl_workbook, workbook_report
from obe.models import Cohort, Curriculum, Program


class Command(BaseCommand):
    help = 'Validasi dan impor workbook nilai akhir MK→CPL sebagai snapshot historis yang dapat diaudit.'

    def add_arguments(self, parser):
        parser.add_argument('path')
        parser.add_argument('--program', default='IF')
        parser.add_argument('--curriculum', default='KUR-2020')
        parser.add_argument('--curriculum-version', type=int, default=1)
        parser.add_argument('--threshold', type=Decimal, default=Decimal('60'))
        parser.add_argument('--target-percent', type=Decimal, default=None,
                            help='opsional: target persentase cohort; workbook tidak menyediakannya')
        parser.add_argument('--apply', action='store_true', help='simpan setelah validasi; tanpa flag ini hanya dry-run')

    def handle(self, *args, **options):
        try:
            parsed = parse_cpl_workbook(options['path'])
        except (OSError, ValueError, RuntimeError) as exc:
            raise CommandError(str(exc)) from exc
        report = workbook_report(parsed)
        self.stdout.write('Validasi workbook berhasil:')
        for key, value in report.items():
            self.stdout.write(f'  {key}: {value}')
        self.stdout.write('  aturan: nilai akhir MK × bobot mentah; dinormalisasi terhadap bobot MK yang benar-benar tersedia')
        if not options['apply']:
            self.stdout.write(self.style.WARNING('DRY-RUN: database belum diubah. Tambahkan --apply untuk mengimpor.'))
            return
        try:
            program = Program.objects.get(code=options['program'])
            curriculum = Curriculum.objects.get(
                program=program, code=options['curriculum'], version=options['curriculum_version'],
            )
            cohort = Cohort.objects.get(program=program, entry_year=parsed.cohort_year)
            dataset, created = import_cpl_workbook(
                parsed, program=program, curriculum=curriculum, cohort=cohort,
                threshold=options['threshold'], target_percent=options['target_percent'],
            )
        except (Program.DoesNotExist, Curriculum.DoesNotExist, Cohort.DoesNotExist) as exc:
            raise CommandError(f'Master program/kurikulum/angkatan tidak ditemukan: {exc}') from exc
        except ValueError as exc:
            raise CommandError(str(exc)) from exc
        if not created:
            self.stdout.write(self.style.WARNING(f'Dataset {dataset.id} dengan checksum sama sudah ada; tidak diduplikasi.'))
            return
        self.stdout.write(self.style.SUCCESS(
            f'Impor selesai: dataset={dataset.id}, mahasiswa={report["students"]}, '
            f'nilai_MK={report["course_results"]}, sumber={dataset.source_name}'
        ))

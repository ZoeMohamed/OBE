"""Replace OBE domain rows from a validated CSV/JSON data package.

Authentication users and LoginProfile rows belong to Django, not to the OBE
data package. They are deliberately preserved and reconnected to the imported
AppUser row with the same stable ID.
"""
import csv
import hashlib
import json
from pathlib import Path

from django.apps import apps
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from obe.models import AppUser, JsonDocument, LoginProfile


class Command(BaseCommand):
    help = 'Replace all OBE domain data from a compatible package; preserve Django logins.'

    def add_arguments(self, parser):
        parser.add_argument('source_dir', help='Folder data containing csv/, json/, and docs/schema_metadata.json')
        parser.add_argument(
            '--confirm-replace', action='store_true',
            help='Required acknowledgement that existing OBE domain rows will be replaced.',
        )

    def handle(self, *args, **options):
        if not options['confirm_replace']:
            raise CommandError('Tambahkan --confirm-replace untuk mengganti data domain OBE.')

        source = Path(options['source_dir']).expanduser().resolve()
        metadata_path = source / 'docs' / 'schema_metadata.json'
        manifest_path = source / 'docs' / 'table_manifest.csv'
        if not metadata_path.is_file() or not manifest_path.is_file():
            raise CommandError('Paket tidak lengkap: schema_metadata.json/table_manifest.csv tidak ditemukan.')

        metadata = json.loads(metadata_path.read_text(encoding='utf-8'))
        models = {
            model._meta.db_table.removeprefix('obe_'): model
            for model in apps.get_app_config('obe').get_models()
            if model is not LoginProfile
        }
        package_tables = set(metadata['import_order'])
        model_tables = set(models)
        if package_tables != model_tables:
            missing = sorted(model_tables - package_tables)
            unknown = sorted(package_tables - model_tables)
            raise CommandError(f'Schema tidak kompatibel; missing={missing}, unknown={unknown}')

        manifest = {
            row['table']: int(row['rows'])
            for row in csv.DictReader(manifest_path.open(encoding='utf-8', newline=''))
        }
        rows_by_table = {}
        ids_by_table = {}
        total = 0
        for table in metadata['import_order']:
            csv_path = source / 'csv' / f'{table}.csv'
            if not csv_path.is_file():
                raise CommandError(f'CSV tidak ditemukan: {csv_path}')
            expected_columns = [column[0] for column in metadata['tables'][table]]
            with csv_path.open(encoding='utf-8', newline='') as handle:
                reader = csv.DictReader(handle)
                if reader.fieldnames != expected_columns:
                    raise CommandError(f'Kolom {table} tidak cocok: {reader.fieldnames}')
                rows = list(reader)
            if len(rows) != manifest.get(table):
                raise CommandError(
                    f'Jumlah {table} tidak cocok: CSV={len(rows)}, manifest={manifest.get(table)}'
                )
            ids = [row['id'] for row in rows]
            if len(ids) != len(set(ids)):
                raise CommandError(f'Primary key duplikat pada {table}.')
            rows_by_table[table] = rows
            ids_by_table[table] = set(ids)
            total += len(rows)

        preserved_profiles = list(LoginProfile.objects.values_list('user__username', 'domain_user_id'))
        missing_profile_ids = sorted({domain_id for _, domain_id in preserved_profiles} - ids_by_table['app_user'])
        if missing_profile_ids:
            raise CommandError(
                'Paket tidak memiliki identitas domain untuk login yang dipertahankan: '
                + ', '.join(missing_profile_ids)
            )

        with transaction.atomic():
            removed = 0
            for table in reversed(metadata['import_order']):
                if table == 'app_user':
                    continue
                removed += models[table].objects.all().delete()[0]

            preserved_domain_ids = {domain_id for _, domain_id in preserved_profiles}
            removed += AppUser.objects.exclude(pk__in=preserved_domain_ids).delete()[0]

            imported = 0
            for table in metadata['import_order']:
                model = models[table]
                column_map = {field.column: field.attname for field in model._meta.fields}
                items = []
                for row in rows_by_table[table]:
                    values = {
                        column_map[key]: None if value == '' else value
                        for key, value in row.items()
                    }
                    if table == 'json_document':
                        json_path = (source / row['json_file']).resolve()
                        if source not in json_path.parents or not json_path.is_file():
                            raise CommandError(f'Path JSON tidak valid: {row["json_file"]}')
                        payload = json.loads(json_path.read_text(encoding='utf-8'))[row['json_key']]
                        canonical = json.dumps(
                            payload, ensure_ascii=False, sort_keys=True, separators=(',', ':'),
                        )
                        if hashlib.sha256(canonical.encode()).hexdigest() != row['sha256']:
                            raise CommandError(f'Checksum JSON tidak cocok: {row["id"]}')
                        values['body'] = payload

                    if table == 'app_user' and row['id'] in preserved_domain_ids:
                        defaults = {key: value for key, value in values.items() if key != 'id'}
                        AppUser.objects.update_or_create(pk=row['id'], defaults=defaults)
                    else:
                        items.append(model(**values))
                if items:
                    model.objects.bulk_create(items, batch_size=500)
                imported += len(rows_by_table[table])
                self.stdout.write(f'{table}: {len(rows_by_table[table])}')

        self.stdout.write(self.style.SUCCESS(
            f'Selesai: {removed} baris domain lama dihapus; {imported}/{total} baris baru diimpor; '
            f'{len(preserved_profiles)} login Django dipertahankan.'
        ))

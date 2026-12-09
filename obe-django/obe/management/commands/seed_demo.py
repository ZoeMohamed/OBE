import csv, hashlib, json
from django.apps import apps
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from obe.models import JsonDocument

class Command(BaseCommand):
    help='Import original CSV/JSON once; never overwrite existing domain records.'
    @transaction.atomic
    def handle(self,*args,**options):
        metadata=json.loads((settings.DATA_DIR/'docs/schema_metadata.json').read_text())
        models={m._meta.db_table.removeprefix('obe_'):m for m in apps.get_app_config('obe').get_models()}
        if any(models[t].objects.exists() for t in metadata['import_order']):
            self.stdout.write('Data OBE sudah ada: impor dilewati tanpa menimpa perubahan.');return
        total=0
        for table in metadata['import_order']:
            model=models[table];items=[]
            with (settings.DATA_DIR/'csv'/f'{table}.csv').open(encoding='utf-8',newline='') as f:
                for row in csv.DictReader(f):
                    column_map={field.column:field.attname for field in model._meta.fields}
                    values={column_map[k]:None if v=='' else v for k,v in row.items()}
                    if table=='json_document':
                        path=(settings.DATA_DIR/row['json_file']).resolve()
                        if settings.DATA_DIR.resolve() not in path.parents:raise CommandError('Invalid JSON path')
                        body=json.loads(path.read_text())[row['json_key']]
                        canonical=json.dumps(body,ensure_ascii=False,sort_keys=True,separators=(',',':'))
                        if hashlib.sha256(canonical.encode()).hexdigest()!=row['sha256']:raise CommandError('JSON checksum mismatch')
                        values['body']=body
                    items.append(model(**values))
            model.objects.bulk_create(items,batch_size=100)
            total+=len(items)
            self.stdout.write(f'{table}: {len(items)}')
        self.stdout.write(self.style.SUCCESS(f'{len(metadata["tables"])} tabel; {total} baris berhasil diimpor.'))

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand,CommandError
from django.core.exceptions import ValidationError,PermissionDenied
from obe.services import calculate_class
class Command(BaseCommand):
    help='Create immutable student/class achievement snapshots from Released scores.'
    def add_arguments(self,parser):
        parser.add_argument('class_id');parser.add_argument('--username',required=True)
    def handle(self,*args,**opts):
        try:
            user=get_user_model().objects.get(username=opts['username'])
            run=calculate_class(user,opts['class_id'])
        except (get_user_model().DoesNotExist,ValidationError,PermissionDenied) as e:raise CommandError(str(e))
        self.stdout.write(self.style.SUCCESS(f'Run baru: {run.pk}; hasil lama dipertahankan.'))

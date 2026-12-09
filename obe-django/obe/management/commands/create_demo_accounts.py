import getpass
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from obe.models import AppUser,LoginProfile
class Command(BaseCommand):
    help='Create five scoped demo logins with a password chosen interactively; existing passwords untouched.'
    @transaction.atomic
    def handle(self,*args,**opts):
        password=getpass.getpass('Password untuk 5 akun demo (minimal 8 karakter): ')
        if password!=getpass.getpass('Ulangi password: '):raise CommandError('Password tidak sama')
        try:validate_password(password)
        except ValidationError as e:raise CommandError('; '.join(e.messages))
        for username,domain in [('kaprodi','U01'),('dosen','U02'),('gpm','U03'),('wali','U04'),('mahasiswa','US001')]:
            if not AppUser.objects.filter(pk=domain).exists():raise CommandError('Jalankan seed_demo dahulu')
            user,created=get_user_model().objects.get_or_create(username=username)
            if created:user.set_password(password);user.save()
            LoginProfile.objects.get_or_create(user=user,defaults={'domain_user_id':domain})
            self.stdout.write(f'{username}: '+('dibuat' if created else 'sudah ada; password tetap'))

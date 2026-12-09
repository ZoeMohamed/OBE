from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand,CommandError
from obe.models import AppUser,LoginProfile
class Command(BaseCommand):
    help='Link an existing Django login to a domain identity; no implicit permission changes.'
    def add_arguments(self,parser):
        parser.add_argument('username');parser.add_argument('domain_id')
    def handle(self,*args,**opts):
        try:
            user=get_user_model().objects.get(username=opts['username'])
            domain=AppUser.objects.get(pk=opts['domain_id'])
        except (get_user_model().DoesNotExist,AppUser.DoesNotExist):raise CommandError('Login atau domain ID tidak ditemukan')
        LoginProfile.objects.update_or_create(user=user,defaults={'domain_user':domain})
        self.stdout.write(self.style.SUCCESS(f'{user.username} -> {domain.id} ({domain.name})'))

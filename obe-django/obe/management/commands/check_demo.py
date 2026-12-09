from decimal import Decimal
from django.core.management.base import BaseCommand, CommandError
from obe.models import *
class Command(BaseCommand):
    help='Recompute every stored achievement from source scores and verify scope/draft integrity.'
    def handle(self,*args,**opts):
        count=0
        for a in Achievement.objects.all():
            if a.scope=='Student':
                src=AchievementSource.objects.filter(achievement=a).select_related('score__assessment','score__enrollment')
                if not src.exists():raise CommandError(f'{a.pk}: no source')
                value=Decimal(0)
                for s in src:
                    if s.score.status!='Released' or s.score.enrollment.student_id!=a.student_id or s.score.enrollment.class_ref_id!=a.run.class_ref_id:raise CommandError(f'{a.pk}: invalid source scope/status')
                    value+=s.score.raw_score/s.score.assessment.max_score*100*s.coefficient
            else:
                members=Achievement.objects.filter(id__in=AchievementMember.objects.filter(achievement=a).values('member_id'))
                if not members.exists() or members.values('student_id').distinct().count()!=members.count():raise CommandError('Empty/duplicate cohort')
                value=Decimal(members.filter(value__gte=a.target_ref.threshold).count())*100/members.count()
            if abs(value-a.value)>Decimal('.00001'):raise CommandError(f'{a.pk}: expected {value}, got {a.value}')
            count+=1
        self.stdout.write(self.style.SUCCESS(f'PASS: {count} capaian sesuai sumber Released dan scope mahasiswa.'))

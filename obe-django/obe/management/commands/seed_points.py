"""Dataset kecil bermodel poin, untuk menguji rumus N point tanpa menyentuh
data lama.

Dipilih lewat filter Kurikulum di dashboard, berdampingan dengan KUR-2020.
Ukurannya sengaja minimal tetapi memuat edge case yang ingin kita lihat:

  * CPL tanpa MK sama sekali          -> 0 poin, harus dikeluarkan (bukan nol)
  * satu CPMK ke SATU CPL             -> model ideal papan tulis
  * dua CPMK satu MK ke CPL SAMA      -> struktur lama yang diperbolehkan
  * satu CPMK ke DUA CPL              -> struktur lama yang diperbolehkan
  * SKS berbeda-beda                  -> pembagian proporsional tidak rata
  * mahasiswa tidak mengambil satu MK -> cakupan < 100%
  * nilai di bawah ambang             -> penanda merah
"""
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from obe.models import *
from obe.services import calculate_class

P='PT-'
# kode, nama, sks, semester, periode
MK=[('PA','Pengantar Poin',2,1,'P1'),
    ('PB','Basis Poin',3,1,'P1'),
    ('PC','Cakupan Poin',3,2,'P2'),
    ('PD','Desain Poin',4,2,'P2')]
# CPL yang dipetakan tiap MK
PETA={'PA':['C1'],'PB':['C1','C2'],'PC':['C2'],'PD':['C1','C3']}
# CPMK tiap MK -> daftar (kode CPMK, CPL tujuan, bobot porsi)
CPMK={
    'PA':[('K1','C1',Decimal('1.0'))],                                  # 1 CPMK -> 1 CPL
    'PB':[('K1','C1',Decimal('1.0')),('K2','C2',Decimal('1.0'))],       # beda CPL
    'PC':[('K1','C2',Decimal('0.7')),('K2','C2',Decimal('0.3'))],       # dua CPMK -> CPL sama
    'PD':[('K1','C1',Decimal('1.0')),('K1','C3',Decimal('1.0')),        # satu CPMK -> dua CPL
          ('K2','C1',Decimal('0.0001'))],
}
# nim, nama, nilai per MK (None = tidak diambil)
MHS=[('PT001','Poin Tinggi',{'PA':95,'PB':92,'PC':90,'PD':93}),
     ('PT002','Poin Sedang',{'PA':78,'PB':75,'PC':80,'PD':77}),
     ('PT003','Poin Gagal MK',{'PA':88,'PB':45,'PC':82,'PD':85}),      # satu MK di bawah ambang
     ('PT004','Poin Belum Lengkap',{'PA':84,'PB':81,'PC':79,'PD':None}),# cakupan < 100%
     ('PT005','Poin Rendah',{'PA':58,'PB':61,'PC':55,'PD':60})]        # semua rendah


class Command(BaseCommand):
    help='Seed dataset poin minimal (kurikulum KUR-POIN) untuk uji rumus N point.'

    def add_arguments(self,parser):
        parser.add_argument('--username',default='shakilaAdmin')
        parser.add_argument('--reset',action='store_true',help='Hapus dataset PT- lalu buat ulang.')

    @transaction.atomic
    def handle(self,*a,**o):
        from django.contrib.auth import get_user_model
        if o['reset']:
            for model in (Achievement,CalculationRun,RubricScore,Score,Enrollment,
                          AssessmentCpmkMap,RubricItem,Rubric,Assessment,RpsMeeting,
                          CpmkCplMap,RpsCpmk,Rps,ClassSection,CourseCplMap,OutcomeTarget,
                          Cpmk,Cpl,CurriculumCourse,Course,Student,Cohort,Curriculum):
                model.objects.filter(pk__startswith=P).delete()
            self.stdout.write('dataset lama PT- dihapus')

        owner=AppUser.objects.get(pk='U01')
        prog=Program.objects.first()
        kur=Curriculum.objects.create(id=P+'KUR',program=prog,code='KUR-POIN',version=1,
            status='Approved',owner=owner,approved_at=timezone.now())
        cpl={}
        for kode,nama in [('C1','Menerapkan model poin'),('C2','Menganalisis cakupan poin'),
                          ('C3','Merancang pembagian poin'),('C4','CPL tanpa mata kuliah')]:
            cpl[kode]=Cpl.objects.create(id=P+kode,curriculum=kur,code='CPL-'+kode,
                statement=nama,version=1,status='Approved',owner=owner)
        cohort=Cohort.objects.create(id=P+'COH',program=prog,curriculum=kur,
            entry_year=2027,status='Active')

        formula=FormulaPolicy.objects.filter(code='WEIGHTED-ATTAINMENT').first()
        kelas={}
        for kode,nama,sks,smt,per in MK:
            course=Course.objects.create(id=P+kode,program=prog,code=kode,name=nama,credits=sks)
            cc=CurriculumCourse.objects.create(id=P+'CC'+kode,curriculum=kur,course=course,semester=smt)
            for c in PETA[kode]:
                CourseCplMap.objects.create(id=P+'M'+kode+c,curriculum_course=cc,cpl=cpl[c],
                    contribution=Decimal('1'),version=1,status='Approved',rationale='seed poin')
            kelas[kode]=ClassSection.objects.create(id=P+'K'+kode,curriculum_course=cc,
                cohort=cohort,period_id=per,code='2027-'+kode,delivery_type='Luring',status='Active')

        # target: satu per CPL dan per CPMK, pada kedua periode
        for per in ('P1','P2'):
            for c in cpl.values():
                OutcomeTarget.objects.create(id=P+'T'+per+c.id,cpl=c,cpmk=None,formula=formula,
                    period_id=per,set_by=owner,set_at=timezone.now(),
                    target_percent=Decimal('75'),threshold=Decimal('60'))

        mhs={}
        for nim,nama,_ in MHS:
            u=AppUser.objects.create(id=P+nim,name=nama,email=nim.lower()+'@poin.invalid',status='Active')
            mhs[nim]=Student.objects.create(id=P+'S'+nim,user=u,cohort=cohort,nim=nim,status='Active')

        for kode,nama,sks,smt,per in MK:
            kls=kelas[kode]
            rps=Rps.objects.create(id=P+'R'+kode,class_ref=kls,version=1,title='RPS '+nama,
                status='Verified',author=owner,verified_by=AppUser.objects.get(pk='U03'),
                submitted_at=timezone.now(),verified_at=timezone.now())
            for w in range(1,17):
                RpsMeeting.objects.create(id=f'{P}MT{kode}{w}',rps=rps,week=w,
                    topic=f'Pertemuan {w}',method='Kuliah',minutes=100)
            rc={}
            for kk,ctarget,bobot in CPMK[kode]:
                if kk not in rc:
                    cm=Cpmk.objects.create(id=P+'P'+kode+kk,course=kls.curriculum_course.course,
                        code='CPMK-'+kk[-1],statement=f'{nama} {kk}',bloom_domain='Kognitif',
                        bloom_level=3,version=1,status='Approved')
                    rc[kk]=RpsCpmk.objects.create(id=P+'RC'+kode+kk,rps=rps,cpmk=cm)
                CpmkCplMap.objects.create(id=P+'CM'+kode+kk+ctarget,rps_cpmk=rc[kk],
                    course_cpl_map=CourseCplMap.objects.get(pk=P+'M'+kode+ctarget),
                    contribution=bobot,status='Approved',rationale='seed poin')
                OutcomeTarget.objects.get_or_create(id=P+'TC'+per+kode+kk,
                    defaults=dict(cpl=None,cpmk=rc[kk].cpmk,formula=formula,period_id=per,
                        set_by=owner,set_at=timezone.now(),
                        target_percent=Decimal('75'),threshold=Decimal('60')))
            asm=Assessment.objects.create(id=P+'A'+kode,rps=rps,code='UAS',name='Ujian',
                type='Exam',course_weight=Decimal('1'),max_score=Decimal('100'),
                status='Published',due_at=timezone.now())
            porsi=Decimal('1')/len(rc)
            for i,(kk,obj) in enumerate(rc.items()):
                w=porsi if i<len(rc)-1 else Decimal('1')-porsi*(len(rc)-1)
                AssessmentCpmkMap.objects.create(id=P+'AM'+kode+kk,assessment=asm,rps_cpmk=obj,weight=w)
            rub=Rubric.objects.create(id=P+'RB'+kode,assessment=asm,version=1,name='Rubrik',status='Published')
            item=RubricItem.objects.create(id=P+'RI'+kode,rubric=rub,criterion='Total',max_score=Decimal('100'))

            for nim,_,nilai in MHS:
                if nilai[kode] is None:continue
                en=Enrollment.objects.create(id=P+'E'+kode+nim,class_ref=kls,student=mhs[nim],status='Active')
                sc=Score.objects.create(id=P+'SC'+kode+nim,enrollment=en,assessment=asm,attempt=1,
                    raw_score=Decimal(nilai[kode]),rubric_score_total=Decimal(nilai[kode]),
                    status='Released',released_at=timezone.now(),graded_by=owner)
                RubricScore.objects.create(id=P+'RS'+kode+nim,score=sc,rubric_item=item,
                    points=Decimal(nilai[kode]),feedback='seed')

        user=get_user_model().objects.get(username=o['username'])
        for kode,_,_,_,_ in MK:
            calculate_class(user,kelas[kode].id)
        self.stdout.write(self.style.SUCCESS(
            f'KUR-POIN siap: {len(MK)} MK, {len(cpl)} CPL (1 tanpa MK), {len(MHS)} mahasiswa.'))

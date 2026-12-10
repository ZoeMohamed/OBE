from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from obe import dosen_views, kaprodi_views, views
urlpatterns=[path('admin/',admin.site.urls),path('login/',auth_views.LoginView.as_view(template_name='registration/login.html'),name='login'),path('logout/',auth_views.LogoutView.as_view(),name='logout'),path('',views.dashboard,name='dashboard'),path('radar/',views.radar,name='radar'),path('matriks/',views.matrix,name='matrix'),path('students/',views.students,name='students'),path('students/<str:nim>/cpl/',views.student_cpl_detail,name='student_cpl_detail'),path('classes/',views.classes,name='classes'),path('classes/<str:pk>/',views.class_detail,name='class_detail'),path('classes/<str:pk>/aksi/',views.class_action,name='class_action'),path('classes/<str:pk>/template/<str:kind>/',views.class_template,name='class_template'),path('kurikulum/',kaprodi_views.curriculum_list,name='curriculum_list'),path('kurikulum/template/kerangka/',kaprodi_views.curriculum_template,name='curriculum_template'),path('kurikulum/impor/',kaprodi_views.curriculum_import,name='curriculum_import'),path('kurikulum/konversi-workbook/',kaprodi_views.workbook_convert,name='workbook_convert'),path('kurikulum/<str:pk>/',kaprodi_views.curriculum_detail,name='curriculum_detail'),path('kurikulum/<str:pk>/template/target/',kaprodi_views.target_template,name='target_template'),path('kurikulum/<str:pk>/impor-target/',kaprodi_views.target_import,name='target_import'),path('achievement/<str:pk>/',views.trace,name='trace'),path('cqi/',views.cqi_list,name='cqi'),path('ai/',views.ai_list,name='ai'),path('evidence/<str:pk>/',views.evidence_download,name='evidence'),path('tables/',views.table_list,name='tables'),path('tables/<str:table>/export/',views.export_csv,name='export_csv')]

urlpatterns += [
    path("classes/<str:pk>/rps/edit/", dosen_views.rps_edit, name="rps_edit"),
    path("classes/<str:pk>/nilai/edit/", dosen_views.score_edit, name="score_edit"),
    path("kurikulum/<str:pk>/edit/", kaprodi_views.curriculum_edit, name="curriculum_edit"),
    path("kurikulum/<str:pk>/target/edit/", kaprodi_views.target_edit, name="target_edit"),
    path("kurikulum/<str:pk>/angkatan/", kaprodi_views.curriculum_cohort, name="curriculum_cohort"),
    path("kurikulum/<str:pk>/template/data-dasar/", kaprodi_views.basic_template, name="basic_template"),
    path("kurikulum/<str:pk>/impor-data-dasar/", kaprodi_views.basic_import, name="basic_import"),
]

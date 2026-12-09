from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from obe import views
urlpatterns=[path('admin/',admin.site.urls),path('login/',auth_views.LoginView.as_view(template_name='registration/login.html'),name='login'),path('logout/',auth_views.LogoutView.as_view(),name='logout'),path('',views.dashboard,name='dashboard'),path('matriks/',views.matrix,name='matrix'),path('students/',views.students,name='students'),path('students/<str:nim>/cpl/',views.student_cpl_detail,name='student_cpl_detail'),path('classes/',views.classes,name='classes'),path('classes/<str:pk>/',views.class_detail,name='class_detail'),path('achievement/<str:pk>/',views.trace,name='trace'),path('cqi/',views.cqi_list,name='cqi'),path('ai/',views.ai_list,name='ai'),path('evidence/<str:pk>/',views.evidence_download,name='evidence'),path('tables/',views.table_list,name='tables'),path('tables/<str:table>/export/',views.export_csv,name='export_csv')]

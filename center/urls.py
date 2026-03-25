from django.contrib import admin
from django.urls import path
from myapp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # BASIC PAGES
    path('', views.home),
    path('about/', views.about),

    # REGISTRATION
    path('register_institution/', views.register_institution),
    path('register_teacher/', views.register_teacher),
    path('register_student/', views.register_student),

    # LOGIN / LOGOUT
    path('login/', views.login_view),
    path('logout/', views.logout_view),


    # ------------------------ ADMIN URLS ------------------------
    path('admin_home/', views.admin_home),
    path('admin_dash/', views.admin_dash),

    path('admin_view_institutions/', views.admin_view_institutions),
    path('admin_pending_institutions/', views.admin_pending_institutions),
    path('approve_institution/', views.approve_institution),
    path('reject_institution/', views.reject_institution),
    path('block_institution/', views.block_institution),
    path('unblock_institution/', views.unblock_institution),

    path('admin_view_teachers/', views.admin_view_teachers),
    path('admin_pending_teachers/', views.admin_pending_teachers),
    path('approve_teacher/', views.approve_teacher),
    path('reject_teacher/', views.reject_teacher),
    path('block_teacher/', views.block_teacher),
    path('unblock_teacher/', views.unblock_teacher),

    path('admin_view_students/', views.admin_view_students),
    path('admin_view_feedback/', views.admin_view_feedback),
    path('reply_feedback/', views.reply_feedback),
    path('admin_view_reports/', views.admin_view_reports),


    # ------------------------ INSTITUTION URLS ------------------------
    path('institution_home/', views.institution_home),
    path('institution_dash/', views.institution_dash),

    path('institution_profile/', views.institution_profile),

    path('institution_add_vacancy/', views.add_vacancy),
    path('institution_view_vacancies/', views.institution_view_vacancies),
    path('institution_edit_vacancy/', views.edit_vacancy),
    path('institution_delete_vacancy/', views.delete_vacancy),

    path('institution_view_applications/', views.institution_view_applications),
    path('institution_approve_application/', views.approve_application),
    path('institution_reject_application/', views.reject_application),
    path('institution_view_teachers/', views.institution_view_teachers),
    path('institution_view_students/', views.institution_view_students),


    path('institution_view_admission_requests/', views.institution_view_admission_requests),
    path('institution_approve_admission/', views.approve_admission),
    path('institution_reject_admission/', views.reject_admission),
    path('institution_view_feedback/', views.institution_view_feedback),

    # ------------------------ TEACHER URLS ------------------------
    path('teacher_home/', views.teacher_home),
    path('teacher_dashboard/', views.teacher_dashboard),

    path('teacher_profile/', views.teacher_profile),
    path('teacher_edit_profile/', views.teacher_edit_profile),

    path('teacher_vacancies/', views.teacher_vacancy_list, name='teacher_vacancies'),
    path('teacher_apply_vacancy/<int:vacancy_id>/', views.teacher_apply_vacancy, name='teacher_apply_vacancy'),

    path('teacher_my_applications/', views.teacher_my_applications),
    # urls.py
    path("teacher_tuition_requests/", views.teacher_tuition_requests),
    path("teacher_approve_tuition/", views.teacher_approve_tuition),
    path("teacher_reject_tuition/", views.teacher_reject_tuition),
    path("teacher_view_feedback/", views.teacher_view_feedback),



    # ------------------------ STUDENT URLS ------------------------
    path('student_home/', views.student_home),
    path('student_dashboard/', views.student_dashboard),

    path('student_profile/', views.student_profile),
    path('student_edit_profile/', views.student_edit_profile),

    path('student_view_institutions/', views.student_view_institutions),

    # Single correct admission path (GET ?inst_id=)
    path('student_send_admission/', views.student_send_admission),

    path('student_institution_details/', views.student_institution_details),

    path('student_view_teachers/', views.student_view_teachers),

    # If tuition uses ?teacher_id=, keep like this:
    path('student_send_tuition/', views.student_send_tuition),

    path('student_my_requests/', views.student_my_requests),
    
    path('cancel_admission/', views.cancel_admission),
    path('cancel_tuition/', views.cancel_tuition),

    path('student_feedback/', views.student_feedback),
    path('student_report/', views.student_report),

]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

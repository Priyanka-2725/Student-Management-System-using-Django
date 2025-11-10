from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.custom_login, name='login'),
    path('logout/', views.custom_logout, name='logout'),
    path('dashboard/', views.student_list, name='student_list'),
    
    # Student URLs
    path('student/add/', views.student_create, name='student_create'),
    path('student/<int:pk>/', views.student_detail, name='student_detail'),
    path('student/<int:pk>/edit/', views.student_update, name='student_update'),
    path('student/<int:pk>/delete/', views.student_delete, name='student_delete'),
    path('student/<int:pk>/marks-report/', views.student_marks_report, name='student_marks_report'),
    
    # Subject URLs
    path('subjects/', views.subject_list, name='subject_list'),
    path('subject/add/', views.subject_create, name='subject_create'),
    path('subject/<int:pk>/edit/', views.subject_update, name='subject_update'),
    path('subject/<int:pk>/delete/', views.subject_delete, name='subject_delete'),
    
    # Mark URLs
    path('student/<int:student_pk>/add-mark/', views.add_mark, name='add_mark'),
    path('mark/<int:pk>/edit/', views.edit_mark, name='edit_mark'),
    path('mark/<int:pk>/delete/', views.delete_mark, name='delete_mark'),
]

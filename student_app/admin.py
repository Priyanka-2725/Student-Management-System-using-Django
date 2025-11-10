from django.contrib import admin
from .models import Student, Subject, Mark

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['student_id', 'full_name', 'email', 'department', 'grade']
    search_fields = ['student_id', 'first_name', 'last_name', 'email']
    list_filter = ['department', 'grade']

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'semester', 'max_marks', 'credits', 'department']
    search_fields = ['code', 'name']
    list_filter = ['semester', 'department']

@admin.register(Mark)
class MarkAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'exam_type', 'marks_obtained', 'exam_date', 'get_grade']
    search_fields = ['student__first_name', 'student__last_name', 'student__student_id', 'subject__name']
    list_filter = ['exam_type', 'exam_date', 'subject']

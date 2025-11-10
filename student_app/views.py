from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponse
from .models import Student, Subject, Mark
from .forms import StudentForm, LoginForm, SignUpForm, SubjectForm, MarkForm, AddMarkForm

def landing_page(request):
    """Landing page with signup and login options"""
    if request.user.is_authenticated:
        return redirect('student_list')
    return render(request, 'student_app/landing.html')

def signup(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('student_list')
    
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, f'Welcome {username}! Your account has been created.')
            return redirect('student_list')
    else:
        form = SignUpForm()
    
    return render(request, 'student_app/signup.html', {'form': form})

def custom_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            remember_me = form.cleaned_data['remember_me']
            
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                
                # Set session expiry based on remember me
                if not remember_me:
                    request.session.set_expiry(0)  # Browser close
                
                # Set cookie for last login
                response = redirect('student_list')
                response.set_cookie('last_login', 'success', max_age=3600)
                
                messages.success(request, f'Welcome back, {username}!')
                return response
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'student_app/login.html', {'form': form})

def custom_logout(request):
    logout(request)
    response = redirect('login')
    response.delete_cookie('last_login')
    messages.info(request, 'You have been logged out.')
    return response

@login_required
def student_list(request):
    # Get filter and sort parameters from URL
    department_filter = request.GET.get('department', '')
    grade_filter = request.GET.get('grade', '')
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', '-created_at')
    
    # Start with all students
    students = Student.objects.all()
    
    # Apply filters
    if department_filter:
        students = students.filter(department=department_filter)
    
    if grade_filter:
        students = students.filter(grade=grade_filter)
    
    if search_query:
        students = students.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(student_id__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    # Apply sorting
    students = students.order_by(sort_by)
    
    # Store last filter in session
    request.session['last_filter'] = {
        'department': department_filter,
        'grade': grade_filter,
        'search': search_query,
        'sort': sort_by
    }
    
    context = {
        'students': students,
        'department_filter': department_filter,
        'grade_filter': grade_filter,
        'search_query': search_query,
        'sort_by': sort_by,
        'department_choices': Student.DEPARTMENT_CHOICES,
        'grade_choices': Student.GRADE_CHOICES,
    }
    
    return render(request, 'student_app/student_list.html', context)

@login_required
def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student {student.full_name()} created successfully!')
            return redirect('student_list')
    else:
        form = StudentForm()
    
    return render(request, 'student_app/student_form.html', {'form': form, 'title': 'Add Student'})

@login_required
def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            student = form.save()
            messages.success(request, f'Student {student.full_name()} updated successfully!')
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)
    
    return render(request, 'student_app/student_form.html', {'form': form, 'title': 'Edit Student'})

@login_required
def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == 'POST':
        student_name = student.full_name()
        student.delete()
        messages.success(request, f'Student {student_name} deleted successfully!')
        return redirect('student_list')
    
    return render(request, 'student_app/student_confirm_delete.html', {'student': student})

@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    marks = student.marks.all().select_related('subject')
    context = {
        'student': student,
        'marks': marks,
    }
    return render(request, 'student_app/student_detail.html', context)


# Subject Management Views
@login_required
def subject_list(request):
    """List all subjects"""
    subjects = Subject.objects.all()
    return render(request, 'student_app/subject_list.html', {'subjects': subjects})


@login_required
def subject_create(request):
    """Create a new subject"""
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            subject = form.save()
            messages.success(request, f'Subject {subject.name} created successfully!')
            return redirect('subject_list')
    else:
        form = SubjectForm()
    
    return render(request, 'student_app/subject_form.html', {'form': form, 'title': 'Add Subject'})


@login_required
def subject_update(request, pk):
    """Update a subject"""
    subject = get_object_or_404(Subject, pk=pk)
    
    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            subject = form.save()
            messages.success(request, f'Subject {subject.name} updated successfully!')
            return redirect('subject_list')
    else:
        form = SubjectForm(instance=subject)
    
    return render(request, 'student_app/subject_form.html', {'form': form, 'title': 'Edit Subject'})


@login_required
def subject_delete(request, pk):
    """Delete a subject"""
    subject = get_object_or_404(Subject, pk=pk)
    
    if request.method == 'POST':
        subject_name = subject.name
        subject.delete()
        messages.success(request, f'Subject {subject_name} deleted successfully!')
        return redirect('subject_list')
    
    return render(request, 'student_app/subject_confirm_delete.html', {'subject': subject})


# Mark Management Views
@login_required
def add_mark(request, student_pk):
    """Add marks for a student"""
    student = get_object_or_404(Student, pk=student_pk)
    
    if request.method == 'POST':
        form = AddMarkForm(request.POST, student=student)
        if form.is_valid():
            mark = form.save()
            messages.success(request, f'Marks added for {student.full_name()} in {mark.subject.name}!')
            return redirect('student_detail', pk=student_pk)
    else:
        form = AddMarkForm(student=student)
    
    context = {
        'form': form,
        'student': student,
        'title': f'Add Marks for {student.full_name()}'
    }
    return render(request, 'student_app/mark_form.html', context)


@login_required
def edit_mark(request, pk):
    """Edit existing mark"""
    mark = get_object_or_404(Mark, pk=pk)
    student = mark.student
    
    if request.method == 'POST':
        form = AddMarkForm(request.POST, instance=mark, student=student)
        if form.is_valid():
            mark = form.save()
            messages.success(request, f'Marks updated for {mark.subject.name}!')
            return redirect('student_detail', pk=student.pk)
    else:
        form = AddMarkForm(instance=mark, student=student)
    
    context = {
        'form': form,
        'student': student,
        'title': f'Edit Marks - {mark.subject.name}'
    }
    return render(request, 'student_app/mark_form.html', context)


@login_required
def delete_mark(request, pk):
    """Delete a mark entry"""
    mark = get_object_or_404(Mark, pk=pk)
    student_pk = mark.student.pk
    
    if request.method == 'POST':
        subject_name = mark.subject.name
        mark.delete()
        messages.success(request, f'Marks for {subject_name} deleted successfully!')
        return redirect('student_detail', pk=student_pk)
    
    return render(request, 'student_app/mark_confirm_delete.html', {'mark': mark})


@login_required
def student_marks_report(request, pk):
    """View detailed marks report for a student"""
    student = get_object_or_404(Student, pk=pk)
    marks = student.marks.all().select_related('subject').order_by('subject__semester', 'subject__code')
    
    context = {
        'student': student,
        'marks': marks,
    }
    return render(request, 'student_app/student_marks_report.html', context)

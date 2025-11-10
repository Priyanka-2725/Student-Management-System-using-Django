from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.db.models import Q
from .models import Student, Subject, Mark

# Department codes considered Engineering-related for Subject filtering in AddMarkForm
ENGINEERING_DEPARTMENT_CODES = {
    'CS', 'EE', 'ME', 'CE', 'IT', 'ECE', 'VLSI', 'BT', 'DS', 'AIML', 'CSEC',
    'IOT', 'AI', 'MC', 'AIMLIT', 'AIMLM', 'ITI', 'CSER'
}

class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = '__all__'
        widgets = {
            'enrollment_date': forms.DateInput(attrs={'type': 'date'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
            'email': forms.EmailInput(attrs={'type': 'email'}),
        }
    
    def clean_student_id(self):
        student_id = self.cleaned_data.get('student_id')
        if Student.objects.filter(student_id=student_id).exists():
            if self.instance and self.instance.student_id == student_id:
                return student_id
            raise forms.ValidationError("A student with this ID already exists.")
        return student_id
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        
        # Validate email format
        try:
            validate_email(email)
        except ValidationError:
            raise forms.ValidationError("Please enter a valid email address.")
        
        # Check for duplicate email
        if Student.objects.filter(email=email).exists():
            if self.instance and self.instance.email == email:
                return email
            raise forms.ValidationError("A student with this email already exists.")
        
        return email

class LoginForm(forms.Form):
    username = forms.CharField(max_length=100)
    password = forms.CharField(widget=forms.PasswordInput)
    remember_me = forms.BooleanField(required=False)

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = '__all__'
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        max_marks = cleaned_data.get('max_marks')
        passing_marks = cleaned_data.get('passing_marks')
        
        if max_marks and passing_marks and passing_marks >= max_marks:
            raise ValidationError("Passing marks must be less than maximum marks.")
        
        return cleaned_data


class MarkForm(forms.ModelForm):
    class Meta:
        model = Mark
        fields = '__all__'
        widgets = {
            'exam_date': forms.DateInput(attrs={'type': 'date'}),
            'remarks': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # If editing existing mark, show the max marks for reference
        if self.instance and self.instance.pk and self.instance.subject:
            self.fields['marks_obtained'].help_text = f"Maximum marks: {self.instance.subject.max_marks}"
    
    def clean_marks_obtained(self):
        marks_obtained = self.cleaned_data.get('marks_obtained')
        subject = self.cleaned_data.get('subject')
        
        if subject and marks_obtained > subject.max_marks:
            raise ValidationError(f"Marks obtained cannot exceed maximum marks ({subject.max_marks}).")
        
        return marks_obtained


class AddMarkForm(forms.ModelForm):
    """Simplified form for adding marks - student is pre-selected"""
    class Meta:
        model = Mark
        fields = ['subject', 'exam_type', 'marks_obtained', 'exam_date', 'remarks']
        widgets = {
            'exam_date': forms.DateInput(attrs={'type': 'date'}),
            'remarks': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, student=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.student = student

        # Build subject queryset focusing on engineering-related subjects.
        # Always include blank-department (general) subjects.
        base_q = Q(department__in=ENGINEERING_DEPARTMENT_CODES) | Q(department='')

        # Ensure the instance's subject stays selectable during edit even if it doesn't match filter
        preserve_current = Q()
        if getattr(self.instance, 'pk', None) and getattr(self.instance, 'subject_id', None):
            preserve_current = Q(pk=self.instance.subject_id)

        if self.student and self.student.department in ENGINEERING_DEPARTMENT_CODES:
            # Narrow down to the student's engineering department or general subjects
            qs = Subject.objects.filter(preserve_current | Q(department=self.student.department) | Q(department=''))
        else:
            # Default to all engineering-related or general subjects
            qs = Subject.objects.filter(preserve_current | base_q)

        self.fields['subject'].queryset = qs.order_by('semester', 'code')

        # Add dynamic help text for marks upper bound when subject is preselected in edit
        if self.instance and self.instance.pk and self.instance.subject:
            self.fields['marks_obtained'].help_text = f"Maximum marks: {self.instance.subject.max_marks}"

        # For now, detailed max validation is handled in clean method
    
    def clean_marks_obtained(self):
        marks_obtained = self.cleaned_data.get('marks_obtained')
        subject = self.cleaned_data.get('subject')
        
        if subject and marks_obtained > subject.max_marks:
            raise ValidationError(f"Marks obtained cannot exceed maximum marks for {subject.name} ({subject.max_marks}).")
        
        return marks_obtained
    
    def save(self, commit=True):
        mark = super().save(commit=False)
        if self.student:
            mark.student = self.student
        if commit:
            mark.save()
        return mark

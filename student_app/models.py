from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Student(models.Model):
    DEPARTMENT_CHOICES = [
        ('CS', 'Computer Science'),
        ('EE', 'Electrical Engineering'),
        ('ME', 'Mechanical Engineering'),
        ('CE', 'Civil Engineering'),
        ('PH', 'Physics'),
        ('CH', 'Chemistry'),
        ('CSER', 'B.Tech-Computer Science & Engineering (Regional)'),
        ('IT', 'B.Tech-Information Technology'),
        ('ECE', 'B.Tech - Electronics & Communication Engineering'),
        ('VLSI', 'B.Tech. in Electronics Engineering (VLSI Design and technology)'),
        ('BT', 'B.Tech-Biotechnology'),
        ('DS', 'B.Tech-CSE (Data Science)'),
        ('AIML', 'B.Tech-CSE (Artificial Intelligence and Machine Learning)'),
        ('CSEC', 'B. Tech CSE (Cyber-Security)'),
        ('CBS', 'B. Tech in Computer Science & Business Systems'),
        ('IOT', 'B.Tech-CSE (Internet of Things)'),
        ('AI', 'B.Tech-CSE (Artificial Intelligence)'),
        ('MC', 'B.Tech-Mathematics and Computing'),
        ('BBA', 'BBA - Bachelor of Business Administration'),
        ('AIMLIT', 'B.Tech-CSE (Artificial Intelligence/International Twinning)'),
        ('AIMLM', 'B.Tech CSE (Artificial Intelligence and Machine Learning)'),
        ('ITI', 'B.Tech Information Technology (International'),
        ('BCA', 'Bachelor of Computer Applications'),
    ]
    
    GRADE_CHOICES = [
        ('A', 'A (90-100)'),
        ('B', 'B (80-89)'),
        ('C', 'C (70-79)'),
        ('D', 'D (60-69)'),
        ('F', 'F (Below 60)'),
    ]
    
    student_id = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15)
    department = models.CharField(max_length=10, choices=DEPARTMENT_CHOICES)
    grade = models.CharField(max_length=1, choices=GRADE_CHOICES)
    enrollment_date = models.DateField()
    date_of_birth = models.DateField()
    address = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.student_id})"
    
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def get_average_marks(self):
        """Calculate average marks across all subjects"""
        marks = self.marks.all()
        if marks:
            total = sum(mark.marks_obtained for mark in marks)
            return round(total / len(marks), 2)
        return 0
    
    def get_total_marks(self):
        """Calculate total marks obtained"""
        return sum(mark.marks_obtained for mark in self.marks.all())
    
    def get_percentage(self):
        """Calculate overall percentage"""
        marks = self.marks.all()
        if marks:
            total_obtained = sum(mark.marks_obtained for mark in marks)
            total_maximum = sum(mark.subject.max_marks for mark in marks)
            if total_maximum > 0:
                return round((total_obtained / total_maximum) * 100, 2)
        return 0


class Subject(models.Model):
    """Model for subjects/courses"""
    SEMESTER_CHOICES = [
        ('1', 'Semester 1'),
        ('2', 'Semester 2'),
        ('3', 'Semester 3'),
        ('4', 'Semester 4'),
        ('5', 'Semester 5'),
        ('6', 'Semester 6'),
        ('7', 'Semester 7'),
        ('8', 'Semester 8'),
    ]
    
    code = models.CharField(max_length=20, unique=True, help_text="Subject code (e.g., CS101)")
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    semester = models.CharField(max_length=1, choices=SEMESTER_CHOICES)
    max_marks = models.PositiveIntegerField(default=100, validators=[MinValueValidator(1)])
    passing_marks = models.PositiveIntegerField(default=40, validators=[MinValueValidator(1)])
    credits = models.PositiveIntegerField(default=3, validators=[MinValueValidator(1)])
    department = models.CharField(max_length=10, choices=Student.DEPARTMENT_CHOICES, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['semester', 'code']
    
    def __str__(self):
        return f"{self.code} - {self.name}"


class Mark(models.Model):
    """Model for student marks in subjects"""
    EXAM_TYPE_CHOICES = [
        ('MID', 'Mid-Term'),
        ('END', 'End-Term'),
        ('QUIZ', 'Quiz'),
        ('ASSIGN', 'Assignment'),
        ('PROJ', 'Project'),
        ('PRAC', 'Practical'),
    ]
    
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='marks')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='marks')
    exam_type = models.CharField(max_length=10, choices=EXAM_TYPE_CHOICES, default='END')
    marks_obtained = models.DecimalField(
        max_digits=5, 
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    exam_date = models.DateField()
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-exam_date']
        unique_together = ['student', 'subject', 'exam_type']  # One mark entry per exam type per subject
    
    def __str__(self):
        return f"{self.student.full_name()} - {self.subject.code} - {self.get_exam_type_display()}: {self.marks_obtained}"
    
    def is_pass(self):
        """Check if student passed this exam"""
        return self.marks_obtained >= self.subject.passing_marks
    
    def get_grade(self):
        """Calculate grade based on percentage"""
        percentage = (self.marks_obtained / self.subject.max_marks) * 100
        if percentage >= 90:
            return 'A+'
        elif percentage >= 80:
            return 'A'
        elif percentage >= 70:
            return 'B'
        elif percentage >= 60:
            return 'C'
        elif percentage >= 50:
            return 'D'
        elif percentage >= 40:
            return 'E'
        else:
            return 'F'

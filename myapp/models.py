
from django.db import models
from django.contrib.auth.models import AbstractUser

class Login(AbstractUser):
    userType = models.CharField(max_length=50)   # admin / institution / teacher / student
    viewPass = models.CharField(max_length=100, null=True)
   

    def __str__(self):
        return self.username

class Institution(models.Model):
    loginid = models.ForeignKey(Login, on_delete=models.CASCADE)
    
    name = models.CharField(max_length=200)
    email = models.EmailField(max_length=100)
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=300)
    description = models.TextField(null=True)
    logo = models.ImageField(upload_to="institution_logo", null=True)

    status = models.CharField(max_length=40, default='pending')  # pending/approved/blocked

    def __str__(self):
        return self.name


class Teacher(models.Model):
    loginid = models.ForeignKey(Login, on_delete=models.CASCADE)

    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=300)

    qualification = models.CharField(max_length=200)
    specialization = models.CharField(max_length=200)
    experience = models.IntegerField(default=0)

    profile_image = models.ImageField(upload_to="teacher_images", null=True)

    workType = models.CharField(max_length=50, default="private")  
    # private / institution

    fee_per_hour = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    # only relevant for private teachers

    institution = models.ForeignKey(Institution, on_delete=models.SET_NULL, null=True, blank=True)

    status = models.CharField(max_length=40, default='pending')

    def __str__(self):
        return self.name
    

class Student(models.Model):
    loginid = models.ForeignKey(Login, on_delete=models.CASCADE)

    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=300)

    class_level = models.CharField(max_length=50)

    image = models.ImageField(upload_to="student_images", null=True)

    def __str__(self):
        return self.name
    
class Vacancy(models.Model):
    institution = models.ForeignKey(Institution, on_delete=models.CASCADE)

    title = models.CharField(max_length=200)
    subject = models.CharField(max_length=100)
    salary = models.CharField(max_length=100)
    description = models.CharField(max_length=300)

    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=40, default='open')

    def __str__(self):
        return f"{self.title} - {self.institution.name}"
    

class VacancyApplication(models.Model):
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)
    vacancy = models.ForeignKey(Vacancy, on_delete=models.CASCADE)

    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=40, default='pending')  
    # pending / approved / rejected

    def __str__(self):
        return f"{self.teacher.name} → {self.vacancy.title}"


class AdmissionRequest(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    institution = models.ForeignKey(Institution, on_delete=models.CASCADE)

    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=40, default='pending')

    def __str__(self):
        return f"{self.student.name} → {self.institution.name}"


class TuitionRequest(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE)

    tuition_type = models.CharField(max_length=50, default='home')  
    # home / student_home

    message = models.CharField(max_length=300, null=True)

    date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=40, default='pending')

    def __str__(self):
        return f"{self.student.name} → {self.teacher.name}"
    

class Feedback(models.Model):
    user = models.ForeignKey(Login, on_delete=models.CASCADE)
    message = models.TextField()
    reply = models.TextField(null=True, blank=True)

    rating = models.IntegerField(default=5)

    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.rating}"


class Report(models.Model):
    user = models.ForeignKey(Login, on_delete=models.CASCADE)
    report_text = models.TextField()

    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username

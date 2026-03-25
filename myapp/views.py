from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from .models import *


# -----------------------------------------------------------
# BASIC PAGES
# -----------------------------------------------------------
def home(request):
    return render(request, "index.html")


def about(request):
    return render(request, "about.html")

from django.contrib.auth import logout as auth_logout
from django.shortcuts import redirect

def logout_view(request):
    auth_logout(request)  # Call Django's logout
    return redirect("/login")


# -----------------------------------------------------------
# REGISTRATION VIEWS
# -----------------------------------------------------------
def register_institution(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # prevent duplicate username
        if Login.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect("/register_institution")

        try:
            login_obj = Login.objects.create_user(
                username=username,
                password=password,
                userType="institution",
                viewPass=password
            )
        except:
            messages.error(request, "Error creating account. Try again.")
            return redirect("/register_institution")

        Institution.objects.create(
            loginid=login_obj,
            name=request.POST.get("name"),
            email=request.POST.get("email"),
            phone=request.POST.get("phone"),
            address=request.POST.get("address"),
            description=request.POST.get("description"),
            logo=request.FILES.get("logo"),
            status="pending"
        )

        messages.success(request, "Registration submitted. Wait for admin approval.")
        return redirect("/login")

    return render(request, "institution_reg.html")

def register_teacher(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        # prevent duplicate username
        if Login.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect("/register_teacher")

        login_obj = Login.objects.create_user(
            username=username,
            password=password,
            userType="teacher",
            viewPass=password
        )

        work_type = request.POST.get("workType")

        institution = None
        if work_type == "institution":
            iid = request.POST.get("institution")
            if iid:
                institution = Institution.objects.get(id=iid)

        fee_per_hour = request.POST.get("fee_per_hour") or None

        Teacher.objects.create(
            loginid=login_obj,
            name=request.POST.get("name"),
            email=request.POST.get("email"),
            phone=request.POST.get("phone"),
            address=request.POST.get("address"),
            qualification=request.POST.get("qualification"),
            specialization=request.POST.get("specialization"),
            experience=request.POST.get("experience") or 0,
            profile_image=request.FILES.get("profile_image"),
            workType=work_type,
            institution=institution,
            fee_per_hour=fee_per_hour if work_type == "private" else None,
            status="pending"
        )

        messages.success(request, "Teacher registration submitted. Wait for admin approval.")
        return redirect("/login")

    # send institutions list to dropdown
    institutions = Institution.objects.filter(status="approved")
    return render(request, "teacher_reg.html", {'institutions': institutions})



def register_student(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if Login.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect("/register_student")

        login_obj = Login.objects.create_user(
            username=username,
            password=password,
            userType="student",
            viewPass=password
        )

        Student.objects.create(
            loginid=login_obj,
            name=request.POST.get("name"),
            email=request.POST.get("email"),
            phone=request.POST.get("phone"),
            address=request.POST.get("address"),
            class_level=request.POST.get("class_level"),
            image=request.FILES.get("image")
        )

        messages.success(request, "Student registered successfully!")
        return redirect("/login")

    return render(request, "student_reg.html")

# -----------------------------------------------------------
# LOGIN / LOGOUT
# -----------------------------------------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(username=username, password=password)

        if not user:
            messages.error(request, "Invalid username or password")
            return redirect("/login")

        # ADMIN LOGIN
        if user.userType == "admin":
            login(request, user)
            request.session["aid"] = user.id
            return redirect("/admin_home")

        # INSTITUTION LOGIN
        if user.userType == "institution":
            try:
                inst = Institution.objects.get(loginid=user)
                if inst.status != "approved":
                    messages.error(request, "Institution not approved yet")
                    return redirect("/login")
            except:
                messages.error(request, "Institution profile not found")
                return redirect("/login")

            login(request, user)
            request.session["iid"] = user.id
            return redirect("/institution_home")

        # TEACHER LOGIN
        if user.userType == "teacher":
            try:
                teacher = Teacher.objects.get(loginid=user)
                if teacher.status != "approved":
                    messages.error(request, "Teacher not approved yet")
                    return redirect("/login")
            except:
                messages.error(request, "Teacher profile not found")
                return redirect("/login")

            login(request, user)
            request.session["tid"] = user.id   # FIXED
            return redirect("/teacher_dashboard")

        # STUDENT LOGIN
        if user.userType == "student":
            login(request, user)
            request.session["sid"] = user.id   # FIXED
            return redirect("/student_home")

        messages.error(request, "Invalid account type")
        return redirect("/login")

    return render(request, "login.html")



# -----------------------------------------------------------
# ADMIN VIEWS
# -----------------------------------------------------------

def admin_home(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    return render(request, "ADMIN/index.html")


def admin_dash(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    context = {
        "total_inst": Institution.objects.count(),
        "total_teacher": Teacher.objects.count(),
        "total_student": Student.objects.count(),
        "total_vacancies": Vacancy.objects.count(),
        "pending_inst": Institution.objects.filter(status="pending").count(),
        "pending_teacher": Teacher.objects.filter(status="pending").count(),
    }
    return render(request, "ADMIN/dashboard.html", context)


def admin_view_institutions(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    institutions = Institution.objects.all()
    return render(request, "ADMIN/view_institutions.html", {"institutions": institutions})


def admin_pending_institutions(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    institutions = Institution.objects.filter(status="pending")
    return render(request, "ADMIN/pending_institutions.html", {"institutions": institutions})


def approve_institution(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    inst_id = request.GET.get("id")
    if inst_id:
        inst = Institution.objects.get(id=inst_id)
        inst.status = "approved"
        inst.save()
    return redirect(request.META.get('HTTP_REFERER', '/admin_home'))


def block_institution(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    inst_id = request.GET.get("id")
    if inst_id:
        inst = Institution.objects.get(id=inst_id)
        inst.status = "blocked"
        inst.save()
    return redirect(request.META.get('HTTP_REFERER', '/admin_home'))


def unblock_institution(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    inst_id = request.GET.get("id")
    if inst_id:
        inst = Institution.objects.get(id=inst_id)
        inst.status = "approved"
        inst.save()
    return redirect(request.META.get('HTTP_REFERER', '/admin_home'))


def reject_institution(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    inst_id = request.GET.get("id")
    if inst_id:
        inst = Institution.objects.get(id=inst_id)
        inst.status = "rejected"
        inst.save()
    return redirect(request.META.get('HTTP_REFERER', '/admin_home'))


def admin_view_teachers(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    teachers = Teacher.objects.all()
    return render(request, "ADMIN/view_teachers.html", {"teachers": teachers})


def admin_pending_teachers(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    teachers = Teacher.objects.filter(status="pending")
    return render(request, "ADMIN/pending_teachers.html", {"teachers": teachers})


def approve_teacher(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    tid = request.GET.get("id")
    if tid:
        teacher = Teacher.objects.get(id=tid)
        teacher.status = "approved"
        teacher.save()
    return redirect(request.META.get('HTTP_REFERER', '/admin_home'))


def block_teacher(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    tid = request.GET.get("id")
    if tid:
        teacher = Teacher.objects.get(id=tid)
        teacher.status = "blocked"
        teacher.save()
    return redirect(request.META.get('HTTP_REFERER', '/admin_home'))


def unblock_teacher(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    tid = request.GET.get("id")
    if tid:
        teacher = Teacher.objects.get(id=tid)
        teacher.status = "approved"
        teacher.save()
    return redirect(request.META.get('HTTP_REFERER', '/admin_home'))


def reject_teacher(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    tid = request.GET.get("id")
    if tid:
        teacher = Teacher.objects.get(id=tid)
        teacher.status = "rejected"
        teacher.save()
    return redirect(request.META.get('HTTP_REFERER', '/admin_home'))


def admin_view_students(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    students = Student.objects.all()
    return render(request, "ADMIN/view_students.html", {"students": students})


def admin_view_feedback(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    feedbacks = Feedback.objects.all().order_by("-date")
    return render(request, "ADMIN/view_feedback.html", {"feedbacks": feedbacks})


def reply_feedback(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    fid = request.GET.get("id")
    fb = Feedback.objects.get(id=fid)

    if request.method == "POST":
        fb.reply = request.POST.get("reply")
        fb.save()
        return redirect("/admin_view_feedback")

    return render(request, "ADMIN/reply_feedback.html", {"fb": fb})


def admin_view_reports(request):
    if not request.user.is_authenticated or request.user.userType != "admin":
        return redirect("/login")

    reports = Report.objects.all().order_by("-date")
    return render(request, "ADMIN/view_reports.html", {"reports": reports})






# -----------------------------------------------------------
# INSTITUTION VIEWS (FIXED)
# -----------------------------------------------------------

def institution_home(request):
    if "iid" not in request.session:
        return redirect("/login")
    return render(request, "INSTITUTE/index.html")


def institution_dash(request):
    if "iid" not in request.session:
        return redirect("/login")

    login_user = Login.objects.get(id=request.session["iid"])
    institution = Institution.objects.get(loginid=login_user)

    vacancies = Vacancy.objects.filter(institution=institution).order_by("-date")
    pending_admissions = AdmissionRequest.objects.filter(institution=institution, status="pending").count()
    pending_applications = VacancyApplication.objects.filter(vacancy__institution=institution, status="pending").count()

    return render(request, "INSTITUTE/dashboard.html", {
        "inst": institution,
        "vacancies": vacancies,
        "pending_admissions": pending_admissions,
        "pending_applications": pending_applications
    })


def institution_profile(request):
    if "iid" not in request.session:
        return redirect("/login")

    login_user = Login.objects.get(id=request.session["iid"])
    inst = Institution.objects.get(loginid=login_user)

    if request.method == "POST":
        inst.name = request.POST.get("name")
        inst.email = request.POST.get("email")
        inst.phone = request.POST.get("phone")
        inst.address = request.POST.get("address")
        inst.description = request.POST.get("description")

        if request.FILES.get("logo"):
            inst.logo = request.FILES.get("logo")

        inst.save()
        messages.success(request, "Profile updated successfully!")
        return redirect("/institution_profile")

    return render(request, "INSTITUTE/profile.html", {"inst": inst})


def add_vacancy(request):
    if "iid" not in request.session:
        return redirect("/login")

    login_user = Login.objects.get(id=request.session["iid"])
    inst = Institution.objects.get(loginid=login_user)

    if request.method == "POST":
        Vacancy.objects.create(
            institution=inst,
            title=request.POST.get("title"),
            subject=request.POST.get("subject"),
            salary=request.POST.get("salary"),
            description=request.POST.get("description")
        )
        messages.success(request, "Vacancy created successfully!")
        return redirect("/institution_view_vacancies")

    return render(request, "INSTITUTE/add_vacancy.html")


def institution_view_vacancies(request):
    if "iid" not in request.session:
        return redirect("/login")

    login_user = Login.objects.get(id=request.session["iid"])
    inst = Institution.objects.get(loginid=login_user)

    vacancies = Vacancy.objects.filter(institution=inst).order_by("-date")
    return render(request, "INSTITUTE/view_vacancies.html", {"vacancies": vacancies})


def edit_vacancy(request):
    if "iid" not in request.session:
        return redirect("/login")

    vid = request.GET.get("id")
    vacancy = Vacancy.objects.get(id=vid)

    if request.method == "POST":
        vacancy.title = request.POST.get("title")
        vacancy.subject = request.POST.get("subject")
        vacancy.salary = request.POST.get("salary")
        vacancy.description = request.POST.get("description")
        vacancy.save()
        messages.success(request, "Vacancy updated successfully!")
        return redirect("/institution_view_vacancies")

    return render(request, "INSTITUTE/edit_vacancy.html", {"vacancy": vacancy})


def delete_vacancy(request):
    if "iid" not in request.session:
        return redirect("/login")

    vid = request.GET.get("id")
    if vid:
        Vacancy.objects.filter(id=vid).delete()

    return redirect("/institution_view_vacancies")


def institution_view_applications(request):
    if "iid" not in request.session:
        return redirect("/login")

    login_user = Login.objects.get(id=request.session["iid"])
    inst = Institution.objects.get(loginid=login_user)

    apps = VacancyApplication.objects.filter(vacancy__institution=inst).order_by("-date")

    return render(request, "INSTITUTE/view_applications.html", {"applications": apps})


def approve_application(request):
    if "iid" not in request.session:
        return redirect("/login")

    app_id = request.GET.get("id")
    if app_id:
        app = VacancyApplication.objects.get(id=app_id)
        app.status = "approved"
        app.save()

        # assign teacher to institution
        teacher = app.teacher
        teacher.institution = app.vacancy.institution
        teacher.workType = "institution"
        teacher.save()

    return redirect("/institution_view_applications")


def reject_application(request):
    if "iid" not in request.session:
        return redirect("/login")

    app_id = request.GET.get("id")
    if app_id:
        app = VacancyApplication.objects.get(id=app_id)
        app.status = "rejected"
        app.save()

    return redirect("/institution_view_applications")


def institution_view_admission_requests(request):
    if "iid" not in request.session:
        return redirect("/login")

    login_user = Login.objects.get(id=request.session["iid"])
    inst = Institution.objects.get(loginid=login_user)

    requests_list = AdmissionRequest.objects.filter(institution=inst).order_by("-date")

    return render(request, "INSTITUTE/admission_requests.html", {"requests": requests_list})


def approve_admission(request):
    if "iid" not in request.session:
        return redirect("/login")

    rid = request.GET.get("id")
    if rid:
        req = AdmissionRequest.objects.get(id=rid)
        req.status = "approved"
        req.save()

    return redirect("/institution_view_admission_requests")


def reject_admission(request):
    if "iid" not in request.session:
        return redirect("/login")

    rid = request.GET.get("id")
    if rid:
        req = AdmissionRequest.objects.get(id=rid)
        req.status = "rejected"
        req.save()

    return redirect("/institution_view_admission_requests")


def institution_view_teachers(request):
    if 'iid' not in request.session:
        return redirect("/login")

    login_user = Login.objects.get(id=request.session['iid'])
    inst = Institution.objects.get(loginid=login_user)

    teachers = Teacher.objects.filter(institution=inst)

    return render(request, "INSTITUTE/view_teachers.html", {"teachers": teachers})


def institution_view_students(request):
    if 'iid' not in request.session:
        return redirect("/login")

    login_user = Login.objects.get(id=request.session['iid'])
    inst = Institution.objects.get(loginid=login_user)

    # Fetch students with approved admission requests for this institution
    students = Student.objects.filter(admissionrequest__institution=inst, admissionrequest__status="approved")
    
    return render(request, "INSTITUTE/view_students.html", {"students": students})


def institution_view_feedback(request):
    if 'iid' not in request.session:
        return redirect("/login")

    feedbacks = Feedback.objects.all().order_by("-date")
    return render(request, "INSTITUTE/view_feedback.html", {"feedbacks": feedbacks})
# ------------------------ TEACHER VIEWS ------------------------
def teacher_home(request):
    if "tid" not in request.session:
        return redirect("/login")
    return render(request, "TEACHER/index.html")


def teacher_dashboard(request):
    if "tid" not in request.session:
        return redirect("/login")

    login_id = request.session["tid"]
    teacher = Teacher.objects.filter(loginid_id=login_id).first()
    if not teacher:
        messages.error(request, "Teacher profile not found")
        return redirect("/register_teacher")

    # Fetch teacher-related data
    applications = VacancyApplication.objects.filter(teacher=teacher)
    tuition_requests = TuitionRequest.objects.filter(teacher=teacher, status="Pending")

    return render(request, "TEACHER/dashboard.html", {
        "teacher": teacher,
        "applications": applications,
        "tuition_requests": tuition_requests
    })


def teacher_profile(request):
    if "tid" not in request.session:
        return redirect("/login")

    login_id = request.session["tid"]
    teacher = Teacher.objects.filter(loginid_id=login_id).first()
    if not teacher:
        messages.error(request, "Teacher profile not found")
        return redirect("/register_teacher")

    return render(request, "TEACHER/profile.html", {"teacher": teacher})


def teacher_edit_profile(request):
    if "tid" not in request.session:
        return redirect("/login")

    login_id = request.session["tid"]
    teacher = Teacher.objects.filter(loginid_id=login_id).first()
    if not teacher:
        messages.error(request, "Teacher profile not found")
        return redirect("/register_teacher")

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        address = request.POST.get("address")
        qualification = request.POST.get("qualification")
        specialization = request.POST.get("specialization")
        experience = request.POST.get("experience")

        # Check if email/phone is taken by ANOTHER teacher
        if Teacher.objects.filter(email=email).exclude(id=teacher.id).exists():
            messages.warning(request, "This email is already registered with another teacher.")
            return redirect("/teacher_edit_profile")
        
        if Teacher.objects.filter(phone=phone).exclude(id=teacher.id).exists():
            messages.warning(request, "This phone number is already registered with another teacher.")
            return redirect("/teacher_edit_profile")

        try:
            teacher.name = name
            teacher.email = email
            teacher.phone = phone
            teacher.address = address
            teacher.qualification = qualification
            teacher.specialization = specialization
            teacher.experience = experience

            if teacher.workType == "private":
                fee = request.POST.get("fee_per_hour")
                teacher.fee_per_hour = fee if fee else None

            if request.FILES.get("profile_image"):
                teacher.profile_image = request.FILES.get("profile_image")

            teacher.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("/teacher_profile")
        except Exception as e:
            messages.error(request, f"Update failed: {str(e)}")
            return redirect("/teacher_edit_profile")

    institutions = Institution.objects.filter(status="approved")
    return render(request, "TEACHER/edit_profile.html", {"teacher": teacher, "institutions": institutions})


def teacher_view_feedback(request):
    if "tid" not in request.session:
        return redirect("/login")

    feedbacks = Feedback.objects.all().order_by("-date")
    return render(request, "TEACHER/view_feedback.html", {"feedbacks": feedbacks})


def teacher_vacancy_list(request):
    if "tid" not in request.session:
        return redirect("/login")

    vacancies = Vacancy.objects.filter(status="open").order_by("-id")
    return render(request, "TEACHER/vacancies.html", {"vacancies": vacancies})


def teacher_apply_vacancy(request, vacancy_id):
    if "tid" not in request.session:
        return redirect("/login")

    login_id = request.session["tid"]
    teacher = Teacher.objects.filter(loginid_id=login_id).first()
    if not teacher:
        messages.error(request, "Teacher profile not found")
        return redirect("/register_teacher")

    vacancy = Vacancy.objects.filter(id=vacancy_id).first()
    if not vacancy:
        messages.error(request, "Vacancy not found")
        return redirect("/teacher_vacancy_list")

    already = VacancyApplication.objects.filter(teacher=teacher, vacancy=vacancy).first()
    if already:
        messages.warning(request, "You already applied for this vacancy!")
        return redirect("/teacher_vacancies/")

    VacancyApplication.objects.create(
        teacher=teacher,
        vacancy=vacancy
    )
    messages.success(request, "Application submitted successfully!")
    return redirect("/teacher_vacancies/")
    return redirect("/teacher_my_applications")


def teacher_my_applications(request):
    if "tid" not in request.session:
        return redirect("/login")

    login_id = request.session["tid"]
    teacher = Teacher.objects.filter(loginid_id=login_id).first()
    if not teacher:
        messages.error(request, "Teacher profile not found")
        return redirect("/register_teacher")

    applications = VacancyApplication.objects.filter(teacher=teacher).order_by("-id")
    return render(request, "TEACHER/my_applications.html", {"applications": applications})


# ----------------- TUITION REQUEST MANAGEMENT -----------------
def teacher_tuition_requests(request):
    if "tid" not in request.session:
        return redirect("/login")

    login_id = request.session["tid"]
    teacher = Teacher.objects.filter(loginid_id=login_id).first()
    if not teacher:
        messages.error(request, "Teacher profile not found")
        return redirect("/register_teacher")

    tuition_requests = TuitionRequest.objects.filter(teacher=teacher).order_by("-id")
    return render(request, "TEACHER/teacher_requests.html", {"tuition_requests": tuition_requests})


def teacher_approve_tuition(request):
    rid = request.GET.get("id")
    TuitionRequest.objects.filter(id=rid).update(status="Approved")
    messages.success(request, "Tuition request approved!")
    return redirect("/teacher_tuition_requests")


def teacher_reject_tuition(request):
    rid = request.GET.get("id")
    TuitionRequest.objects.filter(id=rid).update(status="Rejected")
    messages.success(request, "Tuition request rejected!")
    return redirect("/teacher_tuition_requests")




# -------------------- HOME --------------------
def student_home(request):
    if "sid" not in request.session:
        return redirect("/login")
    return render(request, "STUDENT/index.html")


# -------------------- DASHBOARD --------------------
def student_dashboard(request):
    if "sid" not in request.session:
        return redirect("/login")

    login_id = request.session["sid"]
    student = Student.objects.filter(loginid_id=login_id).first()

    if not student:
        messages.error(request, "Student profile not found")
        return redirect("/register_student")

    admission_requests = AdmissionRequest.objects.filter(student=student)
    tuition_requests = TuitionRequest.objects.filter(student=student)

    return render(request, "STUDENT/student_dashboard.html", {
        "student": student,
        "admission_requests": admission_requests,
        "tuition_requests": tuition_requests
    })


# -------------------- PROFILE --------------------
def student_profile(request):
    if "sid" not in request.session:
        return redirect("/login")

    student = Student.objects.filter(loginid_id=request.session["sid"]).first()
    if not student:
        messages.error(request, "Student profile not found")
        return redirect("/register_student")

    # Fetch recently sent requests
    admissions = AdmissionRequest.objects.filter(student=student).order_by('-id')[:5]
    tuitions = TuitionRequest.objects.filter(student=student).order_by('-id')[:5]
    
    return render(request, "STUDENT/profile.html", {
        "student": student,
        "admissions": admissions,
        "tuitions": tuitions
    })


def student_edit_profile(request):
    if "sid" not in request.session:
        return redirect("/login")

    student = Student.objects.filter(loginid_id=request.session["sid"]).first()
    if not student:
        messages.error(request, "Student profile not found")
        return redirect("/register_student")

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        address = request.POST.get("address")
        class_level = request.POST.get("class_level")

        # Validation: Check if email/phone is taken by ANOTHER student
        if Student.objects.filter(email=email).exclude(id=student.id).exists():
            messages.warning(request, "This email is already registered with another student.")
            return redirect("/student_edit_profile")
        
        if Student.objects.filter(phone=phone).exclude(id=student.id).exists():
            messages.warning(request, "This phone number is already registered with another student.")
            return redirect("/student_edit_profile")

        try:
            student.name = name
            student.email = email
            student.phone = phone
            student.address = address
            student.class_level = class_level

            if "image" in request.FILES:
                student.image = request.FILES["image"]

            student.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("/student_profile")
        except Exception as e:
            messages.error(request, f"Update failed: {str(e)}")
            return redirect("/student_edit_profile")

    return render(request, "STUDENT/student_edit_profile.html", {"student": student})


# -------------------- INSTITUTIONS --------------------
def student_view_institutions(request):
    if "sid" not in request.session:
        return redirect("/login")

    institutions = Institution.objects.filter(status="approved")
    return render(request, "STUDENT/student_view_institutions.html", {"institutions": institutions})


def student_institution_details(request):
    if "sid" not in request.session:
        return redirect("/login")

    inst_id = request.GET.get("inst_id")
    if not inst_id:
        messages.error(request, "No institution selected")
        return redirect("/student_view_institutions")

    inst = Institution.objects.filter(id=inst_id).first()
    if not inst:
        messages.error(request, "Institution not found")
        return redirect("/student_view_institutions")

    teachers = Teacher.objects.filter(institution=inst)

    return render(request, "STUDENT/institution_details.html", {
        "institution": inst,
        "teachers": teachers
    })


# -------------------- SEND ADMISSION --------------------
def student_send_admission(request):
    if "sid" not in request.session:
        return redirect("/login")

    student = Student.objects.filter(loginid_id=request.session["sid"]).first()
    if not student:
        messages.error(request, "Student profile not found")
        return redirect("/register_student")

    inst_id = request.GET.get("inst_id")
    if not inst_id:
        messages.error(request, "No institution selected")
        return redirect("/student_view_institutions")

    inst = Institution.objects.filter(id=inst_id).first()
    if not inst:
        messages.error(request, "Institution not found")
        return redirect("/student_view_institutions")

    already = AdmissionRequest.objects.filter(student=student, institution=inst).first()
    if already:
        messages.warning(request, "You already sent an admission request!")
        return redirect("/student_view_institutions")

    AdmissionRequest.objects.create(student=student, institution=inst)

    messages.success(request, "Admission request sent!")
    return redirect("/student_my_requests")


# -------------------- TEACHERS --------------------
def student_view_teachers(request):
    if "sid" not in request.session:
        return redirect("/login")

    teachers = Teacher.objects.filter(status="approved", workType="private")
    return render(request, "STUDENT/student_view_teachers.html", {"teachers": teachers})


def student_send_tuition(request):
    if "sid" not in request.session:
        return redirect("/login")

    student = Student.objects.filter(loginid_id=request.session["sid"]).first()
    if not student:
        messages.error(request, "Student profile not found")
        return redirect("/register_student")

    teacher_id = request.GET.get("teacher_id")
    teacher = Teacher.objects.filter(id=teacher_id).first()

    if not teacher:
        messages.error(request, "Teacher not found")
        return redirect("/student_view_teachers")

    # Check for existing request
    already = TuitionRequest.objects.filter(student=student, teacher=teacher).first()
    if already:
        messages.warning(request, "You have already sent a request to this teacher!")
        return redirect("/student_my_requests")

    if request.method == "POST":
        tuition_type = request.POST.get("tuition_type")
        message = request.POST.get("message")

        TuitionRequest.objects.create(
            student=student,
            teacher=teacher,
            tuition_type=tuition_type,
            message=message
        )

        messages.success(request, "Tuition request sent!")
        return redirect("/student_my_requests")

    return render(request, "STUDENT/student_send_tuition.html", {"teacher": teacher})


# -------------------- MY REQUESTS --------------------
def student_my_requests(request):
    # Check session
    if "sid" not in request.session:
        return redirect("/login")

    # Get student
    student = Student.objects.filter(loginid_id=request.session["sid"]).first()

    # If no student found
    if not student:
        return render(request, "STUDENT/student_my_requests.html", {
            "admission_requests": [],
            "tuition_requests": [],
            "msg": "Student profile not found"
        })

    # Get requests
    admission_requests = AdmissionRequest.objects.filter(student=student)
    tuition_requests = TuitionRequest.objects.filter(student=student)

    return render(request, "STUDENT/student_my_requests.html", {
        "admission_requests": admission_requests,
        "tuition_requests": tuition_requests
    })


def cancel_admission(request):
    rid = request.GET.get("id")
    AdmissionRequest.objects.filter(id=rid).update(status="Cancelled")
    return redirect("/student_my_requests")

def cancel_tuition(request):
    rid = request.GET.get("id")
    TuitionRequest.objects.filter(id=rid).update(status="Cancelled")
    return redirect("/student_my_requests")


# -------------------- FEEDBACK --------------------
def student_feedback(request):
    if "sid" not in request.session:
        return redirect("/login")

    feedbacks = Feedback.objects.filter(user_id=request.session["sid"]).order_by("-date")

    if request.method == "POST":
        Feedback.objects.create(
            user_id=request.session["sid"],
            message=request.POST.get("message"),
            rating=request.POST.get("rating")
        )
        messages.success(request, "Feedback submitted!")
        return redirect("/student_feedback")

    return render(request, "STUDENT/student_feedback.html", {"feedbacks": feedbacks})


# -------------------- REPORT --------------------
def student_report(request):
    if "sid" not in request.session:
        return redirect("/login")

    reports = Report.objects.filter(user_id=request.session["sid"]).order_by("-date")

    if request.method == "POST":
        Report.objects.create(
            user_id=request.session["sid"],
            report_text=request.POST.get("report_text")
        )
        messages.success(request, "Report submitted!")
        return redirect("/student_report")

    return render(request, "STUDENT/student_report.html", {"reports": reports})
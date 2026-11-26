from django.shortcuts import render , redirect , get_object_or_404
from django.http import HttpResponse
from django.db.models import Q
from django.contrib import messages 
from .models import User, Login ,Registration ,Course ,Schedule ,Contact ,Certificate ,Review , Payment ,Trainer ,CertificateApplication,Attendance
from datetime import datetime
from django.core.mail import send_mail
from django.urls import reverse
from django.conf import settings
from django.http import FileResponse
from django.utils import timezone
from django.utils.crypto import get_random_string
from io import BytesIO
from reportlab.pdfgen import canvas
import stripe
from decimal import Decimal


# Create your views here.
def home(request):
    return render(request ,'index.html')


def home1(request):

    
    courses = Course.objects.order_by("-id")[:3]
    trainers = Trainer.objects.all().order_by("-id")
    reviews = Review.objects.all()

    context = {
        "courses": courses,
        "reviews": reviews,
        "trainers": trainers,
    }

    return render(
        request,
        "index1.html",
        context
    )

def about_fun(request):
    return render(request , 'about.html')

def classes_fun(request):
    return render(request , 'classes.html')

def user_show(request):
    return render(request , 'user_reg.html')


from django.shortcuts import render, redirect
from django.contrib import messages
import re

from .models import User, Login


def user_registration(request):

    if request.method == "POST":

        full_name = request.POST.get("fullName")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        username = request.POST.get("username")
        address = request.POST.get("address")
        password = request.POST.get("password")

        if not password:
            messages.error(
                request,
                "Password is required."
            )
            return render(request, "user_reg.html")
        if len(password) < 8:
            messages.error(
                request,
                "Password must be at least 8 characters long."
            )
            return render(request, "user_reg.html")

        if not re.search(r"[A-Z]", password):
            messages.error(
                request,
                "Password must contain at least one uppercase letter."
            )
            return render(request, "user_reg.html")
        if not re.search(r"[a-z]", password):
            messages.error(
                request,
                "Password must contain at least one lowercase letter."
            )
            return render(request, "user_reg.html")
        if not re.search(r"[0-9]", password):
            messages.error(
                request,
                "Password must contain at least one number."
            )
            return render(request, "user_reg.html")

        if not re.search(r"[^A-Za-z0-9]", password):
            messages.error(
                request,
                "Password must contain at least one special character."
            )
            return render(request, "user_reg.html")
        if User.objects.filter(email=email).exists():
            messages.error(
                request,
                "Email already exists."
            )
            return render(request, "user_reg.html")
        if Login.objects.filter(username=username).exists():
            messages.error(
                request,
                "Username already exists."
            )
            return render(request, "user_reg.html")
        User.objects.create(
            full_name=full_name,
            username=username,
            email=email,
            phone=phone,
            address=address
        )
        Login.objects.create(
            username=username,
            password=password,
            status=1
        )

        messages.success(
            request,
            "Registration completed successfully."
        )
        return redirect("login_fun")

    return render(
        request,
        "user_reg.html"
    )


def profile(request):

    if "a_id" in request.session:
        return render(request, "admin.html")

    elif "u_id" in request.session:

        login_id = request.session["u_id"]

        user = User.objects.get(id=request.session["u_id"])

        return render(request, "index1.html", {
            "user": user
        })

    return render(request, "index.html")


def login_show(request):
    return render(request, 'login.html')


def login_fun(request): 
    if request.method == 'POST': 
        u = request.POST.get('username') 
        p = request.POST.get('password')  
        if u == 'admin' and p == 'admin':
         request.session['a_id'] = u
         return redirect('admin_dashboard')
        try: 
            data = Login.objects.get(username=u)  

            if data.password == p:  
                if data.status == 1: request.session['u_id'] = u 

                user_data = User.objects.get(username=u) 
                return redirect(home1)
            
            else: return render(request, 'login.html', {'error': 'Invalid Password'}) 

        except Exception as e: print(e) 

        return render(request, 'login.html', {'error': 'Invalid Username'}) 
        
    return render(request, 'login.html')


def logout_fun(request):
        request.session.flush()
        return render(request, 'index.html')

# def logout_fun(request):
#     if 'a_id' in request.session or 'u_id' in request.session:
#         request.session.flush()
#     return redirect('home')

def admin_dash(request):
    if "a_id" not in request.session:
        return redirect("admin_login")

    context = {
        "total_users": User.objects.count(),
        "total_bookings": Registration.objects.count(),
        "total_classes": Course.objects.count(),

        "users": User.objects.all(),
        "registrations": Registration.objects.all(),
        "courses": Course.objects.all(),
    }

    return render(request, "admin.html", context)

def admin_login(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        
        if u == 'admin' and p == 'admin':
            request.session['a_id'] = u
            messages.success(request, 'Welcome Admin!')
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Invalid Admin Credentials')
            return render(request, 'admin_login.html')
    
    return render(request, 'login.html')


def admin_logout(request):
    if 'a_id' in request.session:
        request.session.flush()
        messages.success(request, 'Logged out successfully!')
    return redirect('admin_login')

def admin_user(request):
    users=User.objects.all()
    
    return render(
        request ,
        'admin.html' ,
        {
            'users': users
        }
    )


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Course, DanceBatch, Registration


def registration(request):

    selected_course_id = request.GET.get("course_id")
    selected_batch_id = request.GET.get("batch_id")

    selected_course = None
    selected_batch = None

    # Get selected course
    if selected_course_id:
        selected_course = get_object_or_404(
            Course,
            id=selected_course_id
        )

    # Get selected batch
    if selected_batch_id:
        selected_batch = get_object_or_404(
            DanceBatch,
            id=selected_batch_id
        )

        # Check whether batch belongs to selected course
        if selected_course and selected_batch.course_id != selected_course.id:

            messages.error(request, "Invalid batch selection.")

            return redirect("course_details", id=selected_course.id)

        # If course ID is not provided, get course from batch
        if not selected_course:
            selected_course = selected_batch.course

    # POST REQUEST
    if request.method == "POST":

        full_name = request.POST.get("full_name", "").strip()
        email = request.POST.get("email", "").strip()
        phone = request.POST.get("phone", "").strip()
        dob = request.POST.get("dob") or None

        course_id = request.POST.get("program")
        batch_id = request.POST.get("batch_id")

        # Required field validation
        if not full_name or not email or not phone:

            return render(request, "join.html", {
                "selected_course": selected_course,
                "selected_batch": selected_batch,
                "courses": Course.objects.all().order_by("course_name"),
                "error": "Please fill in all required fields."
            })

        # Course validation
        if not course_id:

            return render(request, "join.html", {
                "selected_course": selected_course,
                "selected_batch": selected_batch,
                "courses": Course.objects.all().order_by("course_name"),
                "error": "Please select a course before registering."
            })

        course = get_object_or_404(
            Course,
            id=course_id
        )

        # Batch validation
        if not batch_id:

            return render(request, "join.html", {
                "selected_course": course,
                "selected_batch": selected_batch,
                "courses": Course.objects.all().order_by("course_name"),
                "error": "Please select a batch."
            })

        batch = get_object_or_404(
            DanceBatch,
            id=batch_id,
            course=course
        )

        # Check available seats
        if batch.available_seats <= 0:

            return render(request, "join.html", {
                "selected_course": course,
                "selected_batch": batch,
                "courses": Course.objects.all().order_by("course_name"),
                "error": "This batch is full. Please select another batch."
            })

        # Save registration
        Registration.objects.create(
            full_name=full_name,
            email=email,
            phone=phone,
            dob=dob,
            course=course,
            batch=batch,
            course_completed=False,
            completed_at=None
        )

        messages.success(
            request,
            "Registration submitted successfully!"
        )

        return redirect("home1")

    # GET REQUEST
    return render(request, "join.html", {
        "selected_course": selected_course,
        "selected_batch": selected_batch,
        "courses": Course.objects.all().order_by("course_name")
    })

from datetime import date
def admin_attendance(request):

    if "a_id" not in request.session:
        return redirect("admin_login")

    courses = Course.objects.all().order_by("course_name")

    selected_date = request.GET.get(
        "date",
        timezone.localdate().isoformat()
    )

    # Validate the selected date
    try:
        attendance_date = date.fromisoformat(selected_date)
    except (ValueError, TypeError):
        attendance_date = timezone.localdate()
        selected_date = attendance_date.isoformat()

    selected_course_id = request.GET.get("course", "")

    registrations = Registration.objects.filter(
        status="Accepted"
    ).select_related("course").order_by("full_name")

    if selected_course_id:
        registrations = registrations.filter(
            course_id=selected_course_id
        )

    # Save attendance for one student
    if request.method == "POST":

        registration_id = request.POST.get("registration_id")
        status = request.POST.get("status")
        posted_date = request.POST.get("date")

        try:
            attendance_date = date.fromisoformat(posted_date)
        except (ValueError, TypeError):
            messages.error(request, "Please select a valid date.")
            return redirect("admin_attendance")

        if status not in ["Present", "Absent"]:
            messages.error(request, "Please select Present or Absent.")
            return redirect(
                f"/admin-attendance/?date={attendance_date.isoformat()}"
            )

        registration = get_object_or_404(
            Registration,
            id=registration_id,
            status="Accepted"
        )

        Attendance.objects.update_or_create(
            student=registration,
            course=registration.course,
            date=attendance_date,
            defaults={"status": status}
        )

        messages.success(
            request,
            f"Attendance saved for {registration.full_name}."
        )

        return redirect(
            f"/admin-attendance/?date={attendance_date.isoformat()}"
            f"&course={registration.course_id}"
        )

    # Get existing records for the selected date
    attendance_records = Attendance.objects.filter(
        date=attendance_date
    ).select_related("student", "course")

    attendance_by_registration = {
        record.student_id: record
        for record in attendance_records
    }

    students = []

    for registration in registrations:
        record = attendance_by_registration.get(registration.id)

        students.append({
            "registration": registration,
            "attendance_status": record.status if record else "",
        })

    return render(
        request,
        "admin_attendance.html",
        {
            "courses": courses,
            "students": students,
            "selected_date": selected_date,
            "selected_course_id": selected_course_id,
        }
    )




def update_course_progress(request, registration_id):

    # 1. Check admin login
    if "a_id" not in request.session:
        return redirect("admin_login")

    # 2. Get registration
    registration = get_object_or_404(
        Registration,
        id=registration_id
    )

    # 3. Only accepted registrations can be updated
    if registration.status != "Accepted":
        messages.error(
            request,
            "Only accepted registrations can be updated."
        )
        return redirect("admin_join")

    # 4. Get total classes from the selected course
    total_classes = getattr(
        registration.course,
        "total_classes",
        registration.total_lessons
    )

    # 5. Handle form submission
    if request.method == "POST":

        if registration.course_completed:
            messages.info(
                request,
                "This course is already completed."
            )
            return redirect("admin_join")

        try:
            completed_classes = int(
                request.POST.get("completed_lessons", 0)
            )
        except (TypeError, ValueError):
            messages.error(
                request,
                "Please enter a valid number of completed classes."
            )
            return redirect(
                "update_course_progress",
                registration_id=registration.id
            )

        # 6. Validate completed classes
        if completed_classes < 0 or completed_classes > total_classes:
            messages.error(
                request,
                f"Completed classes must be between 0 and {total_classes}."
            )
            return redirect(
                "update_course_progress",
                registration_id=registration.id
            )

        # 7. Save progress
        registration.total_lessons = total_classes
        registration.completed_lessons = completed_classes

        # 8. Automatically mark course completed
        if completed_classes == total_classes:
            registration.course_completed = True
            registration.completed_at = timezone.now()

        registration.save()

        messages.success(
            request,
            "Course progress updated successfully."
        )

        return redirect("admin_join")

    # 9. Display the form
    return render(
        request,
        "update_course_progress.html",
        {
            "registration": registration,
            "total_classes": total_classes,
        }
    )

def mark_course_completed(request, id):

    # Check admin login
    if "a_id" not in request.session:
        return redirect("admin_login")

    if request.method != "POST":
        return redirect("admin_join")

    registration = get_object_or_404(
        Registration,
        id=id
    )

    if registration.status != "Accepted":
        messages.error(
            request,
            "Only accepted registrations can be completed."
        )

    elif registration.completed_lessons < registration.total_lessons:
        messages.error(
            request,
            "Complete all lessons before marking the course completed."
        )

    else:
        registration.course_completed = True
        registration.completed_at = timezone.now()
        registration.save()

        messages.success(
            request,
            "Course marked as completed successfully."
        )

    return redirect("admin_join")


from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages

from .models import Registration


def update_registration_status(request, id, status):

    # Check admin login
    if "a_id" not in request.session:
        return redirect("admin_login")

    # Allow only POST requests
    if request.method != "POST":
        return redirect("admin_join")

    # Get registration
    registration = get_object_or_404(
        Registration,
        id=id
    )

    # Validate status
    if status not in ["Accepted", "Rejected"]:
        messages.error(request, "Invalid status.")
        return redirect("admin_join")

    # Update status
    registration.status = status
    registration.save(update_fields=["status"])

    messages.success(
        request,
        f"Registration {status.lower()} successfully."
    )

    return redirect("admin_join")



from django.shortcuts import render, redirect, get_object_or_404

from .models import Registration, User, Payment


def registration_detail(request, registration_id):

    # =========================================
    # ADMIN AUTHENTICATION
    # =========================================

    if "a_id" not in request.session:
        return redirect("admin_login")

    # =========================================
    # GET REGISTRATION DETAILS
    # =========================================

    registration = get_object_or_404(
        Registration,
        id=registration_id
    )

    # =========================================
    # GET STUDENT DETAILS
    # =========================================

    student = User.objects.filter(
        email__iexact=registration.email
    ).first()

    # =========================================
    # GET LATEST PAYMENT DETAILS
    # =========================================

    payment = None

    if student:
        payment = Payment.objects.filter(
            user=student,
            course=registration.course
        ).order_by("-created_at").first()

    # =========================================
    # PAYMENT STATUS
    # =========================================

    if payment:
        payment_status = payment.status.strip().lower()
    else:
        payment_status = "not_paid"

    # =========================================
    # CONTEXT
    # =========================================

    context = {
        "r": registration,
        "student": student,
        "payment": payment,
        "payment_status": payment_status,
    }

    return render(
        request,
        "registration_detail.html",
        context
    )


from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import OuterRef, Subquery
from .models import Registration, Payment


def admin_join(request):

    # =========================================
    # CHECK ADMIN LOGIN
    # =========================================
    if "a_id" not in request.session:
        return redirect("admin_login")

    # =========================================
    # GET LATEST PAYMENT FOR SAME STUDENT & COURSE
    # =========================================
    latest_payment = Payment.objects.filter(
        user__email__iexact=OuterRef("email"),
        course=OuterRef("course")
    ).order_by("-created_at")

    # =========================================
    # GET ALL REGISTRATIONS
    # =========================================
    registrations = Registration.objects.select_related(
        "course"
    ).annotate(
        payment_status=Subquery(
            latest_payment.values("status")[:1]
        )
    ).order_by("-created_at")

    # =========================================
    # REGISTRATION STATISTICS
    # =========================================
    total_registrations = registrations.count()

    pending_count = registrations.filter(
        status="Pending"
    ).count()

    accepted_count = registrations.filter(
        status="Accepted"
    ).count()

    rejected_count = registrations.filter(
        status="Rejected"
    ).count()

    # =========================================
    # CONTEXT
    # =========================================
    context = {
        "registrations": registrations,
        "total_registrations": total_registrations,
        "pending_count": pending_count,
        "accepted_count": accepted_count,
        "rejected_count": rejected_count,
    }

    # =========================================
    # RENDER HTML
    # =========================================
    return render(request, "admin_join.html", context)

def admin_pay(request):

    # Get all payments
    payments = Payment.objects.all().order_by("-id")

    # Total number of payments
    total_payments = payments.count()

    # Calculate total amount
    total_amount = sum(
        payment.amount or 0
        for payment in payments
    )

    context = {
        "payments": payments,
        "total_payments": total_payments,
        "total_amount": total_amount,
    }

    return render(
        request,
        "admin_payment.html",
        context
    )

def schedule_fun(request):
    return render(request , 'schedule.html')

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from datetime import datetime
from urllib.parse import urlparse

from .models import User, Registration, Trainer, Schedule

def schedule_classes(request):

    if "a_id" not in request.session:
        return redirect("admin_login")

    schedules = Schedule.objects.select_related(
        "user"
    ).order_by("-id")

    context = {
        "schedules": schedules,
        "total_schedules": schedules.count(),
        "total_classes": Course.objects.count(),
        "total_trainers": Trainer.objects.count(),
    }

    return render(
        request,
        "schedule.html",
        context
    )


def add_schedule(request):

    # Admin authentication
    if "a_id" not in request.session:
        return redirect("admin_login")

    # Get registration ID
    if request.method == "POST":
        registration_id = request.POST.get("registration_id")
    else:
        registration_id = request.GET.get("registration_id")

    if not registration_id:
        messages.error(request, "Registration ID is missing.")
        return redirect("admin_join")

    # Get accepted registration
    registration = get_object_or_404(
        Registration.objects.select_related("course"),
        id=registration_id,
        status="Accepted"
    )

    # Find student account
    registered_user = User.objects.filter(
        email__iexact=registration.email
    ).first()

    if not registered_user:
        messages.error(request, "Student account not found.")
        return redirect("admin_join")

    # Get selected course
    selected_course = registration.course
    course_name = selected_course.course_name

    # Find trainers matching the course
    trainers = Trainer.objects.filter(
        Q(specialization__iexact=course_name) |
        Q(specialization__icontains=course_name)
    ).order_by("name").distinct()

    if request.method == "POST":

        trainer_id = request.POST.get("trainer")
        class_date = request.POST.get("date")
        meet_link = request.POST.get("meet_link", "").strip()

        # Check trainers
        if not trainers.exists():

            messages.error(
                request,
                f"No trainer is assigned to {course_name}."
            )

        # Check required fields
        elif not trainer_id or not class_date:

            messages.error(
                request,
                "Please select a trainer and class date."
            )

        else:

            try:

                # Convert date
                selected_date = datetime.strptime(
                    class_date,
                    "%Y-%m-%d"
                ).date()

                # Validate date
                if selected_date < timezone.localdate():

                    messages.error(
                        request,
                        "Please select today or a future date."
                    )

                # Validate trainer
                elif not trainers.filter(
                    id=trainer_id
                ).exists():

                    messages.error(
                        request,
                        "Please select a valid trainer."
                    )

                # Validate Google Meet link
                elif meet_link and (
                    urlparse(meet_link).scheme != "https"
                    or urlparse(meet_link).hostname != "meet.google.com"
                ):

                    messages.error(
                        request,
                        "Please enter a valid Google Meet link."
                    )

                else:

                    # Get selected trainer
                    trainer = get_object_or_404(
                        trainers,
                        id=trainer_id
                    )

                    # Automatically get weekday
                    selected_day = selected_date.strftime("%A")

                    # Save schedule
                    Schedule.objects.create(
                        user=registered_user,
                        course=course_name,
                        trainer=trainer.name,
                        day=selected_day,
                        date=selected_date,
                        meet_link=meet_link or None
                    )

                    messages.success(
                        request,
                        "Class schedule added successfully."
                    )

                    return redirect("schedule_classes")

            except ValueError:

                messages.error(
                    request,
                    "Invalid date. Please check your entry."
                )

    # Template context
    context = {
        "registration": registration,
        "selected_user": registered_user,
        "selected_course": selected_course,
        "trainers": trainers,
        "today": timezone.localdate(),
    }

    return render(
        request,
        "add_schedule.html",
        context
    )



def course_list(request):

    courses = Course.objects.all().order_by("-id")

    context = {
        "courses": courses,
        "total_courses": Course.objects.count(),
        "total_students": Registration.objects.count(),
    }

    return render(request, "course.html", context)



def course_fun(request):

    courses = Course.objects.all().order_by("course_name")
    instructors = Trainer.objects.all().order_by("-id")

    return render(
        request,
        "classes.html",
        {
            "courses": courses,
            "instructors": instructors,
        }
    )




from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from .models import Course, Schedule

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Course, DanceBatch, User


def course_details(request, id):

    course = get_object_or_404(Course, id=id)

    batches = DanceBatch.objects.filter(
        course=course
    ).order_by("id")

    return render(request, "course_details.html", {
        "course": course,
        "batches": batches
    })



from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Course


# ADD COURSE

def add_course(request):

    if request.method == "POST":

        course_name = request.POST.get("course_name")
        description = request.POST.get("description")
        duration = request.POST.get("duration")
        total_classes = request.POST.get("total_classes")
        fee = request.POST.get("fee")
        image = request.FILES.get("image")

        # Check empty course name
        if not course_name:
            messages.error(request, "Course name is required.")
            return render(request, "add_courses.html")

        # Check duplicate course
        if Course.objects.filter(course_name__iexact=course_name).exists():
            messages.error(request, "Course already exists.")
            return render(request, "add_courses.html")

        # Save course
        Course.objects.create(
            course_name=course_name,
            description=description,
            duration=duration,
            total_classes=total_classes,
            fee=fee,
            image=image
        )

        messages.success(request, "Course added successfully.")
        return redirect("course_list")

    return render(request, "add_courses.html")


# EDIT COURSE

def edit_course(request, id):

    course = get_object_or_404(Course, id=id)

    if request.method == "POST":

        course_name = request.POST.get("course_name")
        description = request.POST.get("description")
        duration = request.POST.get("duration")
        total_classes = request.POST.get("total_classes")
        fee = request.POST.get("fee")

        # Check empty course name
        if not course_name:
            messages.error(request, "Course name is required.")
            return render(request, "edit_course.html", {
                "course": course
            })

        # Check duplicate name for another course
        if Course.objects.filter(
            course_name__iexact=course_name
        ).exclude(id=course.id).exists():

            messages.error(request, "Course already exists.")
            return render(request, "edit_course.html", {
                "course": course
            })

        # Update course details
        course.course_name = course_name
        course.description = description
        course.duration = duration
        course.total_classes = total_classes
        course.fee = fee

        # Update image only if a new image is uploaded
        if request.FILES.get("image"):
            course.image = request.FILES.get("image")

        course.save()

        messages.success(request, "Course updated successfully.")
        return redirect("course_list")

    return render(request, "edit_course.html", {
        "course": course
    })



def delete_course(request, id):

    course = get_object_or_404(Course, id=id)

    course.delete()

    messages.success(request, "Course Deleted Successfully")

    return redirect("course_list")




from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Course, DanceBatch


def add_batch(request):

    if "a_id" not in request.session:
        return redirect("admin_login")

    courses = Course.objects.all()

    if request.method == "POST":

        course_id = request.POST.get("course")
        batch_name = request.POST.get("batch_name")
        batch_day = request.POST.get("batch_day")
        class_time = request.POST.get("class_time")
        total_seats = request.POST.get("total_seats")

        course = Course.objects.get(id=course_id)

        DanceBatch.objects.create(
            course=course,
            batch_name=batch_name,
            batch_day=batch_day,
            class_time=class_time,
            total_seats=total_seats
        )

        messages.success(request, "Batch successfully added!")

        return redirect("add_batch")

    return render(request, "add_batch.html", {
        "courses": courses
    })

from django.views.decorators.csrf import csrf_exempt

@csrf_exempt

def forgot_password(request):

    if request.method == "POST":

        email = request.POST.get("email")

        try:
            user = User.objects.get(email=email)

            print("User Found:", user.email)

            token = get_random_string(4)
            print("Generated Token:", token)

            user.reset_token = token
            user.save()

            print("Saved Token:", user.reset_token)
            reset_link = request.build_absolute_uri(
                reverse("reset_password", args=[token])
            )

            send_mail(
                subject="Reset Password",
                message=f"""
Hello {user.full_name},

Click the link below to reset your password.

{reset_link}

Thank You.
""",
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[user.email],
                fail_silently=False
            )

            messages.success(request, "Reset link sent to your email.")

        except User.DoesNotExist:
            messages.error(request, "Email does not exist.")

    return render(request, "forgot.html")




def reset_password(request, token):

    try:
        print("Received Token:", token)

        user = User.objects.get(reset_token=token)

        print("User:", user.username)

    except User.DoesNotExist:
        messages.error(request, "Invalid reset link.")
        return redirect("forgot_password")

    if request.method == "POST":

        password = request.POST.get("new_password")
        confirm = request.POST.get("confirm_password")

        if password != confirm:
            messages.error(request, "Passwords do not match.")
            return redirect("reset_password", token=token)

        login = Login.objects.get(username=user.username)

        print(login.username)   

        login.password = password
        login.save()

        # user.reset_token = ""
        # user.save()

        messages.success(request, "Password updated successfully.")
        return redirect(login_fun)

    return render(request, "reset.html")





def show_review(request):
    return render(request,"review.html",)


def add_review(request):

    if "u_id" not in request.session:
        return redirect("login_show")
    
    username = request.session["u_id"]
    user = get_object_or_404(
        User,
        username=username
    )

    if request.method == "POST":

        rating = request.POST.get("rating")
        comment = request.POST.get("comment")

        if not rating:
            messages.error(
                request,
                "Please select a rating."
            )
            return render(
                request,
                "review.html",
                {
                    "user": user
                }
            )

        if not comment:

            messages.error(
                request,
                "Please write a review."
            )

            return render(
                request,
                "review.html",
                {
                    "user": user
                }
            )

        Review.objects.create(
            user=user,
            rating=int(rating),
            comment=comment
        )

        messages.success(
            request,
            "Thank you! Your review has been submitted successfully."
        )

        return redirect("home1")




    return render(
        request,
        "review.html",
        {
            "user": user
        }
    )


def contact(request):

    if request.method == "POST":

        name = request.POST.get("name")
        email = request.POST.get("email")
        contact_no = request.POST.get("contact_no")
        message = request.POST.get("message")



        if not name or not email or not contact_no or not message:

            messages.error(
                request,
                "Please enter your name, email, phone number and message."
            )

            return render(
                request,
                "contact.html",
                {
                    "name": name,
                    "email": email,
                    "contact_no": contact_no,
                    "message": message,
                }
            )


        Contact.objects.create(
            name=name,
            email=email,
            contact_no=contact_no,
            message=message
        )



        messages.success(
            request,
            "Your message has been sent successfully!"
        )


        return redirect("contact_admin")


    return render(
        request,
        "contact.html"
    )



def admin_messages(request):


    if "a_id" not in request.session:

        return redirect("admin_login")


    if request.method == "POST":

        contact_id = request.POST.get("contact_id")
        reply_message_text = request.POST.get("reply_message")



        if not contact_id:

            messages.error(
                request,
                "Invalid contact message."
            )

            return redirect("admin_messages")


        contact = get_object_or_404(
            Contact,
            id=contact_id
        )

        if not reply_message_text:

            messages.error(
                request,
                "Please enter a reply message."
            )

            return redirect("admin_messages")


        contact.reply_message = reply_message_text

        contact.save(
            update_fields=["reply_message"]
        )


        messages.success(
            request,
            "Reply sent successfully."
        )


        return redirect("admin_messages")



    contacts = Contact.objects.all().order_by(
        "-created_at"
    )


    return render(
        request,
        "admin_message.html",
        {
            "contacts": contacts
        }
    )


def reply_message(request, id):



    if "a_id" not in request.session:

        return redirect("admin_login")

    contact = get_object_or_404(
        Contact,
        id=id
    )



    if request.method == "POST":

        reply_text = request.POST.get("reply")


        if not reply_text:

            messages.error(
                request,
                "Please enter a reply message."
            )

            return render(
                request,
                "reply_messages.html",
                {
                    "contact": contact
                }
            )


        contact.reply_message = reply_text

        contact.save(
            update_fields=["reply_message"]
        )


        messages.success(
            request,
            "Reply sent successfully."
        )


        return redirect(
            "admin_messages"
        )


    return render(
        request,
        "reply_messages.html",
        {
            "contact": contact
        }
    )


def instructor_list(request):

    if "a_id" not in request.session:
        return redirect("admin_login")

    instructors = Trainer.objects.all().order_by("-id")

    return render(
        request,
        "instructor.html",
        {
            "instructors": instructors,
            "total_instructors": Trainer.objects.count()
        }
    )
  

def add_instructor(request):


    
    courses = Course.objects.all().order_by("course_name")

    if request.method == "POST":

        name = request.POST.get("name")
        course_name = request.POST.get("course_name")
        experience = request.POST.get("experience") or 0
        image = request.FILES.get("image")

   
        if not name:
            messages.error(
                request,
                "Instructor name is required."
            )

            return render(
                request,
                "add_instructor.html",
                {
                    "courses": courses
                }
            )


        if not course_name:
            messages.error(
                request,
                "Please select a dance course."
            )

            return render(
                request,
                "add_instructor.html",
                {
                    "courses": courses
                }
            )


        Trainer.objects.create(
            name=name,
            specialization=course_name,
            experience=experience,
            image=image
        )


        messages.success(
            request,
            "Instructor added successfully!"
        )

    
        return redirect("instructor_list")

    
    return render(
        request,
        "add_instructor.html",
        {
            "courses": courses
        }
    )

def instructor_detail(request, id):

    

    instructor = get_object_or_404(
        Trainer,
        id=id
    )

    return render(
        request,
        "instructor_details.html",
        {
            "instructor": instructor
        }
    )



def edit_instructor(request, id):

    # Check admin login
    if "a_id" not in request.session:
        return redirect("admin_login")

    instructor = get_object_or_404(Trainer, id=id)

    if request.method == "POST":

        instructor.name = request.POST.get("name", "").strip()
        instructor.specialization = request.POST.get(
            "specialization", ""
        ).strip()

        instructor.experience = request.POST.get("experience", 0)

        # Update image only if a new image is uploaded
        if request.FILES.get("image"):
            instructor.image = request.FILES["image"]

        instructor.save()

        messages.success(
            request,
            "Instructor details updated successfully."
        )

        return redirect("instructor_list")

    return render(
        request,
        "edit_instructor.html",
        {"instructor": instructor}
    )


def delete_instructor(request, id):

    # Check admin login
    if "a_id" not in request.session:
        return redirect("admin_login")

    instructor = get_object_or_404(Trainer, id=id)

    if request.method == "POST":
        instructor.delete()

        messages.success(
            request,
            "Instructor deleted successfully."
        )

    return redirect("instructor_list")





stripe.api_key = settings.STRIPE_SECRET_KEY


def payment(request, course_id):

  
    if "u_id" not in request.session:
        messages.error(
            request,
            "Please login before making payment."
        )
        return redirect("login_fun")

    course = get_object_or_404(
        Course,
        id=course_id
    )

    user = get_object_or_404(
        User,
        username=request.session["u_id"]
    )


    try:
        fee = Decimal(str(course.fee))
    except (ValueError, TypeError):
        messages.error(
            request,
            "Invalid course fee."
        )
        return redirect(
            "course_details",
            id=course.id
        )

    context = {
        "course": course,
        "user": user,
        "fee": fee,
        "stripe_publishable_key": settings.STRIPE_PUBLISHABLE_KEY,
    }

    return render(
        request,
        "payment.html",
        context
    )

from decimal import Decimal, InvalidOperation

import stripe

from django.conf import settings
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import User, Course, Registration, Payment


@require_POST
def create_checkout_session(request, course_id):

    # 1. Check user login
    if "u_id" not in request.session:
        messages.error(
            request,
            "Please login before making payment."
        )
        return redirect("login_fun")

    # 2. Get course
    course = get_object_or_404(
        Course,
        id=course_id
    )

    # 3. Get logged-in user
    user = get_object_or_404(
        User,
        username=request.session["u_id"]
    )

    # 4. Check admin-approved registration
    registration = Registration.objects.filter(
        email=user.email,
        course=course,
        status="Accepted",
        course_completed=False
    ).first()

    if not registration:
        messages.warning(
            request,
            "Payment is available only after admin accepts your registration."
        )
        return redirect("profile")

    # 5. Validate course fee
    try:
        amount = Decimal(str(course.fee))

        if not amount.is_finite() or amount <= 0:
            raise InvalidOperation

        # Convert rupees to paise
        stripe_amount = int(amount * Decimal("100"))

        if stripe_amount <= 0:
            raise InvalidOperation

    except (InvalidOperation, ValueError, TypeError):
        messages.error(
            request,
            "Invalid course fee."
        )
        return redirect(
            "payment",
            course_id=course.id
        )

    # 6. Check whether payment is already successful
    already_paid = Payment.objects.filter(
        user=user,
        course=course,
        status__iexact="success"
    ).exists()

    if already_paid:
        messages.info(
            request,
            "You have already paid for this course."
        )
        return redirect("profile")

    # 7. Create Stripe Checkout Session
    try:
        stripe.api_key = settings.STRIPE_SECRET_KEY

        checkout_session = stripe.checkout.Session.create(
            payment_method_types=["card"],

            line_items=[
                {
                    "price_data": {
                        "currency": "inr",
                        "product_data": {
                            "name": course.course_name,
                        },
                        "unit_amount": stripe_amount,
                    },
                    "quantity": 1,
                }
            ],

            mode="payment",

            success_url=request.build_absolute_uri(
                reverse(
                    "payment_success",
                    kwargs={"course_id": course.id}
                )
            ) + "?session_id={CHECKOUT_SESSION_ID}",

            cancel_url=request.build_absolute_uri(
                reverse(
                    "payment_cancel",
                    kwargs={"course_id": course.id}
                )
            ),

            metadata={
                "course_id": str(course.id),
                "username": user.username,
                "registration_id": str(registration.id),
            }
        )

        # 8. Save payment as pending
        Payment.objects.create(
            user=user,
            course=course,
            amount=amount,
            stripe_session_id=checkout_session.id,
            status="pending"
        )

        # 9. Redirect to Stripe Checkout
        return redirect(checkout_session.url)

    except stripe.error.StripeError:
        messages.error(
            request,
            "Unable to start Stripe payment. Please try again."
        )
        return redirect(
            "payment",
            course_id=course.id
        )




def payment_success(request, course_id):

    # Check login
    if "u_id" not in request.session:
        return redirect("login_fun")

    # Get course
    course = get_object_or_404(
        Course,
        id=course_id
    )

    # Get user
    user = get_object_or_404(
        User,
        username=request.session["u_id"]
    )

    # Get latest payment
    payment_obj = Payment.objects.filter(
        user=user,
        course=course
    ).order_by(
        "-created_at"
    ).first()

    # Mark payment successful
    if payment_obj:

        payment_obj.status = "success"

        payment_obj.save(
            update_fields=["status"]
        )

    return render(
        request,
        "payment_success.html",
        {
            "course": course,
            "user": user,
            "payment": payment_obj,
        }
    )




def payment_cancel(request, course_id):

    if "u_id" not in request.session:
        return redirect("login_fun")

    course = get_object_or_404(
        Course,
        id=course_id
    )

    user = get_object_or_404(
        User,
        username=request.session["u_id"]
    )


    payment_obj = Payment.objects.filter(
        user=user,
        course=course,
        status="pending"
    ).order_by("-created_at").first()


    if payment_obj:

        payment_obj.status = "failed"
        payment_obj.save()

   
    messages.warning(
        request,
        "Payment cancelled. Your payment was not completed."
    )

    return render(
        request,
        "payment_cancel.html",
        {
            "course": course,
            "user": user,
            "payment": payment_obj,
        }
    )

from io import BytesIO
from datetime import datetime

from django.conf import settings
from django.core.mail import EmailMessage
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import get_random_string

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor

from .models import (
    User,
    Course,
    Trainer,
    Certificate,
    CertificateApplication,
)


# ==================================================
# ADMIN: CERTIFICATE LIST
# ==================================================

def certificate_list(request):
    if "a_id" not in request.session:
        return redirect("admin_login")

    certificates = (
        Certificate.objects
        .select_related("user", "course", "trainer")
        .order_by("-id")
    )

    return render(
        request,
        "certificate_list.html",
        {
            "certificates": certificates,
            "total_certificates": certificates.count(),
        }
    )


# ==================================================
# ADMIN: ADD CERTIFICATE AND EMAIL PDF
# ==================================================

def add_certificate(request, application_id=None):

    # Check admin login
    if "a_id" not in request.session:
        return redirect("admin_login")

    if application_id is None:
        messages.error(
            request,
            "Please select a certificate application."
        )
        return redirect("certificate_applications")

    # Only accepted applications can receive certificates
    application = get_object_or_404(
        CertificateApplication,
        id=application_id,
        status="Accepted",
    )

    # Find the registered student using application email
    student = User.objects.filter(
        email__iexact=application.email
    ).first()

    if student is None:
        messages.error(
            request,
            "No registered student matches this application email."
        )
        return redirect("certificate_applications")

    course = application.course

    # Find instructor for the selected course
    trainer = Trainer.objects.filter(
        specialization__iexact=course.course_name
    ).first()

    # Prevent duplicate certificates
    existing_certificate = Certificate.objects.filter(
        user=student,
        course=course,
    ).exists()

    if existing_certificate:
        messages.warning(
            request,
            "A certificate already exists for this student and course."
        )
        return redirect("certificate_list")

    if request.method == "POST":

        certificate_name = (
            request.POST.get("certificate_name", "").strip()
            or "Dance Course Completion Certificate"
        )

        grade = request.POST.get("grade", "").strip()
        issue_date_text = request.POST.get("issue_date", "").strip()
        description = request.POST.get("description", "").strip()

        # Validate required fields
        if not grade or not issue_date_text:
            messages.error(
                request,
                "Grade and issue date are required."
            )
            return redirect(
                "add_certificate",
                application_id=application.id,
            )

        # Validate date
        try:
            issue_date = datetime.strptime(
                issue_date_text,
                "%Y-%m-%d"
            ).date()
        except ValueError:
            messages.error(request, "Please enter a valid issue date.")
            return redirect(
                "add_certificate",
                application_id=application.id,
            )

        # Generate a unique certificate number
        while True:
            certificate_number = (
                f"RDA-{timezone.localdate().year}-"
                f"{get_random_string(6, allowed_chars='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')}"
            )

            if not Certificate.objects.filter(
                certificate_number=certificate_number
            ).exists():
                break

        # Save certificate before sending email
        certificate = Certificate.objects.create(
            user=student,
            course=course,
            trainer=trainer,
            grade=grade,
            certificate_name=certificate_name,
            certificate_number=certificate_number,
            issue_date=issue_date,
            description=description,
        )

        # Generate PDF using the saved certificate
        pdf_bytes = generate_certificate_pdf(certificate)

        # Build the certificate viewing URL
        certificate_path = reverse(
            "my_certificate_detail",
            kwargs={"certificate_id": certificate.id}
        )
        certificate_link = request.build_absolute_uri(
            certificate_path
        )

        # Prepare email content
        subject = (
            "Your Dance Course Certificate - "
            "Rhythm Dance Academy"
        )

        email_body = f"""
Dear {student.full_name},

Congratulations!

Rhythm Dance Academy is pleased to award you your
Dance Course Completion Certificate.

CERTIFICATE DETAILS
----------------------------------
Student Name: {student.full_name}
Course: {course.course_name}
Instructor: {trainer.name if trainer else 'Not assigned'}
Grade: {grade}
Certificate Number: {certificate_number}
Issue Date: {issue_date.strftime('%d %B %Y')}

VIEW YOUR CERTIFICATE
----------------------------------


Your certificate is also attached to this email as a PDF file.

Congratulations on your achievement!

Regards,
Rhythm Dance Academy
"""

        try:
            if not student.email:
                raise ValueError(
                    "The student has no registered email address."
                )

            # Create email
            email = EmailMessage(
                subject=subject,
                body=email_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[student.email],
            )

            # Attach actual certificate PDF
            email.attach(
                filename=f"{certificate_number}.pdf",
                content=pdf_bytes,
                mimetype="application/pdf",
            )

            # Send email
            email.send(fail_silently=False)

            messages.success(
                request,
                f"Certificate created and PDF emailed to {student.email}."
            )

        except Exception as error:
            # Certificate remains saved if email delivery fails
            print("Certificate email error:", error)

            messages.warning(
                request,
                "Certificate was saved, but the email could not be sent. "
                "Check your email settings and the terminal error."
            )

        return redirect("certificate_list")

    # Show form with student and course details
    return render(
        request,
        "add_certificates.html",
        {
            "application": application,
            "student": student,
            "course": course,
            "trainer": trainer,
        },
    )


# ==================================================
# ADMIN: VIEW CERTIFICATE
# ==================================================

def certificate_detail(request, certificate_id):

    if "a_id" not in request.session:
        return redirect("admin_login")

    certificate = get_object_or_404(
        Certificate.objects.select_related(
            "user",
            "course",
            "trainer",
        ),
        id=certificate_id,
    )

    return render(
        request,
        "certificate_detail.html",
        {"certificate": certificate},
    )


# ==================================================
# STUDENT: VIEW OWN CERTIFICATE
# ==================================================

def my_certificate_detail(request, certificate_id):
    # Check whether the user is logged in
    username = request.session.get('u_id')

    if not username:
        messages.error(request, "Please login to view your certificate.")
        return redirect('login_fun')

    # Get the logged-in student
    student = get_object_or_404(User, username=username)

    # Show only the certificate belonging to this student
    certificate = get_object_or_404(
        Certificate,
        id=certificate_id,
        user=student
    )

    context = {
        'certificate': certificate,
    }

    return render(
        request,
        'my_certificate_detail.html',
        context
    )


# ==================================================
# STUDENT: DOWNLOAD CERTIFICATE PDF
# ==================================================

def download_certificate(request, certificate_id):
    # Check whether the student is logged in
    username = request.session.get('u_id')

    if not username:
        messages.error(request, "Please login to download your certificate.")
        return redirect('login_fun')

    # Get the logged-in student
    student = get_object_or_404(User, username=username)

    # Allow students to download only their own certificates
    certificate = get_object_or_404(
        Certificate,
        id=certificate_id,
        user=student
    )

    # Use the same PDF design as the certificate attached to the email.
    pdf_data = generate_certificate_pdf(certificate)

    response = HttpResponse(pdf_data, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="{certificate.certificate_number}.pdf"'
    )
    return response


# ==================================================
# STUDENT: APPLY FOR CERTIFICATE
# ==================================================

def apply_certificate(request):

    if "u_id" not in request.session:
        return redirect("login_fun")

    user = get_object_or_404(
        User,
        username=request.session["u_id"],
    )

    courses = Course.objects.all().order_by("course_name")

    if request.method == "POST":

        course_id = request.POST.get("course")

        if not course_id:
            messages.error(request, "Please select a course.")
            return redirect("apply_certificate")

        course = get_object_or_404(Course, id=course_id)

        # Prevent duplicate Pending or Accepted applications
        existing = CertificateApplication.objects.filter(
            email__iexact=user.email,
            course=course,
            status__in=["Pending", "Accepted"],
        ).exists()

        if existing:
            messages.warning(
                request,
                "You already have a pending or accepted application "
                "for this course.",
            )
            return redirect("my_certificate_applications")

        # Do not allow another application when certificate exists
        if Certificate.objects.filter(
            user=user,
            course=course,
        ).exists():
            messages.warning(
                request,
                "You already have a certificate for this course.",
            )
            return redirect("my_certificate_applications")

        CertificateApplication.objects.create(
            full_name=user.full_name,
            email=user.email,
            phone=user.phone,
            course=course,
            status="Pending",
        )

        messages.success(
            request,
            "Your certificate application was submitted successfully.",
        )

        return redirect("my_certificate_applications")

    return render(
        request,
        "apply_certificate.html",
        {
            "user": user,
            "courses": courses,
        },
    )


# ==================================================
# STUDENT: VIEW OWN APPLICATIONS
# ==================================================

def my_certificate_applications(request):

    if "u_id" not in request.session:
        return redirect("login_fun")

    user = get_object_or_404(
        User,
        username=request.session["u_id"],
    )

    applications = (
        CertificateApplication.objects
        .filter(email__iexact=user.email)
        .select_related("course")
        .order_by("-applied_at")
    )

    return render(
        request,
        "my_certificate_applications.html",
        {"applications": applications},
    )


# ==================================================
# ADMIN: VIEW APPLICATIONS
# ==================================================

def certificate_applications(request):

    if "a_id" not in request.session:
        return redirect("admin_login")

    applications = (
        CertificateApplication.objects
        .select_related("course")
        .order_by("-applied_at")
    )

    context = {
        "applications": applications,
        "total_applications": applications.count(),
        "pending_count": applications.filter(status="Pending").count(),
        "accepted_count": applications.filter(status="Accepted").count(),
        "rejected_count": applications.filter(status="Rejected").count(),
    }

    return render(
        request,
        "certificate_applications.html",
        context
    )

# ==================================================
# ADMIN: ACCEPT OR REJECT APPLICATION
# ==================================================

def update_certificate_application(
    request,
    application_id,
    status,
):

    if "a_id" not in request.session:
        return redirect("admin_login")

    if request.method != "POST":
        return redirect("certificate_applications")

    if status not in ["Accepted", "Rejected"]:
        messages.error(request, "Invalid application status.")
        return redirect("certificate_applications")

    application = get_object_or_404(
        CertificateApplication,
        id=application_id,
    )

    # Do not change status if a certificate already exists
    certificate_exists = Certificate.objects.filter(
        user__email__iexact=application.email,
        course=application.course,
    ).exists()

    if certificate_exists:
        messages.warning(
            request,
            "A certificate already exists for this student and course.",
        )
        return redirect("certificate_applications")

    application.status = status
    application.save(update_fields=["status"])

    messages.success(
        request,
        f"Application {status.lower()} successfully.",
    )

    return redirect("certificate_applications")


# ==================================================
# GENERATE CERTIFICATE PDF
# ==================================================

def generate_certificate_pdf(certificate):

    buffer = BytesIO()

    page_size = landscape(A4)
    pdf = canvas.Canvas(buffer, pagesize=page_size)

    width, height = page_size

    # Background
    pdf.setFillColor(HexColor("#fffaf0"))
    pdf.rect(0, 0, width, height, fill=1, stroke=0)

    # Outer border
    pdf.setStrokeColor(HexColor("#c58b20"))
    pdf.setLineWidth(4)
    pdf.rect(
        22, 22,
        width - 44,
        height - 44,
        fill=0,
        stroke=1,
    )

    # Inner border
    pdf.setLineWidth(1)
    pdf.rect(
        30, 30,
        width - 60,
        height - 60,
        fill=0,
        stroke=1,
    )

    # Academy name
    pdf.setFillColor(HexColor("#142447"))
    pdf.setFont("Times-Bold", 27)
    pdf.drawCentredString(
        width / 2,
        height - 85,
        "RHYTHM DANCE ACADEMY",
    )

    # Certificate title
    pdf.setFillColor(HexColor("#a66b13"))
    pdf.setFont("Times-Roman", 22)
    pdf.drawCentredString(
        width / 2,
        height - 125,
        certificate.certificate_name[:80],
    )

    # Presentation text
    pdf.setFillColor(HexColor("#142447"))
    pdf.setFont("Times-Roman", 14)
    pdf.drawCentredString(
        width / 2,
        height - 165,
        "This certificate is proudly presented to",
    )

    # Student name
    pdf.setFont("Times-BoldItalic", 30)
    pdf.drawCentredString(
        width / 2,
        height - 210,
        certificate.user.full_name[:70],
    )

    pdf.setStrokeColor(HexColor("#c58b20"))
    pdf.line(
        width / 2 - 160,
        height - 220,
        width / 2 + 160,
        height - 220,
    )

    # Course details
    pdf.setFont("Times-Roman", 16)
    pdf.drawCentredString(
        width / 2,
        height - 255,
        f"for successfully completing the "
        f"{certificate.course.course_name[:70]} course",
    )

    # Grade
    pdf.setFont("Times-Bold", 14)
    pdf.drawCentredString(
        width / 2,
        height - 290,
        f"Grade: {certificate.grade or 'N/A'}",
    )

    # Instructor
    instructor = (
        certificate.trainer.name
        if certificate.trainer
        else "Not assigned"
    )

    pdf.setFont("Times-Roman", 13)
    pdf.drawCentredString(
        width / 2,
        height - 315,
        f"Instructor: {instructor[:70]}",
    )

    # Description
    if certificate.description:
        pdf.setFont("Times-Italic", 11)
        pdf.drawCentredString(
            width / 2,
            height - 345,
            certificate.description[:120],
        )

    # Certificate number
    pdf.setFont("Helvetica", 10)
    pdf.drawString(
        48,
        48,
        f"Certificate No: {certificate.certificate_number}",
    )

    # Issue date
    pdf.drawRightString(
        width - 48,
        48,
        f"Issue Date: {certificate.issue_date.strftime('%d-%m-%Y')}",
    )

    # Verification text
    pdf.setFont("Times-Bold", 12)
    pdf.drawCentredString(
        width / 2,
        75,
        "Verified - Rhythm Dance Academy",
    )

    pdf.save()

    buffer.seek(0)
    return buffer.getvalue()



from django.shortcuts import render, redirect
from .models import Complaint


def complaint_list(request):

    # Check admin login
    if "a_id" not in request.session:
        return redirect("admin_login")

    # Fetch all complaints
    complaints = Complaint.objects.select_related(
        "user"
    ).order_by("-created_at")

    # Calculate complaint statistics
    total_complaints = Complaint.objects.count()

    pending_complaints = Complaint.objects.filter(
        status="Pending"
    ).count()

    resolved_complaints = Complaint.objects.filter(
        status="Resolved"
    ).count()

    return render(
        request,
        "complaint_list.html",
        {
            "complaints": complaints,
            "total_complaints": total_complaints,
            "pending_complaints": pending_complaints,
            "resolved_complaints": resolved_complaints,
        }
    )





# ==================================================
# USER COMPLAINT BOX
# ==================================================

def user_complaint(request):

    # Check student login
    if "u_id" not in request.session:
        return redirect("login_fun")

    # Get logged-in student
    user = get_object_or_404(
        User,
        username=request.session["u_id"]
    )

    # Submit complaint
    if request.method == "POST":

        description = request.POST.get(
            "description", ""
        ).strip()

        if not description:

            messages.error(
                request,
                "Please enter your complaint description."
            )

        else:

            Complaint.objects.create(
                user=user,
                description=description,
                status="Pending"
            )

            messages.success(
                request,
                "Your complaint has been submitted successfully!"
            )

            return redirect("user_complaint")

    # Get complaints submitted by this student
    complaints = Complaint.objects.filter(
        user=user
    ).order_by("-created_at")

    return render(
        request,
        "user_complaint.html",
        {
            "user": user,
            "complaints": complaints,
        }
    )


# ==================================================
# ADMIN MANAGE COMPLAINTS
# ==================================================


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone

from .models import Complaint


# ==================================================
# ADMIN MANAGE COMPLAINTS
# ==================================================

def admin_complaints(request):

    # Check admin login
    if "a_id" not in request.session:
        return redirect("admin_login")

    # ------------------------------------------
    # HANDLE ADMIN REPLY
    # ------------------------------------------

    if request.method == "POST":

        complaint_id = request.POST.get("complaint_id")

        admin_reply = request.POST.get(
            "admin_reply", ""
        ).strip()

        status = request.POST.get("status", "Replied")

        # Allowed status values
        allowed_statuses = [
            "Pending",
            "In-Progress",
            "Replied",
            "Resolved"
        ]

        if not complaint_id:

            messages.error(
                request,
                "Invalid complaint ID."
            )

            return redirect("admin_complaints")

        complaint = get_object_or_404(
            Complaint,
            id=complaint_id
        )

        if not admin_reply:

            messages.error(
                request,
                "Please enter your reply."
            )

        elif status not in allowed_statuses:

            messages.error(
                request,
                "Invalid complaint status."
            )

        else:

            # Save admin reply
            complaint.admin_reply = admin_reply

            # Update status
            complaint.status = status

            # Save reply date
            complaint.replied_at = timezone.now()

            complaint.save(
                update_fields=[
                    "admin_reply",
                    "status",
                    "replied_at"
                ]
            )

            messages.success(
                request,
                "Complaint reply sent successfully!"
            )

        return redirect("admin_complaints")

    # ------------------------------------------
    # FETCH ALL COMPLAINTS
    # ------------------------------------------

    complaints = Complaint.objects.select_related(
        "user"
    ).order_by("-created_at")

    # ------------------------------------------
    # COMPLAINT STATISTICS
    # ------------------------------------------

    total_complaints = complaints.count()

    pending_complaints = complaints.filter(
        status="Pending"
    ).count()

    in_progress_complaints = complaints.filter(
        status="In-Progress"
    ).count()

    resolved_complaints = complaints.filter(
        status="Resolved"
    ).count()

    # ------------------------------------------
    # SEND DATA TO HTML
    # ------------------------------------------

    context = {
        "complaints": complaints,

        "total_complaints": total_complaints,

        "pending_complaints": pending_complaints,

        "in_progress_complaints": in_progress_complaints,

        "resolved_complaints": resolved_complaints,
    }

    return render(
        request,
        "admin_complaints.html",
        context
    )



from django.utils import timezone
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from .models import Payment, MeetingLink


def admin_send_meet_link(request):

    # =========================================
    # CHECK ADMIN LOGIN
    # =========================================

    if "a_id" not in request.session:
        return redirect("admin_login")


    # =========================================
    # HANDLE POST REQUEST
    # =========================================

    if request.method == "POST":

        payment_id = request.POST.get("payment_id")

        meet_url = request.POST.get(
            "meet_url", ""
        ).strip()


        # =========================================
        # GET SUCCESSFUL PAYMENT
        # =========================================

        payment = get_object_or_404(
            Payment.objects.select_related(
                "user", "course"
            ),
            id=payment_id,
            status__iexact="success"
        )


        # =========================================
        # VALIDATE GOOGLE MEET LINK
        # =========================================

        if not meet_url:

            messages.error(
                request,
                "Please enter a Google Meet link."
            )

            return redirect("admin_send_meet_link")


        # =========================================
        # CREATE OR UPDATE MEETING LINK
        # =========================================

        meeting, created = MeetingLink.objects.update_or_create(

            payment=payment,

            defaults={
                "meet_url": meet_url,
                "sent_at": timezone.now()
            }

        )


        # =========================================
        # SUCCESS MESSAGE
        # =========================================

        if created:

            messages.success(
                request,
                "Google Meet link saved successfully."
            )

        else:

            messages.success(
                request,
                "Google Meet link updated successfully."
            )


        return redirect("admin_send_meet_link")


    # =========================================
    # DISPLAY SUCCESSFUL PAYMENTS
    # =========================================

    payments = Payment.objects.filter(

        status__iexact="success"

    ).select_related(

        "user", "course"

    ).order_by(

        "-created_at"

    )


    # =========================================
    # RENDER HTML PAGE
    # =========================================

    return render(

        request,

        "admin_send_meet_link.html",

        {
            "payments": payments
        }

    )

def profile_fun(request):
    return(request ,"profile.html")



# ==========================================
# STUDENT PROFILE
# ==========================================

from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404

from .models import (
    User,
    Registration,
    Course,
    Attendance,
    Payment,
    Schedule,
    Contact,
    Certificate,
    CertificateApplication,
    Complaint,
    MeetingLink
)


def profile_view(request):

    # ==========================================
    # CHECK STUDENT LOGIN
    # ==========================================

    if "u_id" not in request.session:
        return redirect("login_fun")

    # ==========================================
    # GET LOGGED-IN STUDENT
    # ==========================================

    user = get_object_or_404(
        User,
        username=request.session["u_id"]
    )

    # ==========================================
    # COURSE REGISTRATIONS
    # ==========================================

    registrations = Registration.objects.filter(
        email__iexact=user.email
    ).select_related(
        "course",
        "batch"
    ).order_by(
        "-created_at"
    )

    latest_registration = registrations.first()

    registration_count = registrations.count()

    # ==========================================
    # REGISTERED COURSES
    # ==========================================

    courses = Course.objects.filter(
        id__in=registrations.values_list(
            "course_id",
            flat=True
        )
    ).distinct()

    total_courses = courses.count()

    # ==========================================
    # ATTENDANCE
    # ==========================================

    attendance_records = Attendance.objects.filter(
        student__in=registrations
    ).select_related(
        "student",
        "student__course",
        "course"
    ).order_by(
        "-date"
    )

    # ==========================================
    # PAYMENTS
    # ==========================================

    payments = Payment.objects.filter(
        user=user
    ).select_related(
        "course"
    ).order_by(
        "-created_at"
    )

    paid_payments = payments.filter(
        status__iexact="success"
    )

    # ==========================================
    # PAID COURSE IDS
    # ==========================================

    paid_course_ids = list(
        paid_payments.filter(
            course__isnull=False
        ).values_list(
            "course_id",
            flat=True
        ).distinct()
    )

    # ==========================================
    # PAID COURSE NAMES
    # ==========================================

    paid_course_names = list(
        paid_payments.filter(
            course__isnull=False
        ).values_list(
            "course__course_name",
            flat=True
        ).distinct()
    )

    # ==========================================
    # CLASS SCHEDULES
    # ==========================================

    schedules = Schedule.objects.filter(
        user=user,
        course__in=paid_course_names
    ).order_by(
        "date"
    )

    # ==========================================
    # TOTAL AMOUNT PAID
    # ==========================================

    total_paid = sum(
        (
            payment.amount or Decimal("0.00")
            for payment in paid_payments
        ),
        Decimal("0.00")
    )

    total_payments = paid_payments.count()

    # ==========================================
    # CONTACT MESSAGES
    # ==========================================

    contact_messages = Contact.objects.filter(
        email__iexact=user.email
    ).order_by(
        "-id"
    )

    # ==========================================
    # ISSUED CERTIFICATES
    # ==========================================

    certificates = Certificate.objects.filter(
        user=user
    ).select_related(
        "course",
        "trainer"
    ).order_by(
        "-issue_date"
    )

    total_certificates = certificates.count()

    # ==========================================
    # CERTIFICATE APPLICATIONS
    # ==========================================

    applications = CertificateApplication.objects.filter(
        email__iexact=user.email
    ).select_related(
        "course"
    ).order_by(
        "-applied_at"
    )

    # ==========================================
    # STUDENT COMPLAINTS
    # ==========================================

    complaints = Complaint.objects.filter(
        user=user
    ).order_by(
        "-created_at"
    )

    # ==========================================
    # GOOGLE MEET LINKS
    # ==========================================

    meeting_links = MeetingLink.objects.filter(
        payment__user=user,
        payment__status__iexact="success",
        sent_at__isnull=False
    ).select_related(
        "payment",
        "payment__course"
    ).order_by(
        "-sent_at"
    )

    # ==========================================
    # DASHBOARD CONTEXT
    # ==========================================

    context = {

        "user": user,

        # Registrations
        "registrations": registrations,
        "latest_registration": latest_registration,
        "registration_count": registration_count,
        "total_registrations": registration_count,

        # Courses
        "courses": courses,
        "total_courses": total_courses,

        # Attendance
        "attendance_records": attendance_records,

        # Payments
        "payments": payments,
        "paid_payments": paid_payments,
        "paid_course_ids": paid_course_ids,
        "paid_course_names": paid_course_names,
        "total_paid": total_paid,
        "total_payments": total_payments,

        # Schedules
        "schedules": schedules,

        # Contact Messages
        "contact_messages": contact_messages,

        # Certificates
        "certificates": certificates,
        "applications": applications,
        "total_certificates": total_certificates,

        # Complaints
        "complaints": complaints,

        # Google Meet
        "meeting_links": meeting_links,

    }

    return render(
        request,
        "profile.html",
        context
    )
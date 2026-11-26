from django.db import models

# Create your models here.

class User(models.Model):

    full_name = models.CharField(max_length=100)
    username = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()

    reset_token = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

class Login(models.Model):
    username = models.CharField(max_length=100)
    password = models.CharField(max_length=120)
    status = models.IntegerField()

def __str__(self):
    return str(self.username)



from django.db import models

class Course(models.Model):

    course_name = models.CharField(max_length=100)
    description = models.TextField()
    duration = models.CharField(max_length=100)
    fee = models.DecimalField(max_digits=10, decimal_places=2)
    total_classes = models.PositiveIntegerField(default=20)
    image = models.ImageField(upload_to='courses/', null=True, blank=True)

    def __str__(self):
        return self.course_name

from django.db import models
from django.utils import timezone




class Registration(models.Model):

    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("Accepted", "Accepted"),
        ("Rejected", "Rejected"),
    ]

    # Student details
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)

    dob = models.DateField(null=True, blank=True)

    language = models.CharField(max_length=50)

    # Selected course
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )

    # Selected batch
    batch = models.ForeignKey(
    'DanceBatch',
    on_delete=models.SET_NULL,
    null=True,
    blank=True,
    related_name='registrations'
   )

    message = models.TextField(blank=True, null=True)

    # Admin approval status
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    # Lesson progress
    total_lessons = models.PositiveIntegerField(default=10)
    completed_lessons = models.PositiveIntegerField(default=0)

    # Course completion
    course_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    # Registration date
    created_at = models.DateTimeField(auto_now_add=True)

    # Progress percentage
    @property
    def progress_percentage(self):

        if self.total_lessons <= 0:
            return 0

        completed = min(
            self.completed_lessons,
            self.total_lessons
        )

        return int(completed * 100 / self.total_lessons)

    # Update progress
    def update_progress(self, completed_lessons):

        completed_lessons = max(
            0,
            min(completed_lessons, self.total_lessons)
        )

        self.completed_lessons = completed_lessons

        if (
            self.total_lessons > 0
            and completed_lessons >= self.total_lessons
        ):

            self.course_completed = True

            if not self.completed_at:
                self.completed_at = timezone.now()

        else:

            self.course_completed = False
            self.completed_at = None

        self.save(
            update_fields=[
                "completed_lessons",
                "course_completed",
                "completed_at",
            ]
        )

    # Mark course completed
    def mark_completed(self):

        self.completed_lessons = self.total_lessons
        self.course_completed = True

        if not self.completed_at:
            self.completed_at = timezone.now()

        self.save(
            update_fields=[
                "completed_lessons",
                "course_completed",
                "completed_at",
            ]
        )

    def __str__(self):
        return f"{self.full_name} - {self.course.course_name}"

class DanceBatch(models.Model):

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="batches"
    )

    batch_name = models.CharField(max_length=100)
    batch_day = models.CharField(max_length=100)
    class_time = models.CharField(max_length=100)

    total_seats = models.PositiveIntegerField(default=20)

    def __str__(self):
        return f"{self.course.course_name} - {self.batch_name}"

    @property
    def booked_seats(self):
        return self.registrations.count()

    @property
    def available_seats(self):
        return max(0, self.total_seats - self.booked_seats)
class Schedule(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='schedules'
    )

    course = models.CharField(max_length=100)

    trainer = models.CharField(max_length=100)

    day = models.CharField(max_length=20, null=True, blank=True)

    date = models.DateField(null=True, blank=True)

    trainer = models.CharField(max_length=150)

 


    meet_link = models.URLField(
        blank=True,
        null=True
    )

    image = models.ImageField(
        upload_to='schedule_images/',
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.course} - {self.day}"

class Payment(models.Model):

    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("success", "Success"),
        ("failed", "Failed"),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    stripe_session_id = models.CharField(
        max_length=255,
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.course.course_name}"

    
    
    

class Review(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    
    rating = models.IntegerField()
    comment = models.TextField()


from django.utils import timezone

class Certificate(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )

    trainer = models.ForeignKey(
        "Trainer",
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    grade = models.CharField(
        max_length=10,
        null=True,
        blank=True
    )

    certificate_name = models.CharField(
        max_length=200,
        default="Dance Course Completion Certificate"
    )

    certificate_number = models.CharField(
        max_length=100,
        unique=True
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    issue_date = models.DateField(
        default=timezone.now
    )

    # =================================================
    # CERTIFICATE FILE
    # =================================================

    file = models.FileField(
        upload_to="certificates/",
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.certificate_name
class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    contact_no = models.CharField(max_length=20)
    message = models.TextField()

    reply_message = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Trainer(models.Model):

    name = models.CharField(max_length=150)
    specialization = models.CharField(max_length=100)
    experience = models.PositiveIntegerField(
        default=0
    )
    image = models.ImageField(
        upload_to="instructors/",
        blank=True,
        null=True
    )



    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.name
 
class CertificateApplication(models.Model):

    STATUS_CHOICES = (
        ("Pending", "Pending"),
        ("Completed", "Completed"),
    )

    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.full_name

  
class Attendance(models.Model):
    student = models.ForeignKey(
        Registration,
        on_delete=models.CASCADE,
        related_name="attendance_records"
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="attendance_records"
    )

    date = models.DateField()

    status = models.CharField(
        max_length=10,
        choices=[
            ("Present", "Present"),
            ("Absent", "Absent"),
        ],
        default="Present"
    )


class Complaint(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="complaints"
    )

    description = models.TextField()

    admin_reply = models.TextField(
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        default="Pending"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    replied_at = models.DateTimeField(
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.user.full_name} - Complaint"


from django.db import models

class MeetingLink(models.Model):
    payment = models.OneToOneField(
        Payment,
        on_delete=models.CASCADE,
        related_name="meeting_link"
    )

    meet_url = models.URLField()

    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Meet Link - {self.payment.user.full_name}"
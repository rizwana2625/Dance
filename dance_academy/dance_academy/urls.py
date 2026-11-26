"""
URL configuration for dance_academy project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from user_app import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home),
    path('', views.profile, name='index'),
    path('home1/' , views.home1 ,name="home1"),
    path('userreg', views.user_show),
    path("user/", views.user_registration, name="user_registration"),
    path('login/' , views.login_fun , name='login_fun'),
    path('logg' , views.login_show),
    path('logout/', views.logout_fun, name='logout_fun'),
    path('about' , views.about_fun),
    path("classes/", views.course_fun, name="course"),
    path("review/",views.show_review,name="show_review"),
    path("add-review/",views.add_review,name="add_review"),
    path('admin-dashboard/', views.admin_dash, name='admin_dashboard'),
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-logout/', views.admin_logout, name='admin_logout'),
    path('admin-users/', views.admin_user, name='admin_users'),
    path('registration/', views.registration, name='registration_classes'),
    path('admin_join/',views.admin_join,name='admin_join'),

    path(
        'registration-details/<int:registration_id>/',
        views.registration_detail,
        name='registration_detail'
    ),
    path ('profile1' ,views.profile_fun , name='profile'),
    path("schedule-classes/",views.schedule_classes,name="schedule_classes"),
    path("schedule/",views.schedule_fun,name="schedule"),
    path("add-schedule/",views.add_schedule,name="add_schedule"),
    path("courses/", views.course_list, name="course_list"),
    path("course-details/<int:id>/",views.course_details,name="course_details"),
    path("add-course/", views.add_course, name="add_course"),
    path("edit-course/<int:id>/", views.edit_course, name="edit_course"),
    path("delete-course/<int:id>/", views.delete_course, name="delete_course"),
    path("classes/", views.classes_fun, name="classes"),
    path("profile/",views.profile_view,name="profile"),

    path('forgot/', views.forgot_password, name='forgot_password'),
    path('reset-password/<str:token>/', views.reset_password, name='reset_password'),

    path("contact-submit/",views.contact,name="contact_admin"),
    path("admin-messages/",views.admin_messages,name="admin_messages"),
    path("reply-message/<int:id>/",views.reply_message,name="reply_message"),
    path("instructors/",views.instructor_list,name="instructor_list"),
    path("instructors/add/",views.add_instructor,name="add_instructor"),
    path("instructors/details/<int:id>/",views.instructor_detail,name="instructor_detail"),
    
    path("add-batch/", views.add_batch, name="add_batch"),

    
    path(
        'edit_instructor/<int:id>/',
        views.edit_instructor,
        name='edit_instructor'
    ),

    path(
        'delete_instructor/<int:id>/',
        views.delete_instructor,
        name='delete_instructor'
    ),

    path(
            "certificates/",
            views.certificate_list,
            name="certificate_list"
        ),

  path(
    "certificates/add/<int:application_id>/",
    views.add_certificate,
    name="add_certificate"
),

    path(
        "certificates/detail/<int:certificate_id>/",
        views.certificate_detail,
        name="certificate_detail"
    ),
    path(
        'my-certificate/<int:certificate_id>/',
        views.my_certificate_detail,
        name='my_certificate_detail'
    ),

    path(
        "download-certificate/<int:certificate_id>/",
        views.download_certificate,
        name="download_certificate"
    ),
    path(
    "mark-course-completed/<int:id>/",
    views.mark_course_completed,
    name="mark_course_completed"
    ),

    path(
    "registration-status/<int:id>/<str:status>/",
    views.update_registration_status,
    name="update_registration_status"
    ),

    
    path(
        "apply_certificate/",
        views.apply_certificate,
        name="apply_certificate"
    ),

    path(
        "my_certificate_applications/",
        views.my_certificate_applications,
        name="my_certificate_applications"
    ),

    path(
        "certificate_applications/",
        views.certificate_applications,
        name="certificate_applications"
    ),


    path(
        'update_certificate_application/<int:application_id>/<str:status>/',
        views.update_certificate_application,
        name='update_certificate_application'
    ),


    path(
    "update_course_progress/<int:registration_id>/",
    views.update_course_progress,
    name="update_course_progress"
    ),

    path(
    "admin-attendance/",
    views.admin_attendance,
    name="admin_attendance"
    ),
    path("payment/<int:course_id>/",views.payment,name="payment"),
    path("create-checkout-session/<int:course_id>/",views.create_checkout_session,name="create_checkout_session"),
    path("payment-success/<int:course_id>/",views.payment_success,name="payment_success"),
    path("payment-cancel/<int:course_id>/",views.payment_cancel,name="payment_cancel"),
    path("admin_payment",views.admin_pay ,name='admin_payment'),


    
    path(
    "complaint_list/",
    views.complaint_list,
    name="complaint_list"
    ),
    path(
        "user-complaint/",
        views.user_complaint,
        name="user_complaint"
    ),

    # Admin Complaints
    path(
        "admin-complaints/",
        views.admin_complaints,
        name="admin_complaints"
    ),
    path(
        "admin-send-meet-link/",
        views.admin_send_meet_link,
        name="admin_send_meet_link"
    ),


]


 


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT)


   
    





    


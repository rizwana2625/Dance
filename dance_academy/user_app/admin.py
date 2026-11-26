from django.contrib import admin
from .models import User,Login,Registration,Schedule ,Course  ,Payment,Certificate ,Contact,Review ,Trainer ,CertificateApplication,Complaint,MeetingLink ,DanceBatch

admin.site.register(User)
admin.site.register(Login)
admin.site.register(Registration)


admin.site.register(Course)
admin.site.register(Schedule)
admin.site.register(CertificateApplication)
admin.site.register(Payment)
admin.site.register(Certificate)
admin.site.register(Contact)
admin.site.register(Review)
admin.site.register(Trainer)
admin.site.register(Complaint)
admin.site.register(MeetingLink)

admin.site.register(DanceBatch)

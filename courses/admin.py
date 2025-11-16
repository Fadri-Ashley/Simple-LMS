from django.contrib import admin
from .models import Course, CourseContent, CourseMember, Completion, Comment

admin.site.register(Course)
admin.site.register(CourseContent)
admin.site.register(CourseMember)
admin.site.register(Completion)
admin.site.register(Comment)

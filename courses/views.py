from django.shortcuts import render, get_object_or_404
from .models import Course

def course_list(request):
    courses = Course.objects.all()
    return render(request, 'courses/course_list.html', {'courses': courses})

def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    contents = course.coursecontent_set.all().order_by('order')
    return render(request, 'courses/course_detail.html', {'course': course, 'contents': contents})

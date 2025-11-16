from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Course, CourseContent, CourseMember, Completion, Comment
from django.db.models import Count, Q
from django.contrib.admin.views.decorators import staff_member_required

@login_required
def dashboard(request):
    member_courses = CourseMember.objects.filter(user=request.user)

    progress_list = []

    for m in member_courses:
        total = CourseContent.objects.filter(course=m.course).count()
        completed = Completion.objects.filter(member=m, is_completed=True).count()

        progress = (completed / total * 100) if total > 0 else 0

        progress_list.append({
            'course': m.course,
            'completed': completed,
            'total': total,
            'progress': int(progress)
        })

    return render(request, 'courses/dashboard.html', {
        'progress_list': progress_list
    })

def course_list(request):
    courses = Course.objects.all()
    return render(request, 'courses/course_list.html', {'courses': courses})


def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    contents = course.coursecontent_set.all().order_by('order')

    is_member = False
    if request.user.is_authenticated:
        is_member = CourseMember.objects.filter(user=request.user, course=course).exists()

    return render(request, 'courses/course_detail.html', {
        'course': course,
        'contents': contents,
        'is_member': is_member
    })


@login_required
def enroll_course(request, pk):
    course = get_object_or_404(Course, pk=pk)
    
    CourseMember.objects.get_or_create(
        user=request.user,
        course=course
    )

    return redirect('course_detail', pk=pk)


@login_required
def profile(request):
    member_courses = CourseMember.objects.filter(user=request.user)
    return render(request, 'courses/profile.html', {
        'user': request.user,
        'member_courses': member_courses,
    })


@login_required
def content_detail(request, course_id, content_id):
    course = get_object_or_404(Course, pk=course_id)
    content = get_object_or_404(CourseContent, pk=content_id)

    # Check membership
    member = CourseMember.objects.filter(user=request.user, course=course).first()
    is_member = member is not None

    # Create progress row if not exists
    completion, created = Completion.objects.get_or_create(
        member=member,
        content=content
    ) if is_member else (None, None)

    # Handle complete content
    if request.method == "POST":
        if 'complete' in request.POST and is_member:
            completion.is_completed = True
            completion.completed_at = timezone.now()
            completion.save()

        if 'add_comment' in request.POST and is_member:
            text = request.POST.get('comment')
            if text.strip():
                Comment.objects.create(
                    content=content,
                    user=request.user,
                    comment=text
                )

        return redirect('content_detail', course_id=course_id, content_id=content_id)

    comments = content.comment_set.all().order_by('-created_at')

    return render(request, 'courses/content_detail.html', {
        'course': course,
        'content': content,
        'comments': comments,
        'is_member': is_member,
        'completion': completion,
    })

def search_course(request):
    query = request.GET.get('q', '')

    courses = Course.objects.filter(title__icontains=query)

    return render(request, 'courses/search.html', {
        'query': query,
        'courses': courses,
    })

@staff_member_required
def instructor_panel(request):
    courses = Course.objects.all()
    return render(request, 'courses/instructor_panel.html', {
        'courses': courses
    })

@staff_member_required
def add_course(request):
    if request.method == "POST":
        title = request.POST.get("title")
        desc = request.POST.get("description")

        if title.strip():
            Course.objects.create(title=title, description=desc)

        return redirect('instructor_panel')

    return render(request, 'courses/add_course.html')


@staff_member_required
def add_content(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        order = request.POST.get('order', 0)

        CourseContent.objects.create(
            course=course,
            title=title,
            content=content,
            order=order
        )

        return redirect('instructor_panel')

    return render(request, 'courses/add_content.html', {
        'course': course
    })

@login_required
def course_certificate(request, pk):
    course = get_object_or_404(Course, pk=pk)

    member = CourseMember.objects.filter(user=request.user, course=course).first()
    total = CourseContent.objects.filter(course=course).count()
    completed = Completion.objects.filter(member=member, is_completed=True).count()

    if completed < total or total == 0:
        return render(request, 'courses/certificate_not_ready.html', {
            'course': course
        })

    return render(request, 'courses/certificate.html', {
        'course': course,
        'user': request.user
    })

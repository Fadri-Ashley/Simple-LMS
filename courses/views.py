from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Course, CourseContent, CourseMember, Completion, Comment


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

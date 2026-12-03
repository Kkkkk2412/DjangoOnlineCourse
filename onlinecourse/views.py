
from django.shortcuts import render, get_object_or_404
from .models import Course


def course_details(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    return render(
        request,
        'onlinecourse/course_details_bootstrap.html',
        {'course': course}
    )

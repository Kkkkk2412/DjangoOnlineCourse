
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseNotAllowed
from django.contrib.auth.decorators import login_required

from .models import (
    Course,
    Question,
    Choice,
    Submission,
    Learner,
    Enrollment
)


def course_details(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    return render(
        request,
        'onlinecourse/course_details_bootstrap.html',
        {'course': course}
    )


@login_required
def submit(request, course_id):

    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    course = get_object_or_404(Course, id=course_id)

    learner = get_object_or_404(
        Learner,
        user=request.user
    )

    enrollment = get_object_or_404(
        Enrollment,
        learner=learner,
        course=course
    )

    questions = Question.objects.filter(
        lesson__course=course,
        is_exam=True
    )

    submission = Submission.objects.create(
        enrollment=enrollment
    )

    for question in questions:
        choice_id = request.POST.get(
            f'question_{question.id}'
        )

        if choice_id:
            choice = Choice.objects.filter(
                id=choice_id,
                question=question
            ).first()

            if choice:
                submission.choices.add(choice)

    return redirect(
        'show_exam_result',
        submission_id=submission.id
    )


@login_required
def show_exam_result(request, submission_id):

    submission = get_object_or_404(
        Submission,
        id=submission_id,
        enrollment__learner__user=request.user
    )

    questions = Question.objects.filter(
        lesson__course=submission.enrollment.course,
        is_exam=True
    )

    selected_choices = submission.choices.all()

    score = sum(
        choice.question.grade
        for choice in selected_choices
        if choice.is_correct
    )

    total_score = sum(
        question.grade for question in questions
    )

    results = []

    for question in questions:

        selected = selected_choices.filter(
            question=question
        ).first()

        correct = question.choices.filter(
            is_correct=True
        ).first()

        results.append({
            'question': question,
            'selected': selected,
            'correct': correct,
            'is_correct': (
                selected is not None
                and selected.is_correct
            )
        })

    return render(
        request,
        'onlinecourse/exam_result.html',
        {
            'submission': submission,
            'results': results,
            'score': score,
            'total_score': total_score
        }
    )
@login_required
def take_exam(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    questions = Question.objects.filter(
        lesson__course=course,
        is_exam=True
    ).prefetch_related('choices')

    return render(
        request,
        'onlinecourse/exam.html',
        {
            'course': course,
            'questions': questions
        }
    )

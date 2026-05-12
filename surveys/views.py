import re
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseNotAllowed

from .models import Survey, Question, Response, Answer, Choice


def index_view(request):
    surveys = Survey.objects.filter(is_active=True)
    return render(request, 'surveys/index.html', {'surveys': surveys})


def survey_detail_view(request, pk):
    survey = get_object_or_404(
        Survey.objects.prefetch_related('questions__choices'),
        pk=pk,
        is_active=True,
    )
    return render(request, 'surveys/survey_detail.html', {'survey': survey})


def survey_submit_view(request, pk):
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])

    survey = get_object_or_404(
        Survey.objects.prefetch_related('questions__choices'),
        pk=pk,
        is_active=True,
    )

    errors = {}
    post = request.POST

    name  = post.get('respondent_name', '').strip()
    email = post.get('respondent_email', '').strip()

    if not name:
        errors['respondent_name'] = 'Пожалуйста, введите ваше имя.'
    if not email:
        errors['respondent_email'] = 'Пожалуйста, введите email.'
    elif not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
        errors['respondent_email'] = 'Введите корректный email-адрес.'

    question_errors = {}
    answers_data = {}

    for question in survey.questions.all():
        field_name = f'question_{question.pk}'

        if question.question_type == Question.TEXT:
            value = post.get(field_name, '').strip()
            answers_data[question.pk] = {'type': 'text', 'value': value}
            if question.is_required and not value:
                question_errors[question.pk] = 'Это поле обязательно для заполнения.'

        elif question.question_type == Question.RADIO:
            value = post.get(field_name, '').strip()
            answers_data[question.pk] = {'type': 'radio', 'value': value}
            if question.is_required and not value:
                question_errors[question.pk] = 'Пожалуйста, выберите один вариант.'

        elif question.question_type == Question.CHECKBOX:
            values = post.getlist(field_name)
            answers_data[question.pk] = {'type': 'checkbox', 'values': values}
            if question.is_required and not values:
                question_errors[question.pk] = 'Выберите хотя бы один вариант.'

    if errors or question_errors:
        preserved = {}
        for question in survey.questions.all():
            field = f'question_{question.pk}'
            if question.question_type == Question.CHECKBOX:
                preserved[str(question.pk)] = post.getlist(field)
            else:
                preserved[str(question.pk)] = post.get(field, '')

        return render(request, 'surveys/survey_detail.html', {
            'survey': survey,
            'errors': errors,
            'question_errors': {str(k): v for k, v in question_errors.items()},
            'preserved': preserved,
            'post_data': post,
        })

    ip = _get_client_ip(request)
    response = Response.objects.create(
        survey=survey,
        respondent_name=name,
        respondent_email=email,
        ip_address=ip,
    )

    for question in survey.questions.all():
        data = answers_data[question.pk]
        answer = Answer.objects.create(response=response, question=question)

        if data['type'] == 'text':
            answer.text_value = data['value']
            answer.save()

        elif data['type'] == 'radio':
            try:
                choice = Choice.objects.get(pk=int(data['value']), question=question)
                answer.choices.add(choice)
            except (Choice.DoesNotExist, ValueError):
                pass

        elif data['type'] == 'checkbox':
            choice_ids = []
            for v in data['values']:
                try:
                    choice_ids.append(int(v))
                except ValueError:
                    pass
            choices = Choice.objects.filter(pk__in=choice_ids, question=question)
            answer.choices.set(choices)

    return redirect('surveys:thank_you', response_pk=response.pk)


def thank_you_view(request, response_pk):
    response = get_object_or_404(Response, pk=response_pk)
    return render(request, 'surveys/thank_you.html', {'response': response})


def _get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')

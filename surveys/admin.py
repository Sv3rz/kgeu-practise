from django.contrib import admin
from django.utils.html import format_html
from .models import Survey, Question, Choice, Response, Answer


class ChoiceInline(admin.TabularInline):
    model  = Choice
    extra  = 3
    fields = ['text', 'order']


class QuestionInline(admin.StackedInline):
    model            = Question
    extra            = 1
    fields           = ['text', 'question_type', 'order', 'is_required']
    show_change_link = True


@admin.register(Survey)
class SurveyAdmin(admin.ModelAdmin):
    list_display  = ['title', 'is_active', 'created_at', 'response_count']
    list_filter   = ['is_active']
    search_fields = ['title']
    inlines       = [QuestionInline]

    @admin.display(description='Ответов')
    def response_count(self, obj):
        return obj.responses.count()


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'survey', 'question_type', 'order', 'is_required']
    list_filter  = ['survey', 'question_type']
    inlines      = [ChoiceInline]


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ['text', 'question', 'order']
    list_filter  = ['question__survey']


class AnswerInline(admin.TabularInline):
    model           = Answer
    extra           = 0
    readonly_fields = ['question', 'text_value', 'selected_choices']
    can_delete      = False

    @admin.display(description='Выбранные варианты')
    def selected_choices(self, obj):
        return ', '.join(c.text for c in obj.choices.all()) or '—'


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):
    list_display    = ['respondent_name', 'respondent_email', 'survey', 'submitted_at', 'ip_address']
    list_filter     = ['survey', 'submitted_at']
    search_fields   = ['respondent_name', 'respondent_email']
    readonly_fields = ['survey', 'respondent_name', 'respondent_email', 'submitted_at', 'ip_address']
    inlines         = [AnswerInline]

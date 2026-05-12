from django.db import models


class Survey(models.Model):
    title       = models.CharField(max_length=255, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')
    is_active   = models.BooleanField(default=True, verbose_name='Активен')
    created_at  = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    updated_at  = models.DateTimeField(auto_now=True, verbose_name='Обновлён')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Опрос'
        verbose_name_plural = 'Опросы'

    def __str__(self):
        return self.title


class Question(models.Model):
    RADIO    = 'radio'
    CHECKBOX = 'checkbox'
    TEXT     = 'text'
    QUESTION_TYPES = [
        (RADIO,    'Один вариант (radio)'),
        (CHECKBOX, 'Несколько вариантов (checkbox)'),
        (TEXT,     'Текстовый ответ'),
    ]

    survey        = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='questions', verbose_name='Опрос')
    text          = models.CharField(max_length=1000, verbose_name='Текст вопроса')
    question_type = models.CharField(max_length=10, choices=QUESTION_TYPES, default=RADIO, verbose_name='Тип')
    order         = models.PositiveIntegerField(default=0, verbose_name='Порядок')
    is_required   = models.BooleanField(default=True, verbose_name='Обязательный')

    class Meta:
        ordering = ['order']
        verbose_name = 'Вопрос'
        verbose_name_plural = 'Вопросы'

    def __str__(self):
        return f'[{self.get_question_type_display()}] {self.text[:60]}'


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices', verbose_name='Вопрос')
    text     = models.CharField(max_length=500, verbose_name='Вариант ответа')
    order    = models.PositiveIntegerField(default=0, verbose_name='Порядок')

    class Meta:
        ordering = ['order']
        verbose_name = 'Вариант ответа'
        verbose_name_plural = 'Варианты ответа'

    def __str__(self):
        return self.text


class Response(models.Model):
    survey           = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='responses', verbose_name='Опрос')
    respondent_name  = models.CharField(max_length=255, verbose_name='Имя')
    respondent_email = models.EmailField(verbose_name='Email')
    submitted_at     = models.DateTimeField(auto_now_add=True, verbose_name='Дата отправки')
    ip_address       = models.GenericIPAddressField(null=True, blank=True, verbose_name='IP-адрес')

    class Meta:
        ordering = ['-submitted_at']
        verbose_name = 'Ответ'
        verbose_name_plural = 'Ответы'

    def __str__(self):
        return f'{self.respondent_name} — {self.survey.title} ({self.submitted_at:%Y-%m-%d})'


class Answer(models.Model):
    response   = models.ForeignKey(Response, on_delete=models.CASCADE, related_name='answers', verbose_name='Ответ')
    question   = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers', verbose_name='Вопрос')
    text_value = models.TextField(blank=True, verbose_name='Текст ответа')
    choices    = models.ManyToManyField(Choice, blank=True, verbose_name='Выбранные варианты')

    class Meta:
        verbose_name = 'Ответ на вопрос'
        verbose_name_plural = 'Ответы на вопросы'

    def __str__(self):
        return f'Ответ на «{self.question.text[:40]}»'

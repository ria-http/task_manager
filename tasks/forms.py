from django import forms

from .models import Task


class TaskForm(forms.ModelForm):
    """Форма создания и редактирования задачи.

    Поля owner и date_added пользователю не передаются: владелец назначается
    в представлении через request.user перед первым сохранением объекта,
    а дата создания проставляется автоматически.
    """

    class Meta:
        model = Task
        fields = ('title', 'description', 'due_date', 'priority', 'completed')
        widgets = {
            'title': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Что нужно сделать?',
                    'autocomplete': 'off',
                }
            ),
            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Подробности задачи...',
                }
            ),
            'due_date': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={
                    'class': 'form-control',
                    'type': 'datetime-local',
                },
            ),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'completed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'title': 'Название',
            'description': 'Описание',
            'due_date': 'Срок выполнения',
            'priority': 'Приоритет',
            'completed': 'Задача выполнена',
        }
        help_texts = {
            'description': 'Описание можно оставить пустым.',
            'due_date': 'Необязательно. Например: 01.09.2026 18:00.',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['due_date'].required = False
        # Форматы ввода срока: HTML-виджет datetime-local и ручной ввод.
        self.fields['due_date'].input_formats = [
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%d %H:%M',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%d',
        ]

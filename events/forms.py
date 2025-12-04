from django import forms
from .models import Event, EventCategory, Group

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'start_date', 'end_date', 'location', 'category', 'group', 'max_participants']
        widgets = {
            'start_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)  # Получаем пользователя
        super().__init__(*args, **kwargs)

        if user:
            # Ограничиваем выбор групп только теми, в которых пользователь состоит
            self.fields['group'].queryset = Group.objects.filter(members=user)
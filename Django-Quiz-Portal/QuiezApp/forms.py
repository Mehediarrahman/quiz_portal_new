from django import forms
from django.contrib.auth.forms import UserCreationForm,AuthenticationForm
from .models import *


class RegistrationForm(UserCreationForm):
    class Meta:
        model = UserModel
        fields = ['username','user_type', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for i_name,i in self.fields.items():
            i.widget.attrs['class'] = 'form-control'
    
class LoginForm(AuthenticationForm):
    class Meta:
        model = UserModel
        fields = ['username', 'password']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for i_name,i in self.fields.items():
            i.widget.attrs['class'] = 'form-control'


class QuizForm(forms.ModelForm):
    class Meta:
        model = QuizModel
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for i_name,i in self.fields.items():
            i.widget.attrs['class'] = 'form-control'

class QuestionForm(forms.ModelForm):
    class Meta:
        model = QuestionModel
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for i_name,i in self.fields.items():
            i.widget.attrs['class'] = 'form-control'

class OptionForm(forms.ModelForm):
    class Meta:
        model = OptionModel
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for i_name,i in self.fields.items():
            i.widget.attrs['class'] = 'form-control'


class ParticipantForm(forms.ModelForm):
    class Meta:
        model = ParticipantModel
        fields = '__all__'
        exclude = ['user']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for i_name,i in self.fields.items():
            i.widget.attrs['class'] = 'form-control'

class QuizAttemptForm(forms.Form):
    def __init__(self, *args, **kwargs):
        questions = kwargs.pop('questions', None)
        super().__init__(*args, **kwargs)
        if questions:
            for question in questions:
                choices = [(opt.id, opt.option) for opt in question.optionmodel_set.all()]
                self.fields[f'question_{question.id}'] = forms.ChoiceField(
                    choices=choices,
                    widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
                    label=question.question,
                    required=True
                )
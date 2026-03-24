from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError
from django.utils import timezone

from .models import User, Role, Task


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username","password1","password2")


class loginForm(forms.Form):
  username = forms.CharField(max_length=100)
  password = forms.CharField(widget=forms.PasswordInput)

  def clean(self):
      cleaned_data = super().clean()
      username = cleaned_data.get("username")
      password = cleaned_data.get("password")
      if not username or not password:
          return cleaned_data
      user = authenticate(username=username, password=password)
      if user is None:
          raise ValidationError("שם משתמש או סיסמה לא נכונים")
      self.user = user
      return cleaned_data



class PersonalAreaForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("role", "team")

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        team = cleaned_data.get("team")

        if not team:
            raise ValidationError("חובה לבחור צוות")

        if role == Role.ADMIN and team:
            exists_other_admin = User.objects.filter(
                team=team,
                role=Role.ADMIN
            ).exclude(pk=self.instance.pk).exists()

            if exists_other_admin:
                raise ValidationError("כבר יש מנהל לצוות הזה")


        return cleaned_data

        # שמירת המשתמש והגדרת המנהל לצוות
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
        role = self.cleaned_data.get("role")
        team = self.cleaned_data.get("team")
        if role == Role.ADMIN and team:
            team.admin = user
            team.save()
        return user

#task

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['name', 'description', 'finishDate']
        widgets = {
            'finishDate': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean_finishDate(self):
        finish_date = self.cleaned_data.get('finishDate')
        if finish_date and finish_date < timezone.now().date():
            raise forms.ValidationError("לא ניתן לבחור תאריך שכבר עבר!")
        return finish_date


class AddTaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['name', 'description', 'finishDate', 'worker']
        widgets = {
            'finishDate': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        self.fields['worker'].required = False
        if user and user.team:
            self.fields['worker'].queryset = User.objects.filter(team=user.team)

    def clean_finishDate(self):
        finish_date = self.cleaned_data.get('finishDate')
        if finish_date and finish_date < timezone.now().date():
            raise forms.ValidationError("לא ניתן לבחור תאריך שכבר עבר!")
        return finish_date





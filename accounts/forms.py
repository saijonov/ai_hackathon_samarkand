from django import forms
from django.contrib.auth import forms as auth_forms


class LoginForm(auth_forms.AuthenticationForm):
    username = forms.CharField(label='Login', max_length=50)
    password = forms.CharField(label='Parol', strip=False, widget=forms.PasswordInput)


class PasswordChangeForm(auth_forms.PasswordChangeForm):
    old_password = forms.CharField(label='Joriy parol', strip=False, widget=forms.PasswordInput)
    new_password1 = forms.CharField(label='Yangi parol', strip=False, widget=forms.PasswordInput)
    new_password2 = forms.CharField(label='Yangi parolni takrorlang', strip=False, widget=forms.PasswordInput)

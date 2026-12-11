from django.contrib import admin
from django.contrib.auth import forms as auth_forms

from .models import User


class UserCreationForm(auth_forms.UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'ism', 'rol', 'klinika', 'bolim', 'telefon')


class UserChangeForm(auth_forms.UserChangeForm):
    class Meta:
        model = User
        fields = ('username', 'ism', 'rol', 'klinika', 'bolim', 'telefon', 'is_active', 'is_superuser')


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    list_display = ('ism', 'username', 'rol', 'klinika', 'is_active')
    list_filter = ('rol', 'is_active')
    search_fields = ('username', 'ism', 'telefon')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ("Shaxsiy ma'lumotlar", {'fields': ('ism', 'telefon')}),
        ('Ruxsat', {'fields': ('rol', 'klinika', 'bolim', 'is_active', 'is_superuser')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'ism', 'rol', 'klinika', 'bolim', 'telefon', 'password1', 'password2'),
        }),
    )

    def get_form(self, request, obj=None, **kwargs):
        defaults = {}
        if obj is None:
            defaults['form'] = self.add_form
        defaults.update(kwargs)
        return super().get_form(request, obj, **defaults)

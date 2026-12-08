from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from core.forms import Styled
from core.i18n import get_lang


class LoginForm(Styled, AuthenticationForm):
    def __init__(self, request=None, *args, **kwargs):
        super().__init__(request, *args, **kwargs)
        self.apply(get_lang(request))
        self.fields["username"].label = self.T["f_username"]


class RegisterForm(Styled, UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "first_name")

    def __init__(self, *args, lang="ru", **kwargs):
        super().__init__(*args, **kwargs)
        self.apply(lang)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(self.T["err_email"])
        return email


class ProfileForm(Styled, forms.ModelForm):
    city = forms.CharField(required=False, max_length=80)

    class Meta:
        model = User
        fields = ("first_name", "email")

    def __init__(self, *args, lang="ru", **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        self.fields["city"].initial = self.instance.profile.city
        self.apply(lang)
        self.fields["city"].label = self.T["f_city_profile"]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(self.T["err_email"])
        return email

    def save(self, commit=True):
        user = super().save(commit)
        user.profile.city = self.cleaned_data.get("city", "")
        user.profile.save()
        return user

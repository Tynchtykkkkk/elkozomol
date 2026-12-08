from django import forms

from core.constants import CATEGORIES, CITIES, LAT_RANGE, LNG_RANGE, STATUSES
from core.forms import Styled

from .models import Report, validate_image_size


class ReportForm(Styled, forms.ModelForm):
    class Meta:
        model = Report
        fields = ["title", "description", "category", "city", "district", "address", "lat", "lng", "photo"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
            "lat": forms.NumberInput(attrs={"step": "any", "readonly": "readonly"}),
            "lng": forms.NumberInput(attrs={"step": "any", "readonly": "readonly"}),
            "city": forms.TextInput(attrs={"list": "city-list", "autocomplete": "off"}),
            "photo": forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}),
        }

    def __init__(self, *args, lang="ru", **kwargs):
        super().__init__(*args, **kwargs)
        self.apply(lang)
        self.fields["category"].choices = [(c, self.T["cat_" + c]) for c in CATEGORIES]
        self.fields["photo"].required = False
        self.cities = list(CITIES)

    def clean_title(self):
        v = self.cleaned_data["title"].strip()
        if len(v) < 5:
            raise forms.ValidationError(self.T["err_short_title"])
        return v

    def clean_description(self):
        v = self.cleaned_data["description"].strip()
        if len(v) < 20:
            raise forms.ValidationError(self.T["err_short_desc"])
        return v

    def clean(self):
        data = super().clean()
        lat, lng = data.get("lat"), data.get("lng")
        if lat is not None and lng is not None:
            if not (LAT_RANGE[0] <= lat <= LAT_RANGE[1] and LNG_RANGE[0] <= lng <= LNG_RANGE[1]):
                self.add_error("lat", self.T["err_coords"])
        return data


class ReportAdminForm(ReportForm):
    class Meta(ReportForm.Meta):
        fields = ["title", "description", "category", "city", "district", "address", "lat", "lng",
                  "urgency", "photo", "after_photo"]
        widgets = {**ReportForm.Meta.widgets,
                   "lat": forms.NumberInput(attrs={"step": "any"}), "lng": forms.NumberInput(attrs={"step": "any"}),
                   "after_photo": forms.ClearableFileInput(attrs={"accept": "image/jpeg,image/png,image/webp"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["urgency"].choices = [(i, self.T["urg_%d" % i]) for i in (1, 2, 3)]


class StatusForm(Styled, forms.Form):
    status = forms.ChoiceField(choices=[(s, s) for s in STATUSES])
    comment = forms.CharField(required=False, max_length=300)
    after_photo = forms.ImageField(required=False)

    def __init__(self, *args, lang="ru", **kwargs):
        super().__init__(*args, **kwargs)
        self.apply(lang)
        self.fields["status"].choices = [(s, self.T["status_" + s]) for s in STATUSES]

    def clean_after_photo(self):
        f = self.cleaned_data.get("after_photo")
        if f:
            try:
                validate_image_size(f)
            except forms.ValidationError:
                raise forms.ValidationError(self.T["err_image"])
        return f

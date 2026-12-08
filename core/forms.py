from django import forms

from .i18n import build


class Styled:
    # Добавляет Bootstrap-подобные классы и переводит подписи полей
    def apply(self, lang):
        self.T = build(lang)
        for name, field in self.fields.items():
            widget = field.widget
            if not isinstance(widget, (forms.CheckboxInput, forms.ClearableFileInput)):
                cls = "form-select" if isinstance(widget, forms.Select) else "form-control"
                widget.attrs["class"] = (widget.attrs.get("class", "") + " " + cls).strip()
            if ("f_" + name) in self.T:
                field.label = self.T["f_" + name]

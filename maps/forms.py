from django import forms


class MapImportForm(forms.Form):
    json_file = forms.FileField(label="JSON-файл с картой")
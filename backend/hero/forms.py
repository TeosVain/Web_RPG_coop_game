from django import forms
from .models import Race
from config.constants import ABILITY_SCORES


class RaceAdminForm(forms.ModelForm):
    class Meta:
        model = Race
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if not self.instance.pk:
            self.fields['ability_bonuses'].initial = {
                key: 0 for key in ABILITY_SCORES
            }
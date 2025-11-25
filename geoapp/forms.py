from django import forms

CONTINENT_CHOICES = [
    ('africa', 'Africa'),
    ('americas', 'Americas'),
    ('asia', 'Asia'),
    ('europe', 'Europe'),
    ('oceania', 'Oceania'),
]

class ContinentForm(forms.Form):
    continent = forms.ChoiceField(
        choices=CONTINENT_CHOICES,
        label='Select a continent'
    )

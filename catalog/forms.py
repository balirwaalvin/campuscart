"""Forms for creating listings and filtering the catalogue."""

from django import forms

from .images import prepare_photo
from .models import MIN_PRICE, Category, Listing

MAX_PHOTO_BYTES = 8 * 1024 * 1024


class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ["title", "category", "condition", "price", "quantity", "description", "photo"]
        widgets = {"description": forms.Textarea(attrs={"rows": 5})}
        help_texts = {
            "price": f"Whole shillings, at least {MIN_PRICE:,}.",
            "quantity": "How many you have to sell. Set it to 0 when you run out.",
            "photo": "A clear photo of the actual item (JPG, PNG or WebP, up to 8 MB). "
                     "We shrink it and remove hidden data such as the location it was taken.",
        }

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")
        if not photo or not hasattr(photo, "content_type"):
            return photo  # No new upload: keep the current photo (or none).
        if photo.size > MAX_PHOTO_BYTES:
            raise forms.ValidationError("The photo is too large. Use one under 8 MB.")
        try:
            return prepare_photo(photo)
        except (OSError, ValueError):
            raise forms.ValidationError("We couldn't read that photo. Try a JPG or PNG.")


class ListingFilterForm(forms.Form):
    SORTS = [
        ("new", "Newest first"),
        ("price_asc", "Price: low to high"),
        ("price_desc", "Price: high to low"),
    ]

    q = forms.CharField(required=False, label="Search", widget=forms.TextInput(attrs={"placeholder": "Search listings"}))
    category = forms.ModelChoiceField(queryset=Category.objects.all(), required=False, empty_label="All categories",
                                      to_field_name="slug")
    condition = forms.ChoiceField(required=False, choices=[("", "Any condition")] + list(Listing.Condition.choices))
    min_price = forms.IntegerField(required=False, min_value=0, label="Min price")
    max_price = forms.IntegerField(required=False, min_value=0, label="Max price")
    sort = forms.ChoiceField(required=False, choices=SORTS)

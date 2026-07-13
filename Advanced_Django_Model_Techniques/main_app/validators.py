from django.core.exceptions import ValidationError


def validate_space_and_letters_only(value):
    if not all(c.isalpha() or c.isspace() for c in value):
        raise ValidationError("Name can only contain letters and spaces")

def validate_bulgarian_phone_number(value):
    if not value.startswith("+359") and all(c.isdigit() for c in value[5:]):
        raise ValidationError("Phone number must start with '+359' followed by 9 digits")
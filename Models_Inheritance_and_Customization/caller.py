import os
import django
from datetime import date
from django.core.exceptions import ValidationError

# Set up Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "orm_skeleton.settings")
django.setup()

# Import your models here
from main_app.models import Hotel, Room, SpecialReservation

# Create queries within functions

import os
from datetime import timedelta, date

import django
from django.db.models import QuerySet, Avg

# Set up Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "orm_skeleton.settings")
django.setup()

# Import your models here
from main_app.models import Author, Song, Artist, Product, Review, DrivingLicense, Driver, Owner, Registration, Car


# Create queries within functions
def show_all_authors_with_their_books() -> str:
    author_info = []

    for author in Author.objects.filter(book__isnull=False):
        books = ','.join(author.book_set.values_list('title', flat=True))
        author_info.append(f"{author.name} has written - {books}!")

    return "\n".join(author_info)

def delete_all_authors_without_books() -> None:
    Author.objects.filter(book__isnull=True).delete()

def add_song_to_artist(artist_name: str, song_title: str) -> None:
    artist = Artist.objects.get(name=artist_name)
    song = Song.objects.get(title=song_title)
    artist.songs.add(song)

def get_songs_by_artist(artist_name: str) -> QuerySet[Song]:
    return Song.objects.filter(artists__name=artist_name).order_by("-id")

def remove_song_from_artist(artist_name: str, song_title: str) -> None:
    Artist.objects.get(name=artist_name).songs.remove(Song.objects.get(title=song_title))

def calculate_average_rating_for_product_by_name(product_name: str) -> float:
    product = Product.objects.get(name=product_name)
    return Review.objects.filter(product=product).aggregate(average_rating=Avg("rating"))["average_rating"]

def get_reviews_with_high_ratings(threshold: int) -> QuerySet[Review]:
    return Review.objects.filter(rating__gte=threshold)

def get_products_with_no_reviews() -> QuerySet[Product]:
    return Product.objects.filter(reviews__isnull=True).order_by("-name")

def delete_products_without_reviews() -> None:
    Product.objects.filter(reviews__isnull=True).delete()

def calculate_licenses_expiration_dates() -> str:
    return "\n".join(f"License with number: {l.license_number} "
                     f"expires on {l.issue_date + timedelta(days=365)}!"
                     for l in DrivingLicense.objects.all().order_by("-license_number"))

def get_drivers_with_expired_licenses(due_date: date) -> QuerySet[Driver]:
    return Driver.objects.filter(license__issue_date__lt= due_date - timedelta(days=365))

def register_car_by_owner(owner: Owner) -> str:
    registration = Registration.objects.filter(car__isnull=True).first()
    car = Car.objects.filter(registration__isnull=True).first()

    car.owner = owner
    car.registration = registration
    car.save()

    registration.car = car
    registration.registration_date = date.today()
    registration.save()

    return (f"Successfully registered {car.model} "
            f"to {owner.name} with registration number {registration.registration_number}.")

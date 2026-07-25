from django.core.validators import MinLengthValidator, MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Count

# Create your models here.
class PublisherManager(models.Manager):
    def get_publishers_by_books_count(self):
        return self.annotate(num_books=Count("books")).order_by("-num_books", "name")

class Publisher(models.Model):
    name = models.CharField(
        max_length=100,
        validators=[
            MinLengthValidator(3, "Publisher name must be at least 3 characters long"),
        ],
    )

    established_date = models.DateField(
        default="1800-01-01",
    )

    country = models.CharField(
        max_length=40,
        default="TBC",
    )

    rating = models.FloatField(
        validators=[
            MinValueValidator(0.0),
            MaxValueValidator(5.0),
        ],
        default=0.0,
    )

    objects = PublisherManager()

class Author(models.Model):
    name = models.CharField(
        max_length=100,
        validators=[
            MinLengthValidator(3, "Author name must be at least 3 characters long"),
        ],
    )

    birth_date = models.DateField(
        null=True,
        blank=True,
    )

    country = models.CharField(
        max_length=40,
        default="TBC",
    )

    is_active = models.BooleanField(
        default=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

class Book(models.Model):
    class Genre(models.TextChoices):
        FICTION = "Fiction", "Fiction"
        NONFICTION = "Non-Fiction", "Non-Fiction"
        OTHER = "Other", "Other"

    title = models.CharField(
        max_length=200,
        validators=[
            MinLengthValidator(2, "Book title must be at least 3 characters long"),
        ],
    )

    publication_date = models.DateField()

    summary = models.TextField(
        null=True,
        blank=True,
    )

    genre = models.CharField(
        max_length=11,
        choices=Genre.choices,
        default=Genre.OTHER,
    )

    price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0.01,
        validators=[
            MinValueValidator(0.01),
            MaxValueValidator(9999.99),
        ],
    )

    rating = models.FloatField(
        default=0.0,
        validators=[
            MinValueValidator(0.0),
            MaxValueValidator(5.0),
        ],
    )

    is_bestseller = models.BooleanField(
        default=False,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    publisher = models.ForeignKey(
        Publisher,
        on_delete=models.CASCADE,
        related_name="books",
    )

    main_author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="main_books",
    )

    co_authors = models.ManyToManyField(
        Author,
        related_name="co_authored_books",
    )

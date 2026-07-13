from django.core.validators import MinValueValidator, MinLengthValidator
from django.db import models
from decimal import Decimal

from main_app.validators import validate_space_and_letters_only, validate_bulgarian_phone_number


# Create your models here.
class Customer(models.Model):
    name = models.CharField(
        max_length=100,
        validators=[validate_space_and_letters_only]
    )
    age = models.PositiveIntegerField(
        validators=[
            MinValueValidator(18, "Age must be greater than or equal to 18")
        ]
    )
    email = models.EmailField(
        error_messages={
            "invalid": "Enter a valid email address"
        }
    )
    phone_number = models.CharField(
        max_length=13,
        validators=[
            validate_bulgarian_phone_number
        ]
    )
    website_url = models.URLField(
        error_messages={
            "invalid": "Enter a valid URL"
        }
    )

class BaseMedia(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    genre = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True
        ordering = ["-created_at", "title"]

class Book(BaseMedia):
    author = models.CharField(
        max_length=100,
        validators=[
            MinLengthValidator(5, "Author must be at least 5 characters long")
        ]
    )
    isbn = models.CharField(
        max_length=20,
        unique=True,
        validators=[
            MinLengthValidator(6, "ISBN must be at least 6 characters long")
        ]
    )

    class Meta(BaseMedia.Meta):
        verbose_name = "Model Book"
        verbose_name_plural = "Models of type - Book"

class Movie(BaseMedia):
    director = models.CharField(
        max_length=100,
        validators=[
            MinLengthValidator(8, "Director must be at least 8 characters long")
        ]
    )

    class Meta(BaseMedia.Meta):
        verbose_name = "Model Movie"
        verbose_name_plural = "Models of type - Movie"

class Music(BaseMedia):
    artist = models.CharField(
        max_length=100,
        validators=[
            MinLengthValidator(9, "Artist must be at least 9 characters long")
        ]
    )

    class Meta(BaseMedia.Meta):
        verbose_name = "Model Music"
        verbose_name_plural = "Models of type - Music"

class Product(models.Model):
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def calculate_tax(self) -> Decimal:
        return self.price * Decimal(0.08)

    @staticmethod
    def calculate_shipping_cost(weight: Decimal) -> Decimal:
        return weight * Decimal(2)

    def format_product_name(self) -> str:
        return f"Product: {self.name}"

class DiscountedProduct(Product):
    def calculate_price_without_discount(self) -> Decimal:
        return self.price * Decimal(1.2)

    def calculate_tax(self) -> Decimal:
        return self.price * Decimal(0.05)

    @staticmethod
    def calculate_shipping_cost(weight: Decimal) -> Decimal:
        return weight * Decimal(1.5)

    def format_product_name(self) -> str:
        return f"Discounted Product: {self.name}"

    class Meta:
        proxy = True

class RechargeEnergyMixin:
    def recharge_energy(self, amount: int) -> None:
        self.energy = min(100, self.energy + amount)
        self.save(update_fields=["energy"])

class Hero(RechargeEnergyMixin, models.Model):
    name = models.CharField(max_length=100)
    hero_title = models.CharField(max_length=100)
    energy = models.PositiveIntegerField()

class SpiderHero(Hero):
    def swing_from_buildings(self) -> str:
        if self.energy < 80:
            return f"{self.name} as Spider Hero is out of web shooter fluid"

        self.energy = max(1, self.energy - 80)
        self.save(update_fields=["energy"])
        return f"{self.name} as Spider Hero swings from buildings using web shooters"

    class Meta:
        proxy = True

class FlashHero(Hero):
    def run_at_super_speed(self) -> str:
        if self.energy < 65:
            return f"{self.name} as Flash Hero needs to recharge the speed force"

        self.energy = max(1, self.energy - 65)
        self.save(update_fields=["energy"])
        return f"{self.name} as Flash Hero runs at lightning speed, saving the day"

    class Meta:
        proxy = True

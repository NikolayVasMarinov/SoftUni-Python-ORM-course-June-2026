import os
import django
from decimal import Decimal

from django.db.models import QuerySet
from django.db.models.functions import Mod

# Set up Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "orm_skeleton.settings")
django.setup()

# Import your models here
from main_app.models import Pet, Artifact, Location, Car, Task, HotelRoom, Character


# Create queries within functions
def create_pet(name: str, species: str) -> str:
    Pet.objects.create(name=name, species=species)
    return f"{name} is a very cute {species}!"

def create_artifact(name: str, origin: str, age: int, description: str, is_magical: bool = False) -> str:
    Artifact.objects.create(
        name=name,
        origin=origin,
        age=age,
        description=description,
        is_magical=is_magical
    )

    return f"The artifact {name} is {age} years old!"

def rename_artifact(artifact: Artifact, new_name: str) -> None:
    if artifact.age > 250 and artifact.is_magical:
        artifact.name = new_name
        artifact.save()

def delete_all_artifacts() -> None:
    Artifact.objects.all().delete()

def show_all_locations() -> str:
    locations_info = []
    for location in Location.objects.all().order_by('-id'):
        locations_info.append(f"{location.name} has a population of {location.population}!")

    return "\n".join(locations_info)

def new_capital() -> None:
    Location.objects.first().is_capital = True
    Location.objects.first().save()

def delete_first_location() -> None:
    Location.objects.first().delete()

def apply_discount() -> None:
    for car in Car.objects.all():
        discount_percentage = sum(int(digit) for digit in str(car.year))
        car.price_with_discount = car.price * Decimal(1 - discount_percentage / 100)
        car.save()

def get_recent_cars() -> QuerySet[Car]:
    return Car.objects.filter(year__gt=2020).only("model", "price_with_discount")

def delete_last_car() -> None:
    Car.objects.last().delete()

def show_unfinished_tasks() -> str:
    tasks_info = []
    for task in Task.objects.filter(is_finished=False):
        tasks_info.append(f"Task - {task.title} needs to be done until {task.due_date}!")

    return "\n".join(tasks_info)

def complete_odd_tasks() -> None:
    for task in (
        Task.objects
        .annotate(remainder=Mod("id", 2))
        .filter(remainder=1)
    ):
        task.is_finished = True
        task.save()

def encode_and_replace(text: str, task_title: str) -> None:
    encoded_text = "".join(chr(ord(letter) - 3) for letter in text)

    for task in Task.objects.filter(title=task_title):
        task.description = encoded_text
        task.save()

def get_deluxe_rooms() -> str:
    room_info = []

    for room in (
        HotelRoom.objects
        .annotate(remainder=Mod("id", 2))
        .filter(room_type="Deluxe", remainder=0)
    ):
        room_info.append(
            f"Deluxe room with number {room.room_number} "
            f"costs {room.price_per_night}$ per night!"
        )

    return "\n".join(room_info)

def increase_room_capacity() -> None:
    for room in HotelRoom.objects.filter(is_reserved=True):
        if room.id == 1:
            room.capacity += room.id
            room.save()
            continue

        room.capacity += HotelRoom.objects.get(id=room.id - 1).capacity
        room.save()

def reserve_first_room() -> None:
    HotelRoom.objects.first().is_reserved = True
    HotelRoom.objects.first().save()

def delete_last_room() -> None:
    if HotelRoom.objects.last().is_reserved == False:
        HotelRoom.objects.last().delete()

def update_characters() -> None:
    for character in Character.objects.all():
        if character.class_name == "Mage":
            character.level += 3
            character.intelligence -= 7

        elif character.class_name == "Warrior":
            character.hit_points /= 2
            character.dexterity += 4

        else:
            character.inventory = "The inventory is empty"

        character.save()

def fuse_characters(first_character: Character, second_character: Character) -> None:
    INVENTORY = {
        "Mage": "Bow of the Elven Lords, Amulet of Eternal Wisdom",
        "Scout": "Bow of the Elven Lords, Amulet of Eternal Wisdom",
        "Warrior": "Dragon Scale Armor, Excalibur",
        "Assassin": "Dragon Scale Armor, Excalibur"
    }

    Character.objects.create(
        name= f"{first_character.name} {second_character.name}",
        class_name= "Fusion",
        level= (first_character.level + second_character.level) // 2,
        strength= int((first_character.strength + second_character.strength) * 1.2),
        hit_points= first_character.hit_points + second_character.hit_points,
        intelligence= int((first_character.intelligence + second_character.intelligence) * 1.5),
        dexterity= int((first_character.dexterity + second_character.dexterity) * 1.4),
        inventory= INVENTORY[first_character.class_name],
    )

    first_character.delete()
    second_character.delete()

def grand_dexterity() -> None:
    Character.objects.update(dexterity=30)

def grand_intelligence() -> None:
    Character.objects.update(intelligence=40)

def grand_strength() -> None:
    Character.objects.update(strength=50)

def delete_characters() -> None:
    Character.objects.filter(inventory= "The inventory is empty").delete()

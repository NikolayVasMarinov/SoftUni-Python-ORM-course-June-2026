import os
import django
from datetime import date

from decimal import Decimal
from django.db.models import Count, Avg, Q, F, ExpressionWrapper, FloatField, DecimalField, Case, When

# Set up Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "orm_skeleton.settings")
django.setup()

# Import your models here
from main_app.models import Publisher, Book, Author

# Create queries within functions
def populate_db() -> None:
    epic_reads = Publisher.objects.create(
        name="Epic Reads",
        established_date=date(1923, 5, 15),
        country="U.S.",
        rating=4.94,
    )

    global_prints = Publisher.objects.create(
        name="Global Prints",
        country="Australia",
    )

    abrams_books = Publisher.objects.create(
        name="Abrams Books",
        rating=1.05,
    )

    jack_london = Author.objects.create(
        name="Jack London",
        birth_date=date(1876, 1, 12),
        country="U.S.",
        is_active=False,
    )

    craig_richardson = Author.objects.create(
        name="Craig Richardson",
    )

    ramsey_hamilton = Author.objects.create(
        name="Ramsey Hamilton",
    )

    luciano_ramalho = Author.objects.create(
        name="Luciano Ramalho",
    )

    adventures_in_python = Book.objects.create(
        title="Adventures in Python",
        publication_date=date(2015, 6, 1),
        summary="An engaging and detailed guide to mastering a popular programming language.",
        price=49.99,
        rating=4.8,
        publisher=epic_reads,
        main_author=craig_richardson,
    )
    adventures_in_python.co_authors.add(ramsey_hamilton)

    call_of_the_wild = Book.objects.create(
        title="The Call of the Wild",
        publication_date=date(1903, 11, 23),
        summary="A classic fiction adventure story set during the Klondike Gold Rush.",
        genre=Book.Genre.FICTION,
        price=29.99,
        rating=4.9,
        is_bestseller=True,
        publisher=global_prints,
        main_author=jack_london,
    )

    django_world = Book.objects.create(
        title="Django World",
        publication_date=date(2025, 1, 1),
        summary="A comprehensive resource for advanced users of a web development framework.",
        genre=Book.Genre.NONFICTION,
        price=90.00,
        rating=5.0,
        publisher=epic_reads,
        main_author=craig_richardson,
    )
    django_world.co_authors.add(luciano_ramalho, ramsey_hamilton)

    integration_testing = Book.objects.create(
        title="Integration Testing",
        publication_date=date(2024, 12, 31),
        summary="A thorough exploration of expert-level testing strategies.",
        genre=Book.Genre.NONFICTION,
        price=89.99,
        rating=4.89,
        is_bestseller=True,
        publisher=epic_reads,
        main_author=ramsey_hamilton,
    )

    unit_testing = Book.objects.create(
        title="Unit Testing",
        publication_date=date(2025, 2, 1),
        summary="A detailed guide to foundational testing principles.",
        genre=Book.Genre.NONFICTION,
        price=50.00,
        rating=3.99,
        publisher=epic_reads,
        main_author=craig_richardson,
    )
    unit_testing.co_authors.add(ramsey_hamilton)

def get_publishers(search_string=None) -> str:
    if search_string is None:
        return "No search criteria."

    publishers = (
        Publisher.objects
        .filter(
            Q(name__icontains=search_string) |
            Q(country__icontains=search_string)
        )
        .order_by("-rating", "name")
    )

    if not publishers.exists():
        return "No publishers found."

    return "\n".join(
        f"Publisher: {p.name}, country: {'Unknown' if p.country == 'TBC' else p.country}, rating: {p.rating:.1f}"
        for p in publishers
    )

def get_top_publisher() -> str:
    if Publisher.objects.count() == 0:
        return "No publishers found."

    top_publisher = Publisher.objects.get_publishers_by_books_count().first()

    return f"Top Publisher: {top_publisher.name} with {top_publisher.num_books} books."

def get_authors_by_books_count() -> str:
    if Author.objects.count() == 0 or Book.objects.count() == 0:
        return "No results."

    top_three_authors = (
        Author.objects
        .annotate(
            num_books=Count("main_books", distinct=True)
            + Count("co_authored_books", distinct=True)
        )
        .order_by("-num_books", "name")[:3]
    )

    return "\n".join(
        f"{author.name} authored {author.num_books} books."
        for author in top_three_authors
    )

def get_bestseller() -> str:
    bestseller = (
        Book.objects
        .filter(is_bestseller=True)
        .select_related("main_author")
        .prefetch_related("co_authors")
        .annotate(
            num_authors=Count("co_authors") + 1,
            composite_index=ExpressionWrapper(
                F("rating") + F("num_authors"),
                output_field=FloatField(),
            )
        )
        .order_by("-composite_index", "-rating", "-num_authors", "title")
        .first()
    )

    if bestseller is None:
        return "No results."

    co_authors = list(bestseller.co_authors.order_by("name").values_list("name", flat=True))

    co_authors = "/".join(co_authors) if co_authors else "N/A"

    return (
        f"Top bestseller: {bestseller.title}, "
        f"index: {bestseller.composite_index:.1f}. "
        f"Main author: {bestseller.main_author.name}. "
        f"Co-authors: {co_authors}."
    )

def increase_price() -> str:
    updated = (
        Book.objects
        .annotate(
            sum_rating=ExpressionWrapper(
                F("rating") + F("publisher__rating"),
                output_field=FloatField(),
            )
        )
        .filter(
            publication_date__year=2025,
            sum_rating__gte=8.0,
        )
        .update(
            price=Case(
                When(
                    price__gt=50,
                    then=ExpressionWrapper(
                        F("price") * Decimal("1.10"),
                        output_field=DecimalField(max_digits=6, decimal_places=2),
                    ),
                ),
                default=ExpressionWrapper(
                    F("price") * Decimal("1.20"),
                    output_field=DecimalField(max_digits=6, decimal_places=2),
                ),
            )
        )
    )

    if updated == 0:
        return "No changes in price."

    return f"Prices increased for {updated} book/s."
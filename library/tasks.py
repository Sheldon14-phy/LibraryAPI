from celery import shared_task
from django.db.models import F
import requests

from .models import Author


@shared_task
def increase_author_age():
    Author.objects.all().update(age=F("age") + 1)


@shared_task
def author_import(count):
    response = requests.get(
        f"https://randomuser.me/api/?results={count}",
        timeout=10,
    )

    response.raise_for_status()

    users = response.json()["results"]

    authors = []

    for user in users:
        authors.append(
            Author(
                name=user["name"]["first"],
                surname=user["name"]["last"],
                age=user["dob"]["age"],
            )
        )

    Author.objects.bulk_create(authors)

    return f"{len(authors)} yazar başarıyla içe aktarıldı."
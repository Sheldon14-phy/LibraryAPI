from django.db import models


class Book(models.Model):
    name = models.CharField(max_length=255, unique=True)
    genre = models.CharField(max_length=100)
    page_count = models.IntegerField()
    publisher = models.CharField(max_length=255)

    def __str__(self):
        return self.name

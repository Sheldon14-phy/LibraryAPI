from rest_framework import serializers
from .models import Book


class BookSerializer(serializers.ModelSerializer):
    genre = serializers.ChoiceField(
        choices=[
            "Roman",
            "Bilim Kurgu",
            "Fantastik",
            "Polisiye",
            "Tarih",
            "Biyografi"
        ]
    )

    class Meta:
        model = Book
        fields = "__all__"

    def validate_publisher(self, value):
        count = Book.objects.filter(publisher=value).count()

        if count >= 5:
            raise serializers.ValidationError(
                "Bu yayınevi için en fazla 5 kitap eklenebilir."
            )

        return value
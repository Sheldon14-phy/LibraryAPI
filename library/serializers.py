from rest_framework import serializers
from .models import Book, Author


class AuthorSerializer(serializers.ModelSerializer):
    book_count = serializers.SerializerMethodField()

    class Meta:
        model = Author
        fields = "__all__"

    def get_book_count(self, obj):
        return Book.objects.filter(author=obj).count()
    #Bu veritabanında ayrıca saklanmayan,her istek geldiğinde o an ki veriye bakılarak YENİDEN HESAPLANAN bir alan tanımlamasını sağlar.
    def update(self, instance, validated_data):
        validated_data.pop("age", None)
        return super().update(instance, validated_data)
        


class BookAuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = ["name", "surname"]#(nested serialization)
        #Book için kullanılan serializer, author bilgisini gösterirken kendi içinde küçük bir
        #Author serializer'i(sadece name ve surname alanlarını içeren) kullanılır.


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

    author = BookAuthorSerializer(read_only=True)

    author_id = serializers.PrimaryKeyRelatedField(
        queryset=Author.objects.all(),
        source="author",
        write_only=True
    )

    class Meta:
        model = Book
        fields = "__all__"

    def validate_publisher(self, value):
        books = Book.objects.filter(publisher=value)

        if self.instance:
            books = books.exclude(id=self.instance.id)#güncellenen kitabı yayınevinin kitap sayısından çıkarır;böylce ikinci kez saymaz

        if books.count() >= 5:
            raise serializers.ValidationError(
                "Bu yayınevi için en fazla 5 kitap eklenebilir."
            )

        return value
from rest_framework import serializers
from django.core.cache import cache
from .models import Book, Author

class AuthorSerializer(serializers.ModelSerializer):
    book_count = serializers.SerializerMethodField()

    class Meta:
        model = Author
        fields = "__all__"

    def get_book_count(self, obj):
        cache_key = f"author:{obj.id}:book_count"
        #her yazar için kendine ait bir cache anahtarı oluştur

        cached_count = cache.get(cache_key)#önce Redis'e bak

        if cached_count is not None:
            print(f"Book count Redis cache'den okundu: Author {obj.id}")
            return cached_count

        book_count = Book.objects.filter(author=obj).count()
#DB'den gerçek kitap sayısını hesaplıyoruz.
        cache.set(cache_key, book_count, timeout=120)
#bulduğumuz sonucu 2 dakika boyunca Redis'te saklıyoruz.
        print(f"Book count DB'den okundu ve Redis'e kaydedildi: Author {obj.id}")

        return book_count
        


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
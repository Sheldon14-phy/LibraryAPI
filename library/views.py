from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from django.core.cache import cache
from .models import Book, Author
from .serializers import BookSerializer, AuthorSerializer


class AuthorViewSet(ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

    @action(detail=False, methods=["get"])
    def random(self, request):
        author = Author.objects.order_by("?").first()
        # standart olmayan bir işlev gerektiğinde (rastgele kayıt döndürmek gibi ) özel bir metot eklemek gerekir.
        # Bu ekstra endpointlere DRF'de custom action denir.
        if not author:
            return Response({"detail": "Yazar bulunamadı."}, status=404)

        serializer = self.get_serializer(author)
        return Response(serializer.data)

    @action(detail=False, methods=["post"])
    def import_authors(self, request):
        count = request.query_params.get("count")

        if not count:
            return Response(
                {"detail": "count parametresi zorunludur."},
                status=400,
            )

        try:
            count = int(count)
        except ValueError:
            return Response(
                {"detail": "count parametresi sayı olmalıdır."},
                status=400,
            )

        if count <= 0:
            return Response(
                {"detail": "count 0'dan büyük olmalıdır."},
                status=400,
            )

        from .tasks import author_import

        author_import.delay(count)

        return Response(
            {"message": f"{count} yazar içe aktarımı başladı."},
            status=202,
        )

class BookViewSet(ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

    @action(detail=False, methods=["get"])
    def random(self, request):
        book = Book.objects.order_by("?").first()
#standart olmayan bir işlev gerektiğinde (rastgele kayıt döndürmek gibi ) özel bir metot eklemek gerekir.
        #Bu ekstra endpointlere DRF'de custom action denir.
        if not book:
            return Response({"detail": "Kitap bulunamadı."}, status=404)

        serializer = self.get_serializer(book)
        return Response(serializer.data)

    def get_queryset(self):
        queryset = Book.objects.all()

        search = self.request.query_params.get("search")

        if search:
            queryset = queryset.filter(name__icontains=search)
            #kitap adı tam olamamalı ve büyük/küçük harf fark etmemeli

        return queryset

    def perform_create(self, serializer):
        book = serializer.save()

        cache_key = f"author:{book.author.id}:book_count"
        cache.delete(cache_key)

        print(f"Author {book.author.id} için book count cache silindi.")

    def perform_destroy(self, instance):
        author_id = instance.author.id

        instance.delete()

        cache_key = f"author:{author_id}:book_count"
        cache.delete(cache_key)

        print(f"Author {author_id} için book count cache silindi.")

    def perform_update(self, serializer):
        old_author_id = serializer.instance.author.id
    #kitabın eski yazarını saklıyoruz
        book = serializer.save()
#güncelleme
        new_author_id = book.author.id
#Güncellemeden sonra yeni yazarı alıyoruz
        if old_author_id != new_author_id:
            cache.delete(f"author:{old_author_id}:book_count")
            cache.delete(f"author:{new_author_id}:book_count")

            print(
                f"Author {old_author_id} ve Author {new_author_id} "
                "için book count cache silindi."
            )
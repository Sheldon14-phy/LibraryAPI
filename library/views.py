from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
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
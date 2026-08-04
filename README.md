# Library API

Bu proje Django ve Django REST Framework kullanılarak geliştirilmiş basit bir kitap yönetim API'sidir.

## Özellikler

- Kitap listeleme
- Kitap ekleme
- Tek kitap görüntüleme
- Kitap güncelleme
- Kitap silme
- Genre alanı ChoiceField doğrulaması
- Aynı yayınevine en fazla 5 kitap ekleme kontrolü
- Django ORM kullanımı
- SQLite veritabanı

## Endpointler

GET /api/books/

POST /api/books/

GET /api/books/{id}/

PUT /api/books/{id}/

DELETE /api/books/{id}/

## Kullanılan Teknolojiler

- Python
- Django
- Django REST Framework
- SQLite
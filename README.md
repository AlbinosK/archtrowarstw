# Serwis zarządzania użytkownikami - Architektura trójwarstwowa

Serwis webowy do zarządzania danymi użytkowników zaimplementowany w architekturze trójwarstwowej z użyciem Flask'a w Pythonie.

## Architektura

Projekt jest zorganizowany w trzy warstwy:

### 1. Warstwa Prezentacji (Routes)

- Obsługuje HTTP requests/responses
- Zlokalizowana w: `app/routes/user_routes.py`
- Implementuje 5 endpointów:
  - `GET /users` - lista użytkowników
  - `GET /users/<id>` - szczegóły użytkownika
  - `POST /users` - tworzenie użytkownika
  - `PATCH /users/<id>` - aktualizacja użytkownika
  - `DELETE /users/<id>` - usuwanie użytkownika

### 2. Warstwa Biznesowa (Services)

- Zawiera logikę aplikacji
- Walidacja danych
- Obliczanie wieku
- Zlokalizowana w: `app/services/user_service.py`

### 3. Warstwa Persystencji (Persistence)

- Zarządzanie danymi
- In-memory storage (słownik)
- Zlokalizowana w: `app/persistence/user_repository.py`

## Model danych

### Input (POST/PATCH)

```json
{
    "firstName": "string",
    "lastName": "string",
    "birthYear": int,
    "group": "user|premium|admin"
}
```

### Output (GET/POST/PATCH)

```json
{
    "id": int,
    "firstName": "string",
    "lastName": "string",
    "age": int,
    "group": "string"
}
```

## Instalacja i uruchomienie

### Wymagania

- Python 3.8+
- pip

### Instalacja zależności

```bash
pip install -r requirements.txt
```

### Uruchomienie aplikacji

```bash
python run.py
```

Aplikacja będzie dostępna na `http://127.0.0.1:5000`

## Testy

### Uruchomienie wszystkich testów

```bash
pytest
```

### Uruchomienie testów ze sprawdzeniem pokrycia kodu

```bash
pytest --cov=app
```

### Uruchomienie tylko testów jednostkowych

```bash
pytest tests/test_user_service.py
```

### Uruchomienie tylko testów integracyjnych

```bash
pytest tests/test_api.py
```

## Kody odpowiedzi HTTP

- `200 OK` - Sukces (GET, PATCH)
- `201 Created` - Zasób utworzony (POST)
- `204 No Content` - Sukces bez treści (DELETE)
- `400 Bad Request` - Błąd w danych wejściowych
- `404 Not Found` - Zasób nie znaleziony
- `405 Method Not Allowed` - Nieprawidłowa metoda HTTP

## Konwencje kodu

Projekt stosuje się do wytycznych PEP 8 dla Pythona:

- Nazewnictwo: snake_case dla funkcji i zmiennych
- Dokumentacja: docstrings dla wszystkich funkcji
- Typ anotacji: Type hints w funkcjach

## Historia zmian

Projekt zawiera historię Git commitów dokumentującą przebieg pracy:

- Inicjalizacja struktury projektu
- Implementacja warstwy persystencji
- Implementacja warstwy biznesowej
- Implementacja warstwy prezentacji
- Dodanie testów jednostkowych
- Dodanie testów integracyjnych

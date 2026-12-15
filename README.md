# Kalvi Reading Room – Library Backend API

## Project Overview

Kalvi Reading Room is a library management backend application developed using Python, Flask, and SQLite.

It provides REST API endpoints to manage books, members, and book loans. It also calculates due dates, overdue status, and return fines.

## Technologies Used

- Python
- Flask
- SQLite
- SQL
- Pytest
- Postman
- Git and GitHub

## Project Structure

```text
KalviReadingRoom/
│
├── app.py
├── loans.py
├── schema.sql
├── seed.sql
├── queries.sql
├── check_queries.py
├── requirements.txt
├── README.md
├── BUGS.md
├── .gitignore
│
├── tests/
│   └── test_api.py
│
└── .github/
    └── workflows/
        └── tests.yml
```

## Features

- View all books and filter by category or title.
- View individual book details.
- Add, update, and delete books.
- Validate book information.
- Protect write operations using an API key.
- Borrow and return books.
- Calculate 14-day loan due dates.
- Calculate overdue fines at ₹2 per day, capped at ₹100.
- Limit members to three active loans.
- View member loan summaries.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Check API status |
| GET | /books | List and filter books |
| GET | /books/<id> | Get book details |
| POST | /books | Add a book |
| PUT | /books/<id> | Update a book |
| DELETE | /books/<id> | Delete a book |
| POST | /loans | Borrow a book |
| POST | /loans/<id>/return | Return a book |
| GET | /members/<id>/summary | View member summary |

## Installation and Setup

1. Clone the repository.
2. Create a virtual environment.
3. Install dependencies.
4. Run the application.

```bash
git clone https://github.com/vaikundaramya-7/jrba-backend-412623149027.git

python -m venv venv

# Windows PowerShell
.\venv\Scripts\Activate.ps1

pip install -r requirements.txt

python app.py
```

The API runs at:

http://127.0.0.1:5000

## API Key

Write operations require the following header:

```text
X-API-Key: kalvi-dev-key
```

The key can be configured using the LIBRARY_API_KEY environment variable.

## Running Tests

Run the automated test suite:

```bash
python -m pytest -v
```

The project includes automated tests for loan rules and API endpoints.

## Database

SQLite is used to store books, members, and loans. The schema and sample records are provided in schema.sql and seed.sql.

## Continuous Integration

GitHub Actions automatically installs dependencies and runs the pytest test suite when changes are pushed to the master branch.

## Author

Developed as part of the Back-end Developer assignment.

# 📚 LibrarySys — Library Management System

A beginner-friendly, full-stack **Library Management System** built as a B.Tech college project.
It supports complete CRUD operations on books, issuing/returning books to students, a live
dashboard, and search — all wrapped in a clean, modern, responsive Bootstrap 5 UI.

---

## 🛠 Tech Stack

| Layer            | Technology                          |
|------------------|--------------------------------------|
| Frontend         | HTML5, CSS3, Bootstrap 5, JavaScript |
| Backend          | Python Flask                        |
| Database         | SQLite                              |
| ORM              | SQLAlchemy (Flask-SQLAlchemy)       |
| Template Engine  | Jinja2                              |
| Charts           | Chart.js                            |
| Icons / Fonts    | Bootstrap Icons, Google Font (Poppins) |

---

## 📁 Project Structure

```
LibraryManagementSystem/
│
├── app.py                 # Flask app + all routes
├── models.py               # SQLAlchemy models (Book, IssuedBook)
├── requirements.txt        # Python dependencies
├── library.db               # SQLite database (auto-created on first run)
│
├── static/
│   ├── css/style.css        # Custom styling
│   ├── js/script.js         # Validation, modals, search, toasts
│   └── images/               # (placeholder for future images)
│
├── templates/
│   ├── base.html             # Shared layout (navbar + footer)
│   ├── index.html            # Home page
│   ├── dashboard.html        # Dashboard with stats + chart
│   ├── books.html            # Book list + search + delete modal
│   ├── add_book.html         # Add book form
│   ├── edit_book.html        # Edit book form
│   ├── issue_book.html       # Issue book form
│   ├── return_book.html       # Return book table
│   └── about.html             # About page
│
└── README.md
```

---

## 🚀 Getting Started

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the application
```bash
python app.py
```

The first time you run the app, it will automatically:
- Create `library.db`
- Create the `books` and `issued_books` tables
- Insert a few sample books so the dashboard isn't empty

### 3. Open in your browser
```
http://127.0.0.1:5000/
```

---

## 🧭 Routes

| Route                     | Method    | Description                     |
|----------------------------|-----------|----------------------------------|
| `/`                         | GET       | Home page                        |
| `/dashboard`                | GET       | Dashboard with stats & chart     |
| `/books`                    | GET       | View all books (with search)    |
| `/books/add`                | GET, POST | Add a new book                   |
| `/books/edit/<id>`          | GET, POST | Edit an existing book            |
| `/books/delete/<id>`        | POST      | Delete a book                    |
| `/issue`                    | GET, POST | Issue a book to a student        |
| `/return`                   | GET, POST | Return an issued book             |
| `/search`                   | GET       | Redirects to `/books` with filters |
| `/about`                    | GET       | About page                       |

---

## ✅ Validation Rules

- All fields are required when adding/editing a book.
- Quantity and Available Copies cannot be negative.
- Available Copies cannot exceed total Quantity.
- ISBN must be unique.
- A book can only be issued if it has at least 1 available copy.
- Due Date cannot be earlier than the Issue Date.
- Success/error messages are shown using Bootstrap alerts (and toast notifications).

---

## 🎨 UI Theme

- White background with light-gray cards
- Blue (`#0d6efd`) primary accent color
- Rounded corners & soft shadows throughout
- Poppins Google Font
- Bootstrap Icons
- Fully responsive navbar, tables, and forms (mobile-friendly)

---

## 📌 Notes for Students

This project intentionally keeps everything in a single `app.py` file (instead of
Flask Blueprints) to make the codebase easier to read and understand for a first
full-stack project. Once you're comfortable with the flow, try refactoring the
routes into Blueprints (e.g. `books_bp`, `issue_bp`) as a good next learning step!

---

## 🧪 Quick Test Checklist

1. Add a new book → check it appears in `/books` and dashboard totals update.
2. Edit a book → check available copies validation (try setting available > quantity).
3. Delete a book → confirm modal appears, book is removed.
4. Issue a book → check available copies decrease by 1.
5. Return a book → check available copies increase by 1 and status updates.
6. Search books by title/author/category on the `/books` page.
7. Resize the browser / open on mobile to confirm responsive layout.

Enjoy building on top of this project! 🎓

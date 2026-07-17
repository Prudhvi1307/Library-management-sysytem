"""
app.py
-------
Main Flask application file for the Library Management System.

This file contains:
- App & database configuration
- All routes (Home, Dashboard, Books CRUD, Issue, Return, Search, About)
- Simple server-side validation with flash messages

Run with:
    python app.py
"""

import os
from datetime import datetime, date, timedelta

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

from models import db, Book, IssuedBook

# ---------------------------------------------------------------------------
# App configuration
# ---------------------------------------------------------------------------
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
# Use an absolute path so library.db always lives in the project root,
# regardless of the current working directory the app is launched from.
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "library.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "library-management-secret-key"  # needed for flash messages

db.init_app(app)


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------
def get_stats():
    """Return dashboard statistics as a dictionary."""
    total_books = db.session.query(db.func.coalesce(db.func.sum(Book.quantity), 0)).scalar()
    available_books = db.session.query(db.func.coalesce(db.func.sum(Book.available), 0)).scalar()
    issued_books = IssuedBook.query.filter_by(status="Issued").count()
    returned_books = IssuedBook.query.filter_by(status="Returned").count()
    total_titles = Book.query.count()

    return {
        "total_books": total_books,
        "available_books": available_books,
        "issued_books": issued_books,
        "returned_books": returned_books,
        "total_titles": total_titles,
    }


# ---------------------------------------------------------------------------
# Home Page
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    stats = get_stats()
    recent_books = Book.query.order_by(Book.date_added.desc()).limit(4).all()
    return render_template("index.html", stats=stats, recent_books=recent_books)


# ---------------------------------------------------------------------------
# Dashboard Page
# ---------------------------------------------------------------------------
@app.route("/dashboard")
def dashboard():
    stats = get_stats()

    # Data for the simple category chart
    categories = db.session.query(Book.category, db.func.count(Book.id)).group_by(Book.category).all()
    chart_labels = [c[0] for c in categories]
    chart_values = [c[1] for c in categories]

    recent_issues = IssuedBook.query.order_by(IssuedBook.id.desc()).limit(5).all()

    return render_template(
        "dashboard.html",
        stats=stats,
        chart_labels=chart_labels,
        chart_values=chart_values,
        recent_issues=recent_issues,
    )


# ---------------------------------------------------------------------------
# Books - View (with optional search)
# ---------------------------------------------------------------------------
@app.route("/books")
def books():
    query = Book.query

    search_term = request.args.get("q", "").strip()
    search_field = request.args.get("field", "title")

    if search_term:
        like_pattern = f"%{search_term}%"
        if search_field == "author":
            query = query.filter(Book.author.ilike(like_pattern))
        elif search_field == "category":
            query = query.filter(Book.category.ilike(like_pattern))
        else:
            query = query.filter(Book.title.ilike(like_pattern))

    all_books = query.order_by(Book.id.desc()).all()
    return render_template("books.html", books=all_books, search_term=search_term, search_field=search_field)


# ---------------------------------------------------------------------------
# Books - Search endpoint (used by navbar search / AJAX, returns same page)
# ---------------------------------------------------------------------------
@app.route("/search")
def search():
    return redirect(url_for("books", q=request.args.get("q", ""), field=request.args.get("field", "title")))


# ---------------------------------------------------------------------------
# Books - Add
# ---------------------------------------------------------------------------
@app.route("/books/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        isbn = request.form.get("isbn", "").strip()
        publisher = request.form.get("publisher", "").strip()
        shelf = request.form.get("shelf", "").strip()
        quantity = request.form.get("quantity", "0")
        available = request.form.get("available", "0")

        # ---------------- Validation ----------------
        errors = []
        if not all([title, author, category, isbn, publisher, shelf]):
            errors.append("All fields are required.")

        try:
            quantity = int(quantity)
            available = int(available)
        except ValueError:
            errors.append("Quantity and Available Copies must be numbers.")
            quantity, available = 0, 0

        if quantity < 0 or available < 0:
            errors.append("Quantity/Available copies cannot be negative.")

        if available > quantity:
            errors.append("Available copies cannot exceed total quantity.")

        if Book.query.filter_by(isbn=isbn).first():
            errors.append("A book with this ISBN already exists.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("add_book.html", form_data=request.form)

        # ---------------- Save ----------------
        new_book = Book(
            title=title,
            author=author,
            category=category,
            isbn=isbn,
            publisher=publisher,
            quantity=quantity,
            available=available,
            shelf=shelf,
            date_added=datetime.utcnow(),
        )
        db.session.add(new_book)
        db.session.commit()
        flash(f'Book "{title}" added successfully!', "success")
        return redirect(url_for("books"))

    return render_template("add_book.html", form_data={})


# ---------------------------------------------------------------------------
# Books - Edit
# ---------------------------------------------------------------------------
@app.route("/books/edit/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    book = Book.query.get_or_404(book_id)

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        isbn = request.form.get("isbn", "").strip()
        publisher = request.form.get("publisher", "").strip()
        shelf = request.form.get("shelf", "").strip()
        quantity = request.form.get("quantity", "0")
        available = request.form.get("available", "0")

        errors = []
        if not all([title, author, category, isbn, publisher, shelf]):
            errors.append("All fields are required.")

        try:
            quantity = int(quantity)
            available = int(available)
        except ValueError:
            errors.append("Quantity and Available Copies must be numbers.")
            quantity, available = book.quantity, book.available

        if quantity < 0 or available < 0:
            errors.append("Quantity/Available copies cannot be negative.")

        if available > quantity:
            errors.append("Available copies cannot exceed total quantity.")

        duplicate = Book.query.filter(Book.isbn == isbn, Book.id != book_id).first()
        if duplicate:
            errors.append("Another book with this ISBN already exists.")

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("edit_book.html", book=book)

        book.title = title
        book.author = author
        book.category = category
        book.isbn = isbn
        book.publisher = publisher
        book.shelf = shelf
        book.quantity = quantity
        book.available = available

        db.session.commit()
        flash(f'Book "{title}" updated successfully!', "success")
        return redirect(url_for("books"))

    return render_template("edit_book.html", book=book)


# ---------------------------------------------------------------------------
# Books - Delete
# ---------------------------------------------------------------------------
@app.route("/books/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    title = book.title

    active_issues = IssuedBook.query.filter_by(book_id=book.id, status="Issued").count()
    if active_issues > 0:
        flash(f'Cannot delete "{title}" — it currently has {active_issues} copy(ies) issued to students.', "danger")
        return redirect(url_for("books"))

    db.session.delete(book)
    db.session.commit()
    flash(f'Book "{title}" deleted successfully!', "success")
    return redirect(url_for("books"))


# ---------------------------------------------------------------------------
# Issue Book
# ---------------------------------------------------------------------------
@app.route("/issue", methods=["GET", "POST"])
def issue_book():
    available_books = Book.query.filter(Book.available > 0).all()

    if request.method == "POST":
        student_name = request.form.get("student_name", "").strip()
        book_id = request.form.get("book_id")
        issue_date_str = request.form.get("issue_date")
        due_date_str = request.form.get("due_date")

        errors = []
        if not all([student_name, book_id, issue_date_str, due_date_str]):
            errors.append("All fields are required.")

        book = Book.query.get(book_id) if book_id else None
        if not book:
            errors.append("Please select a valid book.")
        elif book.available <= 0:
            errors.append("Selected book has no available copies.")

        try:
            issue_date = datetime.strptime(issue_date_str, "%Y-%m-%d").date()
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
            if due_date < issue_date:
                errors.append("Due date cannot be earlier than issue date.")
        except (ValueError, TypeError):
            errors.append("Invalid date format.")
            issue_date = due_date = None

        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("issue_book.html", books=available_books)

        # Create issue record & reduce available copies
        new_issue = IssuedBook(
            student_name=student_name,
            book_id=book.id,
            issue_date=issue_date,
            due_date=due_date,
            status="Issued",
        )
        book.available -= 1
        db.session.add(new_issue)
        db.session.commit()

        flash(f'Book "{book.title}" issued to {student_name} successfully!', "success")
        return redirect(url_for("issue_book"))

    return render_template("issue_book.html", books=available_books)


# ---------------------------------------------------------------------------
# Return Book
# ---------------------------------------------------------------------------
@app.route("/return", methods=["GET", "POST"])
def return_book():
    issued_list = IssuedBook.query.filter_by(status="Issued").order_by(IssuedBook.id.desc()).all()

    if request.method == "POST":
        issue_id = request.form.get("issue_id")
        record = IssuedBook.query.get(issue_id) if issue_id else None

        if not record:
            flash("Please select a valid issued book record.", "danger")
            return redirect(url_for("return_book"))

        if record.status == "Returned":
            flash("This book has already been returned.", "warning")
            return redirect(url_for("return_book"))

        record.status = "Returned"
        record.return_date = date.today()
        record.book.available += 1

        db.session.commit()
        flash(f'Book returned successfully by {record.student_name}!', "success")
        return redirect(url_for("return_book"))

    return render_template("return_book.html", issued_list=issued_list, today=date.today())


# ---------------------------------------------------------------------------
# About Page
# ---------------------------------------------------------------------------
@app.route("/about")
def about():
    return render_template("about.html")


# ---------------------------------------------------------------------------
# Database initialization + sample data
# ---------------------------------------------------------------------------
def init_db():
    with app.app_context():
        db.create_all()

        # Add a few sample books only if the database is empty
        if Book.query.count() == 0:
            sample_books = [
                Book(title="The Pragmatic Programmer", author="Andrew Hunt", category="Technology",
                     isbn="9780135957059", publisher="Addison-Wesley", quantity=5, available=5,
                     shelf="A1", date_added=datetime.utcnow()),
                Book(title="Clean Code", author="Robert C. Martin", category="Technology",
                     isbn="9780132350884", publisher="Prentice Hall", quantity=4, available=4,
                     shelf="A2", date_added=datetime.utcnow()),
                Book(title="Introduction to Algorithms", author="Thomas H. Cormen", category="Computer Science",
                     isbn="9780262033848", publisher="MIT Press", quantity=3, available=3,
                     shelf="B1", date_added=datetime.utcnow()),
                Book(title="Sapiens", author="Yuval Noah Harari", category="History",
                     isbn="9780062316097", publisher="Harper", quantity=6, available=6,
                     shelf="C1", date_added=datetime.utcnow()),
                Book(title="Atomic Habits", author="James Clear", category="Self-Help",
                     isbn="9780735211292", publisher="Avery", quantity=7, available=7,
                     shelf="C2", date_added=datetime.utcnow()),
            ]
            db.session.bulk_save_objects(sample_books)
            db.session.commit()


if __name__ == "__main__":
    init_db()
    app.run(debug=True)

# Assignment 4: SQL from Day 20/21 rewritten as select()
from sqlalchemy import func
from api import create_app
from api.extensions import db
from api.models import Author, Book, Review
from seed import seed

app = create_app('config.TestConfig')
with app.app_context():
    db.create_all(); seed()
    # SELECT * FROM books WHERE published_year > 2015;
    print(db.session.execute(db.select(Book).where(Book.published_year > 2015)).scalars().all())
    # SELECT * FROM books ORDER BY id LIMIT 2 OFFSET 2;
    print(db.session.execute(db.select(Book).order_by(Book.id).limit(2).offset(2)).scalars().all())
    # SELECT b.title, a.name FROM books b INNER JOIN authors a ON b.author_id = a.id;
    print(db.session.execute(db.select(Book.title, Author.name).join(Author, Book.author_id == Author.id)).all())
    # SELECT a.name, COUNT(*) FROM authors a JOIN books b ON b.author_id = a.id GROUP BY a.id, a.name HAVING COUNT(*) >= 2;
    stmt = (db.select(Author.name, func.count(Book.id)).join(Book, Book.author_id == Author.id)
            .group_by(Author.id, Author.name).having(func.count(Book.id) >= 2))
    print(db.session.execute(stmt).all())
    # SELECT b.title FROM books b LEFT JOIN reviews r ON r.book_id = b.id WHERE r.id IS NULL;
    print(db.session.execute(db.select(Book.title).outerjoin(Review, Review.book_id == Book.id).where(Review.id.is_(None))).all())
    print(db.session.get(Book, 9999))   # None, no error

   
    n = func.count(Book.id).label('n')
    print(db.session.execute(db.select(Author.name, n).join(Book, Book.author_id == Author.id)
          .where(Book.published_year > 1980).group_by(Author.id, Author.name).order_by(n.desc())).all())

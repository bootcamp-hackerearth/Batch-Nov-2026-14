# Assignment 3: the session (add, update, atomic pair, rollback)
from sqlalchemy.exc import IntegrityError
from api import create_app
from api.extensions import db
from api.models import Author, Book

app = create_app('config.TestConfig')
with app.app_context():
    db.create_all()
    a = Author(name='Ada', country='UK'); db.session.add(a); db.session.commit()   # 1) create
    print('new id:', a.id)                                                          # id exists after commit
    a.country = 'Wales'; db.session.commit()                                        # 2) change attribute, NO add() needed
    print(db.session.execute(db.select(Author).where(Author.name == 'Ada')).scalar_one().country)  # Wales

    b = Author(name='Ben'); db.session.add(b); db.session.flush()                   # 3) flush = get id, not saved yet
    db.session.add(Book(title='B1', published_year=2000, isbn='X1', author_id=b.id))
    db.session.commit()                                                             # both saved together

    c = Author(name='Cara'); db.session.add(c); db.session.flush()
    db.session.add(Book(title='C1', published_year=2000, isbn='X2', author_id=c.id))
    db.session.rollback()                                                           # undo BOTH
    print(db.session.execute(db.select(Author).where(Author.name == 'Cara')).first())   # None
    print(db.session.execute(db.select(Book).where(Book.isbn == 'X2')).first())         # None

    try:                                                                            # stretch: real error
        db.session.add(Book(title='Dup', published_year=2000, isbn='X1', author_id=b.id)); db.session.commit()
    except IntegrityError as e:
        db.session.rollback()                                                       # session usable again
        print('duplicate isbn caught')
    db.session.add(Book(title='Fixed', published_year=2000, isbn='X3', author_id=b.id)); db.session.commit()

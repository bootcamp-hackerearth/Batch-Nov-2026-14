# Assignment 2: see the N+1 problem, then fix it with joinedload
from sqlalchemy import event
from sqlalchemy.orm import joinedload
from api import create_app
from api.extensions import db
from api.models import Author
from seed import seed

app = create_app('config.TestConfig')
count = {'n': 0}

def run_loop(stmt):
    count['n'] = 0
    for author in db.session.execute(stmt).scalars().unique().all():
        print(author.name, len(author.books))
    return count['n']

with app.app_context():
    db.create_all()
    seed()
    db.session.expire_all()                                  
    event.listen(db.engine, 'before_cursor_execute', lambda *a: count.update(n=count['n'] + 1))
    print('Before joinedload:', run_loop(db.select(Author)), 'queries')                  # 1 + N (3 authors = 4)
    db.session.expire_all()
    print('After joinedload :', run_loop(db.select(Author).options(joinedload(Author.books))), 'query')   # 1

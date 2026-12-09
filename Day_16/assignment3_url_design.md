# Assignment 3 - Library System URL Design

| Method | URL | Purpose | Status code |
|---|---|---|---|
| GET | /api/v1/books | List all books | 200 |
| GET | /api/v1/books/<id> | Get one book | 200 (404 if missing) |
| POST | /api/v1/books | Create a book | 201 |
| PUT | /api/v1/books/<id> | Replace a book | 200 |
| DELETE | /api/v1/books/<id> | Delete a book | 204 |
| GET | /api/v1/members | List all members | 200 |
| GET | /api/v1/members/<id> | Get one member | 200 |
| POST | /api/v1/members | Create a member | 201 |
| PATCH | /api/v1/members/<id> | Update some member fields | 200 |
| DELETE | /api/v1/members/<id> | Delete a member | 204 |
| GET | /api/v1/members/<id>/loans | A member's loans (nested) | 200 |
| POST | /api/v1/members/<id>/loans | Create a loan for a member | 201 |

**PUT vs PATCH:** Books use PUT (idempotent: replaces the whole book). Members use PATCH (sends only changed fields, e.g. a new phone number).

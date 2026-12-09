# Assignment 3: RESTful URL Scheme — Library System

## 1. Complete RESTful URL Scheme (`/api/v1/`)

**Update Method Justification (`PATCH` vs. `PUT`):**  
I chose **`PATCH`** for updating books and members because typical library edits modify individual fields (such as updating a member's email/status or correcting a book's available copy count) without forcing the client to resend the entire resource representation.

| Method | URL | Purpose | Status Code |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/books` | List all books in the library catalog | `200 OK` |
| `GET` | `/api/v1/books/<id>` | Retrieve a single book by its ID | `200 OK` |
| `POST` | `/api/v1/books` | Create a new book record | `201 Created` |
| `PATCH` | `/api/v1/books/<id>` | Partially update an existing book's fields | `200 OK` |
| `DELETE` | `/api/v1/books/<id>` | Remove a book from the catalog | `204 No Content` |
| `GET` | `/api/v1/members` | List all registered library members | `200 OK` |
| `GET` | `/api/v1/members/<id>` | Retrieve a single member by ID | `200 OK` |
| `POST` | `/api/v1/members` | Register a new library member | `201 Created` |
| `PATCH` | `/api/v1/members/<id>` | Partially update a member's profile details | `200 OK` |
| `DELETE` | `/api/v1/members/<id>` | Remove a library member | `204 No Content` |
| `GET` | `/api/v1/members/<id>/loans` | List all loans belonging to a specific member | `200 OK` |
| `POST` | `/api/v1/members/<id>/loans` | Create a new book loan for a specific member | `201 Created` |
| `GET` | `/api/v1/loans/<id>` | Retrieve a specific loan directly by loan ID | `200 OK` |
| `PATCH` | `/api/v1/loans/<id>` | Update a loan (e.g., mark `{"status": "returned"}`) | `200 OK` |

---

## 2. Refactoring Non-RESTful (RPC-Style) URLs

1. **`GET /getBooks` $\rightarrow$ `GET /api/v1/books`**  
   *Violation:* Embeds an action verb (`getBooks`) in the URL instead of using a plural resource noun (`/books`) and omits the `/api/v1/` version prefix.
2. **`POST /addNewBook` $\rightarrow$ `POST /api/v1/books`**  
   *Violation:* Uses a verb phrase (`addNewBook`) in the path when the `POST` HTTP method already specifies creation on the `/books` collection, and lacks `/api/v1/`.
3. **`POST /removeBook?id=4` $\rightarrow$ `DELETE /api/v1/books/4`**  
   *Violation:* Uses `POST` with a verb in the path and a query string (`?id=4`) to delete a specific resource instead of the idempotent `DELETE` method on the resource path `/api/v1/books/4`.
4. **`GET /book/4/getLoans` $\rightarrow$ `GET /api/v1/books/4/loans`**  
   *Violation:* Uses a singular resource name (`book`), embeds a verb (`getLoans`) in the sub-resource segment, and omits the `/api/v1/` version prefix.

---

## Stretch: Pagination & Filtering on List Endpoints

* **Paginated book list:** `GET /api/v1/books?page=1&per_page=20`
* **Filtered & paginated member loans:** `GET /api/v1/members/3/loans?status=overdue&page=1&per_page=10`
* **Versioning classification:** Adding optional query parameters (`?page=`, `?per_page=`, `?status=`) to an existing `/api/v1/` endpoint is a **non-breaking change** because existing clients that omit those parameters continue to receive valid responses without changing their request URLs or response parsing logic.

---

## Reflection

A top-level `/api/v1/loans/<id>` route is valuable because every loan has its own globally unique primary key, allowing staff or clients to look up, renew, or return a loan directly without first querying which member borrowed it. A client prefers the nested `/api/v1/members/<id>/loans` route when displaying a specific member's borrowing history or issuing a new loan scoped to that member, and prefers the top-level `/api/v1/loans/<id>` route when scanning a loan receipt/barcode or listing all overdue loans across the entire library (`GET /api/v1/loans?status=overdue`).
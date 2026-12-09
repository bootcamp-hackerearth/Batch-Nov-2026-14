### 1. Classify the changes
---

|Change	                                         |  Classification	|  Justification                                                   |
|------------------------------------------------|------------------|------------------------------------------------------------------|
|Adding optional publisher field	             |  NON-BREAKING	|  Existing clients can ignore the new field to the book response. |
|Renaming title to book_title	                 |  BREAKING	    |  Existing clients expecting title will fail.                     |
|Adding /api/v1/books/{id}/reviews endpoint	     |  NON-BREAKING	|  Existing endpoints remain unchanged.                            |
|Changing available from boolean to string enum	 |  BREAKING	    |  Existing clients expecting true/false will fail.                |

### 2. Design the v2 URLs for breaking changes
---
#### Change 1: Rename `title` to `book_title`
* **Old API:** `GET /api/v1/books/1`
* **New API:** `GET /api/v2/books/1`
* **New response:**
```json
{
  "id": 1,
  "book_title": "Python Programming"
}
```

#### Change 2: Change `available` from boolean to string enum
* **Old API:** `GET /api/v1/books/1`
```json
{
  "available": true
}
```
* **New API:** `GET /api/v2/books/1`
* **New response:**
```json
{
  "availability": "AVAILABLE"
}
```
* **Possible enum values:**
  * `AVAILABLE`
  * `BORROWED`
  * `RESERVED`


Deprecation plan for v1
------------------------
When v2 is introduced, v1 should continue working for existing clients during a migration period.
The API team should announce the v1 deprecation date, provide migration documentation, and give clients sufficient time to move to v2. After the announced sunset date, v1 can be retired.


### 4. Design note – Why start with /api/v1/?
---------------------------------------------
Starting with /api/v1/ makes API versioning easier to manage from the beginning. When breaking changes are introduced, a new version such as /api/v2/ can be created without disrupting existing clients. It also allows different clients to migrate at different times. This improves backward compatibility and makes API maintenance easier.
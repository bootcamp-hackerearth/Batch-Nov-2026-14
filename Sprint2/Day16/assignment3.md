### 1. RESTful URL scheme for library
---
### Books API
|Method |	URL	              |   Purpose	             |  Status code |
|-------|---------------------|--------------------------|--------------|
|GET	| /api/v1/books	      |  List all books	         |  200         |
|GET	| /api/v1/books/{id}  |	 Get one book	         |  200         |
|POST   | /api/v1/books	      |  Create a book	         |  201         |
|PUT	| /api/v1/books/{id}  |	 Replace a book	         |  200         |
|PATCH  | /api/v1/books/{id}  |	 Partially update a book |  200         |
|DELETE | /api/v1/books/{id}  |	 Delete a book	         |  204         |

### Members API
|Method	|   URL	                |   Purpose	               | Status code |
|-------|-----------------------|--------------------------|-------------|
|GET	| /api/v1/members	    |  List all members	       | 200         |
|GET	| /api/v1/members/{id}  |  Get one member	       | 200         |
|POST	| /api/v1/members	    |  Create a member	       | 201         |
|PUT	| /api/v1/members/{id}  |  Replace member details  | 200         |
|PATCH	| /api/v1/members/{id}  |  Partially update member | 200         |
|DELETE	| /api/v1/members/{id}  |  Delete a member	       | 204         |

### Loans API
|Method    |	URL	                               |     Purpose	            | Status code  |
|----------|---------------------------------------|----------------------------|--------------|
|GET	   |  /api/v1/loans	                       | List all loans	            | 200          |
|GET	   |  /api/v1/loans/{id}	               | Get one loan	            | 200          |
|POST      |  /api/v1/members/{id}/loans	       | Create a loan for a member	| 201          |
|GET	   |  /api/v1/members/{id}/loans	       | Get member's loans	        | 200          |
|GET	   |  /api/v1/members/{id}/loans/{loan_id} | Get a specific member loan	| 200          |
|DELETE    |  /api/v1/loans/{id}	               | Delete a loan	            | 204          |


### 3. Rewrite the BAD URL scheme
---
|Bad URL	            | Correct RESTful URL	     |    Reason                   |
|-----------------------|----------------------------|-----------------------------|
|GET /getBooks	        | GET /api/v1/books	         |  Removed action word        |
|POST /addNewBook	    | POST /api/v1/books	     |  POST creates a resource    |
|POST /removeBook?id=4	| DELETE /api/v1/books/4	 |  DELETE removes a resource  |
|GET /book/4/getLoans	| GET /api/v1/books/4/loans	 |  Uses a nested resource     |
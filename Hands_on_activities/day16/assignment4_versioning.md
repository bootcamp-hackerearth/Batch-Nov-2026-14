# Assignment 4: API Versioning and Breaking Changes

## 1. Change Classification & Justification

* **(a) Adding an optional `'publisher'` field to the book response — NON-BREAKING**  
  Existing clients reading known keys (`id`, `title`, `author`) will continue working unaffected while safely ignoring the newly added JSON key.
* **(b) Renaming `'title'` to `'book_title'` — BREAKING**  
  Existing clients expecting `book['title']` will fail with a `KeyError` or receive `None`/`undefined` because the original field no longer exists.
* **(c) Adding a new `GET /api/v1/books/<id>/reviews` endpoint — NON-BREAKING**  
  Introducing a brand-new endpoint adds additive functionality without altering the URL, method, payload, or status codes of any existing `/api/v1/` routes.
* **(d) Changing `'available'` from a boolean (`true`/`false`) to a string enum (`"in_stock"`/`"checked_out"`) — BREAKING**  
  Changing a field's data type breaks client-side type assumptions and conditional logic (for instance, in Python `bool("checked_out")` evaluates to `True`, silently inverting availability checks).

---

## 2. Migration & Deprecation Plan for Breaking Changes

### Change (b): Renaming `'title'` to `'book_title'`
* **Required v2 URL:** `GET /api/v2/books` and `GET /api/v2/books/<id>`
* **Deprecation Plan for v1:** Keep `/api/v1/books` and `/api/v1/books/<id>` running side-by-side with `/api/v2/` returning the original `'title'` field for a 6-month deprecation window. Communicate the sunset date immediately via developer release notes, API documentation banners, and HTTP `Deprecation` response headers before retiring the v1 routes.

### Change (d): Changing `'available'` from `bool` to string enum
* **Required v2 URL:** `GET /api/v2/books` and `GET /api/v2/books/<id>`
* **Deprecation Plan for v1:** Continue serving `'available'` as a boolean on `/api/v1/books` and `/api/v1/books/<id>` for 6 months while new clients adopt `/api/v2/` with the string enum. Notify API consumers via changelog announcements and automated deprecation headers so all integrations migrate before v1 is decommissioned.

---

## 3. Design Note: Why Start at `/api/v1/` Tomorrow?

Starting every Flask route at `/api/v1/` from day one costs zero extra effort now, whereas retrofitting a version prefix onto an unversioned API later forces every existing client to rewrite all of its URLs at once. Even though no `v2` is planned today, requirements inevitably evolve as new features, field renames, or validation rules emerge. Having `/api/v1/` in place from the beginning ensures that `/api/v2/` can eventually run side-by-side with `v1` without disrupting active clients (including our own Sprint 4 Flask client).

---

## Stretch: Deprecation & Sunset Headers

```http
HTTP/1.1 200 OK
Content-Type: application/json
Deprecation: true
Sunset: Wed, 01 Jul 2026 00:00:00 GMT
Link: </api/v2/books>; rel="successor-version"
# Assignment 4 - Versioning

## 1. Classification
- (a) Add optional `publisher` field: **NON-BREAKING** - old clients just ignore the extra field.
- (b) Rename `title` to `book_title`: **BREAKING** - clients reading `title` will now fail.
- (c) Add GET /api/v1/books/<id>/reviews: **NON-BREAKING** - a new endpoint affects nobody existing.
- (d) `available` boolean -> string enum: **BREAKING** - the field's type changed, so old parsing code breaks.

## 2. v2 URLs and deprecation plan
- (b) and (d) need: `GET /api/v2/books` and `GET /api/v2/books/<id>`
- Plan: v1 keeps running unchanged for 6 months after v2 launches. We announce this by email and a `Deprecation` header on v1 responses, then remove v1 only after the sunset date.

## 3. Design note
We should start at /api/v1/ even with no v2 planned because adding a version later means changing every URL that clients already use. Starting versioned costs nothing today. It also gives us a safe way to make breaking changes later without breaking existing clients, including our own Sprint 4 Flask Client.

## Reflection
From the client's view, a renamed field means the old name is gone, so their code looking for `title` finds nothing - exactly the same failure as if the field were deleted.

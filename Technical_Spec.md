# Technical Specification: Product Collections

## 1. Product Overview
**Idea**: Users should be able to save products to personalized collections and share them with other users.

**Objective**: Enable a scalable, secure, and user-friendly feature to create, manage, and share curated product lists within the platform.

**Core Features**:
- Create, Read, Update, Delete (CRUD) personalized collections.
- Add or remove products from collections.
- Set collection visibility (Private, Public, Shared via link).
- Generate shareable links for collections.
- View collections shared by others.

**Target Audience**: Shoppers looking to organize items for future purchase or share lists/gift ideas with friends and family.

---

## 2. User Stories & Acceptance Criteria

**Story 1: Create a Collection**
As a user, I want to create a new collection with a custom name and description so that I can organize products I like.
*Acceptance Criteria:*
- User can input a `title` (max 50 chars) and `description` (optional, max 200 chars).
- System creates an empty collection associated with the user's account.
- User is shown a success message and redirected to the new collection.

**Story 2: Add Product to Collection**
As a user, I want to save a product to one of my collections from the product detail page so that I can easily find it later.
*Acceptance Criteria:*
- A "Save to Collection" button is available on product pages.
- Clicking the button presents a list of existing collections and an option to create a new one.
- Adding the product updates the collection in real-time.
- Duplicate products in the same collection are either ignored or increment a quantity counter.

**Story 3: Manage Collection Privacy**
As a user, I want to change the privacy setting of my collection (Private or Public) so that I can control who sees my saved items.
*Acceptance Criteria:*
- Collections default to 'Private'.
- User can toggle privacy settings from the collection management page.
- 'Private' collections are only visible to the owner.
- 'Public' collections are visible to anyone with the link.

**Story 4: Share a Collection**
As a user, I want to generate a shareable link for my public collection so that I can send it to my friends.
*Acceptance Criteria:*
- A "Share" button is available on public collections.
- Clicking "Share" copies a unique URL to the clipboard.
- Accessing the URL displays the collection in a read-only view for non-owners.

**Story 5: Remove Product from Collection**
As a user, I want to remove a product from my collection so that I can keep my list relevant.
*Acceptance Criteria:*
- A "Remove" button/icon is visible next to each product in the collection view.
- Removing a product requires no page reload (optimistic UI update).
- The product is permanently removed from the specific collection upon success.

---

## 3. REST API Contract

### `POST /api/v1/collections`
Creates a new collection.
**Request Body**:
```json
{
  "title": "Summer Outfits",
  "description": "My favorites for the beach.",
  "visibility": "private"
}
```
**Response (201 Created)**:
```json
{
  "id": "col_123abc",
  "title": "Summer Outfits",
  "visibility": "private",
  "createdAt": "2026-05-28T12:00:00Z"
}
```

### `GET /api/v1/collections/{id}`
Retrieves a collection (if public or owned by user).
**Response (200 OK)**:
```json
{
  "id": "col_123abc",
  "title": "Summer Outfits",
  "ownerId": "usr_456def",
  "products": [
    {"productId": "prod_789", "name": "Sunglasses", "price": 25.00}
  ]
}
```

### `POST /api/v1/collections/{id}/items`
Adds a product to the collection.
**Request Body**:
```json
{
  "productId": "prod_789"
}
```
**Response (200 OK)**

### `DELETE /api/v1/collections/{id}/items/{productId}`
Removes a product from the collection.
**Response (204 No Content)**

### `PATCH /api/v1/collections/{id}`
Updates collection metadata (e.g., visibility, title).
**Request Body**:
```json
{
  "visibility": "public"
}
```
**Response (200 OK)**

---

## 4. Architecture Decision Records (ADR)

### ADR 1: Use of Graph Database vs. Relational Database for Collections
**Status:** Accepted
**Context:** We need to store users, products, and collections, along with the relationships between them. Sharing features might eventually expand to "users following users" or "users following collections."
**Decision:** We will use a Relational Database (PostgreSQL) rather than a Graph Database.
**Rationale:** While graph structures are good for deep social networking features, our current model is simple (User -> creates -> Collection -> contains -> Products). PostgreSQL can easily handle these relationships with high performance using junction tables. It reduces operational complexity and overhead compared to introducing a new DB technology like Neo4j just for this feature.
**Consequences:** Easier setup. Might require careful indexing on junction tables (e.g., `collection_products`) if the data grows into billions of rows.

### ADR 2: Shareable Link Generation Strategy
**Status:** Accepted
**Context:** Need a secure way for users to share collections without exposing internal database sequential IDs, minimizing scraping or guessing of other collections.
**Decision:** We will use NanoID to generate unique, 12-character alphanumeric public identifiers for collections upon creation.
**Rationale:** NanoID is fast, URL-friendly, and collision-resistant. It prevents enumeration attacks (where an attacker increments an ID to find other collections) unlike standard auto-incrementing integer IDs. UUIDv4 is an alternative but results in longer URLs that are less attractive when shared.
**Consequences:** We must index the DB on this string-based `public_id` column for fast lookups when loading shared pages.

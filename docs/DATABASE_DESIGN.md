# Database design

The four applications use PostgreSQL through Django's ORM. Primary keys are generated bigint identifiers except that the company profile's identifier is fixed to 1.

```mermaid
erDiagram
  STORE ||--o{ CATEGORY : contains
  CATEGORY ||--o{ PRODUCT : classifies
  PRODUCT ||--o{ PRODUCT_IMAGE : has
  QUOTATION_REQUEST ||--|{ QUOTATION_ITEM : groups
  PRODUCT o|--o{ QUOTATION_ITEM : references
```

| Model | Fields and integrity |
| --- | --- |
| Store | Name (100 chars), unique indexed slug, description, banner and card image paths, indexed active flag, small positive display order, created/updated timestamps |
| Category | Store FK, name (100 chars), slug, description, optional image, active flag, created/updated timestamps. Store and slug together are unique. |
| Product | Category FK, name (150 chars), unique indexed slug (160 chars), short and full descriptions, optional main image, nullable decimal price (12 digits, 2 decimal places), currency code, selling unit, indexed availability, active/featured flags, created/updated timestamps. Price must be nonnegative. A composite index supports featured/public selection. |
| ProductImage | Product FK, required image path, alt text (150 chars), small positive display order and creation timestamp |
| QuotationRequest | Unique indexed 35-character reference, name (150 chars), phone, optional email, message, preferred contact channel, indexed status, administrative notes and created/updated timestamps |
| QuotationItem | Quotation FK, nullable Product FK, item name/unit snapshots, decimal quantity (9 digits, 2 decimal places), and optional 250-character line notes. Quantity is positive. Each live product appears at most once per quotation. |
| CompanyInformation | Singleton ID constraint, name, logo, address, phone, WhatsApp, email, about text, selling points, optional social and map URLs, and created/updated timestamps |
| QuotationThrottle | HMAC fingerprint, indexed ten-minute window, request count, unique fingerprint plus window. No raw IP address is written to this table. |

Category protects its store from deletion. Product protects its category. Deleting a product cascades to gallery records and sets quotation item product IDs to null. Item name and unit snapshots survive deletion and renaming. Deleting a quotation cascades to its items. Database image record deletion and physical media cleanup are separate operations. Django provides indexes on foreign keys.

Initial migrations are checked in. For schema changes, reproduce the changes locally with `makemigrations`, review generated operations, run tests on a separate database, take backups and apply migrations in staging before production.

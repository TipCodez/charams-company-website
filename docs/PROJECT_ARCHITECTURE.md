# Project architecture

The browser sends form or navigation requests to Django. URL routing selects the appropriate view. Views use the ORM to query PostgreSQL and return rendered HTML. JavaScript handles responsive navigation, slideshow controls and the quotation form's dynamic product rows.

```mermaid
flowchart TD
  UI["Customer and staff browsers"] --> ROUTES["Django URLs and middleware"]
  ROUTES --> READ["Catalogue and company views"]
  ROUTES --> WRITE["Quotation form validation"]
  ROUTES --> ADMIN["Django Admin and permissions"]
  READ --> DB[("PostgreSQL")]
  WRITE --> DB
  ADMIN --> DB
  ADMIN --> MEDIA["Persistent image storage"]
```

| App | Ownership |
| --- | --- |
| Core | Company profile, company pages, WhatsApp link helper, SEO routes, structured-data builders and seed command |
| Stores | Store and category models plus their admin and illustration fallback |
| Products | Public visibility rules, catalogue filters, detail view and image gallery |
| Enquiries | Validated forms, atomic quotation writes, workflow statuses and staff review |

A product belongs to exactly one store through its category. Store and catalogue pages use the same public product query. Product detail links preselect an item on the shared quotation form. Products from different stores can appear on the same quotation. Related catalogue objects are joined in public queries, and gallery images are prefetched on detail views. Media paths use random filenames and are stored separately from versioned static assets.

The form validates selected products and quantities, verifies catalogue visibility again under row locks, and writes the parent and item rows in one transaction. A redirect shows the reference from the customer's session. Staff review submissions through Django Admin. The workflow tracks statuses and internal notes, while staff send quotations through their own communications channels.

# URL and form reference

The application exposes server-rendered Django views and HTML forms. There are no public JSON API endpoints.

| Method and route | Input and result |
| --- | --- |
| GET `/` | Homepage with stores and published featured products |
| GET `/about/`, `/contact/`, `/stores/` | Company and store overview pages |
| GET `/stores/<slug>/` | Scoped catalogue, or 404 for missing/inactive stores. Seeded slugs are `timber`, `electrical`, `cold-store` and `plumbing`. |
| GET `/products/` | Optional `q`, `store` slug, `category` numeric ID, `availability`, `sort` and `page`. Sort values are `name`, `newest`, `price-low`, and `price-high`. Availability values are `in_stock`, `contact`, and `out_of_stock`. Store detail pages take the same filters except `store`. |
| GET `/products/<slug>/` | Published product details and optional WhatsApp link, or 404 |
| GET `/quote/?product=<slug>` | Displays form and optionally prefills one eligible product |
| POST `/quote/` | CSRF-protected enquiry. On success, 302 redirects to confirmation. Invalid data renders field errors. Attempts over the rate limit return 429. |
| GET `/quote/received/` | Session-scoped quotation reference or redirect to the quotation form. Browser cache disabled. |
| GET `/robots.txt`, `/sitemap.xml` | Crawl directives and a sitemap of published content |
| GET/POST `/admin/` and child routes | Staff login and permission-checked administration |

Quotation fields include `customer_name`, `phone`, `email`, `preferred_contact_method` and `message`. The rendered form includes a CSRF token, a hidden honeypot and Django's `form-TOTAL_FORMS` / `form-INITIAL_FORMS` fields. Each indexed item uses `form-N-product`, `form-N-quantity`, optional `form-N-customer_notes` and optional `form-N-DELETE`.

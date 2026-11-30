# Project completion report

## Delivered

- Responsive website with a store slideshow, four independently browsable stores, company pages, Open Graph and Twitter metadata, JSON-LD structured data, sitemap and robots directives.
- Database-backed catalogue with media, search, store/category/availability filters, sorting, pagination and product details. Owner-supplied Cold Store, Electrical Store and Plumbing Store lists are available through repeatable importers that add 148, 530 and 258 products respectively without inventing prices or stock status.
- Multi-product quotations with fractional quantities, unique references, product snapshots, session-scoped confirmation and six staff-managed workflow statuses.
- Company-configurable WhatsApp links, admin management, image validation and role-based access to customer information.
- Four Django apps, initial PostgreSQL migrations, repeatable company and store seeding, a rate-limit cleanup command and the setup, user and deployment documentation.

## Verification

| Check | Outcome |
| --- | --- |
| PostgreSQL 17.12 and Django 5.2.19 | Initial migrations applied and the store seed run repeatedly |
| Django test suite | 29 tests passed in the isolated SQLite development database on 28 November 2026. The earlier 21-test baseline passed in the separate PostgreSQL test database; rerun the expanded suite in PostgreSQL after configuring the local password. |
| Django system checks | No issues with development settings |
| Migration drift | No model changes without migrations |
| Production Django check | Passed with emulated HTTPS proxy settings and HSTS options enabled for the test origin |
| WhiteNoise | Collected assets, hashed asset URL, immutable cache header and HTTPS redirect verified |
| Browser checks | Chromium at 1440 px and 390 px covered navigation, slideshow controls, store browsing, catalogue search, two-item quotation submission and confirmation. Admin status changes and a main photo upload were verified in Chromium. The automated suite verified both main photo and gallery uploads. |
| Structured data | Automated tests parse and verify Organization, WebSite, Product, Offer and breadcrumb JSON-LD. Product pages also expose product-specific Open Graph metadata. |
| Directions | The verified Google Maps destination is exposed through structured data, the Contact page and an accessible map-pin control on every public HTML page. |

## Before public launch

- Add the approved logo and store photos, confirmed inventory, categories, availability, selling units and published prices.
- Confirm the address, telephone, WhatsApp, public email, map and social links. WhatsApp link generation was tested with disposable data. Confirm the company's destination number on a real device.
- Provision hosting, TLS, production PostgreSQL and persistent media, then run the deployment steps and verify the real backup and recovery process. The delivered project has not been deployed to a public host.
- Complete final content and device checks. The Windows instructions are provided for installation on the company's computers. Verification here used Linux.

Illustrative photos ship as placeholders. The initial database seed contains no demonstration inventory. Customers see an empty state until staff publish products. Quotations appear in Admin, and staff send replies manually. Checkout, payments and outbound email notifications are outside this version's workflow. For a substantially larger catalogue, consider replacing the quotation product dropdown with a searchable selector and monitoring catalogue query performance.

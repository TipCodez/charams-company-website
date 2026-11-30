# Development checklist

Last reviewed: 27 November 2026.

## Application foundation

- [x] Django project separated into core, stores, products and enquiries applications.
- [x] Environment-based SQLite development and PostgreSQL production configuration, plus security, static-file and media settings.
- [x] Initial migrations for all project models.
- [x] Repeatable company profile and four-store seed command.
- [ ] Configure `POSTGRES_PASSWORD` on this workstation and rerun the expanded test suite in PostgreSQL.

## Catalogue and store management

- [x] Four independently addressable store pages.
- [x] Admin-managed stores, categories, products, main images and galleries.
- [x] Public visibility rules for inactive stores, categories and products.
- [x] Search, store/category/availability filters, sorting and pagination.
- [x] Optional GHS prices, configurable selling units and availability states.
- [x] Owner-supplied Cold Store inventory imported repeatably with 148 products, source-specific units, no invented prices and availability confirmation.
- [x] Owner-supplied Electrical Store inventory imported repeatably with 530 products, categorized selling units, no invented prices and availability confirmation.
- [x] Owner-supplied Plumbing Store inventory imported repeatably with 258 products, six product categories, no invented prices and availability confirmation.

## Quotations and contact

- [x] Multi-product quotation form with fractional quantities and product notes.
- [x] Unique references and product-name/selling-unit snapshots.
- [x] Confirmation flow, Django Admin workflow and staff permission checks.
- [x] CSRF protection, honeypot validation and database-backed rate limiting.
- [x] Centralized configurable WhatsApp links for general, product and quotation enquiries.

## Interface, accessibility and SEO

- [x] Responsive navy, white and gold interface with four-store hero slideshow.
- [x] Keyboard focus, skip link, visible labels, 44-pixel controls and reduced-motion support.
- [x] Consistent inline SVG store and mobile-navigation icons.
- [x] Unique titles and descriptions, canonical URL support, Open Graph and Twitter metadata.
- [x] Organization, WebSite, Product, Offer and breadcrumb JSON-LD.
- [x] Google Maps directions link with a labeled map-pin control visible on every public page.
- [x] Dedicated Django Admin contact section for verified phone, WhatsApp, email and map updates, with public-link propagation covered by tests.
- [x] Sitemap and robots directives.
- [ ] Replace illustrative images and the logo with approved company assets.
- [ ] Confirm final company contact details, map and social links.
- [ ] Complete final browser/device review after approved content is loaded.

## Verification and release

- [x] Django system check passes.
- [x] Production deployment check passes with emulated HTTPS settings.
- [x] Migration-drift check reports no changes.
- [x] Static files collect successfully.
- [x] All 29 automated tests pass in the isolated SQLite development database.
- [ ] Rerun all 29 tests against the configured PostgreSQL test database.
- [ ] Provision hosting, TLS, production PostgreSQL and persistent media storage.
- [ ] Verify backup and restore procedures on the selected host.
- [ ] Obtain owner approval before public deployment.

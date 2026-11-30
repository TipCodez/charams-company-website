# Admin user guide

## Sign in and delegate access

Visit `/admin/` and use the account created during installation. A superuser can manage all site data and users. Create individual staff accounts in **Users**, tick **Staff status**, and assign permissions through **Groups**. Superuser access is suitable for the site owner and a small set of administrators.

- **Catalogue managers** need store, category and product permissions for the changes they perform. Give them view permissions on related models and gallery add/change/delete permissions if they maintain additional product images.
- **Quotation staff** need **Can view quotation request** and **Can change quotation request**. This opens customer details and requested products and permits status and internal-note changes. Reserve quotation deletion permission for authorized administrators.
- **Company editors** need company-information view/change permissions. Keep customer-data permissions restricted to staff handling enquiries.

## Maintain the catalogue

1. Open **Stores** to edit a seeded store or choose **Add store**. Set its name, slug, introduction, display order, card photograph and banner. Deactivating a store hides its products.
2. Under **Categories**, assign each category to its store. Use **Active** when it is ready.
3. Under **Products**, select the category, enter the name and descriptions, and set the selling unit and availability. Leave price blank to display **Price on request**. The default currency is GHS.
4. Upload a main photo and add gallery images with descriptive alternative text. Images must be JPEG, PNG or WebP, no larger than 5 MB and 20 megapixels. Crop and compress full-size camera photos before uploading.
5. Set **Active** to publish a product. Set **Featured** to include it in the homepage's featured selection. Open its public page to verify the result.

## Handle quotations

Open **Quotation requests**. Search by reference, name, phone or email, or filter by status. Open the request and review its items and quantities. Respond using the customer's preferred channel. Update the status to Pending, Reviewed, Quotation Sent, Accepted, Rejected or Completed as appropriate, and leave private internal notes when needed.

## Update company information

Open **Company information**, then open the single CHARAMS record. The **Contact details** section contains the public phone, WhatsApp, email and Google Maps URL. Update the verified values and choose **Save**; the footer, Contact page, WhatsApp buttons and directions control update immediately. Add WhatsApp as digits only, including the country code. For Ghana, enter the verified international number starting with `233` and omit the local leading zero. Test the resulting telephone, email and WhatsApp links on a phone.

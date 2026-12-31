# Ready Delight reference workbook

One CSV per Google Sheets tab. This is the instructor's reference dataset: every expected output in the Phase 3 slides and lesson plans is checked against it.

| File | Rows | Notes |
|---|---|---|
| `Products.csv` | 10 | 3 products below reorder level: PRD-002, PRD-004, PRD-007 |
| `Customers.csv` | 20 | 12 individual, 5 shop, 3 wholesaler; Lagos zones |
| `Orders.csv` | 15 | Pricing follows the course rules (10% at 11–50 units, 15% at 51+, +5% wholesaler) |
| `Order_Items.csv` | 26 | Linked to Orders and Products by ID |
| `Suppliers.csv` | 5 | `.example` email addresses only |
| `Inventory_Log.csv` | 10 | Restocks, sales and one adjustment |

## Build the workbook

1. Create a Google Sheet called **Ready Delight Workbook**.
2. For each CSV: add a tab with the same name (no `.csv`), then **File → Import → Upload → Replace current sheet**.
3. Keep row 1 as headers, exactly as they are. The workflows match columns by header name.

Students build their own workbook in Module 1. They can import `Products.csv` and `Suppliers.csv` to save class time, and add their own customers and orders as homework.

All names, phone numbers and email addresses are fictional.

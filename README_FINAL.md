# LegalEase - Final Advocate Case & Appointment Management System

## Main modules
- Public LegalEase website and practice-area pages
- Client registration, login, forgot password and profile
- Public Contact form with registered-user auto-fill when logged in
- Client appointment booking
- Two appointment modes: New Case and Existing Case
- Existing Case form auto-fills the selected case type, case title, case number and previous description
- Registered client name, email, mobile and address auto-fill on appointments
- Admin appointment management with Pending -> Approved/Rejected workflow
- Payment request workflow after approval
- Advocate-generated payment code
- UPI intent payment link
- Bank transfer payment option
- Cash / Offline payment option
- Transaction/reference number and proof upload
- Admin payment verification -> appointment automatically becomes Completed
- Payment correction/rejection workflow
- Client payment page and payment status in My Appointments
- Case management, hearings, documents and notifications
- Reports page with search, status filter, case-type filter, date range, sorting, Print and CSV export
- Detailed case report with client, case, hearings, documents, appointments and payment status
- Responsive admin/client pages

## Payment workflow
1. Client submits an appointment.
2. Admin approves it.
3. Admin opens the appointment and creates a payment request with amount and payment method/details.
4. The system generates a unique payment code.
5. Client sees Pay Now from My Appointments and opens the payment page.
6. Client can use UPI intent, bank transfer, or cash/offline payment and submits the transaction/reference details.
7. Admin reviews the submission.
8. Admin verifies the payment.
9. The system changes payment status to Verified and appointment status to Completed automatically.
10. If proof/reference needs correction, admin can reject the payment submission; the appointment returns to Payment Pending and the client can submit again.

## Two appointment modes
### New Case Appointment
Used for a legal matter that does not yet exist as a case in the client's account.

### Existing Case Appointment
The client selects one of their existing cases. The form automatically fills the case type, case title, case number and previous case description. The client can edit the appointment-specific description/update before submitting.

## Reports
The Reports page supports:
- all cases table
- search
- live keyword filter
- status filter
- case type filter
- filing date from/to
- sort by newest, oldest, case ID or client
- reset filters
- Print / Save as PDF from the browser print dialog
- CSV export of currently visible filtered cases
- individual complete case report pages

## Windows setup
1. Keep MongoDB running locally.
2. Open the LegalEase folder.
3. Run `SETUP_LEGALEASE.bat` once.
4. Run `START_LEGALEASE.bat` to start Flask.
5. Open `http://127.0.0.1:5000`

Manual setup is also supported:
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

## Environment
The supplied `.env` uses:
- MongoDB: `mongodb://localhost:27017/`
- Database: `advocate_db`
- Flask secret key
- Admin username/password

Change the secret/admin credentials before deploying beyond a local college demo.

## MongoDB collections
- users
- appointments
- cases
- hearings
- contacts
- notifications
- documents
- availability_settings
- blocked_dates
- payment_settings

## Current validation performed
- Python syntax compilation for project Python source
- Jinja syntax parsing for all templates
- JavaScript syntax checks for modified inline scripts and appointment JavaScript
- Flask route registration smoke test (98 routes registered)
- Appointment existing-case booking logic smoke test with a mocked data layer
- Payment request / verification workflow smoke test with a mocked data layer
- Client payment submission workflow smoke test with a mocked data layer

The test environment used for validation did not have a live MongoDB server running, so a live database transaction test must be done on the laptop after starting MongoDB.

## Important
The payment module is a controlled UPI/bank/offline proof-and-verification workflow. It does not claim to be a third-party payment-gateway integration such as Razorpay or Stripe. A real gateway requires the merchant account credentials and gateway-specific webhook configuration.

# CampusCart

**An integrated campus e-business platform for Uganda Christian University (UCU).**

CampusCart replaces WhatsApp statuses, noticeboards and social media groups with one trusted marketplace for second-hand textbooks, electronics and hostel equipment:

- **Verified students only.** Accounts need a confirmed `@ucu.ac.ug` email address.
- **Mobile money checkout.** MTN Mobile Money and Airtel Money (simulated in the prototype).
- **Escrow.** Money is held until the buyer inspects and approves the item at a campus safe zone.
- **Vendor tools.** Inventory, order routing, sales reconciliation and automated payouts.

> This is a student project prototype with sample data. Payments are simulated. It is not an official UCU service.

## Run it locally

1. Install Python 3.12 and PostgreSQL 16, and create a database called `campuscart`.
2. Copy `.env.example` to `.env` and adjust `DATABASE_URL` and `SECRET_KEY`.
3. Install and start:

   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py runserver
   ```

4. Create an administrator with `python manage.py createsuperuser` (use a `@ucu.ac.ug` address).

Verification emails are printed in the terminal while `EMAIL_BACKEND` is the console backend.

## Tests

```bash
python manage.py check
python manage.py test
```

GitHub Actions runs the same checks against PostgreSQL 16 on every push.

## Deploy

`render.yaml` is a Render Blueprint: one web service and one free PostgreSQL database. `build.sh` installs packages, collects static files and runs migrations. Every push to `main` redeploys.

## Progress

See [`docs/PROGRESS.md`](docs/PROGRESS.md) for the day-by-day plan.

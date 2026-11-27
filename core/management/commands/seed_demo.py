"""Load sample users and listings for the demo. Safe to run again: it never duplicates."""

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import User
from catalog.models import Category, Listing

DEMO_PASSWORD = "cart12345"

# Fictional people. Phone numbers are sample values only.
USERS = [
    # email, first, last, phone, residence, is_vendor, shop name, shop description, is_staff
    ("buyer@ucu.ac.ug", "Grace", "Namutebi", "0770000101", "Nsibambi Hall", False, "", "", False),
    ("seller@ucu.ac.ug", "Brian", "Okello", "0770000102", "Tucker Hall", True, "Brian's Book Corner",
     "Second-hand course texts for BSIT, BBA and Education students.", False),
    ("techseller@ucu.ac.ug", "Sarah", "Atim", "0750000103", "Mukono town hostel", True, "Atim Gadgets",
     "Tested laptops, phones and accessories. Everything checked before sale.", False),
    ("hostelseller@ucu.ac.ug", "David", "Mugisha", "0750000104", "Kinyama hostel", True, "Moving-Out Sale",
     "Final-year student selling hostel kit before graduation.", False),
    ("admin@ucu.ac.ug", "Campus", "Admin", "0770000100", "", False, "", "", True),
]

LISTINGS = [
    # seller email, category slug, title, condition, price, quantity, description
    ("seller@ucu.ac.ug", "textbooks", "Database System Concepts (7th edition)", "GOOD", 45000, 2,
     "Silberschatz, Korth and Sudarshan. Used for Database Systems I and II. Light pencil notes in chapter 3."),
    ("seller@ucu.ac.ug", "textbooks", "Calculus: Early Transcendentals", "LIKE_NEW", 60000, 1,
     "Stewart, 8th edition. Barely used, no highlighting."),
    ("seller@ucu.ac.ug", "textbooks", "Principles of Marketing", "FAIR", 25000, 3,
     "Kotler and Armstrong. Cover worn but all pages intact. Good for BBA year 1."),
    ("seller@ucu.ac.ug", "textbooks", "Introduction to Algorithms", "GOOD", 70000, 1,
     "CLRS 3rd edition. Essential for Data Structures and Algorithms."),
    ("techseller@ucu.ac.ug", "electronics", "HP EliteBook 840 G3 laptop", "GOOD", 950000, 1,
     "Core i5, 8 GB RAM, 256 GB SSD, Windows 11. Battery lasts about 4 hours. Charger included."),
    ("techseller@ucu.ac.ug", "electronics", "Lenovo ThinkPad T470", "LIKE_NEW", 1100000, 1,
     "Core i5 7th gen, 8 GB RAM, 512 GB SSD. Backlit keyboard. Comes with a laptop bag."),
    ("techseller@ucu.ac.ug", "electronics", "65 W USB-C laptop charger", "NEW", 55000, 5,
     "Universal USB-C charger for HP, Lenovo and Dell laptops. Still in the box."),
    ("techseller@ucu.ac.ug", "electronics", "Scientific calculator (Casio fx-991ES)", "GOOD", 35000, 2,
     "Works perfectly. Allowed in UCU exams."),
    ("hostelseller@ucu.ac.ug", "hostel-equipment", "4-inch foam mattress (single)", "GOOD", 80000, 1,
     "Clean, no tears, used for one year. Fits standard hostel beds."),
    ("hostelseller@ucu.ac.ug", "hostel-equipment", "Electric kettle 1.7 L", "LIKE_NEW", 30000, 1,
     "Stainless steel, boils fast. Used for one semester."),
    ("hostelseller@ucu.ac.ug", "hostel-equipment", "Standing fan", "GOOD", 65000, 1,
     "Three speeds, oscillates. Perfect for hot afternoons."),
    ("hostelseller@ucu.ac.ug", "other", "Graduation gown hire set", "GOOD", 40000, 2,
     "Gown and hood for the next graduation. Dry-cleaned."),
]


class Command(BaseCommand):
    help = "Create demo users and listings. Every demo password is %s." % DEMO_PASSWORD

    @transaction.atomic
    def handle(self, *args, **options):
        users = {}
        for email, first, last, phone, residence, vendor, shop, about, staff in USERS:
            user, created = User.objects.get_or_create(email=email, defaults={
                "first_name": first, "last_name": last, "phone": phone, "residence": residence,
                "email_verified": True, "is_vendor": vendor, "shop_name": shop, "shop_description": about,
                "is_staff": staff, "is_superuser": staff,
            })
            if created:
                user.set_password(DEMO_PASSWORD)
                user.save()
            users[email] = user

        categories = {c.slug: c for c in Category.objects.all()}
        made = 0
        for email, slug, title, condition, price, quantity, description in LISTINGS:
            _, created = Listing.objects.get_or_create(seller=users[email], title=title, defaults={
                "category": categories[slug], "condition": condition, "price": price,
                "quantity": quantity, "description": description,
            })
            made += created

        self.stdout.write(self.style.SUCCESS(
            f"Demo data ready: {len(users)} users, {made} new listings. Password for every demo user: {DEMO_PASSWORD}"
        ))

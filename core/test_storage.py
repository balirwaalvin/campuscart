"""Tests for photo storage on Cloudflare R2, photo clean-up and the demo cover images."""

import io

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from accounts.models import User
from catalog.images import prepare_photo
from catalog.models import Category, Listing
from config.storage import r2_storage

H = {"HTTP_HOST": "localhost"}
R2_ENV = {"R2_ACCOUNT_ID": "abc123", "R2_BUCKET": "campuscart-media",
          "R2_ACCESS_KEY_ID": "key", "R2_SECRET_ACCESS_KEY": "secret"}


def photo_upload(size=(3000, 2000), mode="RGB", fmt="JPEG", exif=True, name="phone.jpg"):
    image = Image.new(mode, size, "teal")
    buffer = io.BytesIO()
    kwargs = {}
    if exif:
        data = Image.Exif()
        data[0x010F] = "PhoneMaker"  # Make
        data[0x8825] = {2: (0.0, 21.0, 0.0)}  # GPS latitude
        kwargs["exif"] = data
    image.save(buffer, format=fmt, **kwargs)
    return SimpleUploadedFile(name, buffer.getvalue(), content_type=f"image/{fmt.lower()}")


class R2SettingsTests(TestCase):
    def test_not_configured_without_keys(self):
        self.assertIsNone(r2_storage({}))
        self.assertIsNone(r2_storage({**R2_ENV, "R2_SECRET_ACCESS_KEY": ""}))

    def test_private_bucket_uses_signed_links(self):
        config = r2_storage(R2_ENV)
        options = config["OPTIONS"]
        self.assertEqual(config["BACKEND"], "storages.backends.s3.S3Storage")
        self.assertEqual(options["endpoint_url"], "https://abc123.r2.cloudflarestorage.com")
        self.assertEqual(options["region_name"], "auto")
        self.assertTrue(options["querystring_auth"])
        self.assertNotIn("custom_domain", options)
        self.assertFalse(options["file_overwrite"])

    def test_public_domain_gives_plain_links(self):
        options = r2_storage({**R2_ENV, "R2_PUBLIC_DOMAIN": "https://campuscart-media.treez.tech/"})["OPTIONS"]
        self.assertEqual(options["custom_domain"], "campuscart-media.treez.tech")
        self.assertFalse(options["querystring_auth"])

    def test_signed_url_points_at_r2(self):
        from storages.backends.s3 import S3Storage
        url = S3Storage(**r2_storage(R2_ENV)["OPTIONS"]).url("listings/2026/11/x.jpg")
        self.assertTrue(url.startswith("https://abc123.r2.cloudflarestorage.com/campuscart-media/listings/"))
        self.assertIn("X-Amz-Signature", url)


class PhotoPreparationTests(TestCase):
    def test_large_photo_resized_and_metadata_removed(self):
        prepared = prepare_photo(photo_upload())
        with Image.open(prepared) as image:
            self.assertEqual(image.format, "JPEG")
            self.assertEqual(max(image.size), 1600)
            self.assertEqual(len(image.getexif()), 0)
        self.assertTrue(prepared.name.endswith(".jpg"))
        self.assertNotIn("phone", prepared.name)

    def test_transparent_png_becomes_jpeg(self):
        prepared = prepare_photo(photo_upload(size=(400, 300), mode="RGBA", fmt="PNG", exif=False, name="x.png"))
        with Image.open(prepared) as image:
            self.assertEqual((image.format, image.mode, image.size), ("JPEG", "RGB", (400, 300)))


class ListingPhotoTests(TestCase):
    def setUp(self):
        self.seller = User.objects.create_user(email="seller@ucu.ac.ug", password="x", email_verified=True,
                                               is_vendor=True, shop_name="Shop", phone="0770000001")
        self.client.force_login(self.seller)
        self.category = Category.objects.get(slug="electronics")

    def post(self, url, photo=None, **extra):
        data = {"title": "Laptop", "category": self.category.pk, "condition": "GOOD", "price": 500000,
                "quantity": 1, "description": "Core i5", **extra}
        if photo is not None:
            data["photo"] = photo
        return self.client.post(url, data, **H)

    def test_uploaded_photo_is_cleaned_before_storage(self):
        self.post(reverse("catalog:create"), photo_upload())
        listing = Listing.objects.get()
        self.assertTrue(listing.photo.name.startswith("listings/"))
        with listing.photo.open() as f, Image.open(f) as image:
            self.assertEqual(max(image.size), 1600)
            self.assertEqual(len(image.getexif()), 0)

    def test_not_an_image_is_rejected(self):
        bad = SimpleUploadedFile("x.jpg", b"not a picture", content_type="image/jpeg")
        response = self.post(reverse("catalog:create"), bad)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Listing.objects.exists())

    def test_replacing_a_photo_deletes_the_old_file(self):
        self.post(reverse("catalog:create"), photo_upload(size=(800, 600)))
        listing = Listing.objects.get()
        old_name = listing.photo.name
        self.post(reverse("catalog:edit", args=[listing.pk]), photo_upload(size=(900, 600)))
        listing.refresh_from_db()
        self.assertNotEqual(listing.photo.name, old_name)
        self.assertFalse(listing.photo.storage.exists(old_name))
        self.assertTrue(listing.photo.storage.exists(listing.photo.name))

    def test_editing_without_new_photo_keeps_it(self):
        self.post(reverse("catalog:create"), photo_upload(size=(800, 600)))
        listing = Listing.objects.get()
        name = listing.photo.name
        self.post(reverse("catalog:edit", args=[listing.pk]), price=450000)
        listing.refresh_from_db()
        self.assertEqual((listing.photo.name, listing.price), (name, 450000))
        self.assertTrue(listing.photo.storage.exists(name))


class DemoCoverTests(TestCase):
    def test_seed_gives_demo_listings_cover_images_once(self):
        call_command("seed_demo", verbosity=0)
        names = set(Listing.objects.values_list("photo", flat=True))
        self.assertEqual(Listing.objects.filter(photo="").count(), 0)
        call_command("seed_demo", verbosity=0)
        self.assertEqual(set(Listing.objects.values_list("photo", flat=True)), names)

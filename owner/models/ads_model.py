# owner/models/ads_model.py

from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify
from django.core.exceptions import ValidationError


# ---------------------------------------
# Master tables (chips / amenities)
# ---------------------------------------

class Amenity(models.Model):
    """
    Optional master amenities (if you want admin controlled amenities list).
    If you don't need it, you can remove this model and keep only AdServiceTag.
    """
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:80] or "amenity"
            slug = base
            i = 1
            while Amenity.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f"{base}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.name


class AdServiceTag(models.Model):
    """
    Step-4 chips:
    Garden, Pool, Balcony, Terrace, Box, Garage, Parking, Cellar, Basement,
    No overlooking, Beautiful view, South-facing
    """
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=80, unique=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name)[:70] or "tag"
            slug = base
            i = 1
            while AdServiceTag.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                i += 1
                slug = f"{base}-{i}"
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


# ---------------------------------------
# Choices / enums
# ---------------------------------------

class AdStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PENDING = "pending", "Pending validation"
    ACTIVE = "active", "Active"
    PAUSED = "paused", "Paused"
    REJECTED = "rejected", "Rejected"
    ARCHIVED = "archived", "Archived"


class AdStep(models.IntegerChoices):
    INFO = 1, "Information"
    DETAILS = 2, "Details"
    PHOTOS = 3, "Photos"
    SERVICES = 4, "Services"
    COMPLETED = 5, "Completed"


class PropertyType(models.TextChoices):
    STUDIO = "studio", "Studio"
    APARTMENT = "apartment", "Apartment"
    HOUSE = "house", "House"
    ROOM = "room", "Room"
    OTHER = "other", "Other"


class RentalType(models.TextChoices):
    FURNISHED = "furnished", "Furnished"
    UNFURNISHED = "unfurnished", "Unfurnished"
    SEMI_FURNISHED = "semi_furnished", "Semi-furnished"
    OTHER = "other", "Other"


class EnergyLabel(models.TextChoices):
    A = "A", "A"
    B = "B", "B"
    C = "C", "C"
    D = "D", "D"
    E = "E", "E"
    F = "F", "F"
    G = "G", "G"
    UNKNOWN = "unknown", "Unknown"


class Orientation(models.TextChoices):
    NORTH = "north", "North"
    SOUTH = "south", "South"
    EAST = "east", "East"
    WEST = "west", "West"
    NORTHEAST = "northeast", "Northeast"
    NORTHWEST = "northwest", "Northwest"
    SOUTHEAST = "southeast", "Southeast"
    SOUTHWEST = "southwest", "Southwest"
    UNKNOWN = "unknown", "Unknown"


# ---------------------------------------
# Draft (Wizard)
# ---------------------------------------

class AdDraft(models.Model):
    """
    Multi-step wizard draft.
    Contains ALL fields required by UI steps (1-4).
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ad_drafts",
    )

    status = models.CharField(max_length=20, choices=AdStatus.choices, default=AdStatus.DRAFT)
    current_step = models.PositiveSmallIntegerField(choices=AdStep.choices, default=AdStep.INFO)

    # Step completion flags
    step_info_completed = models.BooleanField(default=False)
    step_details_completed = models.BooleanField(default=False)
    step_photos_completed = models.BooleanField(default=False)
    step_services_completed = models.BooleanField(default=False)

    # -------------------
    # Step-1 Information
    # -------------------
    title = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)

    # exact address rule: "won't be visible until consent"
    # keep two fields so you can hide exact address publicly
    address = models.CharField(max_length=255, blank=True)         # exact address (private)
    display_address = models.CharField(max_length=255, blank=True) # public address label (optional)
    show_exact_address = models.BooleanField(default=False)

    city = models.CharField(max_length=120, blank=True)
    postal_code = models.CharField(max_length=30, blank=True)

    property_type = models.CharField(max_length=30, choices=PropertyType.choices, default=PropertyType.OTHER)
    rental_type = models.CharField(max_length=30, choices=RentalType.choices, default=RentalType.OTHER)

    available_from = models.DateField(null=True, blank=True)

    rent = models.DecimalField(max_digits=10, decimal_places=2, default=0)      # "Rent excluding charge"
    monthly_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    deposit = models.DecimalField(max_digits=10, decimal_places=2, default=0)   # security deposit

    # -------------------
    # Step-2 Details
    # -------------------
    surface_sqm = models.PositiveIntegerField(default=0)
    floor = models.IntegerField(default=0)
    built_year = models.PositiveIntegerField(null=True, blank=True)

    rooms = models.PositiveIntegerField(default=0)
    pieces = models.PositiveIntegerField(default=0)

    # UI shows "Energy" and "GHG"
    dpe = models.CharField(max_length=10, choices=EnergyLabel.choices, default=EnergyLabel.UNKNOWN)
    ghg = models.CharField(max_length=10, choices=EnergyLabel.choices, default=EnergyLabel.UNKNOWN)

    # Optional extra details (future-proof)
    furnished = models.BooleanField(default=False)
    bedrooms = models.PositiveIntegerField(default=0)
    bathrooms = models.PositiveIntegerField(default=0)
    orientation = models.CharField(max_length=20, choices=Orientation.choices, default=Orientation.UNKNOWN)

    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    # -------------------
    # Step-4 Services
    # -------------------
    service_tags = models.ManyToManyField(
        AdServiceTag,
        blank=True,
        related_name="drafts",
    )

    # Optional: keep a separate amenity system too (admin managed)
    amenities = models.ManyToManyField(
        Amenity,
        blank=True,
        related_name="drafts",
    )

    rent_guarantee_insurance = models.BooleanField(default=False)

    # Moderation / internal notes
    admin_note = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]
        indexes = [
            models.Index(fields=["owner", "status"]),
            models.Index(fields=["status", "-updated_at"]),
            models.Index(fields=["city"]),
            models.Index(fields=["postal_code"]),
            models.Index(fields=["rent"]),
        ]

    def __str__(self):
        return f"AdDraft({self.id}) owner={self.owner_id} status={self.status}"

    def clean(self):
        if self.rent < 0 or self.monthly_charges < 0 or self.deposit < 0:
            raise ValidationError("Rent/Monthly charges/Deposit cannot be negative.")

    @property
    def is_ready_to_post(self) -> bool:
        return all(
            [
                self.step_info_completed,
                self.step_details_completed,
                self.step_photos_completed,
                self.step_services_completed,
            ]
        )


# ---------------------------------------
# Images (Step-3)
# ---------------------------------------

class AdImage(models.Model):
    """
    Images can belong to a draft OR to a final ad.
    Only one of draft/ad should be set.
    """

    draft = models.ForeignKey(
        AdDraft,
        on_delete=models.CASCADE,
        related_name="images",
        null=True,
        blank=True,
    )
    ad = models.ForeignKey(
        "owner.Ad",
        on_delete=models.CASCADE,
        related_name="images",
        null=True,
        blank=True,
    )

    image = models.ImageField(upload_to="ads/")
    alt_text = models.CharField(max_length=120, blank=True)
    caption = models.CharField(max_length=200, blank=True)

    is_primary = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]
        indexes = [
            models.Index(fields=["draft", "is_primary"]),
            models.Index(fields=["ad", "is_primary"]),
        ]

    def __str__(self):
        target = f"draft={self.draft_id}" if self.draft_id else f"ad={self.ad_id}"
        return f"AdImage({self.id}) {target}"

    def clean(self):
        # Must be attached to exactly one target
        if bool(self.draft_id) == bool(self.ad_id):
            raise ValidationError("AdImage must be linked to exactly one of draft or ad.")

    def save(self, *args, **kwargs):
        self.full_clean()

        # Ensure only one primary per target
        if self.is_primary:
            if self.draft_id:
                AdImage.objects.filter(draft_id=self.draft_id, is_primary=True).exclude(pk=self.pk).update(
                    is_primary=False
                )
            if self.ad_id:
                AdImage.objects.filter(ad_id=self.ad_id, is_primary=True).exclude(pk=self.pk).update(
                    is_primary=False
                )

        super().save(*args, **kwargs)


# ---------------------------------------
# Final Ad (My Ads list + Public listing)
# ---------------------------------------

class Ad(models.Model):
    """
    Final posted ad.
    Contains full info (copied from draft).
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="ads",
    )

    status = models.CharField(max_length=20, choices=AdStatus.choices, default=AdStatus.PENDING)

    # ---------- Full listing fields ----------
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    address = models.CharField(max_length=255, blank=True)          # exact address (private)
    display_address = models.CharField(max_length=255, blank=True)  # public label
    show_exact_address = models.BooleanField(default=False)

    city = models.CharField(max_length=120, blank=True)
    postal_code = models.CharField(max_length=30, blank=True)

    property_type = models.CharField(max_length=30, choices=PropertyType.choices, default=PropertyType.OTHER)
    rental_type = models.CharField(max_length=30, choices=RentalType.choices, default=RentalType.OTHER)

    available_from = models.DateField(null=True, blank=True)

    rent = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    monthly_charges = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    deposit = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    surface_sqm = models.PositiveIntegerField(default=0)
    floor = models.IntegerField(default=0)
    built_year = models.PositiveIntegerField(null=True, blank=True)

    rooms = models.PositiveIntegerField(default=0)
    pieces = models.PositiveIntegerField(default=0)

    dpe = models.CharField(max_length=10, choices=EnergyLabel.choices, default=EnergyLabel.UNKNOWN)
    ghg = models.CharField(max_length=10, choices=EnergyLabel.choices, default=EnergyLabel.UNKNOWN)

    furnished = models.BooleanField(default=False)
    bedrooms = models.PositiveIntegerField(default=0)
    bathrooms = models.PositiveIntegerField(default=0)
    orientation = models.CharField(max_length=20, choices=Orientation.choices, default=Orientation.UNKNOWN)

    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)

    # ---------- Services / amenities ----------
    service_tags = models.ManyToManyField(
        AdServiceTag,
        blank=True,
        related_name="ads",
    )
    amenities = models.ManyToManyField(
        Amenity,
        blank=True,
        related_name="ads",
    )
    rent_guarantee_insurance = models.BooleanField(default=False)

    # ---------- Lifecycle ----------
    posted_at = models.DateTimeField(null=True, blank=True)
    paused_at = models.DateTimeField(null=True, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)

    # ---------- Performance ----------
    total_views = models.PositiveIntegerField(default=0)
    total_applications = models.PositiveIntegerField(default=0)

    # Optional moderation note
    admin_note = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["owner", "status"]),
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["city"]),
            models.Index(fields=["postal_code"]),
            models.Index(fields=["rent"]),
        ]

    def __str__(self):
        return f"Ad({self.id}) owner={self.owner_id} status={self.status}"

    def clean(self):
        if self.rent < 0 or self.monthly_charges < 0 or self.deposit < 0:
            raise ValidationError("Rent/Monthly charges/Deposit cannot be negative.")

    # ---------- Lifecycle helpers ----------
    def mark_posted(self):
        if not self.posted_at:
            self.posted_at = timezone.now()
        self.status = AdStatus.ACTIVE
        self.save(update_fields=["status", "posted_at", "updated_at"])

    def pause(self):
        self.status = AdStatus.PAUSED
        self.paused_at = timezone.now()
        self.save(update_fields=["status", "paused_at", "updated_at"])

    def archive(self):
        self.status = AdStatus.ARCHIVED
        self.archived_at = timezone.now()
        self.save(update_fields=["status", "archived_at", "updated_at"])

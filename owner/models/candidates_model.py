# owner/models/candidates_model.py
from django.conf import settings
from django.db import models
from django.utils import timezone


class CandidateStatus(models.TextChoices):
    REGISTERED = "registered", "Registered"
    CONTACTED = "contacted", "Contacted"


class ContactChannel(models.TextChoices):
    PHONE = "phone", "Phone"
    EMAIL = "email", "Email"


class OwnerCandidateState(models.Model):
    """
    Owner ↔ Tenant relationship tracker for Tenant Directory UI:
    - Tabs: All / Registered / Contacted
    - Track: contacted_at, channel, notes, last_contacted info
    """

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="candidate_states",
    )

    # Candidate = tenant user (tenant profile/research/files live in tenant app)
    candidate = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="as_candidate_states",
    )

    status = models.CharField(
        max_length=20,
        choices=CandidateStatus.choices,
        default=CandidateStatus.REGISTERED,
    )

    contacted_at = models.DateTimeField(null=True, blank=True)
    contact_channel = models.CharField(
        max_length=20,
        choices=ContactChannel.choices,
        null=True,
        blank=True,
    )

    note = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("owner", "candidate")  # 1 owner -> 1 state per candidate
        ordering = ["-updated_at"]
        indexes = [
            models.Index(fields=["owner", "status"]),
            models.Index(fields=["candidate"]),
        ]

    def __str__(self):
        return f"OwnerCandidateState(owner={self.owner_id}, candidate={self.candidate_id}, status={self.status})"

    def mark_contacted(self, channel: str | None = None):
        self.status = CandidateStatus.CONTACTED
        self.contacted_at = timezone.now()
        if channel:
            self.contact_channel = channel
        self.save(update_fields=["status", "contacted_at", "contact_channel", "updated_at"])

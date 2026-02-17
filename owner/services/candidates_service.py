# owner/services/candidates_service.py
from django.contrib.auth import get_user_model
from django.db.models import Q

from owner.models import OwnerCandidateState, CandidateStatus

User = get_user_model()


def _profile_safe(user):
    p = getattr(user, "profile", None)
    first_name = getattr(p, "first_name", "") or ""
    last_name = getattr(p, "last_name", "") or ""
    full_name = f"{first_name} {last_name}".strip()
    dp_image = getattr(p, "dp_image", None)
    dp_image_url = ""
    try:
        if dp_image and hasattr(dp_image, "url"):
            dp_image_url = dp_image.url
    except Exception:
        dp_image_url = ""

    # Optional (later you can map from tenant models)
    professional_situation = getattr(p, "professional_situation", "") or ""

    return {
        "first_name": first_name,
        "last_name": last_name,
        "full_name": full_name,
        "dp_image": dp_image_url,
        "professional_situation": professional_situation,
    }


def list_candidates_for_owner(owner, tab: str = "all", search: str | None = None):
    """
    Returns list of dicts for CandidateListItemSerializer.
    tab: all | registered | contacted
    """

    # Candidate = tenant users (based on profile role)
    # If your profile role values differ, adjust here.
    tenant_users = User.objects.select_related("profile").filter(
        profile__role__in=["TENANT", "tenant"]
    )

    if search:
        tenant_users = tenant_users.filter(
            Q(email__icontains=search)
            | Q(profile__first_name__icontains=search)
            | Q(profile__last_name__icontains=search)
        )

    # Fetch existing states for this owner
    states_qs = OwnerCandidateState.objects.filter(owner=owner).select_related("candidate")

    if tab == "registered":
        states_qs = states_qs.filter(status=CandidateStatus.REGISTERED)
    elif tab == "contacted":
        states_qs = states_qs.filter(status=CandidateStatus.CONTACTED)

    states_map = {s.candidate_id: s for s in states_qs}

    items = []
    for u in tenant_users:
        # For tab filtering, if not "all" we only show tenants that have state row
        if tab != "all" and u.id not in states_map:
            continue

        state = states_map.get(u.id)

        # if no state exists and tab=all => default as registered (virtual)
        status = state.status if state else CandidateStatus.REGISTERED
        contacted_at = state.contacted_at if state else None
        contact_channel = state.contact_channel if state else None

        profile_data = _profile_safe(u)

        items.append(
            {
                "candidate_id": u.id,
                "email": u.email,
                **profile_data,
                "status": status,
                "contacted_at": contacted_at,
                "contact_channel": contact_channel,
            }
        )

    return items


def get_or_create_state(owner, candidate_user):
    obj, _ = OwnerCandidateState.objects.get_or_create(
        owner=owner,
        candidate=candidate_user,
        defaults={"status": CandidateStatus.REGISTERED},
    )
    return obj

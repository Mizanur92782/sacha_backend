# owner/views/candidates_views.py
from django.contrib.auth import get_user_model
from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import action
from rest_framework.response import Response

from owner.permissions.candidates_permissions import IsOwnerOrStaff
from owner.serializers.candidates_serializer import (
    CandidateListItemSerializer,
    CandidateContactActionSerializer,
)
from owner.services.candidates_service import (
    list_candidates_for_owner,
    get_or_create_state,
)

User = get_user_model()


class CandidateViewSet(viewsets.ViewSet):
    """
    Router endpoints:
    - GET    /owner/candidates/?tab=all|registered|contacted&search=...
    - GET    /owner/candidates/{id}/
    - POST   /owner/candidates/{id}/contact/
    """
    permission_classes = [IsAuthenticated, IsOwnerOrStaff]

    def list(self, request):
        """
        GET /owner/candidates/?tab=all|registered|contacted&search=...
        """
        tab = request.query_params.get("tab", "all").strip().lower()
        search = request.query_params.get("search")

        items = list_candidates_for_owner(owner=request.user, tab=tab, search=search)
        serializer = CandidateListItemSerializer(items, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def retrieve(self, request, pk=None):
        """
        GET /owner/candidates/{id}/
        """
        candidate_id = pk
        try:
            candidate = User.objects.select_related("profile").get(pk=candidate_id)
        except User.DoesNotExist:
            return Response({"detail": "Candidate not found"}, status=status.HTTP_404_NOT_FOUND)

        # ensure state row exists
        state = get_or_create_state(owner=request.user, candidate_user=candidate)

        profile = getattr(candidate, "profile", None)

        dp = getattr(profile, "dp_image", None)
        dp_url = ""
        try:
            if dp and hasattr(dp, "url"):
                dp_url = dp.url
        except Exception:
            dp_url = ""

        data = {
            "candidate_id": candidate.id,
            "email": candidate.email,
            "first_name": getattr(profile, "first_name", "") or "",
            "last_name": getattr(profile, "last_name", "") or "",
            "dp_image": dp_url,
            "status": state.status,
            "contacted_at": state.contacted_at,
            "contact_channel": state.contact_channel,
            "note": state.note,
        }
        return Response(data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="contact")
    def contact(self, request, pk=None):
        """
        POST /owner/candidates/{id}/contact/
        body: { "channel": "phone"|"email", "note": "..." }
        """
        candidate_id = pk
        serializer = CandidateContactActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            candidate = User.objects.get(pk=candidate_id)
        except User.DoesNotExist:
            return Response({"detail": "Candidate not found"}, status=status.HTTP_404_NOT_FOUND)

        state = get_or_create_state(owner=request.user, candidate_user=candidate)

        channel = serializer.validated_data.get("channel")
        note = serializer.validated_data.get("note")

        if note is not None:
            state.note = note

        state.mark_contacted(channel=channel)

        return Response(
            {
                "candidate_id": int(candidate_id),
                "status": state.status,
                "contacted_at": state.contacted_at,
                "contact_channel": state.contact_channel,
                "note": state.note,
            },
            status=status.HTTP_200_OK,
        )

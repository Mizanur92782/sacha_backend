import traceback
from authentication.model.profile_mod import Profile


def ProfileCreation(self, data, created_user):
    try:
        # Remove unwanted fields
        data.pop("email", None)
        data.pop("password", None)

        # Create profile
        profile = Profile.objects.create(
            user=created_user,
            **data
        )

        return profile

    except Exception as e:
        print("Profile Creation Error:")
        traceback.print_exc()  # Full traceback show করবে
        raise Exception(f"Profile not created: {str(e)}") from e
        
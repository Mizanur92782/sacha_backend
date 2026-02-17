import traceback
from authentication.model.profile_mod import Profile

def ProfileCreation(data, created_user):
    try:
        # Remove unwanted fields
        data.pop("email", None)
        data.pop("password", None)
        data.pop("password2", None)
        data.pop("otp", None)

        # Ensure phone_number is string-safe (optional extra safety)
        if "phone_number" in data and data["phone_number"] is not None:
            data["phone_number"] = str(data["phone_number"])

        # Create profile
        profile = Profile.objects.create(
            user=created_user,
            **data
        )
        return profile

    except Exception as e:
        print("Profile Creation Error:")
        traceback.print_exc()
        raise Exception(f"Profile not created: {str(e)}") from e

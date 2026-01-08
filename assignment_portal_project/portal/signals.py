from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver
from .models import UserProfile

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Do NOT auto-create an incomplete UserProfile on User creation.
    The registration flow creates the profile with the required fields (role, department).
    """
    # Intentionally do nothing here to avoid creating a UserProfile without required fields
    return

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """
    Save the UserProfile whenever the User is saved, if it already exists.
    Do not create a new profile here because we need required fields populated.
    """
    try:
        instance.userprofile.save()
    except UserProfile.DoesNotExist:
        # Do not auto-create a profile without required fields; the registration form will create it.
        return
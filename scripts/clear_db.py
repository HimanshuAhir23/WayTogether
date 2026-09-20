import os
import sys
import django

# Set up Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
django.setup()

from django.contrib.auth import get_user_model
from organizations.models import Organization, OrganizationMembership, OrganizationDomain
from routes.models import CommuteRoute
from matching.models import MatchResult
from connections.models import ConnectionRequest
from commutes.models import ActiveCommute
from chat.models import ChatMessage
from safety.models import TrustedContact, EmergencyAlert
from ratings.models import CommuteRating
from communities.models import Community, CommunityPost, CommunityComment
from notifications.models import Notification
from verification.models import VerificationRequest

User = get_user_model()

def clear_database():
    print("🧹 Starting database cleanup...")

    # 1. Delete all app-specific data
    print("Deleting Notifications...")
    Notification.objects.all().delete()
    
    print("Deleting Ratings & Safety Data...")
    CommuteRating.objects.all().delete()
    TrustedContact.objects.all().delete()
    EmergencyAlert.objects.all().delete()
    
    print("Deleting Chat & Communities...")
    ChatMessage.objects.all().delete()
    CommunityComment.objects.all().delete()
    CommunityPost.objects.all().delete()
    Community.objects.all().delete()

    print("Deleting Commutes & Routes...")
    ActiveCommute.objects.all().delete()
    ConnectionRequest.objects.all().delete()
    MatchResult.objects.all().delete()
    CommuteRoute.objects.all().delete()

    print("Deleting Organizations & Memberships...")
    VerificationRequest.objects.all().delete()
    OrganizationMembership.objects.all().delete()
    OrganizationDomain.objects.all().delete()
    Organization.objects.all().delete()

    # 2. Delete all users EXCEPT superusers
    print("Deleting standard users...")
    regular_users = User.objects.filter(is_superuser=False)
    user_count = regular_users.count()
    regular_users.delete()
    print(f"✅ Deleted {user_count} standard users.")

    superusers = User.objects.filter(is_superuser=True)
    print(f"🛡️  Kept {superusers.count()} superuser(s) safe: {[u.username for u in superusers]}")

    print("🎉 Database successfully cleared!")

if __name__ == "__main__":
    clear_database()

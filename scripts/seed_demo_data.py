import os
import sys
import django
from datetime import time

# Setup Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
django.setup()

from django.contrib.auth import get_user_model
from organizations.models import Organization, OrganizationDomain, OrganizationMembership
from verification.models import VerificationRequest
from routes.models import CommuteRoute
from matching.models import MatchResult
from matching.services import compute_route_match
from connections.models import ConnectionRequest
from chat.models import ChatMessage
from commutes.models import ActiveCommute
from safety.models import TrustedContact
from communities.models import CommunityPost, PostComment

User = get_user_model()

def seed():
    print("Seeding WayTogether demo data for Medicaps University...")

    # Clear old orgs if they exist (to ensure ONLY medicaps)
    Organization.objects.all().delete()
    User.objects.all().delete()

    # 1. Create Organizations
    org_medicaps, _ = Organization.objects.get_or_create(
        code="MEDICAPS",
        defaults={
            "name": "Medi-Caps University",
            "location_name": "A.B. Road, Rau, Indore, MP",
        }
    )
    OrganizationDomain.objects.get_or_create(organization=org_medicaps, domain="medicaps.ac.in")

    # 2. Create Users
    admin_user, _ = User.objects.get_or_create(
        username="org_admin",
        defaults={
            "email": "admin@medicaps.ac.in",
            "first_name": "Sarah",
            "last_name": "Admin",
            "active_organization": org_medicaps,
            "is_verified": True,
            "is_staff": True,
            "is_superuser": True,
        }
    )
    admin_user.set_password("pass1234")
    admin_user.save()

    user_alice, _ = User.objects.get_or_create(
        username="alice_driver",
        defaults={
            "email": "en23it301053@medicaps.ac.in",
            "first_name": "Alice",
            "last_name": "Chen",
            "phone_number": "+91-9876543210",
            "active_organization": org_medicaps,
            "is_verified": True,
            "bio": "IT Student driving daily from Bhawarkua to Campus.",
            "emergency_contact_name": "David Chen",
            "emergency_contact_phone": "+91-9876543211",
        }
    )
    user_alice.set_password("pass1234")
    user_alice.save()

    user_bob, _ = User.objects.get_or_create(
        username="bob_rider",
        defaults={
            "email": "en23it301054@medicaps.ac.in",
            "first_name": "Bob",
            "last_name": "Smith",
            "phone_number": "+91-9876543212",
            "active_organization": org_medicaps,
            "is_verified": True,
            "bio": "IT Student looking for morning rides along AB Road.",
            "emergency_contact_name": "Mary Smith",
            "emergency_contact_phone": "+91-9876543213",
        }
    )
    user_bob.set_password("pass1234")
    user_bob.save()

    # Memberships
    OrganizationMembership.objects.get_or_create(user=admin_user, organization=org_medicaps, defaults={"role": "admin", "status": "active"})
    OrganizationMembership.objects.get_or_create(user=user_alice, organization=org_medicaps, defaults={"role": "member", "status": "active"})
    OrganizationMembership.objects.get_or_create(user=user_bob, organization=org_medicaps, defaults={"role": "member", "status": "active"})

    # Verifications
    VerificationRequest.objects.get_or_create(user=user_alice, organization=org_medicaps, defaults={"verification_type": "email", "status": "verified", "document_reference": "en23it301053@medicaps.ac.in"})
    VerificationRequest.objects.get_or_create(user=user_bob, organization=org_medicaps, defaults={"verification_type": "email", "status": "verified", "document_reference": "en23it301054@medicaps.ac.in"})

    # Trusted Contacts
    TrustedContact.objects.get_or_create(user=user_alice, name="David Chen", phone_number="+91-9876543211", relationship="Parent")
    TrustedContact.objects.get_or_create(user=user_bob, name="Mary Smith", phone_number="+91-9876543213", relationship="Sibling")

    # 3. Create Commute Routes
    route_alice, _ = CommuteRoute.objects.get_or_create(
        user=user_alice,
        title="Bhawarkua to Medi-Caps",
        defaults={
            "organization": org_medicaps,
            "origin_name": "Bhawarkua Square",
            "origin_lat": 22.6869,
            "origin_lng": 75.8727,
            "dest_name": "Medi-Caps University Campus",
            "dest_lat": 22.6288,
            "dest_lng": 75.8053,
            "travel_mode": "driver",
            "departure_window_start": time(8, 0),
            "departure_window_end": time(8, 30),
            "recurring_days": "Mon,Tue,Wed,Thu,Fri",
        }
    )

    route_bob, _ = CommuteRoute.objects.get_or_create(
        user=user_bob,
        title="Rajiv Gandhi to Campus",
        defaults={
            "organization": org_medicaps,
            "origin_name": "Rajiv Gandhi Square",
            "origin_lat": 22.6738,
            "origin_lng": 75.8617,
            "dest_name": "Medi-Caps University Campus",
            "dest_lat": 22.6288,
            "dest_lng": 75.8053,
            "travel_mode": "passenger",
            "departure_window_start": time(8, 10),
            "departure_window_end": time(8, 35),
            "recurring_days": "Mon,Tue,Wed,Thu,Fri",
        }
    )

    # 4. Generate Match Result
    match_data = compute_route_match(route_alice, route_bob)
    if match_data:
        MatchResult.objects.update_or_create(
            route1=route_alice,
            route2=route_bob,
            defaults={
                "organization": org_medicaps,
                "dest_score": match_data["dest_score"],
                "origin_score": match_data["origin_score"],
                "time_score": match_data["time_score"],
                "total_score": match_data["total_score"],
            }
        )

    # 5. Connection Request
    conn, _ = ConnectionRequest.objects.get_or_create(
        sender=user_bob,
        receiver=user_alice,
        organization=org_medicaps,
        defaults={
            "note": "Hi Alice, saw your route from Bhawarkua. Would love to ride together!",
            "status": "accepted",
        }
    )

    # 6. Chat Messages
    ChatMessage.objects.get_or_create(
        connection=conn,
        sender=user_bob,
        content="Hi Alice! Are you available to pick up at Rajiv Gandhi Square tomorrow morning at 08:15?",
        defaults={"is_read": True}
    )
    ChatMessage.objects.get_or_create(
        connection=conn,
        sender=user_alice,
        content="Hi Bob! Sure, Rajiv Gandhi Square works great for me. See you at 08:15!",
        defaults={"is_read": True}
    )

    # 7. Active Commute
    commute, _ = ActiveCommute.objects.get_or_create(
        connection=conn,
        organization=org_medicaps,
        driver=user_alice,
        passenger=user_bob,
        route=route_alice,
        defaults={
            "public_pickup_name": "Rajiv Gandhi Square (Public Stop)",
            "public_pickup_lat": 22.6738,
            "public_pickup_lng": 75.8617,
            "status": "active",
        }
    )

    # 8. Community Post
    post, _ = CommunityPost.objects.get_or_create(
        organization=org_medicaps,
        author=user_alice,
        title="Carpool from Bhawarkua - 2 seats left",
        defaults={
            "content": "I drive daily from Bhawarkua to the campus around 8:00 AM. Let me know if anyone wants to join my route on the app!",
        }
    )
    PostComment.objects.get_or_create(
        post=post,
        author=user_bob,
        content="Just connected with you for this route!"
    )

    print("Demo data successfully seeded!")
    print("-" * 50)
    print("Demo Users Created (Password: 'pass1234'):")
    print(" - Admin User: org_admin (Medi-Caps Org Admin)")
    print(" - Driver User: alice_driver (Medi-Caps Driver)")
    print(" - Rider User: bob_rider (Medi-Caps Passenger)")
    print("-" * 50)

if __name__ == "__main__":
    seed()

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from organizations.models import Organization, OrganizationMembership
from routes.models import CommuteRoute
from matching.services import haversine_distance, calculate_destination_score, calculate_time_score, compute_route_match
from connections.models import ConnectionRequest
from chat.models import ChatMessage
from commutes.models import ActiveCommute
from safety.models import SOSAlert
from datetime import time

User = get_user_model()


@pytest.mark.django_db
class TestWayTogetherPlatform:

    def setup_method(self):
        self.org1 = Organization.objects.create(name="Stanford University", code="STANFORD")
        self.org2 = Organization.objects.create(name="TechCorp", code="TECHCORP")

        self.user1 = User.objects.create_user(username="alice", email="alice@stanford.edu", active_organization=self.org1)
        self.user2 = User.objects.create_user(username="bob", email="bob@stanford.edu", active_organization=self.org1)
        self.user_other = User.objects.create_user(username="charlie", email="charlie@techcorp.com", active_organization=self.org2)

        OrganizationMembership.objects.create(user=self.user1, organization=self.org1, role="member", status="active")
        OrganizationMembership.objects.create(user=self.user2, organization=self.org1, role="member", status="active")
        OrganizationMembership.objects.create(user=self.user_other, organization=self.org2, role="member", status="active")

    def test_haversine_and_destination_scoring(self):
        # Distance between Stanford Quad (37.4275, -122.1697) and Palo Alto Center (37.4419, -122.1430) is ~2.8 km
        dist = haversine_distance(37.4275, -122.1697, 37.4419, -122.1430)
        assert 2.0 < dist < 3.5

        score = calculate_destination_score(37.4275, -122.1697, 37.4280, -122.1700)
        assert score > 95.0  # Very close destination -> high score

    def test_time_window_overlap(self):
        t1_start, t1_end = time(8, 0), time(8, 30)
        t2_start, t2_end = time(8, 15), time(8, 45)
        score = calculate_time_score(t1_start, t1_end, t2_start, t2_end)
        assert score > 40.0  # 15 minutes overlap out of 30 mins -> ~50%

    def test_organization_isolation_in_matching(self):
        route1 = CommuteRoute.objects.create(
            user=self.user1, organization=self.org1, title="Alice Route",
            origin_name="O1", origin_lat=37.4275, origin_lng=-122.1697,
            dest_name="D1", dest_lat=37.4292, dest_lng=-122.1730,
            departure_window_start=time(8, 0), departure_window_end=time(8, 30)
        )
        route_other = CommuteRoute.objects.create(
            user=self.user_other, organization=self.org2, title="Charlie Route",
            origin_name="O2", origin_lat=37.4275, origin_lng=-122.1697,
            dest_name="D2", dest_lat=37.4292, dest_lng=-122.1730,
            departure_window_start=time(8, 0), departure_window_end=time(8, 30)
        )

        match = compute_route_match(route1, route_other)
        assert match is None  # Strict org isolation prevents matching across orgs

    def test_connection_chat_permission_barrier(self):
        conn = ConnectionRequest.objects.create(
            sender=self.user1, receiver=self.user2, organization=self.org1, status="pending"
        )

        # Messaging must fail while connection is pending
        with pytest.raises(PermissionDenied):
            ChatMessage.objects.create(connection=conn, sender=self.user1, content="Hello before accept")

        # Accept connection
        conn.status = "accepted"
        conn.save()

        # Messaging succeeds when accepted
        msg = ChatMessage.objects.create(connection=conn, sender=self.user1, content="Hello after accept")
        assert msg.id is not None

    def test_active_commute_and_sos_trigger(self):
        conn = ConnectionRequest.objects.create(
            sender=self.user1, receiver=self.user2, organization=self.org1, status="accepted"
        )
        commute = ActiveCommute.objects.create(
            connection=conn, organization=self.org1, driver=self.user1, passenger=self.user2, status="scheduled"
        )

        commute.start()
        assert commute.status == "active"

        sos = SOSAlert.objects.create(
            commute=commute, user=self.user2, organization=self.org1, location_lat=37.4275, location_lng=-122.1697
        )
        assert sos.status == "active"

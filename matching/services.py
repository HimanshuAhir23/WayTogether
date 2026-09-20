import math
from datetime import datetime, time


def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculates the great-circle distance between two points in kilometers."""
    R = 6371.0  # Earth radius in kilometers
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def calculate_destination_score(lat1, lon1, lat2, lon2, max_dist_km=5.0):
    dist = haversine_distance(lat1, lon1, lat2, lon2)
    if dist <= 0.5:
        return 100.0
    if dist >= max_dist_km:
        return 0.0
    # Linear scale between 0.5 km (100) and max_dist_km (0)
    score = 100.0 * (1.0 - (dist - 0.5) / (max_dist_km - 0.5))
    return max(0.0, min(100.0, score))


def calculate_origin_score(lat1, lon1, lat2, lon2, max_dist_km=10.0):
    dist = haversine_distance(lat1, lon1, lat2, lon2)
    if dist <= 1.0:
        return 100.0
    if dist >= max_dist_km:
        return 0.0
    score = 100.0 * (1.0 - (dist - 1.0) / (max_dist_km - 1.0))
    return max(0.0, min(100.0, score))


def calculate_time_score(start1, end1, start2, end2):
    """Calculates departure window overlap percentage."""
    # Convert time objects to minutes from midnight
    def to_minutes(t):
        if isinstance(t, str):
            # Handle both HH:MM and HH:MM:SS
            parts = t.split(":")
            return int(parts[0]) * 60 + int(parts[1])
        return t.hour * 60 + t.minute

    s1, e1 = to_minutes(start1), to_minutes(end1)
    s2, e2 = to_minutes(start2), to_minutes(end2)

    overlap_start = max(s1, s2)
    overlap_end = min(e1, e2)

    if overlap_start >= overlap_end:
        return 0.0  # No overlap

    overlap_minutes = overlap_end - overlap_start
    range1 = max(15, e1 - s1)
    range2 = max(15, e2 - s2)
    avg_range = (range1 + range2) / 2.0

    score = (overlap_minutes / avg_range) * 100.0
    return max(0.0, min(100.0, score))


def compute_route_match(route1, route2):
    """Computes full match score between two CommuteRoutes."""
    if route1.organization_id != route2.organization_id:
        return None  # Strict org isolation barrier

    dest_score = calculate_destination_score(
        route1.dest_lat, route1.dest_lng, route2.dest_lat, route2.dest_lng
    )
    origin_score = calculate_origin_score(
        route1.origin_lat, route1.origin_lng, route2.origin_lat, route2.origin_lng
    )
    time_score = calculate_time_score(
        route1.departure_window_start,
        route1.departure_window_end,
        route2.departure_window_start,
        route2.departure_window_end,
    )

    total_score = (0.40 * dest_score) + (0.35 * origin_score) + (0.25 * time_score)
    
    return {
        "dest_score": round(dest_score, 1),
        "origin_score": round(origin_score, 1),
        "time_score": round(time_score, 1),
        "total_score": round(total_score, 1),
    }

# WayTogether

[![Route matching tests](https://github.com/HimanshuAhir23/WayTogether/actions/workflows/route-matching.yml/badge.svg?branch=main)](https://github.com/HimanshuAhir23/WayTogether/actions/workflows/route-matching.yml)

WayTogether helps verified members of the same organization find commute partners. The Django matching service scores each match by destination proximity (40%), starting point proximity (35%) and departure window overlap (25%). Both people must accept before either can send a message.

[Matching logic](matching/services.py) · [Access controls](core/permissions.py) · [Chat](chat/views.py) · [Verification](verification/views.py) · [Local setup](#installation)

## How matching works

The [scoring function](matching/services.py) rejects routes from different organizations before calculating a score. For eligible pairs, it uses straight-line distance between endpoints and the overlap between departure windows. It does not compare complete road paths.

| Signal | Weight | Full score | Zero score |
| --- | --- | --- | --- |
| Destination distance | 40% | Up to 500 m | 5 km or more |
| Starting point distance | 35% | Up to 1 km | 10 km or more |
| Departure windows | 25% | Identical one-hour windows | No overlap |

For example, two members with the same endpoints and non-overlapping departure windows score **75/100**. The [discovery view](matching/views.py) sorts stored matches by total score.

## Key Features

- Organization-based signup and membership verification
- Mock/demo identity-verification flow (no raw government-ID storage)
- Regular commute routes with Leaflet/OpenStreetMap-based location picking
- Deterministic route-matching engine (destination 40% / origin proximity 35% /
  departure window overlap 25%)
- Mutual-consent connection requests before any private communication
- Private chat, restricted to accepted connections
- Commute planning with public-pickup-point suggestions
- Trusted contacts + SOS during an active commute
- Block / report + organization-admin moderation
- Two-factor rating (Reliability, Behavior) after completed commutes
- Organization-scoped communities and notifications

## Access and privacy

- [Verification](verification/views.py) lets organization admins approve or reject requests. The prototype uses a demo identity check. Use synthetic data for local testing.
- [Permissions](core/permissions.py) distinguish members, verified members and admins.
- [Chat](chat/views.py) checks the accepted connection and participant identity before allowing messages.

## Technology Stack

- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap
- **Backend:** Python, Django, Django REST Framework
- **Database:** SQLite by default, optional MySQL via Django ORM
- **Maps:** Leaflet.js + OpenStreetMap
- **Dev tooling:** Git, `.env` config, Python virtual environment

## Installation

```bash
git clone https://github.com/HimanshuAhir23/WayTogether.git
cd WayTogether
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env            # then edit .env with real local values
```

Set a local `SECRET_KEY` in `.env`. Keep `USE_MYSQL=False` for SQLite and go directly to [migrations](#migrations). The [base settings](config/settings/base.py) select the database. The dependency list includes mysqlclient, which may require native build tools even for SQLite.

## Optional MySQL setup

Use a local database account and replace the example password before running the SQL.

```sql
CREATE DATABASE waytogether CHARACTER SET utf8mb4;
CREATE USER 'waytogether_user'@'localhost' IDENTIFIED BY 'change-me';
GRANT ALL PRIVILEGES ON waytogether.* TO 'waytogether_user'@'localhost';
FLUSH PRIVILEGES;
```

Then set `USE_MYSQL=True` and `DATABASE_*` in `.env` to match.

## Environment Variables

See `.env.example` for the full list (`SECRET_KEY`, `DEBUG`, `DATABASE_*`,
cookie/CSRF security flags, map tile provider, email settings). Never commit
a real `.env` file.

## Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

## Running the Server

```bash
python manage.py runserver
```

## Testing

```bash
pytest
```

The scoring function can also be checked independently of the web server. From the repository root, run this example with Python. Identical routes score 100, and routes from different organizations cannot match.

```python
from datetime import time
from types import SimpleNamespace
from matching.services import compute_route_match

route = dict(origin_lat=22.72, origin_lng=75.86, dest_lat=22.68, dest_lng=75.88,
             departure_window_start=time(8), departure_window_end=time(9))
a = SimpleNamespace(organization_id=1, **route)
b = SimpleNamespace(organization_id=2, **route)
assert compute_route_match(a, a)["total_score"] == 100
assert compute_route_match(a, b) is None
c = SimpleNamespace(**vars(a))
c.departure_window_start, c.departure_window_end = time(10), time(11)
assert compute_route_match(a, c)["total_score"] == 75
```

## What to check locally

1. Use two verified test accounts in the same organization and create routes with a shared destination. Compare the match order after changing one departure time.
2. Send a connection request. Check that chat is blocked while the request is pending and available after acceptance.
3. Use an account in another organization and verify that the original pair is excluded from its matches.

## Future Scope

See `docs/FUTURE_SCOPE.md` — group commutes, real road-network route overlap,
push notifications, optional expense-splitting, MySQL spatial indexing.

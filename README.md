# WayTogether

WayTogether helps verified members of the same organization find commute partners. The Django matching service scores each match by destination (40%), origin proximity (35%) and travel time (25%). Both people must accept before either can send a message.

[Matching logic](matching/services.py) · [Access controls](core/permissions.py) · [Chat](chat/views.py) · [Verification](verification/views.py) · [Local setup](#installation)

## Problem

Members of the same organization (a university, company, hospital, or other
institution) often travel similar routes at similar times, but have no safe,
verified way to find each other — so they fall back on informal, unverified
group chats or travel alone.

## Solution

WayTogether is a **private, organization-based commute-coordination
platform**. It verifies organization membership and identity, runs a
deterministic route-matching engine over members' regular commutes, and only
allows communication after both members mutually accept a connection request.

WayTogether is **not** a taxi, cab-hailing, or ride-booking service. It does
not provide drivers, guarantee transportation, auto-book rides, or process
mandatory payments. Expense sharing between members is entirely optional and
mutually agreed.

## Target Users

- Students
- Working professionals
- Faculty and staff
- Other verified members of a participating organization

## Key Features

- Organization-based signup and membership verification
- Mock/demo identity-verification flow (no raw government-ID storage)
- Regular commute routes with Leaflet/OpenStreetMap-based location picking
- Deterministic route-matching engine (destination 40% / origin proximity 35% /
  time 25%)
- Mutual-consent connection requests before any private communication
- Private chat, restricted to accepted connections
- Commute planning with public-pickup-point suggestions
- Trusted contacts + SOS during an active commute
- Block / report + organization-admin moderation
- Two-factor rating (Reliability, Behavior) after completed commutes
- Organization-scoped communities and notifications

## Safety Model

See `docs/SAFETY_SYSTEM.md`. In short: only verified members of the same
organization are matched; private communication requires mutual acceptance;
exact home addresses are never shown to other members — only public pickup
points are suggested; trusted contacts and an SOS action are available during
an active commute; all actions can be blocked, reported, and reviewed by an
organization admin.

## Verification Model

See `docs/VERIFICATION_SYSTEM.md`. Verification stores a status
(Pending/Verified/Rejected/Expired) and, where needed, a safe reference —
never raw Aadhaar numbers or identity documents. The prototype uses a mock
verification flow rather than requiring real documents.

## Architecture

Django project (`config/`) with one app per bounded concern (`accounts`,
`organizations`, `verification`, `routes`, `matching`, `connections`, `chat`,
`commutes`, `ratings`, `safety`, `communities`, `notifications`), plus a
`core` app for shared, security-sensitive logic (organization-isolation
mixins, common permission classes). See `docs/SYSTEM_ARCHITECTURE.md`.

## Technology Stack

- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap
- **Backend:** Python, Django, Django REST Framework
- **Database:** MySQL via Django ORM
- **Maps:** Leaflet.js + OpenStreetMap
- **Dev tooling:** Git, `.env` config, Python virtual environment

## Folder Structure

See the top-level layout in this repository: `config/`, one directory per
app, `templates/`, `static/`, `media/`, `tests/`, `scripts/`, `docs/`,
`project_notes/`. Full listing in `docs/SYSTEM_ARCHITECTURE.md`.

## Installation

```bash
git clone https://github.com/HimanshuAhir23/WayTogether.git
cd WayTogether
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env            # then edit .env with real local values
```

## MySQL Setup

```sql
CREATE DATABASE waytogether CHARACTER SET utf8mb4;
CREATE USER 'waytogether_user'@'localhost' IDENTIFIED BY 'change-me';
GRANT ALL PRIVILEGES ON waytogether.* TO 'waytogether_user'@'localhost';
FLUSH PRIVILEGES;
```

Then set `DATABASE_*` in `.env` to match.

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
```

## What to check locally

1. Use two verified test accounts in the same organization and create routes with a shared destination. Compare the match order after changing one departure time.
2. Send a connection request. Check that chat is blocked while the request is pending and available after acceptance.
3. Use an account in another organization and verify that the original pair is excluded from its matches.

## Future Scope

See `docs/FUTURE_SCOPE.md` — group commutes, real road-network route overlap,
push notifications, optional expense-splitting, MySQL spatial indexing.

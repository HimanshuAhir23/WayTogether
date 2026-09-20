# Decisions

## Use Django ORM instead of raw SQL
**Reason:** Better security, maintainability, validation, and easier database management.

## Add a `core` app for shared, security-sensitive logic
**Reason:** Organization-isolation and IDOR-prevention logic is used by nearly every app; centralizing it in `core/mixins.py` and `core/permissions.py` avoids copy-pasted (and inconsistently enforced) checks across 12 apps. See spec section 22 and section 32.

## Commutes are pairwise (one Connection) for v1
**Reason:** The Connection system (section 13) is explicitly a two-party sender/receiver model. Multi-rider commutes are deferred to FUTURE_SCOPE.md rather than redesigning Commute as a group model before the pairwise flow is proven.

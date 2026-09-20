# Open Questions

- Should `Block` be its own model, independent of `Connection.status`, so a user can block someone with no existing connection? (See chat review notes.)
- Is `Verification.organization` required for every verification type, or only for organization/institution verification? Phone and government-identity verification arguably aren't org-specific.
- Can a user belong to more than one organization (OrganizationMember suggests yes)? If so, does the dashboard need an organization switcher?

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Organization, OrganizationMembership


@login_required
def organization_directory(request):
    orgs = Organization.objects.filter(is_active=True)
    user_memberships = OrganizationMembership.objects.filter(user=request.user)
    joined_org_ids = [m.organization_id for m in user_memberships]

    return render(request, "organizations/directory.html", {
        "organizations": orgs,
        "joined_org_ids": joined_org_ids,
    })


@login_required
def organization_detail(request, slug):
    org = get_object_or_404(Organization, slug=slug)
    members = OrganizationMembership.objects.filter(organization=org, status="active").select_related("user")
    is_member = OrganizationMembership.objects.filter(organization=org, user=request.user, status="active").exists()

    return render(request, "organizations/detail.html", {
        "organization": org,
        "members": members,
        "is_member": is_member,
    })

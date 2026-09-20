from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST
from .forms import RegisterForm, ProfileEditForm
from organizations.models import Organization, OrganizationMembership
from verification.models import VerificationRequest


def register_view(request):
    if request.user.is_authenticated:
        return redirect("matching:dashboard")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            org = form.cleaned_data["organization"]
            user.active_organization = org
            user.save()

            # Create default membership
            OrganizationMembership.objects.create(
                user=user,
                organization=org,
                role="member",
                status="active"
            )

            # Auto-create pending verification request
            VerificationRequest.objects.create(
                user=user,
                organization=org,
                verification_type="email",
                document_reference=user.email,
                status="pending"
            )

            login(request, user)
            messages.success(request, f"Welcome to WayTogether! Account created for {org.name}.")
            return redirect("matching:dashboard")
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("matching:dashboard")

    if request.method == "POST":
        u_name = request.POST.get("username", "").strip()
        p_word = request.POST.get("password", "")
        
        # Support email login
        from django.contrib.auth import get_user_model
        User = get_user_model()
        if "@" in u_name:
            try:
                # Get the username associated with this email
                user_obj = User.objects.get(email__iexact=u_name)
                u_name = user_obj.username
            except User.DoesNotExist:
                pass # let authenticate() fail naturally
            except User.MultipleObjectsReturned:
                # If multiple users share the email, just grab the first one
                user_obj = User.objects.filter(email__iexact=u_name).first()
                u_name = user_obj.username

        user = authenticate(request, username=u_name, password=p_word)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect(request.GET.get("next") or "matching:dashboard")
        else:
            messages.error(request, "Invalid username, email, or password.")

    return render(request, "accounts/login.html")


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("accounts:login")


@login_required
def profile_view(request):
    user = request.user
    verifications = VerificationRequest.objects.filter(user=user)
    memberships = OrganizationMembership.objects.filter(user=user)
    return render(request, "accounts/profile.html", {
        "user_profile": user,
        "verifications": verifications,
        "memberships": memberships
    })


@login_required
def profile_edit_view(request):
    if request.method == "POST":
        form = ProfileEditForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("accounts:profile")
    else:
        form = ProfileEditForm(instance=request.user)
    return render(request, "accounts/profile_edit.html", {"form": form})


@login_required
@require_POST
def switch_organization_view(request):
    org_id = request.POST.get("organization_id")
    org = get_object_or_404(Organization, id=org_id)
    
    # Check if user has active membership in this org
    membership = OrganizationMembership.objects.filter(user=request.user, organization=org, status="active").first()
    if membership:
        request.user.active_organization = org
        request.user.save(update_fields=["active_organization"])
        messages.success(request, f"Switched active organization to {org.name}.")
    else:
        messages.error(request, "You are not an active member of this organization.")

    return redirect(request.META.get("HTTP_REFERER") or "matching:dashboard")

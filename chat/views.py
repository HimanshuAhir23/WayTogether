from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Q
from django.views.decorators.http import require_POST
from connections.models import ConnectionRequest
from .models import ChatMessage
from notifications.models import Notification


@login_required
def chat_inbox_view(request):
    user = request.user
    org = user.active_organization

    connections = ConnectionRequest.objects.filter(
        organization=org, status="accepted"
    ).filter(Q(sender=user) | Q(receiver=user))

    selected_conn_id = request.GET.get("conn_id")
    active_conn = None
    messages_list = []

    if selected_conn_id:
        active_conn = get_object_or_404(connections, id=selected_conn_id)
        messages_list = ChatMessage.objects.filter(connection=active_conn)
        # Mark incoming unread messages as read
        ChatMessage.objects.filter(connection=active_conn, is_read=False).exclude(sender=user).update(is_read=True)
    elif connections.exists():
        active_conn = connections.first()
        messages_list = ChatMessage.objects.filter(connection=active_conn)
        ChatMessage.objects.filter(connection=active_conn, is_read=False).exclude(sender=user).update(is_read=True)

    chat_partners = []
    for conn in connections:
        partner = conn.receiver if conn.sender == user else conn.sender
        unread_count = ChatMessage.objects.filter(connection=conn, sender=partner, is_read=False).count()
        chat_partners.append({
            "connection": conn,
            "partner": partner,
            "unread_count": unread_count,
        })

    return render(request, "chat/inbox.html", {
        "chat_partners": chat_partners,
        "active_conn": active_conn,
        "active_partner": (active_conn.receiver if active_conn.sender == user else active_conn.sender) if active_conn else None,
        "messages_list": messages_list,
    })


@login_required
@require_POST
def send_message_api(request, conn_id):
    conn = get_object_or_404(ConnectionRequest, id=conn_id, status="accepted")
    if request.user not in [conn.sender, conn.receiver]:
        return JsonResponse({"error": "Unauthorized"}, status=403)

    text = request.POST.get("content", "").strip()
    if not text:
        return JsonResponse({"error": "Empty message"}, status=400)

    msg = ChatMessage.objects.create(
        connection=conn,
        sender=request.user,
        content=text
    )

    recipient = conn.receiver if conn.sender == request.user else conn.sender
    Notification.objects.create(
        user=recipient,
        notification_type="chat",
        message=f"{request.user.username}: {text[:30]}",
        link_url=f"/chat/?conn_id={conn.id}"
    )

    return JsonResponse({
        "status": "success",
        "id": msg.id,
        "sender": msg.sender.username,
        "content": msg.content,
        "created_at": msg.created_at.strftime("%H:%M"),
    })


@login_required
def fetch_messages_api(request, conn_id):
    conn = get_object_or_404(ConnectionRequest, id=conn_id, status="accepted")
    if request.user not in [conn.sender, conn.receiver]:
        return JsonResponse({"error": "Unauthorized"}, status=403)

    messages_qs = ChatMessage.objects.filter(connection=conn)
    # Mark as read
    ChatMessage.objects.filter(connection=conn, is_read=False).exclude(sender=request.user).update(is_read=True)

    data = [
        {
            "id": m.id,
            "sender_id": m.sender_id,
            "sender_name": m.sender.get_full_name() or m.sender.username,
            "is_me": m.sender_id == request.user.id,
            "content": m.content,
            "created_at": m.created_at.strftime("%H:%M"),
        }
        for m in messages_qs
    ]
    return JsonResponse({"messages": data})

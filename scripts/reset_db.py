import os
import sys
import django
import subprocess

# Set up Django environment
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
django.setup()

from django.contrib.auth import get_user_model
from django.db import connection

User = get_user_model()

def reset_database():
    print("1. Saving Superusers...")
    superusers = list(User.objects.filter(is_superuser=True).values(
        'username', 'email', 'password', 'first_name', 'last_name', 'is_staff', 'is_active'
    ))
    
    print(f"   Found {len(superusers)} superusers to preserve.")

    print("2. Closing database connections...")
    connection.close()

    print("3. Deleting db.sqlite3...")
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "db.sqlite3")
    if os.path.exists(db_path):
        os.remove(db_path)
        print("   ✅ db.sqlite3 deleted successfully.")
    else:
        print("   ⚠️ db.sqlite3 not found.")

    print("4. Running Migrations to create fresh database...")
    subprocess.run(["python", "manage.py", "migrate"], check=True)

    print("5. Restoring Superusers...")
    for user_data in superusers:
        user = User(
            username=user_data['username'],
            email=user_data['email'],
            password=user_data['password'], # Keep the exact same hashed password!
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            is_staff=user_data['is_staff'],
            is_active=user_data['is_active'],
            is_superuser=True,
            is_verified=True
        )
        user.save()
        print(f"   ✅ Restored superuser: {user.username}")

    print("🎉 Full database reset complete!")

if __name__ == "__main__":
    reset_database()

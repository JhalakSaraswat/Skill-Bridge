from app.core.database import SessionLocal
from app.models import User


OLD_EMAIL = "student@skillbridge.demo"
NEW_EMAIL = "jhalak@gmail.com"

db = SessionLocal()

try:
    old_user = (
        db.query(User)
        .filter(User.email == OLD_EMAIL)
        .first()
    )

    if not old_user:
        print()
        print("========================================")
        print("Old Aditi account was not found.")
        print("It may already have been changed to Jhalak.")
        print("========================================")
        print()

    else:
        existing_jhalak = (
            db.query(User)
            .filter(
                User.email == NEW_EMAIL,
                User.id != old_user.id,
            )
            .first()
        )

        if existing_jhalak:
            print()
            print("========================================")
            print("UPDATE CANCELLED")
            print("========================================")
            print("jhalak@gmail.com already belongs")
            print("to another account.")
            print("No changes were made.")
            print("========================================")
            print()

        else:
            old_user.full_name = "Jhalak"
            old_user.email = NEW_EMAIL

            db.commit()
            db.refresh(old_user)

            print()
            print("========================================")
            print("STUDENT ACCOUNT UPDATED")
            print("========================================")
            print()
            print("Name     :", old_user.full_name)
            print("Email    :", old_user.email)
            print("Password : Student@123")
            print("Role     :", old_user.role)
            print()
            print("Existing profile and related data")
            print("remain connected to this account.")
            print("========================================")
            print()

finally:
    db.close()
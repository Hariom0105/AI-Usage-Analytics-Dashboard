from app.database import SessionLocal
from app.models import User
from app.auth import hash_password


EMAIL = "demo@example.com"
PASSWORD = "Demo@123"


db = SessionLocal()

try:
    user = db.query(User).filter(
        User.email == EMAIL
    ).first()

    if user:
        user.password_hash = hash_password(PASSWORD)

        print("Existing demo user updated")

    else:
        user = User(
            email=EMAIL,
            password_hash=hash_password(PASSWORD)
        )

        db.add(user)

        print("New demo user created")

    db.commit()

    print()
    print("================================")
    print("Demo user ready")
    print("Email:", EMAIL)
    print("Password:", PASSWORD)
    print("================================")

finally:
    db.close()
from sqlalchemy.orm import Session

from app.models.user import User


def get_local_user(db: Session) -> User:
    user = db.query(User).filter(
        User.username == "local_reader"
    ).first()

    if user:
        return user

    user = User(username="local_reader")

    db.add(user)
    db.commit()
    db.refresh(user)

    return user
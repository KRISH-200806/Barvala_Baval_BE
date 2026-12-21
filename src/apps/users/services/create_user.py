from django.db import IntegrityError

from apps.users.exceptions import UserAlreadyExistsError
from apps.users.models import User


def create_user(*, username: str, email: str, password: str, phone_number: str = "") -> User:
    user = User(username=username, email=email, phone_number=phone_number)
    user.set_password(password)
    try:
        user.save()
    except IntegrityError as e:
        raise UserAlreadyExistsError(f"User with username {username!r} already exists") from e
    return user

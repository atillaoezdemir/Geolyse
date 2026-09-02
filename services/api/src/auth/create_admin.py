from __future__ import annotations

import argparse
import getpass
from datetime import datetime, timezone

from infra.db.session import get_session
from packages.core.db.models.AdminUser import AdminUser
from packages.core.db.repositories.AuthRepository import AuthRepository
from services.api.src.auth.security import hash_password


def main() -> None:
    parser = argparse.ArgumentParser(description="Create or update the single GEOlyse admin.")
    parser.add_argument("action", choices=("create", "set-password"))
    parser.add_argument("--username", required=True)
    parser.add_argument("--email")
    args = parser.parse_args()

    password = getpass.getpass("Password: ")
    confirmation = getpass.getpass("Confirm password: ")
    if password != confirmation:
        raise SystemExit("Passwords do not match.")

    try:
        encoded_password = hash_password(password)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    with get_session() as session:
        existing = AuthRepository.find_single_admin(session)
        if args.action == "create":
            if existing is not None:
                raise SystemExit("An admin already exists; use set-password instead.")
            session.add(
                AdminUser(
                    username=args.username.strip(),
                    email=args.email.strip().casefold() if args.email else None,
                    password_hash=encoded_password,
                    singleton_key=1,
                )
            )
            print(f"Admin '{args.username}' created.")
            return

        admin_user = AuthRepository.find_admin_by_username(session, args.username.strip())
        if admin_user is None:
            raise SystemExit("Admin not found.")
        admin_user.password_hash = encoded_password
        admin_user.token_version += 1
        AuthRepository.revoke_all_sessions(session, admin_user.id, datetime.now(timezone.utc))
        print(f"Password updated and all sessions revoked for '{admin_user.username}'.")


if __name__ == "__main__":
    main()

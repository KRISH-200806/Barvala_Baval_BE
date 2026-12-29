from django.conf import settings

from apps.gallery.exceptions import GoogleDriveNotConfiguredError
from apps.gallery.models import PublicFolder, PublicImage


def sync_public_folders() -> int:
    """Pulls public-with-link folders from Google Drive into the local cache (idempotent).

    Deferred: raises GoogleDriveNotConfiguredError until GOOGLE_DRIVE_CREDENTIALS_FILE
    and GOOGLE_DRIVE_TOKEN_FILE are set. Once real credentials exist, this is where the
    Drive API client (OAuth via credentials/token files, list folders with
    visibility='anyoneWithLink', list image files per folder) plugs in.
    """
    if not settings.GOOGLE_DRIVE_CREDENTIALS_FILE or not settings.GOOGLE_DRIVE_TOKEN_FILE:
        raise GoogleDriveNotConfiguredError("Google Drive credentials are not configured")

    from apps.gallery.google_drive import GoogleDriveManager

    drive_manager = GoogleDriveManager(
        credentials_file=settings.GOOGLE_DRIVE_CREDENTIALS_FILE, token_file=settings.GOOGLE_DRIVE_TOKEN_FILE
    )
    remote_folders = drive_manager.get_public_folders()

    created_count = 0
    for remote_folder in remote_folders:
        folder, _ = PublicFolder.objects.get_or_create(
            folder_id=remote_folder["folder_id"], defaults={"folder_name": remote_folder["folder_name"]}
        )
        for image in remote_folder.get("images", []):
            _, was_created = PublicImage.objects.get_or_create(
                image_id=image["id"],
                folder=folder,
                defaults={"name": image["name"], "type": image["type"], "image_url": image["image_url"]},
            )
            created_count += int(was_created)

    return created_count

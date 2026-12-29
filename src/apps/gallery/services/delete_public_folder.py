from django.db import transaction

from apps.gallery.exceptions import PublicFolderNotFoundError
from apps.gallery.models import PublicFolder, PublicImage


def delete_public_folder(*, folder_id: int) -> None:
    folder = PublicFolder.objects.filter(id=folder_id).first()
    if not folder:
        raise PublicFolderNotFoundError("Folder not found")

    with transaction.atomic():
        PublicImage.objects.filter(folder=folder).delete()
        folder.delete()

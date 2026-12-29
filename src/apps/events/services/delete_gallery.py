from apps.events.exceptions import GalleryNotFoundError
from apps.events.models import Gallery


def delete_gallery(*, gallery_id: int) -> None:
    gallery = Gallery.objects.filter(id=gallery_id).first()
    if not gallery:
        raise GalleryNotFoundError("Gallery not found")
    gallery.images.all().delete()
    gallery.delete()

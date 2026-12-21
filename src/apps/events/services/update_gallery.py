from apps.events.exceptions import GalleryNotFoundError
from apps.events.models import Gallery, GalleryImage


def update_gallery(
    *, gallery_id: int, title: str | None = None, gallery_type: str | None = None, status: bool | None = None, images: list | None = None
) -> Gallery:
    gallery = Gallery.objects.filter(id=gallery_id).first()
    if not gallery:
        raise GalleryNotFoundError("Gallery not found")

    if title:
        gallery.title = title
    if gallery_type:
        gallery.type = gallery_type
    if status is not None:
        gallery.status = status
    gallery.save()

    for image in images or []:
        GalleryImage.objects.create(gallery=gallery, image=image)

    return gallery

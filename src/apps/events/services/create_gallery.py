from apps.events.models import Gallery, GalleryImage


def create_gallery(*, title: str, gallery_type: str = "", status: bool = True, images: list) -> Gallery:
    gallery = Gallery.objects.create(title=title, type=gallery_type, status=status)
    for image in images:
        GalleryImage.objects.create(gallery=gallery, image=image)
    return gallery

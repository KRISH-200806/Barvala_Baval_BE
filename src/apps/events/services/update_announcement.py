from apps.events.exceptions import AnnouncementNotFoundError
from apps.events.models import Announcements


def update_announcement(
    *, announcement_id: int, title: str | None = None, date=None, show_result_button: bool | None = None, image=None
) -> Announcements:
    try:
        announcement = Announcements.objects.get(pk=announcement_id, is_deleted=False)
    except Announcements.DoesNotExist:
        raise AnnouncementNotFoundError("Announcement not found")

    if title:
        announcement.title = title
    if image:
        announcement.image = image
    if show_result_button is not None:
        announcement.show_result_button = show_result_button
    if date:
        announcement.date = date
    announcement.save()

    return announcement

from apps.events.exceptions import AnnouncementNotFoundError
from apps.events.models import Announcements


def delete_announcement(*, announcement_id: int) -> None:
    try:
        announcement = Announcements.objects.get(pk=announcement_id, is_deleted=False)
    except Announcements.DoesNotExist:
        raise AnnouncementNotFoundError("Announcement not found")

    announcement.is_deleted = True
    announcement.save()

import json
import logging
import urllib.error
import urllib.request

from django.conf import settings

logger = logging.getLogger(__name__)


def send_notification(*, message, heading, player_ids=None, segments=None, url=None, image_url=None):
    """Push via OneSignal REST API with fallback for subscription and player IDs."""
    if not settings.ONESIGNAL_APP_ID or not settings.ONESIGNAL_API_KEY:
        logger.warning(
            "OneSignal not configured, skipping notification: %s / %s (player_ids=%s, segments=%s)",
            heading, message, player_ids, segments,
        )
        return None

    clean_pids = [str(pid).strip() for pid in player_ids] if player_ids else []
    clean_pids = [pid for pid in clean_pids if pid]

    base_payload = {
        "app_id": settings.ONESIGNAL_APP_ID,
        "contents": {"en": message},
        "headings": {"en": heading},
        "isIos": True,
        "isAndroid": True,
        "priority": 10,
    }

    if url:
        base_payload["url"] = url
    if image_url:
        base_payload["big_picture"] = image_url

    api_url = "https://onesignal.com/api/v1/notifications"
    api_key = str(settings.ONESIGNAL_API_KEY).strip()
    auth_header = api_key if (api_key.startswith("Basic ") or api_key.startswith("Key ")) else f"Basic {api_key}"

    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Authorization": auth_header,
    }

    def _post_to_onesignal(target_dict):
        payload = {**base_payload, **target_dict}
        req_data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(api_url, data=req_data, headers=headers, method="POST")
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode("utf-8"))

    try:
        if clean_pids:
            # 1. Try with include_subscription_ids
            res = _post_to_onesignal({"include_subscription_ids": clean_pids})
            has_error = isinstance(res, dict) and "errors" in res

            # 2. Fallback to include_player_ids only if initial attempt failed with error
            if not res or has_error:
                logger.info("Subscription ID send failed/errored. Retrying with include_player_ids...")
                res = _post_to_onesignal({"include_player_ids": clean_pids})

            logger.info("OneSignal notification sent successfully: %s", res)
            return res
        else:
            segments_to_use = segments if segments else ["All"]
            res = _post_to_onesignal({"included_segments": segments_to_use})
            logger.info("OneSignal broadcast sent successfully: %s", res)
            return res

    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8") if e.fp else str(e)
        logger.error("OneSignal API HTTP Error %s: %s", e.code, error_body)
        return None
    except Exception as e:
        logger.exception("Failed to send OneSignal notification: %s", e)
        return None

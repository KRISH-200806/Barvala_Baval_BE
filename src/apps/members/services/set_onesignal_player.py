def set_onesignal_player(*, member, onesignal_id: str) -> None:
    if member.onesignal_player == onesignal_id:
        return
    member.onesignal_player = onesignal_id
    member.save(update_fields=["onesignal_player"])


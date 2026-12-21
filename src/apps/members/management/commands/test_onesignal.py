import json
import urllib.error
import urllib.request
from django.conf import settings
from django.core.management.base import BaseCommand
from apps.members.models import MemberEnglish
from main.notifications import send_notification


class Command(BaseCommand):
    help = "Diagnostic tool to test OneSignal push notifications for a specific member or player ID."

    def add_arguments(self, parser):
        parser.add_argument("--id", type=int, help="Member ID")
        parser.add_argument("--email", type=str, help="Member email address")
        parser.add_argument("--player-id", type=str, help="Direct OneSignal Subscription / Player ID")
        parser.add_argument("--title", type=str, default="Test Push Notification", help="Notification title")
        parser.add_argument("--message", type=str, default="This is a test notification from backend.", help="Notification message")

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("\n=== ONESIGNAL DIAGNOSTIC & TESTING TOOL ==="))

        # 1. Environment & Config Check
        app_id = getattr(settings, "ONESIGNAL_APP_ID", None)
        api_key = getattr(settings, "ONESIGNAL_API_KEY", None)

        self.stdout.write(f"• ONESIGNAL_APP_ID : {app_id if app_id else '❌ NOT SET'}")
        self.stdout.write(f"• ONESIGNAL_API_KEY: {'*****' + str(api_key)[-6:] if api_key else '❌ NOT SET'}\n")

        if not app_id or not api_key:
            self.stdout.write(self.style.ERROR("❌ ERROR: ONESIGNAL_APP_ID or ONESIGNAL_API_KEY is missing in settings / .env file!"))
            return

        target_player_ids = []
        member_name = None

        # 2. Resolve Target
        if options["player_id"]:
            target_player_ids = [options["player_id"].strip()]
            member_name = f"Direct Player ID ({options['player_id']})"
        elif options["id"]:
            member = MemberEnglish.objects.filter(pk=options["id"]).first()
            if not member:
                self.stdout.write(self.style.ERROR(f"❌ ERROR: Member with ID {options['id']} not found!"))
                return
            member_name = f"{member.name} (ID: {member.id})"
            if member.onesignal_player:
                target_player_ids = [member.onesignal_player]
            else:
                self.stdout.write(self.style.ERROR(f"❌ ERROR: Member '{member.name}' (ID: {member.id}) has NO onesignal_player ID stored in database!"))
                return
        elif options["email"]:
            member = MemberEnglish.objects.filter(email=options["email"]).first()
            if not member:
                self.stdout.write(self.style.ERROR(f"❌ ERROR: Member with email '{options['email']}' not found!"))
                return
            member_name = f"{member.name} ({member.email})"
            if member.onesignal_player:
                target_player_ids = [member.onesignal_player]
            else:
                self.stdout.write(self.style.ERROR(f"❌ ERROR: Member '{member.name}' has NO onesignal_player ID stored in database!"))
                return
        else:
            # No arguments provided - list all members with onesignal_player IDs
            members_with_ids = MemberEnglish.objects.exclude(onesignal_player__isnull=True).exclude(onesignal_player="")
            count = members_with_ids.count()

            self.stdout.write(self.style.WARNING("No --id, --email, or --player-id provided."))
            self.stdout.write(self.style.SUCCESS(f"\n📋 Total Members in DB with stored OneSignal IDs: {count}"))
            
            if count == 0:
                self.stdout.write(self.style.ERROR("❌ No members currently have a OneSignal player ID stored in DB."))
                self.stdout.write("Ask member to log in from app to register their player ID.")
                return

            self.stdout.write("-" * 80)
            for m in members_with_ids[:10]:
                admin_tag = " [ADMIN]" if m.is_admin else ""
                self.stdout.write(f"  • ID: {m.id:<5} | Name: {m.name:<20}{admin_tag:<8} | Email: {m.email:<25} | Player ID: {m.onesignal_player}")
            self.stdout.write("-" * 80)
            self.stdout.write("\nTo test, run:")
            self.stdout.write(self.style.SUCCESS("  python src/sabhaya_parivar/manage.py test_onesignal --id <MEMBER_ID>"))
            self.stdout.write(self.style.SUCCESS("  python src/sabhaya_parivar/manage.py test_onesignal --email <EMAIL>"))
            self.stdout.write(self.style.SUCCESS("  python src/sabhaya_parivar/manage.py test_onesignal --player-id <SUBSCRIPTION_ID>\n"))
            return

        # 3. Perform Test Push
        self.stdout.write(self.style.MIGRATE_HEADING(f"🚀 Sending notification to: {member_name}"))
        self.stdout.write(f"Target Subscription ID: {target_player_ids[0]}")
        self.stdout.write(f"Title: {options['title']}")
        self.stdout.write(f"Message: {options['message']}\n")

        res = send_notification(
            message=options["message"],
            heading=options["title"],
            player_ids=target_player_ids,
        )

        # 4. Analyze Results
        if res and isinstance(res, dict):
            recipients = res.get("recipients", 0)
            notif_id = res.get("id")
            errors = res.get("errors")

            if recipients > 0:
                self.stdout.write(self.style.SUCCESS(f"\n🎉 SUCCESS! Push notification delivered to {recipients} active device(s)!"))
                self.stdout.write(f"OneSignal Notification ID: {notif_id}")
            elif errors:
                self.stdout.write(self.style.ERROR(f"\n❌ ONESIGNAL RETURNED ERRORS: {errors}"))
            else:
                self.stdout.write(self.style.WARNING(f"\n⚠️ WARNING: OneSignal accepted notification (ID: {notif_id}), but RECIPIENTS COUNT WAS 0."))
                self.stdout.write(self.style.WARNING("Reason: The Subscription ID in DB is inactive/unsubscribed on OneSignal servers."))
                self.stdout.write(self.style.WARNING("Fix: Log out and log back in on the app to update DB with phone's new active Subscription ID.\n"))
        else:
            self.stdout.write(self.style.ERROR("\n❌ FAILED: Notification send returned None. Check error messages above."))

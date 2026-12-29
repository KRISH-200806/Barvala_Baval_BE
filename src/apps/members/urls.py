from django.urls import path

from apps.members.views.approve_member import ApproveMemberView
from apps.members.views.block_member import BlockMemberView
from apps.members.views.delete_member import DeleteMemberView
from apps.members.views.get_app_version import GetAppVersionView
from apps.members.views.get_member_by_id import GetMemberByIdView
from apps.members.views.get_my_profile import GetMyProfileView
from apps.members.views.get_profile_completion import GetProfileCompletionView
from apps.members.views.list_members import ListMembersView
from apps.members.views.list_pending_approvals import ListPendingApprovalsView
from apps.members.views.list_unique_registered_locations import ListUniqueRegisteredLocationsView
from apps.members.views.login_member import LoginMemberView
from apps.members.views.logout_member import LogoutMemberView
from apps.members.views.manage_app_version import ManageAdminAppVersionView
from apps.members.views.refresh_token import RefreshMemberTokenView
from apps.members.views.register_member import RegisterMemberView
from apps.members.views.request_password_reset import RequestPasswordResetView
from apps.members.views.reset_password import ResetPasswordView
from apps.members.views.send_contact_message import SendContactMessageView
from apps.members.views.set_onesignal_player import SetOnesignalPlayerView
from apps.members.views.update_my_profile import UpdateMyProfileView
from apps.members.views.verify_otp import VerifyOTPView

app_name = "members"

urlpatterns = [
    path("register/", RegisterMemberView.as_view(), name="register"),
    path("login/", LoginMemberView.as_view(), name="login"),
    path("refreshToken/", RefreshMemberTokenView.as_view(), name="refresh-token"),
    path("logout/", LogoutMemberView.as_view(), name="logout"),
    path("approve/", ApproveMemberView.as_view(), name="approve"),
    path("pending-approvals/", ListPendingApprovalsView.as_view(), name="pending-approvals"),
    path("delete-account/", DeleteMemberView.as_view(), name="delete-account"),
    path("forgot-password/", RequestPasswordResetView.as_view(), name="forgot-password"),
    path("verify-otp/", VerifyOTPView.as_view(), name="verify-otp"),
    path("reset-password/", ResetPasswordView.as_view(), name="reset-password"),
    path("onesignal/", SetOnesignalPlayerView.as_view(), name="onesignal"),
    path("version-control/", GetAppVersionView.as_view(), name="version-control"),
    path("admin/version-control/", ManageAdminAppVersionView.as_view(), name="admin-version-control"),
    path("send-message/", SendContactMessageView.as_view(), name="send-message"),
    path(
        "unique-registered-locations/",
        ListUniqueRegisteredLocationsView.as_view(),
        name="unique-registered-locations",
    ),
    path("profile/", GetMyProfileView.as_view(), name="my-profile"),
    path("profile/completion/", GetProfileCompletionView.as_view(), name="profile-completion"),
    path("profile/update/", UpdateMyProfileView.as_view(), name="update-profile"),
    path("block/", BlockMemberView.as_view(), name="block-member"),
    path("", ListMembersView.as_view(), name="list-members"),
    path("<str:id>/", GetMemberByIdView.as_view(), name="member-by-id"),
]

import requests
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/drive", "https://www.googleapis.com/auth/drive.file"]


class GoogleDriveManager:
    """OAuth-backed Drive client. First run requires an interactive consent flow
    (run_local_server) — not viable in a headless/production process. Run it once
    locally to produce the token file, then deploy that token file."""

    def __init__(self, *, credentials_file: str, token_file: str):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.creds = self._get_credentials()
        self.access_token = self.creds.token if self.creds else None

    def _get_credentials(self):
        creds = None
        try:
            creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)
        except FileNotFoundError:
            pass

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=8000)
            self._save_credentials(creds)

        return creds

    def _save_credentials(self, creds) -> None:
        if creds.refresh_token:
            with open(self.token_file, "w") as f:
                f.write(creds.to_json())

    def _get_public_url(self, file_id: str) -> dict | None:
        response = requests.get(
            f"https://www.googleapis.com/drive/v3/files/{file_id}",
            params={"fields": "id,name,mimeType,webViewLink"},
            headers={"Authorization": f"Bearer {self.access_token}"},
        )
        response.raise_for_status()
        file_data = response.json()
        if not file_data.get("mimeType", "").startswith("image/"):
            return None
        return {"id": file_data["id"], "name": file_data["name"], "type": file_data["mimeType"], "image_url": file_data["webViewLink"]}

    def get_images_in_folder(self, folder_id: str) -> dict:
        folder_response = requests.get(
            f"https://www.googleapis.com/drive/v3/files/{folder_id}",
            params={"fields": "name"},
            headers={"Authorization": f"Bearer {self.access_token}"},
        )
        folder_response.raise_for_status()
        folder_name = folder_response.json().get("name", "")

        files_response = requests.get(
            "https://www.googleapis.com/drive/v3/files",
            params={"q": f"'{folder_id}' in parents and mimeType contains 'image/'", "fields": "files(id,name,mimeType)"},
            headers={"Authorization": f"Bearer {self.access_token}"},
        )
        files_response.raise_for_status()

        images = [self._get_public_url(f["id"]) for f in files_response.json().get("files", [])]
        return {"folder_name": folder_name, "images": [img for img in images if img]}

    def get_public_folders(self) -> list[dict]:
        response = requests.get(
            "https://www.googleapis.com/drive/v3/files",
            params={
                "q": "mimeType='application/vnd.google-apps.folder' and visibility='anyoneWithLink'",
                "fields": "files(id,name)",
            },
            headers={"Authorization": f"Bearer {self.access_token}"},
        )
        response.raise_for_status()

        folders = []
        for folder in response.json().get("files", []):
            details = self.get_images_in_folder(folder["id"])
            if details["images"]:
                folders.append({"folder_id": folder["id"], "folder_name": details["folder_name"], "images": details["images"]})
        return folders

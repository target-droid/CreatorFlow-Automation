"""Run once on your own PC: python get_token.py client_secret.json"""
import sys
from google_auth_oauthlib.flow import InstalledAppFlow
flow=InstalledAppFlow.from_client_secrets_file(sys.argv[1],["https://www.googleapis.com/auth/youtube.upload"])
c=flow.run_local_server(port=0,access_type="offline",prompt="consent")
print("\nAdd these as GitHub secrets. Never share them in chat.\n")
print("YT_CLIENT_ID =",c.client_id); print("YT_CLIENT_SECRET =",c.client_secret); print("YT_REFRESH_TOKEN =",c.refresh_token)

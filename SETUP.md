# Setup (one time, free, about 30-45 minutes)

## 1. GitHub
1. Create a free account at github.com and a new **private** repository.
2. Upload everything in this folder, keeping the structure. `.github/workflows/daily.yml` is in a hidden folder:
   if it did not upload, use "Add file > Create new file", type that path, and paste the contents.
3. Actions tab > Daily YouTube Short > Run workflow (leave "preview" ticked).
4. After it finishes, download the `video` artifact and watch it with sound.

## 2. Google (for upload)
1. console.cloud.google.com > new project > enable **YouTube Data API v3**.
2. OAuth consent screen: External. Then **publish the app to "In production"**.
   (In "Testing" the login expires every 7 days.) On the "unverified app" warning, continue with your own account.
3. Credentials > Create OAuth client ID > **Desktop app** > download the JSON.
4. On your PC (Python installed): `pip install google-auth-oauthlib` then `python get_token.py client_secret.json`
5. Repo > Settings > Secrets and variables > Actions > add `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.

## 3. Go live
- Run the workflow once with "preview" unticked. The video uploads as **private**. Check it in YouTube Studio.
- Happy? Add a repository *variable* `PRIVACY` = `public`. Optional: `CHANNEL_NAME`, `TTS_VOICE` (en-IN-PrabhatNeural).
- After that it runs daily on its own. Your PC can be off.

## Keep in mind
- 14 topics = 14 days, including the first test upload. Then it stops until you add more to `topics.py`.
- Terminal output is a drawn demo, not a real recording (the description says so).
- GitHub emails you when a run fails (check notification settings).
- Voice uses edge-tts, a free unofficial service with no guarantee; if it fails, nothing is uploaded.
- Very repetitive videos may not qualify for YouTube monetization. Vary your topics.

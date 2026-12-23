"""One daily run: pick an unused topic, render, upload, record. Flags: --preview (no upload), --silent (no voice)."""
import json, os, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from render import make
from topics import TOPICS

HISTORY=Path("history.json")

def upload(path,topic):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    creds=Credentials(None,refresh_token=os.environ["YT_REFRESH_TOKEN"],client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],token_uri="https://oauth2.googleapis.com/token")
    cmds="\n".join(s[0] for s in topic["steps"])
    desc=(f"{topic['title']}\n\nCommands:\n{cmds}\n\nTerminal output video me demo simulation hai. "
          "Sirf apne system ya permission wale lab par practice karein.\n\n#cybersecurity #kalilinux #linux #shorts").replace("<","").replace(">","")
    body={"snippet":{"title":f"{topic['title'][:90]} #shorts","description":desc,"categoryId":"27",
                     "tags":["kali linux","cybersecurity","linux commands","hinglish"]},
          "status":{"privacyStatus":os.getenv("PRIVACY") or "private","selfDeclaredMadeForKids":False},
          "paidProductPlacementDetails":{"hasPaidProductPlacement":False}}
    req=build("youtube","v3",credentials=creds).videos().insert(part="snippet,status,paidProductPlacementDetails",
        body=body,media_body=MediaFileUpload(str(path),resumable=True))
    return req.execute(num_retries=3)["id"]

def main():
    preview="--preview" in sys.argv; silent="--silent" in sys.argv
    if silent and not preview: sys.exit("--silent is only allowed with --preview")
    history=json.loads(HISTORY.read_text()) if HISTORY.exists() else []
    today=datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()
    if not preview and any(h["date"]==today for h in history): return print("Already uploaded today.")
    used={h["topic"] for h in history}
    left=[t for t in TOPICS if t["id"] not in used]
    if not left: sys.exit("All topics used. Add new ones to topics.py (repeats are blocked on purpose).")
    topic=left[0]; out=Path("output")/f"{today}-{topic['id']}.mp4"
    print(f"Rendered {out} ({make(topic,out,silent):.1f}s)")
    if preview: return
    vid=upload(out,topic)
    history.append({"date":today,"topic":topic["id"],"video_id":vid})
    HISTORY.write_text(json.dumps(history,indent=1))
    print(f"Uploaded: https://youtu.be/{vid}. Topics left: {len(left)-1}")

if __name__=="__main__": main()

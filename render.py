"""Hinglish terminal Shorts: grid background, orange cards, typing terminal, captions, CTA."""
import os, subprocess, sys, tempfile, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=1080,1920,30
BG,CARD,LINE="#171b20","#22272e","#3a414b"
ORANGE,WHITE,GREY,GREEN="#ff8c1a","#f4f4f4","#9aa3ad","#55d98a"
VOICE=os.getenv("TTS_VOICE") or "hi-IN-MadhurNeural"
CHANNEL=os.getenv("CHANNEL_NAME","")
FD="/usr/share/fonts/truetype/dejavu/"
def font(size,kind="Sans-Bold"): return ImageFont.truetype(os.getenv("FONT_DIR",FD)+f"DejaVu{kind}.ttf",size)

def run(*a): subprocess.run(a,check=True,capture_output=True)
def duration(p):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(p)]))

def speak(text,out,silent):
    text=text.replace("*","")
    if silent:  # layout preview only, never uploaded
        run("ffmpeg","-y","-f","lavfi","-i","anullsrc=r=44100:cl=stereo","-t",f"{max(2.5,len(text.split())*.38):.2f}",str(out)); return
    mp3=out.with_suffix(".mp3")
    for attempt in range(3):
        r=subprocess.run([sys.executable,"-m","edge_tts","--voice",VOICE,"--rate=+8%","--text",text,"--write-media",str(mp3)],capture_output=True)
        if r.returncode==0 and mp3.exists() and mp3.stat().st_size>1000: break
    else: raise RuntimeError("Voice generation failed: "+r.stderr.decode()[-500:])
    run("ffmpeg","-y","-i",str(mp3),"-af","apad=pad_dur=0.3","-ar","44100","-ac","2",str(out))

def background():
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    for x in range(0,W,54): d.line((x,0,x,H),fill="#252b32")
    for y in range(0,H,54): d.line((0,y,W,y),fill="#252b32")
    return im

def caption(d,text,y):
    words=[]; hot=False
    for w in text.split():
        start=w.startswith("*"); hot=hot or start
        words.append((w.replace("*",""),hot))
        if w.rstrip(".,?!").endswith("*"): hot=False
    f=font(56); lines=[[]]
    for w in words:
        if lines[-1] and d.textlength(" ".join(x for x,_ in lines[-1]+[w]),font=f)>W-120: lines.append([])
        lines[-1].append(w)
    for ln in lines:
        x=(W-d.textlength(" ".join(w for w,_ in ln),font=f))/2
        for w,h in ln:
            d.text((x,y),w,font=f,fill=ORANGE if h else WHITE); x+=d.textlength(w+" ",font=f)
        y+=78

def card(d,head,i,n,p):
    d.rounded_rectangle((60,170,1020,600),28,fill=CARD,outline=LINE,width=3)
    d.text((100,210),head,font=font(48),fill=ORANGE)
    xs=[540] if n==1 else [190+700*k/(n-1) for k in range(n)]
    for k in range(n-1):
        d.line((xs[k],420,xs[k+1],420),fill=LINE,width=6)
        if k<i: d.line((xs[k],420,xs[k+1],420),fill=ORANGE,width=6)
    for k,x in enumerate(xs):
        done=k<i or (k==i and p>.75)
        d.ellipse((x-48,372,x+48,468),fill=ORANGE if done else CARD,outline=ORANGE if k<=i else GREY,width=5)
        d.text((x,420),"✓" if done else str(k+1),font=font(46),fill=BG if done else WHITE,anchor="mm")
        d.text((x,510),f"Step {k+1}",font=font(30),fill=GREY,anchor="mm")

def terminal(d,history,cmd,out,p):
    d.rounded_rectangle((40,660,1040,1340),22,fill="#0c0f13",outline=LINE,width=3)
    for k,c in enumerate(("#ff5f56","#ffbd2e","#27c93f")): d.ellipse((70+k*40,685,94+k*40,709),fill=c)
    d.text((1010,697),"DEMO SIMULATION",font=font(22),fill=GREY,anchor="rm")
    mono=font(32,"SansMono"); bold=font(32,"SansMono-Bold")
    rows=[]
    def add(c,o,typed,show):
        for k,l in enumerate(textwrap.wrap("$ "+c[:typed],48,break_on_hyphens=False) or ["$"]): rows.append((l,bold,GREEN if k==0 else WHITE))
        if show:
            for l in o.split("\n"):
                for s in textwrap.wrap(l,48,replace_whitespace=False,drop_whitespace=False): rows.append((s,mono,"#cfd6de"))
    for c,o in history: add(c,o,len(c),True)
    add(cmd,out,int(len(cmd)*min(1,p/.45)),p>.55)
    y=740
    for text,f,c in rows[-12:]: d.text((70,y),text,font=f,fill=c); y+=48

def frame(base,topic,i,line,history,p):
    im=base.copy(); d=ImageDraw.Draw(im); n=len(topic["steps"])
    if i==-1:  # hook
        d.rounded_rectangle((200,330,880,1130),50,fill=CARD,outline=ORANGE,width=7)
        d.rounded_rectangle((430,640,650,800),24,fill=GREY); d.arc((465,545,615,725),180,360,fill=GREY,width=28)
        d.text((540,440),"KALI / LINUX",font=font(52),fill=WHITE,anchor="mm")
        d.text((540,970),"?",font=font(int(170+30*min(1,p*4))),fill=ORANGE,anchor="mm")
        caption(d,line,1260)
    elif i==n:  # call to action
        d.text((540,700),"COMMENT",font=font(84),fill=GREY,anchor="mm")
        d.text((540,860),"PRACTICAL",font=font(150),fill=WHITE,anchor="mm")
        d.rectangle((120,965,120+int(840*min(1,p*3)),977),fill=ORANGE)
        caption(d,line,1100)
    else:
        cmd,out,_=topic["steps"][i]
        card(d,topic["head"],i,n,p); terminal(d,history,cmd,out,p); caption(d,line,1420)
    if CHANNEL: d.text((540,1800),CHANNEL,font=font(36),fill=GREY,anchor="mm")
    return im

def make(topic,output,silent=False):
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    n=len(topic["steps"]); lines=[topic["hook"]]+[s[2] for s in topic["steps"]]+["Aisi aur practicals ke liye comment karo *PRACTICAL*."]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp); clips=[]
        for k,l in enumerate(lines):
            clips.append(tmp/f"{k}.wav"); speak(l,clips[-1],silent)
        (tmp/"list.txt").write_text("".join(f"file '{c}'\n" for c in clips))
        run("ffmpeg","-y","-f","concat","-safe","0","-i",str(tmp/"list.txt"),str(tmp/"voice.wav"))
        proc=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
            "-i",str(tmp/"voice.wav"),"-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",
            "-af","anull" if silent else "loudnorm=I=-15:TP=-1.5","-ar","44100","-c:a","aac","-b:a","160k","-movflags","+faststart","-shortest",str(output)],stdin=subprocess.PIPE)
        base=background(); elapsed=0.0; done=0
        for k,(l,c) in enumerate(zip(lines,clips)):
            i=k-1; elapsed+=duration(c); count=round(elapsed*FPS)-done; done+=count
            history=[(s[0],s[1]) for s in topic["steps"][:max(0,i)]]
            for f in range(count): proc.stdin.write(frame(base,topic,i,l,history,f/max(1,count-1)).tobytes())
        proc.stdin.close()
        if proc.wait(): raise RuntimeError("FFmpeg failed")
    d=duration(output)
    if not 8<d<=180: raise RuntimeError(f"Bad video length: {d:.1f}s")
    return d

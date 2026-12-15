"""Recreate demo slides from the evidence (optional: Pillow plus FFmpeg)."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json
p=Path("evidence")
live=json.loads((p/"live-report.json").read_text())
drift=json.loads((p/"simulated-report.json").read_text())
font=lambda size:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",size)
bg="#101721"; green="#96ebcd"; fg="#edf3ff"; dim="#a2b3c9"; amber="#ffcc91"
def base(chip,title):
    im=Image.new("RGB",(1280,720),bg); d=ImageDraw.Draw(im)
    d.text((72,66),chip,font=font(24),fill=green)
    d.text((72,122),title,font=font(58),fill=fg)
    return im,d
def t(d,x,y,s,size=24,color=fg):
    if d.textlength(s,font=font(size))>1280-x-55: raise ValueError(f"text overflow: {s}")
    d.text((x,y),s,font=font(size),fill=color)
def pane(d,y1,y2):
    d.rounded_rectangle((72,y1,1208,y2),radius=22,fill="#1a2636")
im,d=base("BITTENSOR  /  CHUTES SN64","Subnet Contract Check")
t(d,72,218,"Catch model catalog changes before a client breaks.",30,dim)
pane(d,313,545);t(d,100,344,"01   Read the public catalog",29);t(d,100,410,"02   Check capabilities, context and cost",29);t(d,100,476,"03   Compare against the last known capture",29)
t(d,72,648,"Developer Tools & Infrastructure  •  Working prototype",20,dim);im.save(p/"demo-1.png")
im,d=base("01  /  REAL NETWORK CAPTURE","12 eligible routes")
t(d,72,222,f"HTTP {live['transport']['http']}  ·  {live['model_count']} advertised models  ·  {live['time_utc'][:10]}",26,dim)
pane(d,309,562)
for i,x in enumerate(live["matches"][:3]):
    t(d,100,340+65*i,x["model"],24)
    t(d,932,340+65*i,f"${x['estimated_usd']:.6f}",24,green)
t(d,72,649,"Policy: 64k+ context, structured text, 4k input / 1k output. Price estimate only.",20,dim);im.save(p/"demo-2.png")
im,d=base("02  /  INTENTIONAL OFFLINE REPLAY","Catch a contract break")
t(d,72,221,"Simulated removal of structured-output capability",29,dim)
pane(d,315,565);t(d,100,348,f"{len(drift['drift']['changed'])} model contracts changed",30);t(d,100,418,"0 eligible routes",30);t(d,100,488,"Exit 1: fail safely before any inference call",30,amber)
t(d,72,650,"Replay fixture, not a live incident. No inference calls or wallet actions.",20,dim);im.save(p/"demo-3.png")
logo=Image.new("RGB",(500,300),bg); l=ImageDraw.Draw(logo)
l.line([(80,170),(146,170),(179,101),(224,214),(273,143),(332,143)],width=13,fill=green)
l.rounded_rectangle((332,120,420,181),radius=17,outline=green,width=8)
l.text((82,224),"SUBNET CONTRACT CHECK",font=font(22),fill=fg)
logo.save(p/"logo.png")

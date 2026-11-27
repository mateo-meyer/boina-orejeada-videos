import subprocess,sys
S=sys.argv[1]; OUT="/home/user/repo/public/clips/mate-natural"
TM="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
BASE="eq=contrast=1.07:brightness=0.03:saturation=1.0"
COOL="curves=all='0/0 0.1/0.07 1/1',colorbalance=rm=0.02:bm=-0.025"
DARK="eq=brightness=0.015"
# clip: (zoom, cx, top, extra, outW)
C={"IMG_5214":(1.0,.5,0,"",1440),"IMG_5215":(1.0,.5,0,"",1440),"IMG_5216":(1.0,.5,0,"",1440),
   "IMG_5218":(1.5,.48,.40,COOL,1440),"IMG_5219":(1.3,.47,.172,COOL,1440),
   "IMG_5220":(1.0,.5,0,DARK,1440),"IMG_5220_2":(1.0,.5,0,DARK,1440),"IMG_5221":(1.2,.53,.167,"",2160)}
AUD="highpass=f=80,afftdn=nf=-28:nr=8,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1.0:g=2.5,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=3,loudnorm=I=-16:TP=-2:LRA=7"
for n,(z,cx,top,ex,W) in C.items():
    if n!="IMG_5218": continue
    w=round(2160/z/2)*2; h=round(3840/z/2)*2
    x=min(max(0,round(cx*2160-w/2)),2160-w); y=min(round(top*3840),3840-h)
    vf=f"crop={w}:{h}:{x}:{y},{TM},{BASE}"+(","+ex if ex else "")+f",scale={W}:{W*16//9}:flags=lanczos"
    cmd=["ffmpeg","-v","error","-y","-i",f"{S}/raw/{n}.mov","-map","0:v:0","-map","0:a:0","-vf",vf,"-af",AUD,"-ar","48000",
         "-c:v","libx264","-crf","15","-preset","medium","-pix_fmt","yuv420p","-g","12","-c:a","aac","-b:a","256k",f"{OUT}/{n}.mp4"]
    subprocess.run(cmd,check=True); print(n,"ok",flush=True)

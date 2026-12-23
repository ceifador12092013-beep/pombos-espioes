#!/usr/bin/env python3
"""Monta Pombos espiões PT: frames + narração por frases + intro reutilizada
+ overlay REC com brilho (scanlines, vinheta, REC piscando, mira rastreando)
+ legendas. Sem cientista: termina olho no céu."""
import os, subprocess, sys, math
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(HERE,"pombos-espioes-pt-480p.mp4")
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PHRASES=[(0.0,4.16,"Você já reparou que um pombo sempre está te olhando?"),
(4.41,7.85,"E olha que doideira: talvez ele não seja um pombo"),
(8.10,13.02,"Eles vivem entre nós, nas praças e nos fios... e ninguém desconfia"),
(13.27,18.27,"E o pior: humanos já colocaram câmeras em pombos de verdade"),
(18.52,23.24,"Você joga um farelo... e o espião entrega o disfarce"),
(23.49,29.49,"Então, da próxima vez que um pombo te encarar... sorria. Você pode estar sendo filmado"),
(29.74,35.34,"Aí todos viram a cabeça ao mesmo tempo. Coincidência? Sei...")]
REC_START,REC_END=13.27,18.52
INTRO_START=4.90

# --- overlay REC animado (PIL): brilho de verdade, nada morto ---
def make_rec_overlay():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    d=os.path.join(HERE,"rec-overlay"); os.makedirs(d,exist_ok=True)
    W,H=480,854; n=int((REC_END-REC_START)*24)
    fb=ImageFont.truetype(FONT,34); fs=ImageFont.truetype(FONT,20); fm=ImageFont.truetype(FONT,24)
    for i in range(n):
        t=i/24
        im=Image.new("RGBA",(W,H),(0,0,0,0)); dr=ImageDraw.Draw(im)
        # tinta verde-câmera + scanlines
        dr.rectangle([0,0,W,H],fill=(40,255,140,26))
        for y in range(0,H,4):
            dr.line([(0,y),(W,y)],fill=(0,0,0,55))
        # faixa de varredura descendo (brilho)
        sy=int((t*260)%(H+160))-80
        for k in range(60):
            a=int(70*(1-k/60))
            if 0<=sy+k<H: dr.line([(0,sy+k),(W,sy+k)],fill=(180,255,210,a))
        # vinheta
        vig=Image.new("L",(W,H),0); vd=ImageDraw.Draw(vig)
        vd.ellipse([-W*0.55,-H*0.35,W*1.55,H*1.35],fill=255)
        vig=vig.filter(ImageFilter.GaussianBlur(90))
        black=Image.new("RGBA",(W,H),(0,0,0,190))
        im.paste(black,(0,0),Image.eval(vig,lambda v:255-v))
        dr=ImageDraw.Draw(im)
        # REC piscando com glow
        if (t%1.0)<0.65:
            for r,a in [(26,60),(18,110)]:
                dr.ellipse([34-r,44-r,34+r,44+r],fill=(255,30,30,a))
            dr.ellipse([22,32,46,56],fill=(255,40,40,255))
            dr.text((58,26),"REC",font=fb,fill=(255,60,60,255),stroke_width=2,stroke_fill=(0,0,0,255))
        # timestamp
        dr.text((W-150,30),f"00:00:{13+int(t):02d}:{int((t%1)*24):02d}",font=fs,fill=(220,255,230,255),stroke_width=2,stroke_fill=(0,0,0,255))
        dr.text((28,H-64),"CAM 03 · POMBO-07",font=fs,fill=(220,255,230,255),stroke_width=2,stroke_fill=(0,0,0,255))
        # mira rastreando o sanduíche (segue o balanço do homem)
        cx=int(W/2+95+math.sin(t*1.9)*55); cy=int(H*0.46+math.sin(t*7.6)*8)
        L=58; g=(90,255,150,255)
        for sx,sy in [(-1,-1),(1,-1),(-1,1),(1,1)]:
            dr.line([(cx+sx*L,cy+sy*L),(cx+sx*(L-26),cy+sy*L)],fill=g,width=5)
            dr.line([(cx+sx*L,cy+sy*L),(cx+sx*L,cy+sy*(L-26))],fill=g,width=5)
        dr.ellipse([cx-4,cy-4,cx+4,cy+4],fill=(255,60,60,255))
        dr.text((cx-L,cy+L+10),"ALVO: SANDUÍCHE",font=fm,fill=(255,230,80,255),stroke_width=2,stroke_fill=(0,0,0,255))
        # bateria
        dr.rectangle([W-92,H-58,W-34,H-34],outline=(220,255,230,255),width=3)
        dr.rectangle([W-88,H-54,W-58,H-38],fill=(255,80,60,255))
        im.save(os.path.join(d,f"rec_{i+1:04d}.png"))
    return d

def chunks(text,n=3):
    words=text.split(); out=[]; i=0
    while i<len(words):
        take=n+1 if len(words)-i==n+1 else n
        out.append(" ".join(words[i:i+take]).lower().strip(",")); i+=take
    return out

rec_dir=make_rec_overlay()
filters=["hqdn3d=5:3:7:5"]
LEG=os.path.join(HERE,"legendas-montagem"); os.makedirs(LEG,exist_ok=True); n=0
for idx,(start,end,text) in enumerate(PHRASES):
    cs=[text.lower()] if idx==0 else chunks(text)
    size=23 if idx==0 else 27
    total=sum(len(c.split()) for c in cs); t=start
    for c in cs:
        dur=(end-start)*len(c.split())/total
        tf=os.path.join(LEG,f"leg-{n}.txt"); n+=1
        open(tf,"w").write(c)
        filters.append(f"drawtext=fontfile={FONT}:textfile={tf}:fontsize={size}:fontcolor=yellow:borderw=3:bordercolor=black:x=(w-text_w)/2:y=h*0.865:enable='between(t\\,{t:.2f}\\,{t+dur:.2f})'")
        t+=dur
fc=",".join(filters)+f"[base];[2:v]format=rgba,setpts=PTS+{INTRO_START}/TB[intro];[base][intro]overlay=0:0:eof_action=pass[v1];"
fc+=f"[3:v]format=rgba,setpts=PTS+{REC_START}/TB[rec];[v1][rec]overlay=0:0:eof_action=pass[vout];"
fc+="[1:a]aresample=44100[aout]"
cmd=["ffmpeg","-y","-framerate","24","-i",os.path.join(HERE,"frames/frame_%04d.png"),
 "-i",os.path.join(HERE,"entrada/voz-final.mp3"),
 "-framerate","24","-i",os.path.join(HERE,"intro/frame_%04d.png"),
 "-framerate","24","-i",os.path.join(rec_dir,"rec_%04d.png"),
 "-filter_complex",fc,"-map","[vout]","-map","[aout]","-c:v","libx264",
 "-pix_fmt","yuv420p","-crf","19","-preset","medium","-r","24","-c:a","aac",
 "-b:a","160k","-shortest","-movflags","+faststart",OUT]
r=subprocess.run(cmd,capture_output=True,text=True)
print(r.stderr[-3000:])
if r.returncode!=0: sys.exit(r.returncode)
print("OK",OUT,os.path.getsize(OUT))

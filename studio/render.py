"""Run from the repository root. No network or API keys needed."""
from pathlib import Path
import argparse, subprocess as sp
from PIL import Image
import episode as ep

root = Path(__file__).resolve().parents[1]
out = root / 'build'
out.mkdir(exist_ok=True)
parser = argparse.ArgumentParser()
parser.add_argument('action', choices=['board','clip','full'])
parser.add_argument('--audio',type=Path, help='Use a finished mix instead of the example soundtrack')
parser.add_argument('--start',type=float,default=0)
parser.add_argument('--seconds',type=float,default=5)
args = parser.parse_args()
if args.action == 'board':
    sheet=Image.new('RGB',(960,427*((len(ep.DEMO)+3)//4)))
    for i,t in enumerate(ep.DEMO):
        sheet.paste(ep.frame(round(t*30)).resize((240,427),Image.Resampling.LANCZOS),(240*(i%4),427*(i//4)))
    sheet.save(out/'board.jpg', quality=95)
else:
    start=round(args.start*30) if args.action=='clip' else 0
    stop=round(ep.DURATION*30)
    if args.action=='clip':
        stop=min(stop,start+round(args.seconds*30))
    if not 0<=start<stop: parser.error('Invalid time interval')
    target=out/(args.action+'.mp4')
    audio=args.audio or root/'assets/incognito.mp4'
    command=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-',
        '-ss',str(start/30),'-i',str(audio),'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','16',
        '-pix_fmt','yuv420p','-af','apad','-t',str((stop-start)/30),'-c:a','aac','-b:a','224k','-movflags','+faststart',str(target)]
    with sp.Popen(command,stdin=sp.PIPE) as p:
        for i in range(start,stop):
            p.stdin.write(ep.frame(i).tobytes())
        p.stdin.close()
        if p.wait():raise SystemExit(p.returncode)
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(target),'-f','null','-'],check=True)
    sp.run(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames,duration',str(target)],check=True)

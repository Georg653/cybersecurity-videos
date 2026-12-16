"""Edit ordered recordings using a JSON cut list, preserving pitch."""
from pathlib import Path
import subprocess as sp, numpy as np, json,sys
plan=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8-sig"))
folder=Path(sys.argv[2]).resolve()
rate=24000
out=[]
dest=Path("build")
dest.mkdir(exist_ok=True)
for record in plan:
    path=(folder/record['file']).resolve()
    if not path.is_relative_to(folder):raise ValueError(path.name)
    x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(path),'-ar','24000','-ac','1','-f','s16le','-']),'<i2')
    for a,b,s,gap in record['segments']:
        if not (0<=a<b<=len(x)/rate+.01 and .5<=s<=2 and gap>=0):raise ValueError((path.name,a,b,s,gap))
        print(round(sum(map(len,out))/rate,3),path.name,a)
        y=x[int(a*rate):int(b*rate)]
        z=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-f','s16le','-ar','24000','-ac','1','-i','-','-af',f'atempo={s}','-f','s16le','-'],input=y.tobytes()),'<i2').astype(float)
        if len(z)<500:raise ValueError('Segment too short')
        z[:180]*=np.linspace(0,1,180)
        z[-320:]*=np.linspace(1,0,320)
        out.extend([z,np.zeros(round(gap*rate))])
z=np.concatenate(out)
if not max(abs(z)):raise ValueError('Silent recording')
sp.run(['ffmpeg','-y','-v','error','-f','s16le','-ar','24000','-ac','1','-i','-','-af','loudnorm=I=-16:TP=-1.8:LRA=8','-ar','48000','build/voice.wav'],input=(z*28500/max(abs(z))).astype('<i2').tobytes(),check=True)
print('Duration',len(z)/rate)

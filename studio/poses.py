"""Character poses on the actual background without scene props."""
import episode as ep
from PIL import Image,ImageDraw
from pathlib import Path
out=Path('build')
out.mkdir(exist_ok=True)
sheet=Image.new('RGB',(960,760),(7,9,10))
d=ImageDraw.Draw(sheet)
poses=[(.44,'Думает'),(2.94,'Пожимает плечами'),(3.82,'Смеётся'),(9.23,'Нажимает'),(15.91,'Поворачивается'),(17.39,'Поправляет шляпу'),(19.14,'Удивляется'),(54.7,'Смотрит в камеру')]
def solo():
    ep.dash(0,540,620,ep.M)
    ep.actor(270,1.36,float(1.55<ep.t<4.2 or ep.t>17))
if __name__=='__main__':
    ep.main=solo
    for i,(time,caption) in enumerate(poses):
        tile=ep.frame(round(time*30)).crop((300,804,780,1430)).resize((240,313))
        x,y=i%4*240,i//4*380
        sheet.paste(tile,(x,y))
        d.text((x+120,y+309),caption,ep.W,font=ep.font('segoeuib',17),anchor='mm')
        d.text((x+120,y+341),f'{time:.2f} c',ep.C,font=ep.font('consola',16),anchor='mm')
    sheet.save(out/'poses.jpg',quality=95)

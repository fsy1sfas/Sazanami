from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
base=Path(__file__).parent.parent
a=Image.new('RGBA',(1024,1024));d=ImageDraw.Draw(a)
d.rounded_rectangle((9,9,1015,1015),207,fill=(17,24,34),outline=(58,66,75),width=8)
for y in range(70,966,18):
 x1=81 if 170<y<858 else 165
 for x in range(x1,1024-x1,18):
  d.ellipse((x,y,x+3,y+3),fill=(33,39,46))
for i,c in enumerate(['#ff351e','#ff5238','#f9f9f3']):
 x=91+i*199
 d.polygon([(x,648),(x+135,648),(x+366,260),(x+231,260)],fill=c)
d.polygon([(107,697),(780,697),(748,751),(74,751)],fill='#ef3423')
d.polygon([(74,751),(748,751),(713,784),(135,784)],fill='#b92016')
a.resize((256,256),Image.Resampling.LANCZOS).save(base/'Game/Art/emblem.png')
a.save(base/'Distribution/Sazanami.ico',sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])

"""Generate branded raster social cards from existing website artwork."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import json
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'artwork/social'
OUT.mkdir(parents=True,exist_ok=True)
SPECS=[["app-center","App Center","Windows & Android software","Explore CharlesTech applications and technical learning tools."],["services","Professional Services","Technology. Repair. Personalization.","Smart key fob upgrades, computer repair and engraving."],["smart-key-fob","Digital Smart LCD","Alcantara Edition","Touchscreen key fob customization and vehicle inquiries."],["videos","Video Center","Vehicle upgrade demonstrations","Explore CharlesTech public YouTube Shorts."],["computer-repair","Computer & Laptop Repair","Software and hardware assessment","Describe your device and request an individual quotation."],["laser-engraving","Personalized Laser Engraving","Custom designs and accessories","Inquire about names, artwork and personalized gifts."]]
class AppMetadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='meta':
            self.meta[a.get('property',a.get('name',''))]=a.get('content','')
for page in sorted((ROOT/'apps').glob('*.html')):
    m=AppMetadata()
    m.feed(page.read_text(encoding='utf-8'))
    title=m.meta['og:title'].replace(' | CharlesTech','')
    SPECS.append([page.stem,title,'CharlesTech Application Catalogue',m.meta['description']])
def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def wrap(draw,text,f,maxw):
    result=[]; line=''
    for word in text.split():
        candidate=(line+' '+word).strip()
        if draw.textlength(candidate,font=f)>maxw and line: result.append(line);line=word
        else: line=candidate
    if line: result.append(line)
    return result
for slug,title,subtitle,desc in SPECS:
    im=Image.new('RGB',(1200,630))
    pix=im.load()
    for y in range(630):
        for x in range(1200):
            glow=max(0,1-((x-1000)**2+(y-320)**2)**.5/1000)
            pix[x,y]=(int(7+9*glow),int(20+43*glow),int(39+65*glow))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((30,30,1170,600),radius=30,outline='#367da5',width=2)
    d.rounded_rectangle((66,66,145,130),radius=16,fill='#086fa9')
    d.text((105,98),'CT',font=font(31,True),anchor='mm',fill='white')
    d.text((164,79),'CharlesTech',font=font(34,True),fill='#edf8ff')
    d.line((67,154,1133,154),fill='#367da5',width=2)
    product=slug=='smart-key-fob'
    maxw=625 if product else 1050
    yy=190
    title_size=61 if len(title)<34 else 49
    for line in wrap(d,title,font(title_size,True),maxw):
        d.text((70,yy),line,font=font(title_size,True),fill='#f0f8ff'); yy+=title_size+14
    yy+=12
    for line in wrap(d,subtitle,font(34,True),maxw):
        d.text((70,yy),line,font=font(34,True),fill='#58d9ff');yy+=43
    yy+=18
    for line in wrap(d,desc,font(25),maxw):
        d.text((70,yy),line,font=font(25),fill='#bdd2e8');yy+=34
    if product:
        asset=Image.open(ROOT/'artwork/alcantara/yellow-brown.webp').convert('RGB')
        asset=ImageOps.contain(asset,(380,330))
        im.paste(asset,(780+(380-asset.width)//2,184+(330-asset.height)//2))
    d.text((70,559),'CHARLESTECH  •  OFFICIAL WEBSITE',font=font(19,True),fill='#75badc')
    im.save(OUT/(slug+'.png'),optimize=True)
print('Generated',len(SPECS),'social cards')

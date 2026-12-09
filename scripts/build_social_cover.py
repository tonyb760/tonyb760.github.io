"""Create a landscape social preview for BM-E001 (not the LinkedIn square artwork)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import hashlib, base64

root=Path(__file__).resolve().parents[1]
out=root/"assets/publications/bm-e001-social.jpg"
out.parent.mkdir(parents=True,exist_ok=True)
im=Image.new("RGB",(1200,630),"#101216")
d=ImageDraw.Draw(im)
def font(size,bold=False,mono=False):
    file="DejaVuSansMono.ttf" if mono else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/"+file,size)
def text(x,y,s,size,color="#f1f1ee",bold=False,mono=False):
    f=font(size,bold,mono)
    d.text((x,y),s,font=f,fill=color)
    return d.textlength(s,font=f)
# Restrained geometry, intentionally not an implementation diagram.
d.rectangle((0,0,14,630),fill="#dc4f46")
d.polygon([(1040,0),(1200,0),(1200,160)],fill="#4e2227")
d.line((1095,0,1200,105),fill="#ed9086",width=2)
d.rectangle((56,46,65,75),fill="#ed9086")
text(82,44,"0xTONYB  /  INDEPENDENT ENGINEERING",22,"#b8bcc5",mono=True)
d.line((56,106,1144,106),fill="#383e47",width=2)
text(56,128,"BM-E001  /  ENGINEERING CASE STUDY",22,"#ed9086",mono=True)
w=text(56,177,"Black",104,bold=True)
text(56+w,177,"Magic",104,"#ed9086",bold=True)
text(58,308,"Engineering for Human Accountability",39,bold=True)
text(58,359,"in AI-Assisted Security Assessments",39,bold=True)
text(58,428,"Design principles  /  Evidence discipline  /  Responsible automation",24,"#b8bcc5")
d.line((56,498,1144,498),fill="#383e47",width=2)
text(58,524,"Bhavesh Manhar (0xTonyb)",31,bold=True)
text(58,568,"Creator, Architect & Lead Engineer",23,"#b8bcc5")
text(930,541,"DEC 2026",21,"#ed9086",mono=True)
assert im.size==(1200,630)
im.save(out,quality=91,optimize=True,progressive=True)
raw=out.read_bytes()
assert raw[:2]==b'\xff\xd8'
print("COVER_INFO:",len(raw),hashlib.sha256(raw).hexdigest(),im.size)
b64=base64.b64encode(raw).decode()
for i in range(0,len(b64),4000):
    print("COVER_B64:"+b64[i:i+4000])

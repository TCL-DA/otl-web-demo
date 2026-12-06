import json, sys, numpy as np
from PIL import Image, ImageDraw, ImageOps
D = r"F:\Kho-anh\iphone-photo\Màu"
MA = {
 "IMG_9204": ["P2043AH","M2089A","M2094A","P2166A","M2280A","M2281W","M2283A","M3005A","M3020A","M3023WS","M4022A","M4032A","M4037A","M4042A","M5010A","M5015A","M5023A","M5029A","M5057A","M5057W","M5139A","M5200A","S5203ACT","M5572A","M6083A","M6083W","M6085A","M6090WS"],
 "IMG_9205": ["M8009A","M8024A","M8182W","M8184W","M8187W","M8667A","M8766A","M8902A","M8966A","M9018A","M9018B","M9018W","M9028A","M9029A","M9042A","M9051F","M9076WS","M9077A","M9079W","M9442W","M9443W","M9656A","M9660AS","M9668A","M9676A","M9696C","M9697A","M9697W"],
 "IMG_9206": ["M6181W","M6210A","M6210W","M7050W","M7051W","M7221A","M7244B","M7246W","M7251T","M7253T","M7262A","M7278W","M7281A","M7283T","M7288W","M7290C","P7321A","M7445W","M7678W","M7683WS","M7690T","M7880A","M7883A","M7887B","M8008H","M8017TD","M8033H","M8180W"],
 "IMG_9207": ["M0150A","M0151A","M0163A","M0169A","M0170F","M0172X","M0174A","M0178A","M0181A","M0191A","M0195A","M0197WS","M0210T","M0215D","M1025D","M1062X","P1106T","M1114T","M1116L","M2000FRL","M2004A-TRS","M2023W","M2041W","M2041A","M2044A","M2272A","M2280W","M2288D"],
 "IMG_9208": ["P2300A-TRS","P3027T","M3035FRL","M3051D","M3401A","M4004A-TRS","M4008FRL","M4026A","P4027W","M4028A","M5002A-TRS","M5006D","M5020A","M5022A","M5022C","M5023W","M5198A","M5205A","M5034A","M5446A","M6002A-TRS","M6004FRL","M6007D","P6139A","PS6150ACT","M6170A","M6174A","M6177A"],
 "IMG_9209": ["M6157A","M6182A","M6183A","M6184A","M6185A","M6212A","M6215A","M6282A","M7051WS","M7054W","M7057A","M7120A","M7128A","M7235A","M7235W","M7237A","M7237T","M7237W","M7241ALF","M7260D","M7280W","M7284W","M7686T","M7693A","M7695W","M7697A","M7881A","P8007H"],
}
GOC = {  # tam o mau: tren-trai, tren-phai, duoi-trai, duoi-phai (anh 720x960)
 "IMG_9204": [(125,157),(595,157),(115,830),(610,828)],
 "IMG_9205": [(128,152),(590,152),(120,832),(612,832)],
 "IMG_9206": [(115,158),(577,155),(105,828),(595,828)],
 "IMG_9207": [(120,158),(580,158),(95,833),(595,835)],
 "IMG_9208": [(128,148),(595,142),(125,833),(605,833)],
 "IMG_9209": [(140,158),(615,155),(130,857),(630,855)],
}
def lin(v): v=v/255; return np.where(v<=0.04045,v/12.92,((v+0.055)/1.055)**2.4)
def srgb(v): v=np.clip(v,0,1); return np.where(v<=0.0031308,v*12.92,1.055*v**(1/2.4)-0.055)*255
ra=[]
for k,ds in MA.items():
    im=ImageOps.exif_transpose(Image.open(f"{D}\\{k}.JPG")).convert("RGB"); a=np.asarray(im).astype(float)
    ov=im.copy(); dr=ImageDraw.Draw(ov)
    (x0,y0),(x1,y1),(x2,y2),(x3,y3)=GOC[k]
    for i,ma in enumerate(ds):
        r,c=divmod(i,4); u=c/3; v=r/6
        x=(1-u)*(1-v)*x0+u*(1-v)*x1+(1-u)*v*x2+u*v*x3; y=(1-u)*(1-v)*y0+u*(1-v)*y1+(1-u)*v*y2+u*v*y3
        x,y=int(x),int(y)
        o=a[y-14:y+14,x-34:x+34].reshape(-1,3)
        # bo vung loe sang (choa) : lay trung vi cua 60 % diem toi nhat theo do sang
        L=o.sum(1); o=o[L<=np.percentile(L,60)]; med=np.median(o,0)
        # trang tham chieu: khe giay ben canh (giua 2 cot) + vach duoi chu ma
        dx=78 if c<3 else -78
        w=a[y-20:y+20,x+dx-3:x+dx+3].reshape(-1,3); w=np.median(w[w.sum(1)>=np.percentile(w.sum(1),50)],0)
        cl=lin(med)*(lin(np.array([236.,236.,236.]))/np.maximum(lin(w),1e-3))
        hx="#%02x%02x%02x"%tuple(int(round(z)) for z in srgb(cl))
        ra.append(dict(ma=ma,hex=hx,tho="#%02x%02x%02x"%tuple(int(z) for z in med),anh=k))
        dr.rectangle((x-34,y-14,x+34,y+14),outline=(255,0,0)); dr.rectangle((x+dx-3,y-20,x+dx+3,y+20),outline=(0,0,255))
        dr.rectangle((x-10,y+16,x+10,y+30),fill=hx)
    ov.save(sys.argv[1]+f"\\ov_{k}.png")
json.dump(ra,open(sys.argv[1]+"\\tnp_hd.json","w",encoding="utf-8"),ensure_ascii=False,indent=0)
print(len(ra))

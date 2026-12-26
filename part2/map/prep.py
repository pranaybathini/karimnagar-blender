"""Terrain grid, joined satellite picture, water, border and roads for the map scene. Run by fetch.sh inside cache/map."""
import json,math,numpy as np,rasterio
from rasterio.merge import merge
from PIL import Image,ImageDraw,ImageFilter
Image.MAX_IMAGE_PIXELS=None
W,S,E,N=78.90,17.98,79.70,18.70
Y=lambda a:math.log(math.tan(math.pi/4+math.radians(a)/2))
V=lambda la:(Y(N)-Y(la))/(Y(N)-Y(S));U=lambda lo:(lo-W)/(E-W)
src=[rasterio.open(p) for p in ('N18E079.tif','N18E078.tif','N17E079.tif')]
a,tr=merge(src,bounds=(W,S,E,N),nodata=-9999);a=a[0];a[a<-100]=np.nan;print('dem',a.shape,np.nanmin(a),np.nanmax(a),'missing',np.isnan(a).mean())
a=np.where(np.isnan(a),np.nanmedian(a),a)
im=Image.fromarray(a.astype('f4'))
GX,GY=1601,1441
g=np.asarray(im.resize((GX,GY),Image.BOX)).copy();np.save('height.npy',g.astype('f4'));print('grid',g.shape,g.min(),g.max())
# picture
d=Image.open('district.jpg').convert('RGB');w,h=d.size
d.save('ground.jpg',quality=95);print('picture',w,h)
# water mask in the picture's own projection
m=Image.new('L',(w,h),0);D=ImageDraw.Draw(m);P=lambda gm:[(U(p['lon'])*w,V(p['lat'])*h) for p in gm]
def rings(ws):
    ws=[list(x) for x in ws if len(x)>1];out=[]
    while ws:
        r=ws.pop(0);go=True
        while r[0]!=r[-1] and go:
            go=False
            for i,q in enumerate(ws):
                if q[0]==r[-1]:r+=q[1:];ws.pop(i);go=True;break
                if q[-1]==r[-1]:r+=q[::-1][1:];ws.pop(i);go=True;break
        out.append(r)
    return out
for e in json.load(open('water.json'))['elements']:
    if e['type']=='way':D.polygon(P(e['geometry']),fill=255)
    else:
        for role,v in (('outer',255),('inner',0)):
            for r in rings([P(q['geometry']) for q in e['members'] if q.get('geometry') and q.get('role')==role]):
                if len(r)>2:D.polygon(r,fill=v)
m.filter(ImageFilter.GaussianBlur(1.2)).save('water.png')
b=json.load(open('border.json'))['elements'][0];R=rings([[(p['lon'],p['lat']) for p in q['geometry']] for q in b['members'] if q.get('geometry') and q.get('role')=='outer'])
R.sort(key=len);print('border rings',[len(r) for r in R],'closed',R[-1][0]==R[-1][-1],'extent',[f(p[i] for p in R[-1]) for i in (0,1) for f in (min,max)])
road=[(e['tags']['highway'],[(p['lon'],p['lat']) for p in e['geometry']]) for f in ('roads','cityroads') for e in json.load(open(f+'.json'))['elements']]
json.dump(dict(border=R[-1],roads=road),open('lines.json','w'));print('roads',len(road))
# soft mask of the district, to dim everything outside it
w,h=2048,1942;m=Image.new('L',(w,h),0);ImageDraw.Draw(m).polygon([(U(x)*w,V(y)*h) for x,y in R[-1]],fill=255);m.filter(ImageFilter.GaussianBlur(3)).save('inside.png')

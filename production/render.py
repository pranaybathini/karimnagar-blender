import bpy as b,sys,os,time,resource
from pathlib import Path
engine,width,samples,start,end,step,folder=sys.argv[sys.argv.index('--')+1:]
s=b.context.scene
s.render.engine='CYCLES' if engine=='cycles' else 'BLENDER_EEVEE'
if engine=='cycles':
 p=b.context.preferences.addons['cycles'].preferences
 try:
  p.compute_device_type='METAL'
  p.refresh_devices()
  for d in p.devices:
   d.use=d.type=='METAL'
   print(d.name,d.type,d.use)
  if any(d.use for d in p.devices):s.cycles.device='GPU'
 except Exception as e:print(e)
 s.cycles.samples=int(samples)
 s.cycles.max_bounces=5
 s.cycles.use_denoising=True
 s.render.use_persistent_data=True
else:s.eevee.taa_render_samples=int(samples)
s.render.resolution_percentage=100
s.render.resolution_x=int(width)
s.render.resolution_y=int(width)*9//16
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
out=Path(folder).resolve()
out.mkdir(exist_ok=True,parents=True)
for i in range(int(start),int(end)+1,int(step)):
 f=out/f'{i:04}.png'
 if f.exists():continue
 s.frame_set(i)
 t=time.monotonic()
 tmp=out/'partial.png'
 s.render.filepath=str(tmp)
 b.ops.render.render(write_still=True)
 tmp.replace(f)
 with open(out/'timings.csv','a') as log:print(i,engine,width,samples,round(time.monotonic()-t,2),resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,sep=',',file=log)

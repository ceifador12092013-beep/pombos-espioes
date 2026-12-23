# Renderiza trecho escondendo outras cenas (grupo pelo offset X).
import bpy, os, sys
argv=sys.argv[sys.argv.index('--')+1:]
start,end=int(argv[0]),int(argv[1])
BASE=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
sc=bpy.context.scene
CUTS=[(107,0),(195,20),(319,40),(445,60),(565,80),(715,100),(849,120)]
def gx_for(f):
    for lim,gx in CUTS:
        if f<lim: return gx
    return 120
groups={}
for o in sc.objects:
    if o.name in ('Cam','Sol','PomboMesh','PomboRig'):
        o.hide_render=o.name in ('PomboMesh','PomboRig'); continue
    gx=int(round(o.matrix_world.translation.x/20.0))*20
    groups.setdefault(gx,[]).append(o)
sc.cycles.samples=8
sc.render.threads_mode='FIXED'; sc.render.threads=1
os.makedirs(os.path.join(BASE,'frames'),exist_ok=True)
for f in range(start,end+1):
    path=os.path.join(BASE,'frames',f'frame_{f:04d}.png')
    if os.path.exists(path): continue
    gx=gx_for(f); sc.frame_set(f)
    for g,objs in groups.items():
        for o in objs:
            o.hide_render=(g!=gx)
    sc.render.filepath=path
    bpy.ops.render.render(write_still=True)
print('RANGE OK',start,end)

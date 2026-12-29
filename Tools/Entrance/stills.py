"""Render one or more preset camera views of the packed model with Blender Cycles."""
import argparse
from pathlib import Path
import sys
import bpy

scene=bpy.context.scene
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('cameras',nargs='*',default=['Connected','Reverse','Wear'])
parser.add_argument('--out',type=Path,default=Path(bpy.data.filepath).parent/'renders')
parser.add_argument('--samples',type=int,default=64)
parser.add_argument('--scale',type=int,default=100)
parser.add_argument('--denoise',action='store_true',help='Use OpenImageDenoise in supported Cycles builds')
params=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
folder=params.out.resolve()
folder.mkdir(exist_ok=True,parents=True)
scene.render.resolution_percentage=params.scale
scene.render.use_persistent_data=True
scene.cycles.samples=params.samples
scene.cycles.use_denoising=params.denoise
if params.denoise:
 scene.cycles.denoiser='OPENIMAGEDENOISE'
for tag in params.cameras:
 camera=bpy.data.objects.get('Cam_'+tag)
 if camera is None or camera.type!='CAMERA':
  raise ValueError(f'No camera named Cam_{tag}.')
 scene.camera=camera
 scene.frame_set(int(camera.get('photo_frame',1)))
 scene.render.resolution_x=camera['width']
 scene.render.resolution_y=camera['height']
 scene.view_settings.exposure=camera['EV']
 scene.render.filepath=str(folder/(tag+'.png'))
 bpy.ops.render.render(write_still=True)

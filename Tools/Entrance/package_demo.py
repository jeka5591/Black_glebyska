"""Pack only the files needed to open the first-person demo in Godot 4."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile

directory=Path(__file__).parent.resolve()
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out',type=Path,default=Path('Entrance_Godot.zip'))
parser.add_argument('--models',type=Path,default=directory.parent.parent/'Models/Entrance')
args=parser.parse_args()
contents={name:args.models/name for name in ('Entrance.glb','Entrance.gd','Entrance.tscn','LiftMirror.gd','LiftMirror.gdshader','Walk.gd','Walk.tscn')}
contents['project.godot']=directory/'project.godot.in'
contents['Entrance.glb.import']=directory/'Entrance.glb.import.in'
contents['README.txt']=directory/'Walk.txt'
for src in contents.values():
 if not src.is_file():raise FileNotFoundError(src)
args.out.parent.mkdir(exist_ok=True,parents=True)
with ZipFile(args.out,'w',compression=ZIP_DEFLATED,compresslevel=5) as z:
 for name,src in contents.items():z.write(src,name)
with ZipFile(args.out,'r') as z:
 error=z.testzip()
 if error:raise ValueError(f'Could not verify {error}')
print(args.out.resolve())

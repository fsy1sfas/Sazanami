"""Package the verified 01:05.242 lap as a fixed opponent and, separately, a native 12 Hz ghost."""
from course import *
import json,hashlib
verified=json.loads((root/'docs/race.json').read_text(encoding='utf-8'))
assert verified['pass'] and verified['event']=='race' and verified['input_frames']==7829
sample=np.fromfile(work/'checkRace.trace',dtype='<f8').reshape(-1,25)
u=np.fromfile(root/'Game/Pilot/Input/race.bin',dtype='<f8').reshape(-1,10)
assert len(u)==len(sample)==verified['input_frames']
assert np.max(np.abs(u[1:,5:]-sample[:-1,:5]))<1e-6
assert sample[-2,0]<finish<=sample[-1,0]
poses=np.c_[sample[:,0],sample[:,1],sample[:,3]+sample[:,9],sample[:,2],sample[:,4],sample[:,7],sample[:,8],sample[:,9]]
poses=np.vstack([[0.,-2.18,0.,0.,0.,0.,0.,0.],poses])
path=root/'Game/Pilot/Input'/'01_05_242.ghost120'
path.write_bytes(poses.astype('<f4').tobytes())
native=poses[::10,:3].astype('<f4')
if (len(poses)-1)%10!=0:native=np.vstack([native,poses[-1,:3]])
(work/'01_05_242.ghost').write_bytes(struct.pack('<II',0x535a3130,len(native))+native.astype('<f4').tobytes())
print('Full samples',len(poses),path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest(),'12Hz samples',len(native))


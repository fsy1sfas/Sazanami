from export_input import *
from hashlib import sha256
import json
def publish(name,sol,mode=0,level=1,laps=1,assist=False):
 h,u,m=sol
 path=root/'Game/Pilot/Input'
 arr=write(sol,name,path)
 finish_tick=0
 if laps>1:
  finish_tick=int(np.searchsorted(h[:,0],length*(laps-1)+26))
 stats=dict(mode=mode,level=level,laps=laps,assist=assist,frames=len(u),time=(len(u)-finish_tick)/120,sha256=sha256(arr.tobytes()).hexdigest(),track=sha256(raw).hexdigest())
 (path/(name+'.json')).write_text(json.dumps(stats,indent=2),encoding='utf8')
 print(name,stats)
if __name__=='__main__':
 publish(sys.argv[2],read(sys.argv[1]),*[int(a) for a in sys.argv[3:]])

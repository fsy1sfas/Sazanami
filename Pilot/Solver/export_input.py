from model import *
def write(sol,name,folder=work):
 h,u,m=sol
 # Rows are gas, brake, axis, handbrake, boost plus s,x,v,heading,yaw for cross-checks, 64-bit little endian
 a=np.ascontiguousarray(np.c_[u,h[:-1,:5]],dtype='<f8')
 (folder/(name+'.bin')).write_bytes(a.tobytes())
 return a
if __name__=='__main__':
 for name in sys.argv[1:]:write(read(name),name)

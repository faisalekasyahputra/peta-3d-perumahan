# perata ringan 3x3 untuk peta cahaya, tanpa scipy (Blender tidak membawanya)
import numpy as np
def halus(a):
    p=np.pad(a,((1,1),(1,1),(0,0)),'edge'); w=((1,2,1),(2,4,2),(1,2,1)); return sum(w[i][j]*p[i:i+a.shape[0],j:j+a.shape[1]] for i in range(3) for j in range(3))/16

import itertools, math
p=[0.01760299519,0.101852149665,0.015531466738,0.087648621096,0.257296319221,0.189729912195,0.1751947264,0.155143809495]
# A product of three binary spectra has log probabilities forming a 3-cube.
logs=sorted([-math.log(x) for x in p]); base=logs[0]; diffs=[x-base for x in logs]
best=(1e9,None)
for i,j,k in itertools.combinations(range(1,8),3):
 a,b,c=diffs[i],diffs[j],diffs[k]
 cube=sorted([0,a,b,c,a+b,a+c,b+c,a+b+c])
 err=max(abs(x-y) for x,y in zip(cube,diffs))
 if err<best[0]: best=(err,(a,b,c,cube,diffs))
print(best)


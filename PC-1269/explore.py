import numpy as np
from scipy.signal import find_peaks
from scipy import linalg

r=np.loadtxt('data/c01.dat')
t=r[:,0]; p=(r[:,1]-1j*r[:,3])*1000
for sign in (1,-1):
 print('sign',sign,abs(np.sum((p-np.mean(p))*np.exp(-sign*2j*np.pi*.848*t)))/len(t))

def local(t,p,width=10,f=.848):
 n=round(width/.05/2); u=np.arange(-n,n+1)*.05
 h=np.hanning(len(u))
 E=np.exp(2j*np.pi*f*u); A=np.exp(2j*np.pi*u)
 X=np.column_stack([np.ones(len(u)),u,u*u,E,E.conj(),A,A.conj()])
 w=np.linalg.pinv(X*np.sqrt(h)[:,None])*np.sqrt(h)[None,:]
 z=np.convolve(p,w[3,::-1],mode='valid')*np.exp(-2j*np.pi*f*t[n:-n])
 return t[n:-n],z
for width in (8,10,12,14):
 tt,z=local(t,p,width)
 peaks,_=find_peaks(-abs(z),distance=60)
 print('\nwidth',width,'rms',np.sqrt(np.mean(abs(z)**2)))
 print([(round(tt[i],2),round(abs(z[i]),1)) for i in peaks if 1910<tt[i]<1945 or 2005<tt[i]<2023])
 print('values',[(year,round(abs(z[np.argmin(abs(tt-year))]),1)) for year in [1925,1930,1935,2015,2017,2019,2021]])
 for a,b in [(1924,1936),(2011,2021)]:
  i=np.argmin(abs(tt-a)); j=np.argmin(abs(tt-b)); print('delta',a,b,round(np.rad2deg(np.angle(z[j]/z[i])),1),'amps',round(abs(z[i]),1),round(abs(z[j]),1))

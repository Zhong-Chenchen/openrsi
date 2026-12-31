exec(open('explore.py').read().split('for width in')[0])
c=np.loadtxt('data/c04.txt'); tc=1900+(c[:,4]+2400000.5-2415020.31352)/365.242198781
select=(t>=tc[0])&(t<=tc[-1]); ti=t[select]
pc=(np.interp(ti,tc,c[:,5])-1j*np.interp(ti,tc,c[:,6]))*1000
print('raw RMS',np.sqrt(np.mean(abs(p[select]-pc)**2)))
t0,z0=local(t,p,8); t1,z1=local(ti,pc,8)
inds=np.searchsorted(t0,t1);print('envelope RMS',np.sqrt(np.mean(abs(z0[inds]-z1)**2)))
for year in (1970,1990,2010,2018,2021):
 i=np.argmin(abs(t1-year)); print(year,round(abs(z0[inds[i]]),3),round(abs(z1[i]),3),round(np.angle(z0[inds[i]]/z1[i],deg=True),3))

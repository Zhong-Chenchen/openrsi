
function build(w,h){
 const W=w+1,H=h+1,N=W*H,sink=N-1,stop=(1<<sink)-1,key=(m,z)=>m*N+z;
 const enCache=new Map();
 function en(m,s){const k=m*(h+w+1)+s;if(enCache.has(k))return enCache.get(k);const a=[];for(let j=0;j<=Math.min(h,s);j++)for(let i=0;i<W;i++){const u=i+j*W;if(m>>u&1)continue;if(!j||(m>>(u-W)&1))a.push(u);break}enCache.set(k,a);return a}
 const active=[],rates=[],filt=[];
 for(let s=0;s<=w+h;s++){
 let start=0;if(s>h)for(let j=0;j<H;j++)start+=((1<<(s-h))-1)<<(j*W)
 const todo=[start],seen=new Set(todo);for(const x of todo)for(const z of en(x,s))if(z!==sink){const y=x+(1<<z);if(!seen.has(y)){seen.add(y);todo.push(y)}}
 active.push(todo);const seq=[];
 for(let r=Math.min(H,W);r>0;r--){const score=new Map();for(const x of [...todo].reverse()){const f=en(x,s);score.set(x,Number(f.length===r)+Math.max(0,...f.filter(u=>u!==sink).map(u=>score.get(x+(1<<u)))))}for(let i=0;i<score.get(start);i++)seq.push(r)}
 rates.push(seq);filt.push(s<h||s===h+w?0:1<<(s-h+W*h))
 }
 function setup(p){
 const edges=new Map;let u=0;for(const a of p){const v=u+(a==='E'?1:W);edges.set(u,v);u=v}edges.set(u,null)
 return active.map((todo,s)=>{const M=new Map(),rev=new Map();for(const x of todo){const f=en(x,s);for(const z of f){if(!edges.has(z))continue;const v=key(x,z),dst=[];for(const k of f){if(k===sink)continue;const y=x+(1<<k);let nxt=z;if(k===z){nxt=edges.get(z);if(!en(y,s).includes(nxt))continue}const uk=key(y,nxt);dst.push(uk);if(!rev.has(uk))rev.set(uk,[]);rev.get(uk).push(v)}M.set(v,[f.length,dst])}}if(s>h)for(const [v,[r,dst]]of M)M.set(v,[r,rev.get(v)??[]]);return M})
 }
 function mul(v,M,r){const out=new Map();const add=(k,x)=>out.set(k,(out.get(k)??0n)+x);for(const [k,x]of v){const [d,L]=M.get(k);if(d!==r)add(k,BigInt(r-d)*x);for(const u of L)add(u,x)}return new Map([...out].filter(([k,x])=>x!==0n))}
 function* series([a,b],F,s){for(const r of rates[s]){if(!b.size)return;if([...a.values(),...b.values()].some(x=>x<=0n))throw Error('nonpositive');yield [a,b];a=mul(a,F[0][s],r);b=mul(b,F[1][s],r)}if(b.size)throw Error('nonterminated')}
 const gcd=(a,b)=>b?gcd(b,a%b):a;
 function project(Q,bit,back){if(!bit&&!back)return Q;return new Map([...Q].filter(([k,v])=>back?back.has(k):Math.floor(k/N)&bit))}
 function side(F,left){const p=left?key(0,0):key(stop,sink);let vv=[[new Map([[p,1n]]),new Map([[p,1n]])]];for(let i=0;i<(left?h:w);i++){const s=left?i:h+w-i,Z=new Map();for(const v of vv)for(const x of series(v,F,s)){let b=project(x[1],left?filt[s]:0,left?null:F[1][s-1]);if(!b.size)continue;let a=project(x[0],left?filt[s]:0,left?null:F[0][s-1]);const g=[...a.values(),...b.values()].reduce(gcd,0n);a=new Map([...a].map(([k,y])=>[k,y/g]));b=new Map([...b].map(([k,y])=>[k,y/g]));const sk=t=>[...t].sort((x,y)=>x[0]-y[0]).map(([k,v])=>k+':'+v).join(',');Z.set(sk(a)+'|'+sk(b),[a,b])}vv=[...Z.values()]}return vv}
 const ref=setup('E'.repeat(w)+'N'.repeat(h));
 function test(p){
 const F=[ref,setup(p)],A=side(F,true),B=side(F,false);if(!A.length||!B.length)throw Error('empty');
 let pairs=0,strict=false;const width=256n,pad=1n<<(width-1n);
 const mask=pad*((1n<<(width*BigInt(B.length)))-1n)/((1n<<width)-1n);
 let bound=0n;const columns=[new Map(),new Map()];for(let i=0;i<B.length;i++)for(let k=0;k<2;k++)for(const [u,t]of B[i][k]){if(t>bound)bound=t;columns[k].set(u,(columns[k].get(u)??0n)+(t<<(BigInt(i)*width)))}
 const sum=x=>[...x.values()].reduce((a,b)=>a+b,0n);
 for(const a of A)for(const [x,y]of series(a,F,h)){pairs+=B.length;if(sum(x)*bound>=pad||sum(y)*bound>=pad)throw Error('overflow');let diff=0n;for(const [u,t]of x)diff+=t*(columns[0].get(u)??0n);for(const [u,t]of y)diff-=t*(columns[1].get(u)??0n);if(((mask+diff)&mask)!==mask)return {p,pass:false,pairs,A:A.length,B:B.length};strict ||=diff!==0n}
 return {p,pass:strict,pairs,A:A.length,B:B.length}
 }
 return {test,rates:rates.map(x=>x.length)}
 }
 function words(w,h,p='',out=[]){if(!w&&!h){out.push(p);return out}if(w)words(w-1,h,p+'E',out);if(h)words(w,h-1,p+'N',out);return out}
 
const b=build(4,2);const result=words(4,2).slice(1).map(b.test);console.log(JSON.stringify({rates:b.rates,result,total:result.reduce((s,x)=>s+x.pairs,0)}));

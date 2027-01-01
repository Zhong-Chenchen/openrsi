
function verify(w,h,only=null,plain=false){
  // State: an ideal represented by the number of filled sites in each row.
  // The mark, unlike the full chain, is determined by the first unfinished path site.
  const width=w+1,height=h+1;
  const states=[];
  function enumerate(row,ceiling){
    if(row.length===height){if(row[height-1]<=w)states.push(row);return}
    for(let a=0;a<=ceiling;a++)enumerate([...row,a],a);
  }
  enumerate([],width);
  states.sort((a,b)=>a.reduce((s,k)=>s+k,0)-b.reduce((s,k)=>s+k,0));
  const ids=new Map(states.map((x,i)=>[x.join(),i])),S=states.length;
  const empty=ids.get(new Array(height).fill(0).join()),final=ids.get(Array(h).fill(width).concat(w).join());
  function choices(x,s){
    const out=[];
    for(let j=0;j<=Math.min(s,h);j++)if(x[j]<width&&(!j||x[j]<x[j-1])){
      const next=x.slice();next[j]++;
      out.push({row:j,col:x[j],target:ids.get(next.join())});
    }
    return out;
  }
  const stages=Array.from({length:w+h+1},(_,s)=>{
    const minimum=Math.max(0,s-h),start=ids.get(new Array(height).fill(minimum).join());
    const allowed=states.map(x=>x[h]>=minimum && x.slice(Math.min(s,h)+1).every(a=>a===0));
    const transitions=states.map((x,i)=>allowed[i]?choices(x,s):[]);
    const rates=transitions.map(a=>a.length);
    const list=[];
    for(let r=Math.min(width,height);r>=1;r--){
      const dp=Array(S).fill(0);
      for(let i=S-1;i>=0;i--)if(allowed[i]){
        dp[i]=Number(rates[i]===r)+Math.max(0,...transitions[i].filter(z=>z.target!==undefined).map(z=>dp[z.target]));
      }
      list.push(...Array(dp[start]).fill(r));
    }
    return {s,allowed,transitions,rates,list};
  });
  function matrices(word){
    let i=0,j=0;const path=[[i,j]];
    for(const c of word)path.push([i+=c==='E'?1:0,j+=c==='N'?1:0]);
    return stages.map(st=>{
      const valid=states.map((x,k)=>{
        if(!st.allowed[k])return false;
        const [i,j]=path.find(([i,j])=>x[j]<=i);
        return st.transitions[k].some(z=>z.col===i&&z.row===j);
      });
      const adj=states.map(()=>[]);
      for(let k=0;k<S;k++)if(valid[k])for(const z of st.transitions[k])if(z.target!==undefined&&valid[z.target]){
        if(st.s>h)adj[z.target].push(k);else adj[k].push(z.target);
      }
      return {valid,adj,rates:st.rates,list:st.list};
    });
  }
  function mul(v,M,r){
    const out=new Map(),add=(k,n)=>out.set(k,(out.get(k)??0n)+n);
    for(const [k,n]of v){
      if(!M.valid[k])throw Error('invalid state');
      add(k,n*BigInt(r-M.rates[k]));
      for(const t of M.adj[k])add(t,n);
    }
    return new Map([...out].filter(([k,n])=>n));
  }
  function* series(v,F,s){
    let [a,b]=v;
    for(const r of stages[s].list){
      if(!b.size)return;
      if([...a.values(),...b.values()].some(n=>n<0n))throw Error('negative coefficient');
      yield [a,b];
      a=mul(a,F[0][s],r);b=mul(b,F[1][s],r);
    }
    if(b.size||a.size)throw Error('annihilator failure');
  }
  function gcd(a,b){while(b)[a,b]=[b,a%b];return a}
  function reduce(pair){
    const g=pair.flatMap(x=>[...x.values()]).reduce(gcd,0n);
    return pair.map(x=>new Map([...x].map(([k,n])=>[k,n/g])));
  }
  function side(F,left){
    const s0=left?empty:final;
    let rows=[[new Map([[s0,1n]]),new Map([[s0,1n]])]];
    for(let i=0;i<(left?h:w);i++){
      const s=left?i:w+h-i,next=left?s+1:s-1;
      const out=new Map();
      for(const row of rows)for(const pair of series(row,F,s)){
        const [a,b]=pair.map((v,j)=>new Map([...v].filter(([k,n])=>F[j][next].valid[k])));
        if(!b.size)continue;
        const r=reduce([a,b]);
        const key=r.map(x=>[...x].sort((a,b)=>a[0]-b[0]).map(([k,n])=>k+':'+n).join(',')).join('|');
        out.set(key,r);
      }
      rows=[...out.values()];
    }
    return rows;
  }
  function words(w,h,p='',out=[]){if(!w&&!h){out.push(p);return out}if(w)words(w-1,h,p+'E',out);if(h)words(w,h-1,p+'N',out);return out}
  const ref=matrices('E'.repeat(w)+'N'.repeat(h)),results=[];
  for(const p of (only??words(w,h).slice(1))){
    const F=[ref,matrices(p)],A=side(F,true),B=side(F,false);
    let count=0,positive=false;
    const bits=256n,pad=1n<<(bits-1n),mask=pad*((1n<<(bits*BigInt(B.length)))-1n)/((1n<<bits)-1n);
    const packed=[Array(S).fill(0n),Array(S).fill(0n)];let bound=0n;
    for(let i=0;i<B.length;i++)for(let j=0;j<2;j++)for(const[k,n]of B[i][j]){if(n>bound)bound=n;packed[j][k]+=n<<(BigInt(i)*bits)}
    const sum=v=>[...v.values()].reduce((a,b)=>a+b,0n);
    const dot=(a,b)=>{let d=0n;for(const [k,n]of a)d+=n*(b.get(k)??0n);return d};
    for(const row of A)for(const [a,b]of series(row,F,h)){
      count+=B.length;
      if(plain){for(const[c,d]of B){const z=dot(a,c)-dot(b,d);if(z<0n)throw Error('negative '+p);positive||=z>0n}}
      else{
        if(sum(a)*bound>=pad||sum(b)*bound>=pad)throw Error('digit overflow');
        let diff=0n;for(const[k,n]of a)diff+=n*packed[0][k];for(const[k,n]of b)diff-=n*packed[1][k];
        if(((mask+diff)&mask)!==mask)throw Error('negative '+p);
        positive||=diff!==0n;
      }
    }
    if(!positive)throw Error('no strict witness '+p);
    results.push({p,A:A.length,B:B.length,count,positive});
  }
  return {w,h,states:S,rates:stages.map(s=>s.list.length),results,total:results.reduce((a,r)=>a+r.count,0)};
}

const [w='4', h='2', mode='plain'] = process.argv.slice(2); console.log(JSON.stringify(verify(Number(w),Number(h),null,mode==='plain'), null, 2));

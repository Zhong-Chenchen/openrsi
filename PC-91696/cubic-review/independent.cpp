#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <vector>
using namespace std;
using Mon = array<int,6>;
constexpr int P=11, Q=23;
int m11(int n) {return (n%P+P)%P;}
Mon shift(Mon a,int n) {
  for(int &i:a) i=m11(i+n);
  sort(a.begin(),a.begin()+3); sort(a.begin()+3,a.end()); return a;
}
int weight(const Mon& a) {return m11(a[0]+a[1]+a[2]-a[3]-a[4]-a[5]);}
int main() {
  int powr[11]={1}; for(int i=1;i<11;i++) powr[i]=powr[i-1]*2%Q;
  vector<Mon> reps[11]; map<Mon,pair<int,int>> lookup;
  for(int a=0;a<11;a++) for(int b=a;b<11;b++) for(int c=b;c<11;c++)
   for(int d=0;d<11;d++) for(int e=d;e<11;e++) for(int f=e;f<11;f++) {
    Mon v{a,b,c,d,e,f}; if(lookup.count(v)) continue;
    int w=weight(v), index=reps[w].size(); reps[w].push_back(v);
    for(int t=0;t<11;t++) {auto inserted=lookup.emplace(shift(v,t),make_pair(index,t)); if(!inserted.second) return 2;}
   }
  for(int w=0;w<11;w++) if(reps[w].size()!=676) return 3;
  vector<array<int,4>> small[11];
  for(int a=0;a<11;a++) for(int b=a;b<11;b++) for(int c=0;c<11;c++) for(int d=c;d<11;d++) {
    array<int,4> u{a,b,c,d}; bool minimal=true;
    for(int t=1;t<11;t++) {array<int,4> v{m11(a+t),m11(b+t),m11(c+t),m11(d+t)}; sort(v.begin(),v.begin()+2);sort(v.begin()+2,v.end()); if(v<u){minimal=false;break;}}
    if(minimal) small[m11(a+b-c-d)].push_back(u);
  }
  for(auto &s:small) if(s.size()!=36) return 4;
  static uint8_t sub[23][23][23];
  for(int h=0;h<Q;h++)for(int a=0;a<Q;a++)for(int b=0;b<Q;b++)sub[h][a][b]=(a-h*b%Q+Q)%Q;
  int inv[23]={}; for(int a=1;a<Q;a++)for(int b=1;b<Q;b++)if(a*b%Q==1)inv[a]=b;
  const int slopes[]={3,4,5,7,8,9};
  for(int k=1;k<11;k++) for(int slope:slopes) {
    int l=m11(2*k*slope); vector<vector<uint8_t>> A;
    for(int line=0;line<3;line++)for(int t=1;t<11;t++) {
      int d=line==0?0:t, f=line==0?t:(line==1?0:m11(-2*t));
      for(auto u:small[m11(k-d)]) {
        vector<uint8_t> row(676,0);
        for(int j=0;j<11;j++) {
          Mon v{u[0],u[1],m11(j+d),u[2],u[3],j};
          sort(v.begin(),v.begin()+3); sort(v.begin()+3,v.end());
          auto [col,off]=lookup.at(v); row[col]=(row[col]+powr[m11(f*j+l*off)])%Q;
        }
        A.push_back(move(row));
      }
    }
    int rank=0;
    for(int col=0;col<676;col++) {
      int pivot=rank; while(pivot<(int)A.size() && !A[pivot][col])pivot++;
      if(pivot==(int)A.size())continue;
      swap(A[rank],A[pivot]); int scale=inv[A[rank][col]];
      for(int j=col;j<676;j++)A[rank][j]=A[rank][j]*scale%Q;
      for(int i=rank+1;i<(int)A.size();i++)if(A[i][col]) {
        int factor=A[i][col]; auto* table=sub[factor][0]; (void)table;
        for(int j=col;j<676;j++)A[i][j]=sub[factor][A[i][j]][A[rank][j]];
      }
      rank++;
    }
    cout << "a="<<slope<<" k="<<k<<" l="<<l<<" rows="<<A.size()<<" cols=676 rank="<<rank<<" codim="<<676-rank<<endl;
    if(rank!=675)return 5;
  }
}

#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <unordered_map>
#include <vector>

// Exponent vectors on coordinates 2,...,10, packed into 3 bits per coordinate.
struct Mono { uint32_t bits; int weight; };
std::vector<Mono> degree(int n) {
    std::vector<Mono> result;
    auto enumerate = [&](auto&& self, int i, int left, uint32_t bits, int weight) -> void {
        if (i == 8) {
            result.push_back({bits | (uint32_t(left) << (3*i)), (weight + 10*left)%11});
            return;
        }
        for (int c=0; c<=left; ++c)
            self(self,i+1,left-c,bits | (uint32_t(c) << (3*i)),(weight+(i+2)*c)%11);
    };
    enumerate(enumerate,0,n,0,0);
    return result;
}
uint64_t key(uint32_t x, uint32_t y) { return uint64_t(x) | (uint64_t(y)<<27); }
int main() {
    constexpr int q=89;
    int power[11]={1};
    for(int i=1;i<11;++i) power[i]=power[i-1]*2%q;
    if(power[10]*2%q!=1 || power[1]==1) return 2;
    int inverse[q]={0};
    for(int x=1;x<q;++x) for(int y=1;y<q;++y) if(x*y%q==1) inverse[x]=y;
    for(int x=1;x<q;++x) if(!inverse[x]) return 3;
    auto x4=degree(4), y3=degree(3), x3=degree(3), y2=degree(2);
    std::unordered_map<uint64_t,int> index;
    index.reserve(10000);
    for (const auto& y:y3) for (const auto& x:x4)
        if(x.weight==y.weight) index.emplace(key(x.bits,y.bits),int(index.size()));
    const int width=index.size();
    if(width!=7425 || x3.size()!=165 || y2.size()!=45) return 4;
    std::vector<std::vector<uint8_t>> pivots(width);
    std::vector<int32_t> row(width);
    int rows=0, rank=0;
    for (auto yi=y2.rbegin();yi!=y2.rend();++yi) for(auto xi=x3.rbegin();xi!=x3.rend();++xi) {
        int d=(yi->weight-xi->weight+11)%11;
        if(!d) continue;
        for(int slope=1;slope>=0;--slope) {
            std::fill(row.begin(),row.end(),0);
            for(int j=2;j<=10;++j) {
                int i=(j+d)%11;
                if(i<2) continue;
                auto it=index.find(key(xi->bits+(1u<<(3*(i-2))),yi->bits+(1u<<(3*(j-2)))));
                if(it==index.end()) return 5;
                row[it->second]+=power[(11-(2*slope*d*j)%11)%11];
            }
            ++rows;
            for(int col=0;col<width;++col) {
                int value=row[col]%q;
                if(!value) continue;
                auto& pivot=pivots[col];
                if(pivot.empty()) {
                    pivot.resize(width-col);
                    pivot[0]=1;
                    int inv=inverse[value];
                    for(int k=col+1;k<width;++k) pivot[k-col]=(row[k]%q)*inv%q;
                    ++rank;
                    break;
                }
                int factor=q-value;
                for(int k=col+1;k<width;++k) row[k]+=factor*pivot[k-col];
            }
            if(rows%1000==0) std::cerr<<"rows="<<rows<<" rank="<<rank<<'\n';
        }
    }
    std::cout<<"field=89 root=2 rows="<<rows<<" columns="<<width<<" rank="<<rank<<"\n";
    return rows==13500 && rank==width ? 0:1;
}

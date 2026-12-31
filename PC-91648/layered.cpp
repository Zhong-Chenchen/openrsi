// Frontier recursion with layer-local indexing of shapes and tags.
// Stores fixed-corner values only for the first unfinished boundary vertex.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <vector>

using Mask = std::uint64_t;
using Bound = std::uint32_t;
using Wide = std::uint64_t;
constexpr Wide scale = Wide(1) << 31;

unsigned bits(Mask x) { return __builtin_popcountll(x); }
Mask lowbit(Mask x) { return x & -x; }

struct Half {
    unsigned count = 0;
    unsigned sum = 0;
    unsigned rank = 0;
    unsigned internal = 0;
    std::array<unsigned,2> previous{};
};

struct Group {
    std::vector<unsigned> masks;
    std::array<unsigned,2> marks{};
};

struct Start {
    unsigned shape = 0;
    unsigned tag = 0;
};

struct Slice {
    unsigned high;
    const Group *low;
};

struct Layer {
    std::vector<Start> start;
    std::vector<Slice> slices;
    Wide shapes = 0;
    Wide tags = 0;
};

struct Boundary {
    Bound corner_lo;
    Bound other_hi;
};

struct Values {
    std::unique_ptr<Bound[]> adaptive;
    std::unique_ptr<Boundary[]> edge;
    Values(Wide tags, Wide shapes) :
        adaptive(new Bound[tags]), edge(new Boundary[shapes]) {}
};

struct Index {
    const unsigned m;
    const unsigned limit;
    const unsigned maxsum;
    const Mask allowed;
    std::vector<Half> half;
    std::vector<Group> groups;

    explicit Index(unsigned width) :
        m(width), limit(1u<<m), maxsum(m*(m-1)/2),
        allowed((Mask(1)<<(2*m-1))-1), half(limit), groups((m+1)*(maxsum+1)) {
        for (unsigned x=0; x<limit; ++x) {
            Half &h = half[x];
            h.count = bits(x);
            for (unsigned y=x; y; y &= y-1) h.sum += __builtin_ctz(y);
            h.internal = bits((x & ~(x>>1)) & ((limit>>1)-1));
            Group &g = groups[h.count*(maxsum+1)+h.sum];
            h.rank = g.masks.size();
            h.previous = g.marks;
            g.masks.push_back(x);
            g.marks[0] += h.internal + (x>>(m-1));
            g.marks[1] += h.internal;
        }
    }

    Layer layer(unsigned area) const {
        Layer out;
        out.start.resize(limit);
        for (unsigned hi=0; hi<limit; ++hi) {
            const Half &h = half[hi];
            int required = int(area+maxsum)-int(h.sum+m*h.count);
            if (required<0 || required>int(maxsum)) continue;
            const Group &g = groups[(m-h.count)*(maxsum+1)+required];
            if (g.masks.empty()) continue;
            out.start[hi] = {unsigned(out.shapes),unsigned(out.tags)};
            out.slices.push_back({hi,&g});
            out.shapes += g.masks.size();
            out.tags += g.marks[hi&1] + h.internal*g.masks.size();
            if (out.shapes>UINT32_MAX || out.tags>UINT32_MAX)
                throw std::overflow_error("layer exceeds offset range");
        }
        return out;
    }

    Start at(const Layer &layer, unsigned hi, unsigned lo) const {
        const Half &l = half[lo];
        Start base = layer.start[hi];
        base.shape += l.rank;
        base.tag += l.previous[hi&1] + l.rank*half[hi].internal;
        return base;
    }

    Mask choices(Mask x) const { return (x & ~(x>>1)) & allowed; }
};

Bound upper(Wide total, unsigned count) {
    assert(total<=count*scale);
    return Bound((total+count-1)/count);
}

// The unfilled part above and to the right of the missing origin is a
// translated rectangle. Read its boundary mark *after* fixing an east step.
void read_rectangles(const Index &index, const Layer &layer, const Values &values,
                     unsigned area, std::vector<Boundary> &rectangles) {
    const unsigned m = index.m;
    const unsigned vertices = m*m-area+1;
    for (unsigned width=1; width<m; ++width) {
        if (vertices%(width+1)) continue;
        const unsigned rows = vertices/(width+1);
        if (rows<2 || rows>m) continue;
        Mask shape = 0;
        for (unsigned r=0; r<m; ++r) {
            unsigned done = r<rows ? m-width-1 : m;
            if (r+1==rows) ++done;
            shape |= Mask(1)<<(r+done);
        }
        assert(bits(index.choices(shape))==2);
        Start pos=index.at(layer,unsigned(shape>>m),unsigned(shape&(index.limit-1)));
        assert(pos.shape<layer.shapes);
        rectangles[width*m+rows-1]=values.edge[pos.shape];
    }
}

void solve(unsigned n, bool include_rectangles) {
    if (n<1 || n>17) throw std::invalid_argument("supported n=1..17");
    const unsigned m = n+1;
    const Index index(m);
    std::vector<Boundary> rectangles(m*m);
    const int last = int(m*m)-1;
    Wide total_shapes=1, total_tags=0, max_shapes=0, max_tags=0;
    for (int a=last; a>=0; --a) {
        Layer layer=index.layer(a);
        total_shapes += layer.shapes;
        total_tags += layer.tags;
        max_shapes = std::max(max_shapes,layer.shapes);
        max_tags = std::max(max_tags,layer.tags);
    }
    Wide expected=1;
    for (unsigned i=1; i<=m; ++i) expected=expected*(m+i)/i;
    assert(total_shapes==expected && total_tags==m*expected/2);
    Values next(max_tags,max_shapes), now(max_tags,max_shapes);
    Layer child = index.layer(last);
    assert(child.tags==1 && child.shapes==1);
    next.adaptive[0] = scale;
    next.edge[0] = {Bound(scale),0};
    for (int area=last-1; area>=0; --area) {
        Layer parent = index.layer(area);
        #pragma omp parallel for schedule(dynamic,8) if(parent.tags>100000)
        for (std::size_t i=0; i<parent.slices.size(); ++i) {
            const Slice &slice=parent.slices[i];
            const unsigned high=slice.high;
            for (unsigned low : slice.low->masks) {
                const Mask shape = (Mask(high)<<m) | low;
                const Start here=index.at(parent,high,low);
                const Mask active=index.choices(shape);
                const unsigned degree=bits(active);
                assert(degree>=1 && degree<=m && here.tag+degree<=parent.tags);
                Wide sums[18] = {};
                Wide corner=0, other=0;
                unsigned i_move=0;
                for (Mask rest=active; rest; rest &= rest-1, ++i_move) {
                    Mask moving=lowbit(rest);
                    Mask after=shape+moving;
                    Start there=index.at(child,unsigned(after>>m),unsigned(after&(index.limit-1)));
                    const Mask available=index.choices(after);
                    bool east=(available & (moving<<1))!=0;
                    bool north=(available & (moving>>1))!=0;
                    const int change=int(east)+int(north)-1;
                    assert(there.shape<child.shapes && there.tag+bits(available)<=child.tags);
                    assert(int(bits(available))==int(degree)+change);
                    const Bound *out=next.adaptive.get()+there.tag;
                    const Boundary b=next.edge[there.shape];
                    for (unsigned j=0; j<i_move; ++j) sums[j]+=out[j];
                    for (unsigned j=i_move+1; j<degree; ++j) sums[j]+=out[int(j)+change];
                    Bound up=north ? out[i_move] : 0;
                    Bound right=east ? out[i_move+unsigned(north)] : 0;
                    sums[i_move]+=std::max(up,right);
                    // The last tag is at the first unfinished vertex of E^n N^n.
                    if (rest!=moving) {
                        corner+=b.corner_lo;
                        other+=b.other_hi;
                    } else if (east) {
                        corner+=b.corner_lo;
                        other+=area==0 ? b.other_hi : std::max(b.other_hi,up);
                    } else if (north) {
                        corner+=b.corner_lo;
                    }
                }
                assert(corner<=degree*scale);
                now.edge[here.shape]={Bound(corner/degree),upper(other,degree)};
                for (unsigned j=0; j<degree; ++j)
                    now.adaptive[here.tag+j]=upper(sums[j],degree);
            }
        }
        std::swap(next,now);
        child=std::move(parent);
        if (include_rectangles)
            read_rectangles(index,child,next,area,rectangles);
    }
    const Boundary b=next.edge[0];
    std::cout<<n<<" "<<total_shapes<<" "<<total_tags<<" "<<scale<<" "
             <<b.corner_lo<<" "<<b.other_hi<<" "<<next.adaptive[0]<<" "
             <<(b.corner_lo>b.other_hi ? "PASS" : "INCONCLUSIVE")<<" "
             <<max_shapes<<" "<<max_tags<<std::endl;
    if (include_rectangles) {
        assert(rectangles[n*m+n].corner_lo==b.corner_lo);
        assert(rectangles[n*m+n].other_hi==b.other_hi);
        std::cout<<"width height east_lower north_lower east_other_upper north_other_upper verdict\n";
        for (unsigned w=1; w<=n; ++w) {
            for (unsigned h=1; h<=w; ++h) {
                Boundary e=rectangles[w*m+h], v=rectangles[h*m+w];
                assert(e.corner_lo>0 && v.corner_lo>0);
                bool pass=std::max(e.corner_lo,v.corner_lo)>std::max(e.other_hi,v.other_hi);
                std::cout<<w<<" "<<h<<" "<<e.corner_lo<<" "<<v.corner_lo<<" "
                         <<e.other_hi<<" "<<v.other_hi<<" "<<(pass?"PASS":"INCONCLUSIVE")<<"\n";
            }
        }
    }
}

int main(int argc,char **argv) {
    std::cout<<"n shapes marked scale corner_lower noncorner_upper adaptive_upper verdict max_shapes max_tags\n";
    bool rectangles=argc>1 && std::string(argv[1])=="--rectangles";
    for (int i=rectangles?2:1; i<argc; ++i) solve(std::stoul(argv[i]),rectangles);
}

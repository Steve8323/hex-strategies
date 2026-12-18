// Static matching replies on small Hex boards. C++17, side <=6.
// Blue wants top-bottom, so every Red left-right path must meet an
// anchor or contain a complete pair. Cell indexing starts at zero.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <utility>
#include <vector>
using namespace std;
using U=uint64_t;
U bit(int i){return U(1)<<i;}
int index_of(U b){return __builtin_ctzll(b);}
int count_set(U b){return __builtin_popcountll(b);}
constexpr int MAX=36, CAP=20000;
U neighbors[MAX],leftside,rightside,full;
int n,N;
long long nodes,limit;
vector<U> paths;
U by_depth[MAX/2+1][CAP],chosen[MAX/2+1];
int depth;
void extend(int i,U p){
    if(bit(i)&rightside){paths.push_back(p);return;}
    for(U q=neighbors[i]&~(leftside|p);q;q&=q-1){
        int j=index_of(q);
        if((neighbors[j]&p)==bit(i))extend(j,p|bit(j));
    }
}
void init(){
    N=n*n; full=bit(N)-1;
    for(int i=0;i<N;i++){
        if(i%n==0)leftside|=bit(i);
        for(int j=0;j<N;j++){
            int a=i/n-j/n,b=i%n-j%n;
            if(abs(a)+abs(b)+abs(a+b)==2)neighbors[i]|=bit(j);
        }
    }
    rightside=leftside<<(n-1);
    for(U p=leftside;p;p&=p-1)extend(index_of(p),p&-p);
    assert(paths.size()<=CAP);
    sort(paths.begin(),paths.end(),[](U a,U b){
        return count_set(a)==count_set(b)?a<b:count_set(a)<count_set(b);
    });
}
bool solve(U vacant,int l,int d){
    if(++nodes>limit){fprintf(stderr,"search inconclusive\n");exit(3);}
    if(l==0){depth=d;return true;}
    U *row=by_depth[d],pick=0;
    int width=N+1;
    for(int i=0;i<l;i++){
        U avail=row[i]&vacant;
        int m=count_set(avail);
        if(m<2)return false;
        if(m<width){width=m;pick=avail;}
    }
    for(U b=pick;b;b&=b-1){
        for(U c=b&(b-1);c;c&=c-1){
            U pair=(b&-b)|(c&-c);
            chosen[d]=pair;
            int k=0; U *next=by_depth[d+1];
            bool ok=true;
            for(int i=0;i<l;i++)if((row[i]&pair)!=pair){
                U p=row[i]&(vacant^pair);
                if(!(p&(p-1))){ok=false;break;}
                next[k++]=p;
            }
            if(ok&&solve(vacant^pair,k,d+1))return true;
        }
    }
    return false;
}
bool check(U blue,U red,int cap){
    int l=0;
    for(U p:paths)if(!(p&blue)&&count_set(p)<=cap)by_depth[0][l++]=p&~red;
    bool ok=solve(full&~(blue|red),l,0);
    return ok;
}
void report(int x,int r,int y,bool ok,int cap){
    printf("%d %d %d %d %d %lld",x,r,y,ok,cap,nodes);
    if(ok)for(int i=0;i<depth;i++)printf(" %d %d",index_of(chosen[i]),63-__builtin_clzll(chosen[i]));
    putchar('\n');fflush(stdout);
}
bool staged(U blue,U red){
    for(int m=7;m<=10;m++)if(!check(blue,red,m))return false;
    return check(blue,red,N);
}
int main(int argc,char**argv){
    assert(argc>=4);
    n=atoi(argv[1]);assert(2<=n&&n<=6);
    init();
    limit=atoll(argv[2]);
    fprintf(stderr,"%dx%d paths %zu\n",n,n,paths.size());
    int x=atoi(argv[3]);
    if(argc==6){
        int r=atoi(argv[4]);int y=atoi(argv[5]);
        U blue=bit(x)|bit(y),red=bit(r);
        for(int v=0;v<N;v++)if((bit(v)&(red|blue))==0){
            bool ok=false;
            for(int t=0;t<N;t++){
                int z=(t+N-1-x)%N;
                if(z==v||(bit(z)&(red|blue)))continue;
                ok=staged(blue|bit(z),red|bit(v));
                if(ok){report(y,v,z,true,N);break;}
            }
            if(!ok)report(y,v,-1,false,N);
        }
    }else if(argc==4){
        for(int a=0;a<(N+1)/2;a++){
            if(x>=0&&x!=a)continue;
            bool ok=false;int cap=N;
            if(n==6){
                for(cap=7;cap<=11;++cap){
                    ok=check(bit(a),0,cap);
                    if(!ok)break;
                }
            }
            if(cap>11||n!=6){cap=N;ok=check(bit(a),0,cap);}
            report(a,-1,-1,ok,cap);
        }
    }else{
        assert(0<=x&&x<N);
        for(int r=0;r<N;r++)if(r!=x&&(atoi(argv[4])<0||atoi(argv[4])==r)){
            bool ok=false;
            for(int t=0;t<N;t++){
                int y=(t+N-1-x)%N;
                if(y==r||y==x)continue;
                ok=staged(bit(x)|bit(y),bit(r));
                if(ok){report(x,r,y,true,N);break;}
            }
            if(!ok)report(x,r,-1,false,N);
        }
    }
}

// Direct denial through turn nine, h=7, infinite width.
#include <cassert>
#include <cstdint>
#include <algorithm>
#include <vector>
#include <iostream>
#include <set>
#include <array>
using namespace std;
using Bits=__uint128_t;
int wt(Bits x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int low(Bits x){return (uint64_t)x?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
Bits bit(int i){assert(i>=0&&i<128);return Bits(1)<<i;}
int best(Bits mask,const int *score){
    int b=low(mask);
    for(Bits m=mask;m;m&=m-1){int i=low(m);if(score[i]>score[b])b=i;}
    return b;
}
long long nodes=0,cases=0;
bool defend(const vector<Bits>& paths,int left);
bool attack(const vector<Bits>& paths,int left){
    ++nodes;
    int score[128]={},total=0;
    Bits choices=0;
    for(Bits p:paths){
        int s=wt(p);
        if(s<=1)return true;
        total+=1<<(left-s);
        choices|=p;
        for(Bits m=p;m;m&=m-1)score[low(m)]+=1<<(2*(left-s));
    }
    if(total<(1<<(left-1)))return false;
    vector<Bits> tail;
    while(choices){
        Bits b=bit(best(choices,score));
        choices^=b;
        tail.clear();
        for(Bits p:paths)if((p&b)||wt(p)<left)tail.push_back(p&~b);
        if(!defend(tail,left-1))return true;
    }
    return false;
}
bool defend(const vector<Bits>& paths,int left){
    int score[128]={},total=0;
    Bits choices=0,forced=0;
    for(Bits p:paths){
        int s=wt(p);
        if(!s)return false;
        if(s==1){if(forced&&forced!=p)return false;forced=p;}
        total+=1<<(left-s);
        choices|=p;
        for(Bits m=p;m;m&=m-1)score[low(m)]+=1<<(2*(left-s));
    }
    if(total<(1<<left))return true;
    if(forced)choices=forced;
    vector<Bits> tail;
    while(choices){
        Bits b=bit(best(choices,score));
        choices^=b;
        tail.clear();
        for(Bits p:paths)if(!(p&b))tail.push_back(p);
        if(!attack(tail,left))return true;
    }
    return false;
}
constexpr int origin=100,space=1500;
int cell(int r,int u){assert(r>=0&&r<7&&abs(u)<90&&(r+u)%2!=0);return (u+origin)*7+r;}
int row(int a){return a%7;}
int col(int a){return a/7-origin;}
using Path=vector<int>;
using List=vector<Path>;
List shape;
void extend(Path& P,int r,int u){
    P.push_back((u+origin)*7+r);
    if(r==6)shape.push_back(P);
    else if((int)P.size()+6-r<=9){
        for(int d:{-2,-1,1,2}){
            int s=r+(abs(d)==1),v=u+d;
            if(!s)continue;
            bool ok=true;
            for(int i=0;i+1<(int)P.size();++i){
                int h=abs(row(P[i])-s),w=abs(col(P[i])-v);
                if((h==0&&w<=2)||(h==1&&w==1))ok=false;
            }
            if(ok)extend(P,s,v);
        }
    }
    P.pop_back();
}
List through[space],singles[space];
void gen(){
    Path P;extend(P,0,0);
    for(int k:{7,8,9})cerr<<k<<" templates "<<count_if(shape.begin(),shape.end(),[&](auto& p){return p.size()==k;})<<"\n";
    for(int u=-50;u<=50;++u)for(int r=0;r<7;r++)if((r+u)%2){
        int a=cell(r,u);
        for(const auto& p:shape)for(int i:p)if(row(i)==r){
            Path q;
            for(int j:p)q.push_back(j+a-i);
            through[a].push_back(q);
            if(q.size()==7)singles[a].push_back(q);
        }
    }
}
bool contains(const Path& p,int x){return find(p.begin(),p.end(),x)!=p.end();}
const int A=cell(3,0);
vector<int> points(int base,int n){
    vector<int> v;
    for(int d=0;d<=n;d++)for(int u:{base+d,base-d}){
        for(int r:{3,2,4,1,5,0,6})if((r+u)%2)v.push_back(cell(r,u));
        if(!d)break;
    }
    return v;
}
struct Test{
    int B,C;
    List prior,hit[space];
    vector<int> ds;
    int fail=0;
    Test(int b,int c):B(b),C(c){
        for(int a:{A,C})for(auto& p:through[a]){
            if(contains(p,B)||(a==C&&contains(p,A)))continue;
            Path q;
            for(int j:p)if(j!=A&&j!=C)q.push_back(j);
            if(q.size()<=6)prior.push_back(q);
            if(q.size()<=7)for(int j:q)hit[j].push_back(q);
        }
        for(int d:points(0,14))if(d!=A&&d!=B&&d!=C)ds.push_back(d);
        for(int d:points(col(C),14))if(abs(col(d))>14&&d!=C&&d!=B)ds.push_back(d);
        for(int r=0;r<7;++r)ds.push_back(cell(r,max(0,col(C))+15+((r+max(0,col(C)))&1)));
    }
    bool good(int E,int D){
        if(E==D)return true;
        ++cases;
        int id[space]={},size=0;
        vector<Bits> paths;
        auto add=[&](const Path& p){
            if(contains(p,E)||contains(p,B))return;
            Bits b=0;
            for(int j:p)if(j!=D&&j!=A&&j!=C){
                if(!id[j])id[j]=++size;
                b|=bit(id[j]-1);
            }
            if(wt(b)<=6)paths.push_back(b);
        };
        for(auto& p:prior)if(!contains(p,D))add(p);
        for(auto& p:hit[D])add(p);
        for(auto& p:singles[D])if(!contains(p,A)&&!contains(p,C))add(p);
        return defend(paths,6);
    }
    bool tryE(int E){
        if(E==C||E==B||E==A)return false;
        if(fail&&!good(E,fail))return false;
        for(int D:ds)if(!good(E,D)){fail=D;return false;}
        return true;
    }
};
int main(int argc,char**argv){
    gen();
    int B=cell(argc>1?atoi(argv[1]):2,argc>2?atoi(argv[2]):1);
    assert(B!=A);
    int lim=argc>3?atoi(argv[3]):30;
    for(int C:points(0,lim)){
        if(C==A||C==B)continue;
        Test t(B,C);
        int E=0;
        for(int e:points(col(C),8))if(t.tryE(e)){E=e;break;}
        if(!E)for(int e:points(0,8))if(t.tryE(e)){E=e;break;}
        if(!E){cerr<<"failed at "<<row(C)<<" "<<col(C)<<" nodes "<<nodes<<" cases "<<cases<<"\n";return 1;}
        cout<<row(C)<<" "<<col(C)<<" "<<row(E)<<" "<<col(E)<<"\n";
    }
    cerr<<"cases "<<cases<<" nodes "<<nodes<<"\n";
}

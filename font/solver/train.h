#pragma once
#include <bits/stdc++.h>
#include <thread>
using namespace std; typedef unsigned long long u;
#define pc __builtin_popcountll
const u NA=~0x0101010101010101ull,NH=~0x8080808080808080ull;
template<int D>static inline u sh(u b){return D==0?(b&NH)<<1:D==1?(b&NA)>>1:D==2?b<<8:D==3?b>>8:D==4?(b&NH)<<9:D==5?(b&NA)<<7:D==6?(b&NH)>>7:(b&NA)>>9;}
template<int D>static inline u mv1(u m,u o){u t=sh<D>(m)&o;for(int i=0;i<5;i++)t|=sh<D>(t)&o;return sh<D>(t);}
static inline u moves(u m,u o){return (mv1<0>(m,o)|mv1<1>(m,o)|mv1<2>(m,o)|mv1<3>(m,o)|mv1<4>(m,o)|mv1<5>(m,o)|mv1<6>(m,o)|mv1<7>(m,o))&~(m|o);}
template<int D>static inline u fl1(u m,u o,u x){u t=sh<D>(x)&o;for(int i=0;i<5;i++)t|=sh<D>(t)&o;return sh<D>(t)&m?t:0;}
static inline u flips(u m,u o,u x){return fl1<0>(m,o,x)|fl1<1>(m,o,x)|fl1<2>(m,o,x)|fl1<3>(m,o,x)|fl1<4>(m,o,x)|fl1<5>(m,o,x)|fl1<6>(m,o,x)|fl1<7>(m,o,x);}
static inline void init(u&m,u&o){m=(1ull<<28)|(1ull<<35);o=(1ull<<27)|(1ull<<36);}
struct Rng{u s;Rng(u x):s(x*0x9E3779B97F4A7C15ull+1){}u operator()(){s^=s<<13;s^=s>>7;s^=s<<17;return s*0x2545F4914F6CDD1Dull;}};
static inline u rnd(u l,Rng&R){int k=(R()>>20)%pc(l);while(k--)l&=l-1;return l&-l;}
// ---- scoring: every square looks at itself (6 states) and up to 4 neighbors (3 states), one weight per square, pattern and stage
const int PH=6; static int NN[64],OFFS[64][4]; const int MAXP=6*81;
static int KIND=2; // 0: square alone, 1: + right, below, diagonal, 2: also longer runs along edges and corners
static void setup(){for(int p=0;p<64;p++){int r=p/8,c=p%8;vector<pair<int,int>>v;
  if(KIND){ if((r==0||r==7)&&(c==0||c==7)){int dc=c?-1:1,dr=r?-1:1;v={{0,dc},{dr,0},{dr,dc},{0,2*dc}};}
   else if(KIND==2&&(r==0||r==7))v={{0,1},{0,2},{0,3},{r?-1:1,0}}; else if(KIND==2&&(c==0||c==7))v={{1,0},{2,0},{3,0},{0,c?-1:1}};
   else v={{0,1},{1,0},{1,1}};}
  NN[p]=0;for(auto&x:v){int R=r+x.first,C=c+x.second;if(R>=0&&R<8&&C>=0&&C<8)OFFS[p][NN[p]++]=R*8+C;}}}
struct Net{float w[PH][64][MAXP];float b[PH];};
static inline int phase(int n){return n<=14?0:n<=24?1:n<=34?2:n<=44?3:n<=54?4:5;}
// me has just moved, op is to move
static inline void feat(u me,u op,int*ix){u a=moves(op,me),b=moves(me,op);unsigned char raw[64],own[64];
 for(int i=0;i<64;i++){int m=me>>i&1,o=op>>i&1;raw[i]=m?1:o?2:0;own[i]=m?1:o?2:(a>>i&1)?((b>>i&1)?5:3):(b>>i&1)?4:0;}
 for(int i=0;i<64;i++){int v=own[i];for(int k=0;k<NN[i];k++)v=v*3+raw[OFFS[i][k]];ix[i]=v;}}
static inline float ev(const Net&N,u me,u op){int ix[64];feat(me,op,ix);int p=phase(pc(me|op));float v=N.b[p];for(int i=0;i<64;i++)v+=N.w[p][i][ix[i]];return v;}
struct QNet{short w[PH][64][MAXP];int b[PH];double sc;};
static inline int evq(const QNet&N,u me,u op){int ix[64];feat(me,op,ix);int p=phase(pc(me|op));int v=N.b[p];for(int i=0;i<64;i++)v+=N.w[p][i][ix[i]];return v;}
static u sym(u b,int s){u r=0;for(u t=b;t;t&=t-1){int p=__builtin_ctzll(t),y=p/8,x=p%8;if(s&1)x=7-x;if(s&2)y=7-y;if(s&4)swap(x,y);r|=1ull<<(y*8+x);}return r;}
static float ab(const Net&N,u m,u o,int d,float a,float b){u l=moves(m,o);if(!l){if(!moves(o,m)){int k=pc(m)-pc(o);return k*100.f;}return -ab(N,o,m,d,-b,-a);}
 if(d==0)return -ev(N,o,m);while(l){u x=l&-l;l^=x;u f=flips(m,o,x);float v=-ab(N,o&~f,m|f|x,d-1,-b,-a);if(v>a)a=v;if(a>=b)break;}return a;}
static u srch(const Net&N,u m,u o,int d){u l=moves(m,o),b=0;float bv=-1e9;while(l){u x=l&-l;l^=x;u f=flips(m,o,x);float v=-ab(N,o&~f,m|f|x,d-1,-1e9,-bv);if(v>bv||!b)bv=v,b=x;}return b;}
static int solve(u m,u o,int a,int b){u l=moves(m,o);if(!l){if(!moves(o,m))return pc(m)-pc(o);return -solve(o,m,-b,-a);}
 while(l){u x=l&-l;l^=x;u f=flips(m,o,x);int v=-solve(o&~f,m|f|x,-b,-a);if(v>a)a=v;if(a>=b)break;}return a;}
static bool load(Net&N,const char*f){FILE*g=fopen(f,"rb");if(!g)return false;bool ok=fread(&N,sizeof N,1,g)==1;fclose(g);return ok;}

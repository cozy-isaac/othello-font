// ./train KIND out.bin games(thousands) [start.bin]   self-play, then logistic regression on who won; last 9 squares solved exactly
#include "train.h"
static Net N; struct Pos{u me,op;float y;};
int main(int c,char**v){KIND=atoi(v[1]);setup();if(c>4&&!load(N,v[4]))return 1;int G=atoi(v[3])*1000,T=6;double lrs[]={.012,.008,.005,.003,.0018,.001};if(c>4)for(double&x:lrs)x*=.36; // gentler steps when going on from an earlier run
 int R=6;
 for(int r=0;r<R;r++){vector<vector<Pos>>D(T);vector<thread>th;int depth=(r>=3||c>4)?1:1;
  for(int t=0;t<T;t++)th.emplace_back([&,t]{Rng Q(1000*r+t+7);auto&d=D[t];d.reserve(G/R/T*62);for(int g=0;g<G/R/T;g++){u m,o;init(m,o);int s=0,pass=0,ply=0;size_t st=d.size();vector<int>sd;int open=4+Q()%14;float res=0;bool done=false;
   while(pass<2){u l=moves(m,o);if(!l){pass++;swap(m,o);s^=1;continue;}pass=0;int e=64-pc(m|o);if(e<=9){int k=solve(m,o,-1,1);if(s)k=-k;res=k>0?1:k<0?0:.5;done=true;break;}
    u x=(ply<open||Q()%100<4)?rnd(l,Q):srch(N,m,o,depth);u f=flips(m,o,x);m|=f|x;o&=~f;d.push_back({m,o,0});sd.push_back(s);swap(m,o);s^=1;ply++;}
   if(!done){int k=pc(m)-pc(o);if(s)k=-k;res=k>0?1:k<0?0:.5;}
   // the very end, played out at random, so the last stage learns too
   while(done){u l=moves(m,o);if(!l){swap(m,o);s^=1;if(!moves(m,o))break;continue;}u x=rnd(l,Q),f=flips(m,o,x);m|=f|x;o&=~f;u l2=moves(o,m);int k;if(!l2&&!moves(m,o))k=pc(m)-pc(o);else k=-solve(o,m,-1,1);d.push_back({m,o,k>0?1.f:k<0?0.f:.5f});sd.push_back(-1);swap(m,o);s^=1;}
   for(size_t i=0;i<sd.size();i++)if(sd[i]>=0)d[st+i].y=sd[i]?1-res:res;}});
  for(auto&x:th)x.join();
  // lock-free parallel updates; collisions are rare and harmless
  double loss[6]={};long n=0;th.clear();float lr=lrs[r];for(int t=0;t<T;t++)th.emplace_back([&,t]{auto&d=D[t];Rng Q(t+99);for(size_t i=d.size()-1;i>0;i--)swap(d[i],d[Q()%(i+1)]);for(auto&q:d){int s=Q()&7;u a=sym(q.me,s),b=sym(q.op,s);int ix[64];feat(a,b,ix);int p=phase(pc(a|b));float z=N.b[p];for(int i=0;i<64;i++)z+=N.w[p][i][ix[i]];
    float y=1/(1+expf(-z)),g=lr*(q.y-y);loss[t]+=(q.y-y)*(q.y-y);N.b[p]+=g*.1f;for(int i=0;i<64;i++){float&w=N.w[p][i][ix[i]];w+=g-lr*2e-5f*w;}}});
  for(auto&x:th)x.join();double L=0;for(int t=0;t<T;t++)L+=loss[t],n+=D[t].size();fprintf(stderr,"kind %d round %d positions %ld error %.4f\n",KIND,r,n,L/n);}
 FILE*f=fopen(v[2],"wb");fwrite(&N,sizeof N,1,f);fclose(f);}

// how the engine does against opponents that never change, and how many turns its games need
// usage: ./match weights.txt DEPTH GAMES TURNS
#include "engine.h"
#include <thread>
#include <mutex>
using namespace std;
static const int PT[64]={100,-20,10,5,5,10,-20,100,-20,-50,-2,-2,-2,-2,-50,-20,10,-2,3,1,1,3,-2,10,5,-2,1,0,0,1,-2,5,5,-2,1,0,0,1,-2,5,10,-2,3,1,1,3,-2,10,-20,-50,-2,-2,-2,-2,-50,-20,100,-20,10,5,5,10,-20,100};
static int look(u m,u o){int v=0;for(u t=m;t;t&=t-1)v+=PT[__builtin_ctzll(t)];for(u t=o;t;t&=t-1)v-=PT[__builtin_ctzll(t)];return v+8*(pc(moves(m,o))-pc(moves(o,m)));}
static int search(u m,u o,int d,int a,int b){u l=moves(m,o);if(!l){if(!moves(o,m))return 10000*(pc(m)-pc(o));return -search(o,m,d,-b,-a);}if(!d)return look(m,o);
 for(;l;l&=l-1){u x=l&-l,f=flips(m,o,x);a=max(a,-search(o&~f,m|f|x,d-1,-b,-a));if(a>=b)break;}return a;}
static int rival(int kind,u m,u o,mt19937&R){vector<int>best;int bv=INT_MIN;for(u l=moves(m,o);l;l&=l-1){u x=l&-l,f=flips(m,o,x);int v=kind==0?0:kind<0?pc(f):-search(o&~f,m|f|x,kind-1,-1000000,1000000);if(v>bv)bv=v,best.clear();if(v==bv)best.push_back(__builtin_ctzll(x));}return best[R()%best.size()];}
int main(int c,char**v){if(!load_weights(v[1]))return 1;DEPTH=atoi(v[2]);int G=atoi(v[3]),TURNS=atoi(v[4]),T=min(10u,thread::hardware_concurrency());mutex mu;
 for(int kind:{0,-1,1,2,3,4,5}){double won=0;int over=0,most=0;vector<thread>th;for(int t=0;t<T;t++)th.emplace_back([&,t]{double w=0;int ov=0,mo=0;for(int g=t;g<G;g+=T){mt19937 R(g*7+kind+9);u me=(1ull<<28)|(1ull<<35),fo=(1ull<<27)|(1ull<<36);int s=0;
    // the rival is black, as on the page, and starts with three random moves for variety
    for(;;s++){u a=moves(me,fo);if(!a&&!moves(fo,me))break;if(a){int x=rival(s<3?0:kind,me,fo,R);u f=flips(me,fo,1ull<<x);me|=f|1ull<<x;fo&=~f;}int x=pick(fo,me,s);if(x>=0){u f=flips(fo,me,1ull<<x);fo|=f|1ull<<x;me&=~f;}}
    w+=pc(fo)>pc(me)?1:pc(fo)==pc(me)?.5:0;ov+=s>TURNS;mo=max(mo,s);}lock_guard<mutex>q(mu);won+=w;over+=ov;most=max(most,mo);});
  for(auto&x:th)x.join();printf("%-10s font wins %3.0f%%   games over %d turns: %.1f%%   longest %d\n",kind==0?"random":kind<0?"greedy":("search "+to_string(kind)).c_str(),100*won/G,TURNS,100.*over/G,most);}}

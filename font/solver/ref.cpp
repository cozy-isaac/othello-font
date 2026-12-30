// reads games as typed ("d3c5..."), one a line; prints the board (U you, F font, N the font's last disc), then the state
#include "engine.h"
using namespace std;
int main(int c,char**v){if(!load_weights(v[1]))return 1;int SLOTS=atoi(v[2]);if(c>3)DEPTH=atoi(v[3]);string l;while(getline(cin,l)){u me=(1ull<<28)|(1ull<<35),fo=(1ull<<27)|(1ull<<36);int last=-1;size_t at=0;string st="play";
  for(int s=0;s<SLOTS;s++){u a=moves(me,fo);if(a){if(at+1>=l.size())break;int x=(l[at+1]-'1')*8+l[at]-'a';at+=2;if(!(a>>x&1)){st="illegal";break;}u f=flips(me,fo,1ull<<x);me|=f|1ull<<x;fo&=~f;last=-1;}
   else if(!moves(fo,me)){st="over";break;}
   int x=pick(fo,me,s);if(x>=0){u f=flips(fo,me,1ull<<x);fo|=f|1ull<<x;me&=~f;last=x;}}
  if(st=="play"&&!moves(me,fo)&&!moves(fo,me))st="over";
  bool full=st=="play"&&at+1<l.size(); // moves typed after the last turn the font has
  for(int i=0;i<64;i++)putchar(me>>i&1?'U':fo>>i&1?(i==last?'N':'F'):'.');printf("|%s %d %d ",st.c_str(),(int)pc(me),(int)pc(fo));for(u a=st=="play"?moves(me,fo):0;a;a&=a-1){int q=__builtin_ctzll(a);printf("%c%c",'a'+q%8,'1'+q/8);}puts(full?" full":"");}
 fprintf(stderr,"wrapped scores: %ld\n",wraps);}

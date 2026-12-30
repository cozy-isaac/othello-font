// how the strong version chooses its answer to the moves given: ./explain weights.txt d3
// prints "move square", then its board, then each answer: square, the font's chance of winning in percent, board
#include "engine.h"
using namespace std;
static void show(u me,u fo){for(int i=0;i<64;i++)putchar(me>>i&1?'U':fo>>i&1?'F':'.');}
int main(int c,char**v){load_weights(v[1]);string l=v[2];u me=(1ull<<28)|(1ull<<35),fo=(1ull<<27)|(1ull<<36);int s=0;for(size_t i=0;i+1<l.size();i+=2,s++){int x=(l[i+1]-'1')*8+l[i]-'a';u f=flips(me,fo,1ull<<x);me|=f|1ull<<x;fo&=~f;if(i+3<l.size()){x=pick(fo,me,s);f=flips(fo,me,1ull<<x);fo|=f|1ull<<x;me&=~f;}}
 int slot=s-1;printf("picks %d\n",pick(fo,me,slot));for(u a=moves(fo,me);a;a&=a-1){u x=a&-a,f=flips(fo,me,x),F=fo|f|x,M=me&~f;printf("move %d ",(int)__builtin_ctzll(x));show(M,F);puts("");
  for(u b=moves(M,F);b;b&=b-1){u y=b&-b,g=flips(M,F,y);printf("answer %d %.0f ",(int)__builtin_ctzll(y),100/(1+exp(score(M|g|y,F&~g,stage(slot))/45.)));show(M|g|y,F&~g);puts("");}}}

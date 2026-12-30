#include "train.h"
static Net N; int main(int c,char**v){setup();load(N,v[1]);float s=45;for(int p=0;p<64;p++){printf("%d",NN[p]);for(int i=0;i<NN[p];i++)printf(" %d",OFFS[p][i]);puts("");}
 for(int t=0;t<PH;t++)for(int p=0;p<64;p++){int n=6;for(int k=0;k<NN[p];k++)n*=3;for(int k=0;k<n;k++)printf("%ld ",lrintf(N.w[t][p][k]*s)+(p==0?lrintf(N.b[t]*s):0));puts("");}}

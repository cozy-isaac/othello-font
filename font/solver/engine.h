// The Othello engine that the font must match exactly. `m` is the side to move, `o` the other side; square = row*8+column, a1 = 0.
#pragma once
#include <bits/stdc++.h>
typedef unsigned long long u;
#define pc __builtin_popcountll
template<int D>static inline u sh(u b){const u A=~0x0101010101010101ull,H=~0x8080808080808080ull;return D==0?(b&H)<<1:D==1?(b&A)>>1:D==2?b<<8:D==3?b>>8:D==4?(b&H)<<9:D==5?(b&A)<<7:D==6?(b&H)>>7:(b&A)>>9;}
template<int D>static inline u ray(u m,u o){u t=sh<D>(m)&o;for(int i=0;i<5;i++)t|=sh<D>(t)&o;return t;}
static inline u moves(u m,u o){return (sh<0>(ray<0>(m,o))|sh<1>(ray<1>(m,o))|sh<2>(ray<2>(m,o))|sh<3>(ray<3>(m,o))|sh<4>(ray<4>(m,o))|sh<5>(ray<5>(m,o))|sh<6>(ray<6>(m,o))|sh<7>(ray<7>(m,o)))&~(m|o);}
template<int D>static inline u fl(u m,u o,u x){u t=ray<D>(x,o);return sh<D>(t)&m?t:0;}
static inline u flips(u m,u o,u x){return fl<0>(m,o,x)|fl<1>(m,o,x)|fl<2>(m,o,x)|fl<3>(m,o,x)|fl<4>(m,o,x)|fl<5>(m,o,x)|fl<6>(m,o,x)|fl<7>(m,o,x);}
const int STAGES=6,LEVELS=1716,DISC=13; static short W[STAGES][64][486]; static int NN[64],OFF[64][4]; static long wraps=0;
static int DEPTH=2; static int stage(int slot){int n=std::min(64,5+DEPTH+2*slot);return n<=14?0:n<=24?1:n<=34?2:n<=44?3:n<=54?4:5;}
static bool load_weights(const char*f){std::ifstream in(f);int s,p,k;for(int q=0;q<64;q++){in>>NN[q];for(int i=0;i<NN[q];i++)in>>OFF[q][i];}for(s=0;s<STAGES;s++)for(p=0;p<64;p++){int n=6;for(k=0;k<NN[p];k++)n*=3;for(k=0;k<n;k++)in>>W[s][p][k];}return bool(in);}
// how good the board is for `me`, who has just moved, as a whole number from -858 to 857
static int score(u me,u op,int st){u a=moves(op,me),b=moves(me,op);int t=0;if(!a&&!b)t=DISC*(pc(me)-pc(op));else for(int i=0;i<64;i++){auto raw=[&](int q){return me>>q&1?1:op>>q&1?2:0;};int v=raw(i);if(!v)v=(a>>i&1)?((b>>i&1)?5:3):(b>>i&1)?4:0;for(int k=0;k<NN[i];k++)v=v*3+raw(OFF[i][k]);t+=W[st][i][v];}
 int w=((t+858)%LEVELS+LEVELS)%LEVELS-858;if(w!=t)wraps++;return w;}
// DEPTH 2: the move whose best answer is worst for the other side. DEPTH 1: the move that leaves the best board; ties go to the lowest square; -1 if there is no move
static int pick(u m,u o,int slot){int st=stage(slot),best=-1,bv=INT_MAX;for(u l=moves(m,o);l;l&=l-1){u x=l&-l,f=flips(m,o,x),a=m|f|x,b=o&~f;int v=INT_MIN;if(DEPTH==1){v=-score(a,b,st);if(v<bv)bv=v,best=__builtin_ctzll(x);continue;}u r=moves(b,a);if(!r)v=score(b,a,st);for(;r;r&=r-1){u y=r&-r,g=flips(b,a,y);v=std::max(v,score(b|g|y,a&~g,st));}if(v<bv)bv=v,best=__builtin_ctzll(x);}return best;}

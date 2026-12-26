// Console front for Carbon on Linux: replaces upstream pisqpipe.cpp (Windows threads). Search code is unmodified.
#include <windows.h>   // the compat header from Tengen; build with -include carbon-pre.h
#include <stdarg.h>
#include "pisqpipe.h"
int width,height,info_timeout_turn=30000,info_timeout_match=1000000000,info_time_left=1000000000,info_max_memory=0,info_game_type=1,info_exact5=0,info_renju=0,info_continuous=0,terminateAI=0;
unsigned start_time;char dataFolder[256];
int pipeOut(char*f,...){va_list v;va_start(v,f);int i=vprintf(f,v);putchar('\n');fflush(stdout);va_end(v);return i;}
static void turn(){start_time=GetTickCount();terminateAI=0;brain_turn();}
int main(){char c[4096];int x,y,w;while(fgets(c,sizeof c,stdin)){
 if(sscanf(c,"INFO timeout_turn %d",&w)==1)info_timeout_turn=w;else if(sscanf(c,"INFO time_left %d",&w)==1)info_time_left=w;else if(sscanf(c,"INFO timeout_match %d",&w)==1)info_timeout_match=w;
 else if(sscanf(c,"INFO max_memory %d",&w)==1)info_max_memory=w;else if(sscanf(c,"INFO rule %d",&w)==1){info_exact5=w&1;info_continuous=(w>>1)&1;info_renju=(w>>2)&1;}
 else if(!strncmp(c,"INFO",4));else if(sscanf(c,"START %d",&w)==1){width=height=w;brain_init();}
 else if(sscanf(c,"TURN %d,%d",&x,&y)==2){brain_opponents(x,y);turn();}else if(!strncmp(c,"BEGIN",5))turn();
 else if(!strncmp(c,"ABOUT",5))pipeOut((char*)"%s",infotext);else if(!strncmp(c,"END",3))return 0;
 else if(!strncmp(c,"BOARD",5)){start_time=GetTickCount();while(fgets(c,sizeof c,stdin)&&sscanf(c,"%d,%d,%d",&x,&y,&w)==3)w==1?brain_my(x,y):brain_opponents(x,y);turn();}
 else pipeOut((char*)"UNKNOWN command");}return 0;}

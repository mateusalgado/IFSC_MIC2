/* Host-only footage: actual game, renderer and audio; scripted joystick input.
 * No STM32/RTOS emulation and no physical audio recording. */
#include "maze_game.h"
#include "game_renderer.h"
#include "game_audio.h"
#include "st7735.h"
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint16_t screen[128][160];
void ST7735_FillRectangle(uint16_t x, uint16_t y, uint16_t w, uint16_t h, uint16_t c)
{
    assert(w && h && x+w<=160 && y+h<=128);
    for (unsigned row=y; row<y+h; ++row)
        for (unsigned col=x; col<x+w; ++col) screen[row][col]=c;
}
void ST7735_FillScreen(uint16_t c) { ST7735_FillRectangle(0,0,160,128,c); }
void ST7735_DrawImage(uint16_t x,uint16_t y,uint16_t w,uint16_t h,const uint16_t *data)
{
    assert(w && h && x+w<=160 && y+h<=128);
    for (unsigned row=0;row<h;++row) for(unsigned col=0;col<w;++col) {
        uint16_t c=data[row*w+col]; screen[y+row][x+col]=(uint16_t)((c<<8)|(c>>8));
    }
}
void ST7735_WriteString(uint16_t x,uint16_t y,const char *str,FontDef font,uint16_t c,uint16_t bg)
{
    assert(x+strlen(str)*font.width<=160 && y+font.height<=128);
    for (;*str;++str,x+=font.width) {
        assert(*str>=32 && *str<=126);
        for(unsigned row=0;row<font.height;++row) for(unsigned col=0;col<font.width;++col)
            screen[y+row][x+col]=(font.data[(*str-32)*font.height+row]&(0x8000U>>col))?c:bg;
    }
}
static FILE *open_output(const char *folder, const char *name)
{
    char path[1024]; snprintf(path,sizeof(path),"%s/%s",folder,name);
    FILE *file=fopen(path,"wb"); assert(file); return file;
}
static void frame(FILE *file)
{
    unsigned char rgb[128*160*3]; unsigned pos=0;
    for(unsigned y=0;y<128;++y) for(unsigned x=0;x<160;++x) {
        unsigned c=screen[y][x];
        rgb[pos++]=(unsigned char)((c>>11)*255/31);
        rgb[pos++]=(unsigned char)(((c>>5)&63)*255/63);
        rgb[pos++]=(unsigned char)((c&31)*255/31);
    }
    assert(fwrite(rgb,1,sizeof(rgb),file)==sizeof(rgb));
}
int main(int argc,char **argv)
{
    assert(argc==2);
    FILE *pixels=open_output(argv[1],"game.rgb");
    FILE *trace=open_output(argv[1],"trace.csv");
    FILE *tones=open_output(argv[1],"tones.csv");
    fprintf(trace,"frame,time_ms,state,map,lives,score,hz,x,y,input_x,input_y\n");
    fprintf(tones,"time_ms,hz\n");
    const int routes[2][5][2]={{{50,16},{50,48},{96,48},{96,88},{144,88}},
                              {{60,16},{60,88},{116,88},{116,48},{144,48}}};
    Game game; Game_Init(&game); GameAudio audio; Audio_Init(&audio); Renderer_Init();
    bool hit=false,paused=false,result=false;
    unsigned waypoint=0,previous_map=0,frames=0;
    for(unsigned tick=0;tick<3000;++tick) {
        GameInput in={.valid=true,.calibrated=true,.render_ready=true};
        if(game.map_index!=previous_map) {waypoint=0;previous_map=game.map_index;}
        if(game.state==GAME_TITLE) {
            if(tick==40 || tick==80) in.y=1000;
            if(tick==120) in.click=true;
        } else if(game.state==GAME_HIT) {
            hit=true;
        } else if(game.state==GAME_PLAYING) {
            if(!hit) in.x=-1000;
            else if(!paused && game.map_index==0 && Game_X(&game)>=35) {
                in.click=true;paused=true;
            } else if(game.map_index<2 && waypoint<5) {
                int dx=routes[game.map_index][waypoint][0]-Game_X(&game);
                int dy=routes[game.map_index][waypoint][1]-Game_Y(&game);
                if(!dx && !dy) ++waypoint;
                else {in.x=(int16_t)((dx>0?1:dx<0?-1:0)*1000);
                      in.y=(int16_t)((dy>0?1:dy<0?-1:0)*1000);}
            }
        } else if(game.state==GAME_PAUSED && game.state_ms>=1600) in.click=true;
        else if(game.state==GAME_RESULT) {
            result=true;
            if(game.state_ms>=1600) in.click=true;
        }
        Game before=game;
        Game_Tick(&game,&in,10);
        uint16_t hz=Audio_Tick(&audio,&before,&game,10);
        fprintf(tones,"%u,%u\n",tick*10,hz);
        assert(game.state!=GAME_FAULT && game.state!=GAME_OVER);
        if(tick*30/100==frames) {
            Renderer_Draw(&game);frame(pixels);
            fprintf(trace,"%u,%u,%u,%u,%u,%u,%u,%d,%d,%d,%d\n",frames,tick*10,
                    (unsigned)game.state,game.map_index+1,game.lives,game.score,hz,
                    Game_X(&game),Game_Y(&game),in.x,in.y);
            ++frames;
        }
    }
    assert(frames==900 && hit && paused && result && game.map_index>=1);
    fclose(pixels);fclose(trace);fclose(tones);
    printf("Exported %u frames, 30 seconds, collision/pause/resume/map completion verified.\n",frames);
    return 0;
}

#ifndef GAME_AUDIO_H
#define GAME_AUDIO_H
#include "maze_game.h"

/* Sequenciador puro: nao espera, nao acessa HAL e nao cria tarefas/filas. */
typedef struct
{
    unsigned effect;
    unsigned note;
    uint32_t elapsed_ms;
} GameAudio;

void Audio_Init(GameAudio *audio);
/* Retorna frequencia em Hz, ou zero para silencio. before/after sao do mesmo tick. */
uint16_t Audio_Tick(GameAudio *audio, const Game *before, const Game *after, uint32_t dt_ms);
#endif

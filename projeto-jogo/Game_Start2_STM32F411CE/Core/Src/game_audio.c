#include "game_audio.h"
#include <stddef.h>

typedef struct { uint16_t hz, ms; } Note;
typedef struct { const Note *notes; unsigned count; } Effect;
enum { SILENT, MENU, START, HIT, TIMEOUT, FINISH, WIN, LOSE, WARNING };
static const Note menu[] = {{1800, 30}};
static const Note start[] = {{880, 70}, {0, 30}, {1320, 100}};
static const Note hit[] = {{300, 100}};
static const Note timeout[] = {{500, 100}, {0, 50}, {350, 150}};
static const Note finish[] = {{1047, 90}, {1319, 90}, {1568, 150}};
static const Note win[] = {{1047, 100}, {1319, 100}, {1568, 100}, {0, 60}, {2093, 240}};
static const Note lose[] = {{660, 140}, {440, 140}, {220, 240}};
static const Note warning[] = {{2200, 40}};
#define EFFECT(notes_) {notes_, sizeof(notes_) / sizeof((notes_)[0])}
static const Effect effects[] = {
    {NULL, 0}, EFFECT(menu), EFFECT(start), EFFECT(hit), EFFECT(timeout),
    EFFECT(finish), EFFECT(win), EFFECT(lose), EFFECT(warning)
};

void Audio_Init(GameAudio *audio)
{
    *audio = (GameAudio){0};
}

static unsigned SelectEffect(const Game *before, const Game *after)
{
    if (before->state != after->state)
    {
        switch (after->state)
        {
        case GAME_READY: return START;
        case GAME_HIT: return after->reason == GAME_TIMEOUT ? TIMEOUT : HIT;
        case GAME_RESULT: return FINISH;
        case GAME_WON: return WIN;
        case GAME_OVER: return LOSE;
        default: break;
        }
    }
    if (before->state == GAME_HELP && after->state == GAME_HELP &&
        before->tutorial_step != after->tutorial_step)
    {
        if (after->tutorial_step == TUTORIAL_IMPACT) return HIT;
        if (after->tutorial_step == TUTORIAL_DONE) return FINISH;
    }
    if (before->state == GAME_TITLE && after->state == GAME_TITLE &&
        before->title_choice != after->title_choice) return MENU;
    if (before->state == GAME_PLAYING && after->state == GAME_PLAYING)
    {
        uint32_t previous = before->remaining_ms / 1000U + (before->remaining_ms % 1000U != 0U);
        uint32_t current = after->remaining_ms / 1000U + (after->remaining_ms % 1000U != 0U);
        if (current > 0 && current <= 5 && current < previous) return WARNING;
    }
    return SILENT;
}

uint16_t Audio_Tick(GameAudio *audio, const Game *before, const Game *after, uint32_t dt_ms)
{
    /* Falha, calibracao e pausa sempre interrompem o som. Voltar ao titulo
     * ou trocar de cena descarta notas da cena anterior, sem fila atrasada. */
    if (after->state == GAME_FAULT || after->state == GAME_CALIBRATING ||
        after->state == GAME_PAUSED ||
        (after->state == GAME_HELP && after->tutorial_step == TUTORIAL_RESUME))
    {
        Audio_Init(audio);
        return 0;
    }
    if (before->scene != after->scene) Audio_Init(audio);
    /* No maximo cinco notas: mesmo um dt grande termina em tempo limitado. */
    while (audio->effect != SILENT && dt_ms > 0)
    {
        const Effect *effect = &effects[audio->effect];
        uint32_t left = effect->notes[audio->note].ms - audio->elapsed_ms;
        if (dt_ms < left)
        {
            audio->elapsed_ms += dt_ms;
            break;
        }
        dt_ms -= left;
        audio->elapsed_ms = 0;
        if (++audio->note >= effect->count) Audio_Init(audio);
    }
    unsigned selected = SelectEffect(before, after);
    if (selected != SILENT)
    {
        *audio = (GameAudio){.effect = selected};
    }
    return audio->effect == SILENT ? 0 : effects[audio->effect].notes[audio->note].hz;
}

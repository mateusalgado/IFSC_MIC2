#include "game_audio.h"
#include <assert.h>
#include <stdio.h>

static GameAudio audio;
static Game current;
static uint16_t Transition(GameState state, GameReason reason)
{
    Game previous = current;
    current.state = state;
    current.reason = reason;
    ++current.scene;
    return Audio_Tick(&audio, &previous, &current, 10);
}
static uint16_t Advance(uint32_t ms)
{
    return Audio_Tick(&audio, &current, &current, ms);
}
int main(void)
{
    Audio_Init(&audio);
    current = (Game){.state = GAME_TITLE};
    assert(Advance(100) == 0);
    assert(Transition(GAME_READY, GAME_NO_ERROR) == 880);
    assert(Advance(69) == 880);
    assert(Advance(1) == 0); /* Gap is part of the effect. */
    assert(Advance(30) == 1320);
    assert(Advance(100) == 0);
    assert(Advance(1000) == 0); /* A state does not retrigger a finished sound. */
    assert(Transition(GAME_HIT, GAME_WALL) == 300);
    assert(Transition(GAME_PAUSED, GAME_NO_ERROR) == 0);
    assert(Transition(GAME_PLAYING, GAME_NO_ERROR) == 0); /* No stale notes after pause. */
    assert(Transition(GAME_HIT, GAME_TIMEOUT) == 500);
    assert(Advance(150) == 350);
    assert(Transition(GAME_OVER, GAME_TIMEOUT) == 660); /* Overrides timeout. */
    assert(Advance(140) == 440);
    assert(Advance(140) == 220);
    assert(Advance(240) == 0);
    assert(Transition(GAME_RESULT, GAME_NO_ERROR) == 1047);
    assert(Advance(UINT32_MAX) == 0); /* Bounded catch-up, no elapsed overflow. */
    assert(Transition(GAME_WON, GAME_NO_ERROR) == 1047);
    assert(Advance(300) == 0);
    assert(Advance(60) == 2093);
    assert(Transition(GAME_FAULT, GAME_DISPLAY_ERROR) == 0);
    assert(Advance(100) == 0);

    current = (Game){.state = GAME_PLAYING, .remaining_ms = 5010};
    Game previous = current;
    current.remaining_ms = 5000;
    assert(Audio_Tick(&audio, &previous, &current, 10) == 2200);
    assert(Advance(40) == 0);
    previous = current;
    current.remaining_ms = 4990;
    assert(Audio_Tick(&audio, &previous, &current, 10) == 0); /* One warning per second. */
    previous = current;
    current.remaining_ms = 0;
    assert(Audio_Tick(&audio, &previous, &current, 10) == 0);
    current = (Game){.state = GAME_TITLE};
    previous = current;
    current.title_choice = 1;
    assert(Audio_Tick(&audio, &previous, &current, 10) == 1800);
    assert(Transition(GAME_HELP, GAME_NO_ERROR) == 0); /* Leaving menu cancels its sound. */
    previous = current;
    current.tutorial_step = TUTORIAL_IMPACT;
    ++current.scene;
    assert(Audio_Tick(&audio, &previous, &current, 10) == 300);
    previous = current;
    current.tutorial_step = TUTORIAL_RESUME;
    assert(Audio_Tick(&audio, &previous, &current, 10) == 0);
    previous = current;
    current.tutorial_step = TUTORIAL_DONE;
    assert(Audio_Tick(&audio, &previous, &current, 10) == 1047);
    assert(Transition(GAME_TITLE, GAME_NO_ERROR) == 0);
    puts("Audio sequencing, priorities, silence, tutorial and timing passed.");
    return 0;
}

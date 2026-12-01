#ifndef GAME_CONFIG_H
#define GAME_CONFIG_H

#ifndef APP_DIAGNOSTIC
#define APP_DIAGNOSTIC 0
#endif
#ifndef APP_AUDIO_ENABLED
/* CubeIDE: audio habilitado para bancada com circuito PA8/BC547 montado.
 * build_base.py seleciona explicitamente audio ou campanha silenciosa. */
#define APP_AUDIO_ENABLED 1
#endif
#if APP_AUDIO_ENABLED && !APP_DIAGNOSTIC
#define GAME_VERSION "AUDIO v0.5"
#else
#define GAME_VERSION "TUTORIAL v0.4"
#endif
#define GAME_STEP_MS 10U
#define GAME_RENDER_MS 33U
#define GAME_SPEED_PX_S 24
#define GAME_INVERT_X 0
#define GAME_INVERT_Y 0

#endif

#ifndef APP_PERF_H
#define APP_PERF_H
#include <stdint.h>
/* Maximos observados em ciclos de CPU; incluem preempcoes entre as leituras.
 * Nao sao WCET nem latencia eletrica joystick->display. */
extern volatile uint32_t game_input_max_cycles;
extern volatile uint32_t game_logic_max_cycles;
extern volatile uint32_t game_render_max_cycles;
extern volatile uint32_t game_adc_irq_max_cycles;
extern volatile uint32_t game_perf_clock_hz;
void AppPerf_Init(void);
uint32_t AppPerf_Now(void);
void AppPerf_Record(volatile uint32_t *maximum, uint32_t start);
#endif

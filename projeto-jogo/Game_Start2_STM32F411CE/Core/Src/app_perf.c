#include "app_perf.h"
#include "main.h"

volatile uint32_t game_input_max_cycles;
volatile uint32_t game_logic_max_cycles;
volatile uint32_t game_render_max_cycles;
volatile uint32_t game_adc_irq_max_cycles;
volatile uint32_t game_perf_clock_hz;

void AppPerf_Init(void)
{
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
    DWT->CYCCNT = 0;
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;
    game_perf_clock_hz = SystemCoreClock;
}
uint32_t AppPerf_Now(void)
{
    return DWT->CYCCNT;
}
void AppPerf_Record(volatile uint32_t *maximum, uint32_t start)
{
    /* Subtracao unsigned aceita uma volta do contador. Janelas de medicao
     * sao menores que 45 s a 96 MHz; nao usar breakpoints durante o ensaio. */
    uint32_t elapsed = DWT->CYCCNT - start;
    if (elapsed > *maximum) *maximum = elapsed;
}

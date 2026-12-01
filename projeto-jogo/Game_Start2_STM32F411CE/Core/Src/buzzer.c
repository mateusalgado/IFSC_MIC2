#include "buzzer.h"
#include "game_config.h"
#include "main.h"

#if APP_AUDIO_ENABLED && !APP_DIAGNOSTIC
static TIM_HandleTypeDef timer;
static uint16_t current_hz;
static uint32_t counter_hz;
static int initialized;

void Buzzer_Init(void)
{
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_TIM1_CLK_ENABLE();
    /* TIM1 pertence exclusivamente a este modulo; TIM4 continua sendo da HAL. */
    __HAL_RCC_TIM1_FORCE_RESET();
    __HAL_RCC_TIM1_RELEASE_RESET();
    uint32_t timer_clock = HAL_RCC_GetPCLK2Freq();
    if ((RCC->CFGR & RCC_CFGR_PPRE2) != 0U) timer_clock *= 2U;
    uint32_t divider = timer_clock / 1000000U;
    if (divider == 0U) { Error_Handler(); return; }
    counter_hz = timer_clock / divider;
    timer.Instance = TIM1;
    timer.Init.Prescaler = divider - 1U;
    timer.Init.CounterMode = TIM_COUNTERMODE_UP;
    timer.Init.Period = 999U;
    timer.Init.ClockDivision = TIM_CLOCKDIVISION_DIV1;
    timer.Init.AutoReloadPreload = TIM_AUTORELOAD_PRELOAD_DISABLE;
    if (HAL_TIM_PWM_Init(&timer) != HAL_OK) { Error_Handler(); return; }
    TIM_OC_InitTypeDef channel = {0};
    channel.OCMode = TIM_OCMODE_PWM1;
    channel.OCPolarity = TIM_OCPOLARITY_HIGH;
    channel.OCNPolarity = TIM_OCNPOLARITY_HIGH;
    channel.OCIdleState = TIM_OCIDLESTATE_RESET;
    channel.OCNIdleState = TIM_OCNIDLESTATE_RESET;
    channel.OCFastMode = TIM_OCFAST_DISABLE;
    channel.Pulse = 0;
    if (HAL_TIM_PWM_ConfigChannel(&timer, &channel, TIM_CHANNEL_1) != HAL_OK)
    { Error_Handler(); return; }
    GPIO_InitTypeDef pin = {0};
    pin.Pin = GPIO_PIN_8;
    pin.Mode = GPIO_MODE_AF_PP;
    pin.Pull = GPIO_PULLDOWN;
    pin.Speed = GPIO_SPEED_FREQ_LOW;
    pin.Alternate = GPIO_AF1_TIM1;
    HAL_GPIO_Init(GPIOA, &pin);
    initialized = 1;
    if (HAL_TIM_PWM_Start(&timer, TIM_CHANNEL_1) != HAL_OK)
    { Buzzer_Stop(); Error_Handler(); }
}

void Buzzer_Stop(void)
{
    if (initialized)
    {
        /* Transferencia imediata de CCR1=0: saida baixa, inclusive em falhas. */
        TIM1->CCR1 = 0;
        TIM1->EGR = TIM_EGR_UG;
        current_hz = 0;
    }
}

void Buzzer_SetTone(uint16_t hz)
{
    if (!initialized) return;
    if (hz < 100U || hz > 5000U) { Buzzer_Stop(); return; }
    if (hz == current_hz) return;
    uint32_t period = counter_hz / hz;
    /* Silencia antes de trocar periodo e inicia a nova nota com duty de 50%. */
    Buzzer_Stop();
    TIM1->ARR = period - 1U;
    TIM1->CCR1 = period / 2U;
    TIM1->CNT = 0;
    TIM1->EGR = TIM_EGR_UG;
    current_hz = hz;
}
#else
void Buzzer_Init(void) {}
void Buzzer_SetTone(uint16_t hz) { (void)hz; }
void Buzzer_Stop(void) {}
#endif

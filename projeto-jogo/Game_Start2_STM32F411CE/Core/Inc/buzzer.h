#ifndef BUZZER_H
#define BUZZER_H
#include <stdint.h>
/* PA8 e sinal para circuito de acionamento; nao e alimentacao do buzzer. */
void Buzzer_Init(void);
void Buzzer_SetTone(uint16_t hz);
/* Seguro antes de Init e em Error_Handler; nao espera nem usa RTOS. */
void Buzzer_Stop(void);
#endif

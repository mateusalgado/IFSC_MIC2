# Fluxo dos dados e conceitos para apresentar

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Guia dos arquivos](GUIA_ARQUIVOS.md) · [Índice](INDEX.md) · [Hardware →](HARDWARE.md)
<!-- docnav:end -->

## Do joystick à imagem

1. O joystick modifica as tensões de PA0/PA1.
2. O ADC converte as tensões em números de 12 bits.
3. O DMA transfere as conversões para um buffer circular de 64 valores.
4. Os callbacks de metade/conclusão calculam a média da metade concluída:
   16 amostras de cada eixo. A ISR publica o par por fila.
5. A tarefa de entrada calibra, filtra e trata o botão.
6. A tarefa de lógica executa a máquina de estados e publica uma cópia de `Game`.
7. A tarefa de desenho transforma essa cópia em pixels e usa o driver SPI.

Código: [main](../Game_Start2_STM32F411CE/Core/Src/main.c),
[tarefas](../Game_Start2_STM32F411CE/Core/Src/app_game.c),
[entrada](../Game_Start2_STM32F411CE/Core/Src/joy_input.c).

## O que é DMA? Por que ADC e não SPI?

DMA significa acesso direto à memória. O controlador transfere dados sem a CPU
precisar copiar cada valor. A CPU configura a transferência e trata eventos;
portanto, DMA não elimina todo o processamento nem o uso dos barramentos.

O ADC produz amostras continuamente, e o buffer circular organiza a aquisição
por blocos. O SPI também suporta DMA no STM32F411, mas o driver atual usa
`HAL_SPI_Transmit`, uma chamada bloqueante com timeout. Isso é uma escolha desta
implementação, não uma limitação do periférico.

Durante a transmissão, a tarefa de desenho ocupa CPU em polling, mas as tarefas
de maior prioridade ainda podem preemptá-la. Migrar o display para DMA exigiria
manter o buffer estável até a conclusão e sincronizar comandos, dados e CS/DC.
Não bastaria trocar o nome da função. DMA poderia reduzir ocupação da CPU;
não aumentaria, por si só, o clock do SPI.

## Jogando → pausa → retomada

Em [maze_game.c](../Game_Start2_STM32F411CE/Core/Src/maze_game.c):

- `UpdatePlaying`: um clique chama `EnterState(game, GAME_PAUSED)`.
- `UpdatePause`: CONTINUAR zera a contagem e entra em `GAME_READY`; SAIR vai ao título.
- `UpdateCountdown`: espera tela pronta e joystick centralizado, então entra em `GAME_PLAYING`.
- `Game_Tick`: o `switch` escolhe qual dessas rotinas executar.

A pausa é um estado do jogo. As tarefas do RTOS continuam funcionando, mas a
rotina que movimenta o jogador e desconta o tempo não é executada na pausa.

## Filas, prioridades e propriedade do display

Quatro filas de comprimento 1 guardam o dado mais recente: ADC, entrada,
estado para desenho e confirmação de cena. Cliques usam fila de oito eventos.
As filas copiam as estruturas, evitando compartilhar diretamente o estado
mutável da lógica com o renderizador. `volatile` não substitui essa sincronização.

Entrada tem prioridade 4, lógica 3 e desenho 1. No FreeRTOS, número maior
significa prioridade maior. No NVIC, número menor significa maior urgência.
A prioridade da ISR que chama APIs do kernel precisa respeitar sua configuração.

Somente `RenderTask` acessa o display. Não precisamos de mutex entre tarefas
para esse recurso porque não há múltiplos proprietários na aplicação.

## Do evento ao som

`Game_Tick` muda o jogo; `Audio_Tick` compara antes/depois e retorna uma frequência.
`Buzzer_SetTone` configura o PWM em PA8/TIM1_CH1. O timer produz a onda enquanto
a tarefa continua. Notas são atualizadas por tempo decorrido, sem `HAL_Delay`.

A animação de apresentação usa as frequências de `Audio_Tick` para sintetizar
áudio. Isso ilustra o software, mas não mede a resposta acústica do PT-3110P.

## Período, duração e latência

10 ms e 33 ms são períodos nominais de tarefas. DWT mede duração dos trechos
instrumentados em ciclos, incluindo preempções. Latência joystick → imagem
precisa de ensaio próprio. Nenhuma dessas grandezas deve ser apresentada como
sinônimo das outras, nem como garantia de todos os prazos.

Fontes de estudo: [aulas indicadas no roteiro](APRESENTACAO_E_PERGUNTAS.md#fontes-da-disciplina-usadas-neste-roteiro).

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Guia dos arquivos](GUIA_ARQUIVOS.md) · [Índice](INDEX.md) · [Hardware →](HARDWARE.md)
<!-- docnav:end -->

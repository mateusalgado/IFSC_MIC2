# Guia dos arquivos e conteúdos da disciplina

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Testes](../testes.md) · [Índice](INDEX.md) · [Fluxo e conceitos →](FLUXO_E_CONCEITOS.md)
<!-- docnav:end -->

Para a apresentação, siga **main → app_game → joy_input → maze_game →
game_renderer → st7735**. Isso acompanha uma entrada do joystick até a tela.

Em C, o `.h` normalmente declara a interface, tipos e constantes; o `.c`
implementa as funções. Cada módulo expõe o necessário e mantém detalhes
internos privados com `static`. `static` não substitui sincronização.

## Inicialização e integração

### main.c / main.h

[Abrir implementação](../Game_Start2_STM32F411CE/Core/Src/main.c) ·
[Abrir header](../Game_Start2_STM32F411CE/Core/Inc/main.h).

Inicializa HAL, clock, GPIO, SPI, ADC, DMA e kernel. `StartDefaultTask` cria a
aplicação e inicia aquisição; a tarefa inicial termina após o bootstrap.
`PublishAdcPair` calcula as médias da metade concluída do buffer DMA.
**Destaque:** periféricos, callbacks, inicialização ordenada e passagem ISR → tarefa.

### app_game.c / app_game.h

[Código](../Game_Start2_STM32F411CE/Core/Src/app_game.c) ·
[Interface](../Game_Start2_STM32F411CE/Core/Inc/app_game.h).

`App_Start` cria cinco filas e três tarefas: entrada (prioridade 4, 10 ms),
lógica (3, 10 ms) e desenho (1, 33 ms). `App_AdcFromISR` publica amostras com
API apropriada para interrupção. `InputTask`, `GameTask` e `RenderTask` possuem
responsabilidades distintas. Só o desenho acessa o display.
**Destaque:** prioridades, preempção, `vTaskDelayUntil`, cópias nas filas,
eventos versus dados recentes, pilha e heap. Períodos são nominais.

### game_config.h

[Código](../Game_Start2_STM32F411CE/Core/Inc/game_config.h).

Centraliza opções de diagnóstico/áudio, versão, períodos, velocidade e inversão
dos eixos. O padrão do CubeIDE habilita áudio; o script de build seleciona cada
variante explicitamente. **Destaque:** compilação condicional e configuração centralizada.

## Entrada e regras

### joy_input.c / joy_input.h

[Código](../Game_Start2_STM32F411CE/Core/Src/joy_input.c) ·
[Interface](../Game_Start2_STM32F411CE/Core/Inc/joy_input.h).

`Joy_Update` trata os eixos e o botão. Calibração encontra o centro; filtragem
reduz variações; zona morta evita movimento involuntário; debounce e rearme
após soltar evitam vários cliques por aperto.
**Destaque:** ADC de 12 bits, normalização −1000…1000, tratamento de sinais e estados do botão.

### maze_game.c / maze_game.h

[Regras](../Game_Start2_STM32F411CE/Core/Src/maze_game.c) ·
[Tipos](../Game_Start2_STM32F411CE/Core/Inc/maze_game.h).

O header define `GameState`, `GameReason`, `GameInput` e `Game`. A implementação
controla vidas, tempo, movimento, pontuação, tutorial e transições. `Game_Tick`
escolhe a rotina do estado; `UpdatePlaying`, `UpdatePause` e `UpdateCountdown`
mostram pausa/retomada. Não chama HAL nem RTOS.
**Destaque:** FSM, `enum`, `struct`, aritmética inteira e regras testáveis.

### maze_map.c / maze_map.h

[Código](../Game_Start2_STM32F411CE/Core/Src/maze_map.c) ·
[Interface](../Game_Start2_STM32F411CE/Core/Inc/maze_map.h).

Consulta paredes e saída. `Maze_Free` testa o jogador inteiro 5×5;
`Maze_SweepFree` verifica o percurso entre posições para evitar atravessar paredes.
**Destaque:** geometria discreta, limites e representação com um bit por pixel.

### maze_mapdata.c

[Código gerado](../Game_Start2_STM32F411CE/Core/Src/maze_mapdata.c) ·
[Mapas JSON](../assets/maps) · [Gerador](../scripts/generate_map.py).

Armazena máscaras e catálogo dos nove mapas. Alterar os JSONs e regenerar,
em vez de editar milhares de bytes manualmente. A mesma geometria serve para
colisão e desenho. **Destaque:** dados constantes na Flash e geração reproduzível.

## Tela e som

### game_renderer.c / game_renderer.h

[Código](../Game_Start2_STM32F411CE/Core/Src/game_renderer.c) ·
[Interface](../Game_Start2_STM32F411CE/Core/Inc/game_renderer.h).

`Renderer_Draw` escolhe menu, mapa, pausa, tutorial ou resultado. Usa cópia do
estado e atualização parcial das regiões alteradas, com buffer gráfico pequeno.
**Destaque:** separação apresentação/regras e uso de memória sem framebuffer completo.

### st7735.c / st7735.h

[Driver](../Game_Start2_STM32F411CE/Core/Src/st7735.c) ·
[Configuração](../Game_Start2_STM32F411CE/Core/Inc/st7735.h).

Envia comandos e pixels ao display SPI. O header define dimensões/orientação e
ligações; o código usa `HAL_SPI_Transmit`, timeout e registro de erro.
**Destaque:** driver versus renderizador; SPI bloqueante, sem DMA nesta implementação.

### fonts.c / fonts.h e figuras.h

[Fontes](../Game_Start2_STM32F411CE/Core/Src/fonts.c) ·
[Tipos de fonte](../Game_Start2_STM32F411CE/Core/Inc/fonts.h) ·
[Tipo de figura](../Game_Start2_STM32F411CE/Core/Inc/figuras.h).

Fontes bitmap desenham caracteres. `figuras.h` preserva `FigDef`, utilizado pela
interface do driver; exemplos antigos de figuras estão em `Legacy`.
**Destaque:** representação de imagens e preservação da base fornecida.

### game_audio.c / game_audio.h

[Sequenciador](../Game_Start2_STM32F411CE/Core/Src/game_audio.c) ·
[Interface](../Game_Start2_STM32F411CE/Core/Inc/game_audio.h).

Compara estados antes/depois, escolhe efeitos e avança notas com tempo decorrido.
`Audio_Tick` retorna frequência ou zero. **Destaque:** máquina de estados temporal,
sem espera bloqueante nem quarta tarefa. Não acessa o transistor diretamente.

### buzzer.c / buzzer.h

[PWM](../Game_Start2_STM32F411CE/Core/Src/buzzer.c) ·
[Interface](../Game_Start2_STM32F411CE/Core/Inc/buzzer.h).

Configura TIM1_CH1 em PA8/AF1. `Buzzer_SetTone` altera período e duty de 50%;
`Buzzer_Stop` silencia. **Destaque:** timer, prescaler, frequência e acionamento
por transistor. A montagem e o teste sonoro são separados da validação do sequenciador.

## Diagnóstico e medições

### app_diagnostic.c / app_diagnostic.h

[Código](../Game_Start2_STM32F411CE/Core/Src/app_diagnostic.c) ·
[Interface](../Game_Start2_STM32F411CE/Core/Inc/app_diagnostic.h).

Modo alternativo mostra X/Y brutos, botão e padrões gráficos.
**Destaque:** isolar hardware e aquisição das regras ao investigar uma falha.

### app_perf.c / app_perf.h

[Código](../Game_Start2_STM32F411CE/Core/Src/app_perf.c) ·
[Contadores](../Game_Start2_STM32F411CE/Core/Inc/app_perf.h).

Usa DWT/CYCCNT para medir os trechos instrumentados e guardar máximos.
**Destaque:** converter ciclos usando o clock, tratar volta do contador,
distinguir período e duração. Inclui preempções; não é WCET garantido.

## Infraestrutura STM32 e RTOS

- [FreeRTOSConfig.h](../Game_Start2_STM32F411CE/Core/Inc/FreeRTOSConfig.h):
  preempção, tick de 1 ms, heap, hooks e prioridades permitidas para APIs de ISR.
  Habilitar suporte a mutex não significa usar mutex na aplicação.
- [freertos.c](../Game_Start2_STM32F411CE/Core/Src/freertos.c): hooks de falha
  de alocação e estouro de pilha. As tarefas do jogo ficam em `app_game.c`.
- [stm32f4xx_it.c/.h](../Game_Start2_STM32F411CE/Core/Src/stm32f4xx_it.c):
  handlers de interrupções e exceções; encaminhamento do DMA e silenciamento em falhas.
- [stm32f4xx_hal_msp.c](../Game_Start2_STM32F411CE/Core/Src/stm32f4xx_hal_msp.c):
  clocks dos periféricos, pinos, DMA e NVIC.
- [stm32f4xx_hal_timebase_tim.c](../Game_Start2_STM32F411CE/Core/Src/stm32f4xx_hal_timebase_tim.c):
  base de tempo da HAL em TIM4, distinta do TIM1 do buzzer.
- [stm32f4xx_hal_conf.h](../Game_Start2_STM32F411CE/Core/Inc/stm32f4xx_hal_conf.h):
  seleção/configuração dos módulos da HAL.
- [system_stm32f4xx.c](../Game_Start2_STM32F411CE/Core/Src/system_stm32f4xx.c):
  suporte de inicialização do Cortex-M e informações do clock.
- [syscalls.c](../Game_Start2_STM32F411CE/Core/Src/syscalls.c) e
  [sysmem.c](../Game_Start2_STM32F411CE/Core/Src/sysmem.c): suporte à biblioteca C;
  `_sbrk` não é o alocador `heap_4` do FreeRTOS.
- [Startup](../Game_Start2_STM32F411CE/Core/Startup): vetor de exceções e caminho
  de inicialização até `main`.
- [Linker Flash](../Game_Start2_STM32F411CE/STM32F411CEUX_FLASH.ld): distribuição
  de código/dados na Flash e RAM.
- [Arquivo .ioc](../Game_Start2_STM32F411CE/Game_Start2_STM32F411CE.ioc):
  configuração CubeMX; observar [regeneração](REGENERACAO.md) e regiões USER CODE.
- [Drivers](../Game_Start2_STM32F411CE/Drivers),
  [Middlewares](../Game_Start2_STM32F411CE/Middlewares) e
  [Legacy](../Game_Start2_STM32F411CE/Legacy): bibliotecas reutilizadas e exemplos
  preservados. Não atribuir a autoria da HAL, CMSIS ou kernel ao aluno.

## Testes, scripts e mídia

- [test_game.c](../tests/test_game.c): regras, controles, mapas e campanha completa no host.
- [test_renderer.c](../tests/test_renderer.c): estados visuais, limites e desenho parcial.
- [test_driver.c](../tests/test_driver.c): driver SPI com HAL simulada.
- [test_app.c](../tests/test_app.c): tarefas/filas com stubs; não simula todo o escalonador.
- [test_audio.c](../tests/test_audio.c): notas, prioridades, silêncio e transições.
- [test_bancada.ps1](../tests/test_bancada.ps1): script de gravação com programador falso.
- [build_base.py](../scripts/build_base.py): gera ELF/HEX/BIN das três variantes.
- [test_host.py](../scripts/test_host.py): compila/executa as suítes com sanitizadores opcionais.
- [check_config.py](../scripts/check_config.py): contrato entre configuração e fontes.
- [bancada.ps1](../scripts/bancada.ps1): hashes, identificação, backup e gravação verificada.
- [bench_monitor.py](../scripts/bench_monitor.py): leituras SWD e registro de saúde.
- [pack_bench.py](../scripts/pack_bench.py): pacote portátil e manifestos de integridade.
- [docs_navigation.py](../scripts/docs_navigation.py): menus e verificação de links locais.
- [export_game.c](../scripts/media/export_game.c) e
  [render_video.py](../scripts/media/render_video.py): executam o código no host e
  produzem o vídeo em perspectiva com som sintetizado. Não simulam hardware/RTOS.
- [render_electronics.py](../scripts/media/render_electronics.py): produz a versão
  só da tela e a montagem ilustrativa em perspectiva, a partir dos mesmos quadros e sons.

## Ordem sugerida para abrir no CubeIDE

1. `app_game.c`: tarefas e filas.
2. `main.c`: ADC/DMA e callbacks.
3. `joy_input.c`: tratamento da entrada.
4. `maze_game.h` e `maze_game.c`: dados e uma transição de estado.
5. `game_renderer.c` e `st7735.c`: desenho e transporte SPI.
6. `game_audio.c` e `buzzer.c`: evento, nota e PWM.
7. `FreeRTOSConfig.h`: justificar prioridades, tick e memória.

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Testes](../testes.md) · [Índice](INDEX.md) · [Fluxo e conceitos →](FLUXO_E_CONCEITOS.md)
<!-- docnav:end -->

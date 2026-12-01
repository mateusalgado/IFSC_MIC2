<img src="assets/ifsc-logo.png" alt="IFSC - Câmpus Florianópolis" width="30%" style="padding: 10px">

# Relatório técnico — Labirinto de Precisão

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Resultados físicos](BANCADA_2026-12-01.md) · [Índice](INDEX.md) · [Apresentação →](APRESENTACAO_E_PERGUNTAS.md)
<!-- docnav:end -->

[Sumário do projeto](../README.md) · [1. Análise](../analise.md) ·
[2. Projeto](../projeto.md) · [3. Implementação](../implementacao.md) ·
[4. Testes](../testes.md)

**Firmware: TUTORIAL v0.4 — 03/11/2026. Revisão documental: 01/12/2026; variante opcional AUDIO v0.5.**

Disciplina: Microcontroladores II — IFSC. Aluno: Mateus Salgado Barboza Costa.
Professor: identificação a confirmar para a entrega. Este relatório descreve o que está
implementado e distingue ensaios automatizados, relato do aluno e medições
pendentes. Não é uma declaração de aprovação docente ou de validação final.

**Revisão de código em 24/11/2026:** aplicação refatorada para leitura didática,
com diagnóstico separado e exemplos antigos em `Legacy`. A
[comparação com a base](COMPARACAO_PROFESSOR.md) detalha as alterações; o
[registro de validação](VALIDACAO_REFATORACAO.md) atualiza builds e testes.
Resultados históricos de regeneração e testes físicos abaixo mantêm suas datas.

## Resumo

Foi desenvolvido um jogo de precisão para STM32F411, display TFT SPI 160×128 e
joystick analógico com botão. O jogador conduz um ponto por nove labirintos,
organizados em três dificuldades, sem tocar nas paredes. O firmware utiliza
FreeRTOS para separar aquisição de entrada, regras e atualização gráfica.
A comunicação usa filas e snapshots; uma única tarefa acessa o display.
A aplicação inclui vidas, tempo, pontuação acumulada, pausa, reinício, vitória
final e um tutorial interativo em uma arena de treinamento sem penalidades.
Em 01/12/2026, áudio voltou ao escopo: sequenciador e PWM opcionais estão
implementados; montagem do buzzer com BC547 e validação sonora estão pendentes.

## 1. Objetivo e requisitos

O trabalho parte do enunciado [Projeto_uC_II_2026_02](../referencias/Projeto_uC_II_2026_02.pdf)
e da base `Game_Start2_STM32F411CE` fornecidos pelo professor. O objetivo é
aplicar programação estruturada por estados, interrupções, periféricos e RTOS
em uma aplicação interativa. A ideia do elevador foi transferida para MAQ e
não integra este firmware.

Requisitos implementados em software: alvo ARM, RTOS, display, joystick,
título, derrota, reinício pelo botão e três níveis de dificuldade.
A aprovação da ideia ainda precisa ser registrada. O requisito de sons exige
a montagem e o teste físico, além do suporte de software já implementado. Os nove mapas e o tutorial não substituem a validação física.

## 2. Hardware e alimentação

Alvo do projeto: STM32F411CEU6. A marcação exata do microcontrolador físico deve
ser registrada por fotografia legível; o alvo de compilação não constitui
identificação visual da placa. O módulo fotografado possui inscrição
**1.8 TFT SPI 128×160 V1.1**, utilizado em paisagem com driver ST7735. O
funcionamento foi relatado pelo aluno, mas a inscrição do controlador interno
não foi confirmada visualmente.

Ligações mantidas:

- TFT: VCC/LED em 3V3, GND em G, CS em PB12, RESET em PB13, DC/A0 em PB14,
  SDA/MOSI em PA7 e SCK em PA5.
- Joystick: VRY em PA0, VRX em PA1, SW em PC15 com pull-up; alimentação em
  3V3 e GND comum, inclusive no terminal do módulo rotulado +5V.
- Depuração: SWD nos pinos PA13/PA14; não confundir com SCK do display.
- PA8 reservado para PWM TIM1_CH1 e acionamento do buzzer por BC547;
  componente desconectado na bancada atual. MicroSD sem utilização.

O esquema detalhado e cuidados de montagem estão em [HARDWARE.md](HARDWARE.md).
Há uma [fotografia dos componentes fornecida pelo aluno](assets/componentes-aluno.png),
que registra a preparação da montagem, sem mostrar o firmware em execução.
Inserir na entrega final fotografia da montagem real, identificação dos
componentes. Não foram produzidas imagens que simulem
uma fotografia de ensaio físico.

## 3. Configuração do microcontrolador

O firmware usa HSI de 16 MHz, PLLM=16, PLLN=192, PLLP=2 e PLLQ=4. O sistema e
AHB operam a 96 MHz; APB1 a 48 MHz e APB2 a 96 MHz. A divisão da SPI1 por 8
resulta em clock nominal de 12 MHz. O ADC usa divisão por 4 e dois canais:
PA0/canal 0/rank 1 para Y, PA1/canal 1/rank 2 para X, com 480 ciclos de amostragem.
Esses números são configurações dos fontes, não medições com osciloscópio.

O DMA2 Stream0/canal 0 usa modo circular e alinhamento half-word. O buffer
contém 64 amostras alternadas; cada callback calcula a média de 16 pares de
uma metade concluída. A interrupção publica a amostra com timestamp por API
FromISR, sem desenho ou espera. A prioridade NVIC 5 respeita o limite 5 do
FreeRTOS. TIM4 fornece o tick da HAL; SysTick/PendSV/SVC permanecem sob o port
FreeRTOS/CMSIS existente.

O `.ioc` foi alinhado ao HSI, liberando PH0/PH1, explicitando o ADC e os
parâmetros de diagnóstico do RTOS. Os hooks de erro ficam em regiões USER CODE
de `freertos.c`. O procedimento e a ressalva de compatibilidade do gerador
estão em [REGENERACAO.md](REGENERACAO.md).

## 4. Arquitetura FreeRTOS

A tarefa bootstrap CMSIS cria recursos e tarefas, inicia ADC/DMA e se encerra.
São mantidas três tarefas nativas:

- **Entrada:** período nominal de 10 ms, prioridade 4, pilha de 256 palavras
  (1024 bytes). Faz calibração, filtro, zona morta e debounce.
- **Jogo:** período nominal de 10 ms, prioridade 3, pilha de 512 palavras
  (2048 bytes). É a única responsável por estado, movimento, vidas e pontos.
- **Desenho:** período nominal de 33 ms, prioridade 1, pilha de 512 palavras
  (2048 bytes). É a única proprietária do ST7735.

O heap reservado do kernel é de 15360 bytes. Os períodos e tamanhos acima são
configurações iniciais; ainda devem ser confrontados com medições na placa.

```mermaid
flowchart LR
    ADC[ADC / DMA] --> ISR[Callback: media e timestamp]
    ISR --> QADC[Fila: ultima amostra]
    QADC --> INPUT[Entrada 10 ms]
    INPUT --> QINPUT[Eixos e validade]
    INPUT --> CLICK[Fila de cliques]
    QINPUT --> GAME[Jogo e tutorial 10 ms]
    CLICK --> GAME
    GAME --> FRAME[Snapshot]
    FRAME --> RENDER[Desenho 33 ms]
    RENDER --> TFT[TFT SPI1]
    RENDER --> ACK[Confirmacao da cena]
    ACK --> GAME
```

Eixos/amostras/snapshots usam filas de comprimento 1 para representar o estado
mais recente; cliques usam fila de oito eventos. A confirmação do desenho
impede começar uma fase antes que a tela esteja pronta. Mutex não é necessário
para o display porque somente uma tarefa o acessa. Esse desenho evita usar
sincronização apenas para cumprir uma lista de APIs sem recurso compartilhado.

## 5. Máquina de estados e regras

A campanha alterna calibração, título, preparação, jogo, pausa, impacto,
resultado, vitória, derrota e falha técnica. COMO JOGAR abre o estado de treino,
com etapas internas; ele não concede pontos nem desconta vidas.

```mermaid
stateDiagram-v2
    [*] --> Calibrando
    Calibrando --> Menu
    Menu --> Treino: Como jogar
    Treino --> Menu: sair ou concluir
    Menu --> Preparando: Jogar
    Preparando --> Jogando: centro e tela prontos
    Jogando --> Pausa: clique
    Pausa --> Preparando: continuar
    Pausa --> Menu: sair
    Jogando --> Impacto: parede ou tempo
    Impacto --> Preparando: restam vidas
    Jogando --> Derrota: ultima vida
    Jogando --> Resultado: saida completa
    Resultado --> Preparando: proximo mapa
    Resultado --> Vitoria: mapa 9 concluido
    Derrota --> Preparando: reiniciar
    Vitoria --> Preparando: reiniciar
```

São três vidas para toda a campanha, sem reposição entre fases. Colisão perde
uma vida e retorna à entrada preservando o tempo restante. Timeout perde uma
vida e restaura o limite da tentativa, mas mantém tempo ativo e penalidades
acumulados para pontuação. Pausa e preparação não contam como tempo ativo.
Falhas de ADC, SPI, fila ou atraso suspendem a aplicação sem descontar vidas.

## 6. Mapas, movimento e pontuação

Mapas 1–3 têm corredores de 14 pixels e 60 s; 4–6, 10 pixels e 50 s;
7–9, 8 pixels e 40 s. O ponto mantém 5×5 pixels e velocidade máxima de
24 pixels/s, proporcional à inclinação e normalizada na diagonal.
A calibração usa aproximadamente um segundo de amostras estáveis, filtro leve,
zona morta de 10% e debounce de 30 ms. Não há inércia após centralizar.

As plantas vêm de JSON e são convertidas em máscaras de um bit por pixel:
2240 bytes por mapa, totalizando 20160 bytes para a campanha. A arena do
tutorial ocupa outros 2240 bytes. As máscaras e metadados ficam constantes na
Flash. Desenho e colisão consultam os mesmos dados; não existem paredes visuais
separadas das paredes lógicas. A varredura inclui as posições atravessadas,
evita atravessar paredes e considera o ponto inteiro, inclusive na saída.

Pontuação por mapa concluído, com dificuldade D=1/2/3, limite T=60/50/40 e
tempo ativo acumulado t arredondado para cima:

```text
max(0, 500D + 5D*max(0,T-t) + bonus_limpo - 100D*colisoes - 200D*timeouts)
bonus_limpo = 200D somente quando nao houve colisao nem timeout
```

A pontuação total soma somente mapas concluídos. Reiniciar zera a campanha;
repetir uma tentativa não apaga penalidades. Exemplos verificados: fácil em
30 s sem erro = 850; médio em 30 s com uma colisão = 1000; difícil com 55 s
acumulados e um timeout = 900. O catálogo e percursos estão em [CAMPANHA.md](CAMPANHA.md).

## 7. Interface e tutorial interativo

A interface usa fontes bitmap 7×10, 11×18 e 16×26 do projeto base. Menu e pausa
possuem seleção destacada; nove segmentos mostram progresso; cor e texto
identificam dificuldade. O HUD mostra vidas, relógio e pontos, com alerta
vermelho nos últimos cinco segundos. O display restaura somente regiões
alteradas durante movimento, utilizando buffer de 160×8 pixels (2560 bytes).
Não há framebuffer completo nem alocação a cada quadro.

O tutorial utiliza o mesmo movimento, normalização e teste de colisão da
campanha, com arena própria. O usuário centraliza o joystick, conduz o ponto
até um alvo, experimenta uma colisão com feedback, contorna um obstáculo até
a saída e pratica pausar/retomar pelo botão. Pode sair durante os exercícios.
O treino exige ações do jogador; não é apenas uma sequência de textos.

![Tutorial desenhado pelo código com display simulado](assets/tutorial-renderizado.png)

Esta imagem e as [prévias da interface](assets/interface-renderizada.png) são
quadros de testes no computador, não fotografias da placa.

## 8. Verificações e evidências disponíveis

- Testes portáveis com GCC, warnings tratados como erro e sanitizadores
  AddressSanitizer/UndefinedBehaviorSanitizer.
- Busca independente de caminhos nas máscaras compiladas e percurso completo
  pelos nove mapas através da máquina de estados real.
- Verificações de vidas, tempo, score, pausa, derrota posterior, vitória,
  reinício, calibração, debounce e falhas técnicas.
- Tutorial percorrido até a conclusão, incluindo erro e repetição sem penalidade.
- Desenho testado em painel simulado: limites de texto, menus, contagem, alerta,
  paredes, saída e igualdade entre atualização parcial e quadro completo.
- Driver ST7735 testado com SPI simulado: bordas, clipping, bytes e timeout.
- Verificador de coerência entre `.ioc`, inicialização C, ADC, RTOS e hooks.
- Compilações ARM do jogo, diagnóstico e cópia regenerada, conforme registro
  de [REGENERACAO.md](REGENERACAO.md).

**Relato físico recebido em 03/11/2026:** ao ser perguntado sobre a conclusão dos
nove mapas e problemas de controle, tela, pausa ou transição, o aluno confirmou:
“sim consegui, sem problemas ate entao”. Registra-se a campanha da versão
anterior ao tutorial como concluída na placa, sem problemas relatados.
O commit exato e a duração da sessão não foram informados. Esse relato
funcional não constitui medição individual de latência, pilha ou estabilidade.
Em 01/12/2026, o aluno confirmou tutorial, partida, pausa/retomada e reinício
na revisão instrumentada. A cópia regenerada ainda precisa de reteste físico.

## 9. Medições e registro de bancada

Em 01/12/2026, STM32F411xC/E ID 0x431 e 512 KB foram identificados pelo
programador. A campanha silenciosa foi gravada com verificação. A indicação de
tensão do ST-LINK foi 3,25 V; não substitui medição independente da alimentação.
O hash do firmware e as coletas estão em [BANCADA_2026-12-01.md](BANCADA_2026-12-01.md).

Após a dificuldade inicial de calibração, o diagnóstico respondeu e o jogo
calibrou. O aluno confirmou tutorial, partida, pausa/retomada e reinício.
A coleta longa foi interrompida aos 495 segundos após três erros de leitura:
ST-LINK não detectado. O ensaio de 30 minutos não foi concluído.

- Heap mínimo observado: 6872 bytes.
- Menores margens de pilha observadas: entrada 192, lógica 422 e desenho
  349 palavras de 32 bits (768, 1688 e 1396 bytes, respectivamente).
- Máximos DWT observados: entrada 16471 ciclos, lógica 43897, desenho
  11598205 e handler ADC/DMA 1553, a 96 MHz.
- Medidas DWT incluem preempções e não são WCET garantido nem latência elétrica.
- Nas leituras válidas da coleta longa, falhas de jogo/SPI e atrasos permaneceram
  em zero. Isso não prova o estado da placa depois da perda de comunicação.

Permanecem: extremos/orientação dos eixos, latência joystick/imagem, nove mapas
desta revisão, ensaio completo de 30 minutos, fotos/vídeo e validação com áudio.
BSS inclui heap reservado e não equivale ao pico de RAM usada durante uma partida.

## 10. Limitações e conclusão parcial

O software implementa nove mapas, tutorial, três tarefas e áudio opcional,
com testes no computador e gravação silenciosa verificada. O aluno confirmou
o conjunto funcional descrito acima. Sons, campanha completa desta revisão,
ensaio prolongado, aprovação docente e evidências finais permanecem pendentes.
Os testes simulados não verificam integridade elétrica nem todos os tempos do
escalonador. Nenhuma validação sonora é presumida pela compilação da variante.

## 11. Reprodução e referências

- [Guia de compilação e bancada](CAMPANHA.md).
- [Configuração e regeneração](REGENERACAO.md).
- [Plano e relação com as aulas](PLANO_LABIRINTO.md): máquinas de estados,
  periodicidade, prioridades, filas, interrupções e propriedade dos recursos.
- [Origem e licenças dos materiais](../referencias/ORIGEM.md). HAL, CMSIS,
  FreeRTOS, fontes e base do professor mantêm seus créditos; não se atribui
  sua autoria ao aluno.
- STMicroelectronics, [UM1718 — STM32CubeMX](https://www.st.com/resource/en/user_manual/um1718-stm32cubemx-for-stm32-configuration-and-initialization-c-code-generation-stmicroelectronics.pdf),
  revisão 50, cópia local consultada, páginas 49–51: comandos de geração.
- STMicroelectronics, [STM32CubeF4 v1.28.3](https://github.com/STMicroelectronics/STM32CubeF4/tree/v1.28.3):
  referência de bibliotecas para o ensaio de regeneração.

---

<div align="center">

[Sumário do projeto](../README.md) | [Testes](../testes.md) | [Entrega](ENTREGA.md)

</div>

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Resultados físicos](BANCADA_2026-12-01.md) · [Índice](INDEX.md) · [Apresentação →](APRESENTACAO_E_PERGUNTAS.md)
<!-- docnav:end -->

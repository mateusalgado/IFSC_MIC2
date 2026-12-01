# Escopo — Labirinto de Precisão

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Entrega](ENTREGA.md) · [Índice](INDEX.md) · [Fechamento →](PLANO_FECHAMENTO.md)
<!-- docnav:end -->

Atualizado em 01/12/2026. Jogo individual para STM32F411 com FreeRTOS,
display matricial e joystick. O jogador conduz um ponto por nove mapas,
três por dificuldade, com vidas, tempo, pontuação, pausa, reinício e tutorial.

## Requisitos da disciplina

- ARM com RTOS e ideia aprovada pelo professor.
- Display matricial, joystick e sons.
- Tela inicial e game over, com reinício pelo joystick.
- Pelo menos três níveis de dificuldade.

A avaliação considera funcionamento, originalidade, criatividade, jogabilidade,
imagens, montagem, domínio do código/hardware e desenvolvimento em sala.
Fonte: [enunciado](../referencias/Projeto_uC_II_2026_02.pdf).

## Decisão atual sobre áudio

Em 01/12/2026, o aluno retomou o requisito de sons, substituindo a decisão de
24/11 de entregar sem áudio. O modelo posteriormente informado é PT-3110P,
piezoelétrico passivo de dois terminais,
com acionamento por BC547. Sequenciador e PWM PA8/TIM1 estão implementados;
identificação elétrica, montagem e teste sonoro estão pendentes.

O CubeIDE usa áudio por padrão (`APP_AUDIO_ENABLED=1`, AUDIO v0.5), para
o teste solicitado pelo aluno. No script, `--audio` produz essa variante;
sem a opção, gera TUTORIAL v0.4 silencioso em pasta separada. Permanecem três tarefas:
o sequenciador usa o ciclo da lógica. Ver [AUDIO.md](AUDIO.md).

## Estado verificado

- [x] Nove mapas, três dificuldades e regras implementados/testados no computador.
- [x] Tutorial e tratamento de entrada implementados/testados no computador.
- [x] Três variantes ARM: campanha silenciosa, áudio e diagnóstico.
- [x] Identificação SWD: STM32F411xC/E, ID 0x431, 512 KB; backup preservado.
- [x] Diagnóstico e campanha silenciosa gravados/verificados em 01/12/2026.
- [x] Calibração concluída; relato do aluno confirma tutorial, partida,
  pausa/retomada e reinício na revisão atual.
- [x] Medições de pilha/heap e máximos DWT registradas.
- [x] Guia de apresentação, pacote de bancada e scripts preparados.
- [ ] Nove mapas completos da revisão atual registrados na placa.
- [ ] Ensaio contínuo de 30 minutos: tentativa interrompida aos 495 s,
  após três erros de leitura e perda de detecção do ST-LINK.
- [ ] Extremos/orientação do joystick e latência elétrica registrados.
- [ ] Buzzer montado e efeitos sonoros validados.
- [ ] Fotos/vídeo, identificação docente e aprovação da ideia registrados.
- [ ] Regeneração CubeMX da revisão com áudio/DWT retestada, se utilizada.

O relato de nove mapas concluídos em 03/11 refere-se à versão anterior ao
tutorial. Não substitui o reteste completo da revisão atual. As leituras válidas
não detectaram falhas, mas não determinam o estado após a desconexão.

## Próximos passos físicos

Seguir [COMECE_AQUI_BANCADA.md](../COMECE_AQUI_BANCADA.md), conferir conexões,
completar a campanha e repetir o ensaio contínuo em nova pasta. Montar o buzzer
com alimentação desligada, validar o circuito e então gravar a variante com som.
Acrescentar evidências reais ao [relatório](RELATORIO.md).

[Registro de bancada](BANCADA_2026-12-01.md) · [Entrega](ENTREGA.md) ·
[Arquitetura implementada](../projeto.md) · [Plano histórico](PLANO_LABIRINTO.md).

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Entrega](ENTREGA.md) · [Índice](INDEX.md) · [Fechamento →](PLANO_FECHAMENTO.md)
<!-- docnav:end -->

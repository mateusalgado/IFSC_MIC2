# Buzzer passivo — preparação e teste

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Hardware](HARDWARE.md) · [Índice](INDEX.md) · [Campanha →](CAMPANHA.md)
<!-- docnav:end -->

Atualização de 01/12/2026: o aluno decidiu incluir áudio novamente. Informou
buzzer passivo de dois terminais, sem modelo, e disponibilidade de BC547 e
protoboard. Isso substitui a decisão de entregar sem áudio de 24/11/2026.
Posteriormente, o aluno informou **PT-3110P**. A ficha Mallory desse modelo
especifica piezoelétrico de acionamento externo, referência de 5 Vp-p com onda
quadrada de 50%, ressonância de 1100 ± 500 Hz e capacitância de 48 nF ±30%.
Fonte: [ficha PT-3110P](https://www.state-elec.com/STORE/PDF/PT-3110P.pdf).
Para esse modelo, usar o ramo piezoelétrico abaixo, com resistor de descarga
em paralelo. O ensaio inicial em 3,3 V não garante o volume especificado a 5 Vp-p.
Não houve montagem observada, gravação ou teste sonoro desta versão.

## Circuito a conferir antes de energizar

PA8/A8 será apenas o sinal de controle do transistor. Não conectar o buzzer
desconhecido diretamente ao GPIO. O BC547 permite separar a corrente da carga
da corrente do pino, mas não determina a tensão suportada pelo buzzer.

Proposta para um primeiro ensaio curto e limitado em corrente, após conferir
o componente e a montagem, com alimentação de 3,3 V:

- A8 → resistor de **2,2 kΩ** → base do BC547.
- Resistor de **100 kΩ** entre base e emissor, para manter desligado no reset.
- Emissor → GND comum da placa.
- 3V3 → resistor de **330 Ω** → terminal positivo do buzzer, se marcado.
- Outro terminal do buzzer → coletor do BC547.

O resistor de 330 Ω limita a corrente fornecida por esse ramo a menos de
10 mA em 3,3 V (3,3/330 = 0,010 A), mesmo com carga de resistência muito baixa.
Isso é uma limitação calculada para o ensaio, não uma especificação do buzzer.
Pode resultar em som baixo. Não remover esse resistor nem aumentar a alimentação
para compensar volume sem identificar ou medir o componente.

**A proteção/descarga depende do tipo de transdutor:**

- Eletromagnético: diodo em paralelo com o buzzer, cátodo/faixa no terminal
  voltado ao resistor de 330 Ω e ânodo no coletor. Um 1N4148 é uma opção para
  este ensaio de baixa corrente.
- Piezoelétrico: resistor de descarga em paralelo com o buzzer; **10 kΩ** é
  um valor inicial para ensaio, a ajustar conforme capacitância e resposta.
  O diodo sozinho não fornece a descarga necessária.

A distinção entre os dois circuitos está nos
[exemplos do fabricante Murata](https://www.murata.com/en-sg/support/faqs/sound/sounder/char/sch0007).
Se o tipo continuar desconhecido, não considerar o circuito fechado: medir o
componente desconectado e inspecioná-lo antes do teste. Resistência estável
baixa sugere bobina; circuito aberto pode indicar piezo ou defeito e, sozinho,
não identifica tensão nominal nem garante o tipo.

Confirmar coletor/base/emissor no componente disponível. A referência
[BC547 da onsemi](https://www.onsemi.com/download/data-sheet/pdf/bc550-d.pdf)
identifica pinos 1=C, 2=B, 3=E no encapsulamento desenhado; conferir a vista
e o fabricante antes de usar a posição física das pernas. Montar sem alimentação.

## Firmware preparado

- `Core/Src/game_audio.c`: sequências curtas para menu, início de fase, colisão,
  timeout, conclusão de mapa, vitória, derrota e alerta nos últimos cinco segundos.
- `Core/Src/buzzer.c`: PWM em **PA8/AF1/TIM1_CH1**, contador de aproximadamente
  1 MHz, frequências entre 100 e 5000 Hz, duty de 50%. As notas atuais usam
  220–2200 Hz; não são frequências de ressonância medidas deste buzzer.
- `GameTask` atualiza o sequenciador a cada ciclo, sem `HAL_Delay`, novas tarefas
  ou filas. O timer gera a onda; o jogo só altera frequência/duração das notas.
- Pausa, falha e mudança de cena cancelam notas antigas. `Error_Handler` e
  handlers de falha da CPU silenciam o PWM. Diagnóstico permanece sem áudio.
- O `.ioc` reserva A8 como saída baixa com nome `AUDIO_PWM`. `buzzer.c` é dono
  de TIM1 e troca A8 para AF1 apenas quando o áudio está habilitado. Não habilitar
  TIM1 também pelo CubeMX. TIM4 permanece como base de tempo HAL.

Para o teste solicitado, o CubeIDE agora usa `APP_AUDIO_ENABLED=1` em
`game_config.h`: a variante mostra **AUDIO v0.5** na tela inicial. Conferir o
circuito antes de gravar. O script continua selecionando explicitamente as
variantes: `--audio` habilita som; sem a opção, gera o jogo silencioso.
Para silenciar uma compilação pelo IDE, definir `APP_AUDIO_ENABLED=0`.

```sh
python3 scripts/check_config.py
python3 scripts/test_host.py --sanitize
python3 scripts/build_base.py --audio --cc <caminho-do-arm-none-eabi-gcc>
```

O script mantém a variante com som em `build/campanha-audio/`, separada da
campanha padrão e do diagnóstico. Arquivo para gravação:
`build/campanha-audio/labirinto-campanha.hex`. `--audio --diagnostic` é rejeitado.

## Conferência na placa

1. Confirmar transistor, tipo de buzzer, resistores, proteção e ausência de curtos.
2. Com firmware sem áudio, conferir que A8 está baixo e o buzzer silencioso.
3. Gravar a variante AUDIO v0.5 via ST-LINK e fazer um primeiro efeito curto.
4. Conferir som, corrente, alimentação estável e ausência de aquecimento.
5. Exercitar colisão, timeout, mapas, vitória e derrota; pausa deve interromper som.
6. Repetir tutorial/campanha e medir pilha, heap e atrasos com áudio habilitado.
7. Registrar commit, hash do firmware, montagem, resultados e vídeo com som.

Testes no computador verificam as sequências e a integração; não substituem
medições do PWM nem validação do componente real. A regeneração pela interface
do CubeMX também precisa ser retestada para esta revisão.

## Validação local em 01/12/2026

- `check_config.py` e `generate_map.py --check`: aprovados.
- `test_host.py --sanitize` em Ubuntu/WSL: 8348 verificações da lógica,
  sequenciador de áudio, renderizador, driver ST7735 e sete cenários de
  tarefas/filas aprovados. A integração das tarefas foi compilada com áudio
  habilitado; a saída física do buzzer é substituída por um stub nesses testes.
- GNU Arm GCC 14.3.1: variantes padrão, áudio e diagnóstico compiladas e ligadas,
  sem avisos emitidos, com ELF/HEX/BIN gerados em diretórios separados.
- Variante áudio: text 80588, data 120 e bss 24376 bytes. Esses valores não
  medem margem de pilha/heap durante o jogo.
- A variante com áudio não foi gravada. Diagnóstico e campanha silenciosa
  foram gravados/verificados; ver [registro da bancada](BANCADA_2026-12-01.md).
  Nenhum resultado sonoro foi presumido.

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Hardware](HARDWARE.md) · [Índice](INDEX.md) · [Campanha →](CAMPANHA.md)
<!-- docnav:end -->

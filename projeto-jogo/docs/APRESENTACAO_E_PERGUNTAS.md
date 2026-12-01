# Preparação para a apresentação — Labirinto de Precisão

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Relatório](RELATORIO.md) · [Índice](INDEX.md) · [Entrega →](ENTREGA.md)
<!-- docnav:end -->

Preparado em 01/12/2026 a partir do enunciado, dos slides da disciplina,
dos exemplos FreeRTOS e do código efetivamente compilado. As perguntas abaixo
são sugestões de estudo; não são perguntas confirmadas do professor.

## Se tiver pouco tempo, domine estes cinco pontos

1. Explicar as **três tarefas**, suas prioridades e por que elas se bloqueiam
   entre ciclos em vez de usar espera ocupada.
2. Percorrer o caminho **joystick → ADC/DMA → interrupção → fila → entrada
   → lógica → snapshot → desenho → SPI/display**.
3. Explicar **filas, cópias de estado e proprietário único do display**.
4. Mostrar uma transição da **máquina de estados** e a separação entre regra e desenho.
5. Demonstrar o jogo e explicar **o que foi testado, o que foi medido e o que falta**.

O enunciado avalia funcionamento, originalidade, criatividade, jogabilidade,
imagens, montagem, domínio do código/hardware e desenvolvimento em sala.
Assim, uma demonstração funcionando acompanhada de explicações claras vale
mais que listar nomes de bibliotecas sem saber justificar as escolhas.

## Abertura sugerida, em aproximadamente 40 segundos

“Meu projeto é o Labirinto de Precisão, executado em um STM32F411 com FreeRTOS.
O jogador usa um joystick para conduzir um ponto por nove mapas, distribuídos
em três dificuldades. Há vidas, tempo, pontuação, pausa, reinício e tutorial.
A aplicação separa leitura do controle, regras e desenho em três tarefas.
Os dados passam por filas, e apenas uma tarefa controla o display. Vou mostrar
primeiro o funcionamento e depois o caminho dos dados e as principais decisões.”

## O que destacar em relação às aulas

### RTOS: o centro da defesa

Nos slides de RTOS, revisar tarefas/TCB/escalonamento (páginas 18–28),
sincronização (30–36), filas (37–39) e memória (41).

- `InputTask`: prioridade **4**, período nominal **10 ms**, pilha de **256 palavras**.
- `GameTask`: prioridade **3**, período nominal **10 ms**, pilha de **512 palavras**.
- `RenderTask`: prioridade **1**, período nominal **33 ms**, pilha de **512 palavras**.

No FreeRTOS nativo, número maior significa prioridade maior. A entrada deve
continuar responsiva mesmo quando o desenho leva mais tempo. A tarefa inicial
cria os recursos, inicia ADC/DMA e se exclui. O kernel ainda possui suas próprias
tarefas, como idle: “três tarefas” significa as três tarefas da aplicação.

### ARM e periféricos

Nos slides ARM, revisar suporte a sistemas operacionais (51–52), DMA (54–58)
e interrupções/NVIC (61–62).

O Cortex-M4 tem um único núcleo: as tarefas concorrem por ele. O DMA transfere
amostras do ADC para memória enquanto a CPU pode executar outras instruções.
O hardware oferece MSP/PSP e exceções usadas pelo port FreeRTOS; não foi
necessário escrever manualmente um escalonador ou a troca de contexto.

### Técnicas de programação

Revisar depuração (página 4), organização/legibilidade/funções/tipos (5–8),
aritmética inteira (19) e máquinas de estados (24).

Mostrar módulos `.c/.h`, funções com responsabilidade definida, tipos de largura
explícita, dados privados `static`, configuração centralizada, testes e histórico.
Este projeto é em C; `struct` não é uma classe C++ e `static` não torna um dado
automaticamente seguro para acesso concorrente.

## Perguntas prováveis e respostas que você deve conseguir explicar

### 1. Por que usar RTOS? Não dava para fazer com um superloop?

“Dava para implementar um jogo assim com um superloop bem projetado. O RTOS
é requisito da disciplina e permite separar as atividades por responsabilidade,
prioridade e período. A leitura e a lógica podem preemptar o desenho, mantendo
o controle responsivo. Essa organização tem custo de memória e troca de contexto.”

### 2. O que acontece quando duas tarefas estão prontas?

“O escalonador escolhe a de maior prioridade entre as prontas. Quando ela
bloqueia, outra pode executar. Uma tarefa prioritária que nunca bloqueia pode
privar tarefas inferiores de CPU. Nossas tarefas usam espera periódica.”

Conectar aos exemplos do laboratório que comparam espera ocupada, prioridades,
`vTaskDelay` e `vTaskDelayUntil`. Não dizer que a CPU executa as três ao mesmo tempo.

### 3. Qual a diferença entre vTaskDelay e vTaskDelayUntil?

“`vTaskDelay` espera a partir do instante da chamada. `vTaskDelayUntil` usa
uma referência periódica anterior, reduzindo o acúmulo do tempo de processamento
no período. Se houver sobrecarga, isso não garante que o prazo será cumprido.”

O tick configurado neste projeto é **1 ms** (`configTICK_RATE_HZ=1000`). O tick,
o período da tarefa, o tempo que ela gasta executando e a latência percebida
pelo jogador são grandezas diferentes.

### 4. Como as tarefas se comunicam? Por que cinco filas?

“Há uma fila de amostras ADC, uma de eixos tratados, uma de cliques, uma de
estado para o desenho e uma de confirmação de cena. Amostras e snapshots
guardam o valor mais recente; cliques são eventos e precisam ser preservados.”

Quatro filas têm comprimento **1** e usam sobrescrita; a de cliques guarda
até **8** eventos. As filas do nosso código copiam as estruturas, não apenas
ponteiros para variáveis locais. A confirmação da cena impede começar uma
fase antes de o desenho correspondente estar pronto.

### 5. Por que não compartilhar simplesmente uma variável global?

“Uma tarefa poderia ler uma estrutura enquanto outra atualiza seus campos,
recebendo um estado inconsistente. A lógica mantém o estado mutável e publica
uma cópia pela fila. O desenho trabalha com essa cópia.”

`volatile` obriga acessos conforme suas regras de compilação, mas **não substitui
sincronização**, não torna uma estrutura inteira atômica e não cria exclusão mútua.

### 6. Vocês usam mutex? Qual a diferença para semáforo?

“O jogo não usa mutex para o display porque só `RenderTask` acessa esse recurso.
Isso evita concorrência no driver por construção. Se várias tarefas precisassem
acessá-lo, seria necessário outro desenho de comunicação ou proteção adequada.”

Saber explicar: semáforo pode sinalizar eventos ou disponibilidade; mutex tem
propriedade de posse e, no FreeRTOS, herança de prioridade. Inversão de prioridade
ocorre quando uma tarefa alta depende de recurso segurado por uma baixa; uma
intermediária pode prolongar a espera. Deadlock envolve espera circular.
Não afirmar que o projeto usa semáforos/mutexes só porque foram estudados.

### 7. Para que serve o DMA neste projeto?

“O ADC converte Y e X continuamente. O DMA coloca os resultados em um buffer
circular. Nos callbacks de metade e de conclusão, a aplicação calcula a média
da metade concluída e publica o par de eixos. Isso evita polling de cada amostra.”

O buffer tem **64 valores de 16 bits**, alternando Y/X. Cada metade tem 16
amostras de cada eixo. A CPU ainda participa do tratamento; DMA não elimina
todo trabalho da CPU nem transforma tarefas em execução paralela no núcleo.

### 8. Por que usar FromISR? Posso desenhar dentro da interrupção?

“A ISR deve ser curta e não pode esperar por uma tarefa. Uso
`xQueueOverwriteFromISR` e a sinalização apropriada de troca de contexto.
O processamento maior e o desenho ficam nas tarefas.”

No projeto, DMA2 Stream0 tem prioridade NVIC **5**, compatível com o limite
de chamadas FreeRTOS configurado. Não confundir: **número menor no NVIC tem
maior urgência**, enquanto número maior na prioridade de tarefa FreeRTOS é maior.

### 9. Como você evita movimento sozinho e vários cliques por aperto?

“O joystick é calibrado, filtrado e normalizado. A zona morta evita interpretar
pequenas variações do centro como movimento. O botão usa debounce e só arma
um novo clique depois de ser solto.”

Calibração: 100 amostras de entrada, aproximadamente um segundo; centro aceitável
entre 1024 e 3072 e variação limitada. ADC de 12 bits: **0 a 4095**.
Eixos tratados: **−1000 a 1000**. Debounce: três períodos estáveis, aproximadamente
30 ms. O botão é ativo em nível baixo, com pull-up em PC15.

### 10. Como funciona a máquina de estados?

“A mesma entrada tem significado diferente conforme o estado. No menu, o botão
confirma; jogando, pausa; no resultado, avança. `Game_Tick` concentra as transições,
e o renderizador escolhe como desenhar cada estado.”

Exemplo para mostrar: `GAME_PLAYING` recebe clique → `GAME_PAUSED`; confirmação
de continuar → `GAME_READY` → `GAME_PLAYING`. Na pausa, o tempo restante e a
posição são preservados. Não confundir estado do jogo com estado da tarefa no RTOS.

### 11. Como detecta colisão? Por que usar inteiros?

“Os mapas usam máscaras de paredes. Verifico a área do ponto 5×5 e o percurso
entre a posição atual e a proposta, para não atravessar uma parede em um passo.
A posição usa milésimos de pixel em inteiros, preservando movimento suave.”

A diagonal é normalizada para não ser mais rápida que o movimento em um eixo.
O Cortex-M4 possui recursos de ponto flutuante, mas não precisamos usá-los para
essas regras. Não dizer que inteiros são sempre mais rápidos em qualquer situação.

### 12. Como controla pilha e heap?

“Cada tarefa tem sua pilha para contexto e dados locais. O heap do FreeRTOS
aloca tarefas/filas na inicialização. Verifico falhas de criação, hooks de
estouro/alocação e consulto as menores margens observadas durante a execução.”

Heap reservado: **15360 bytes**, com `heap_4`. A lógica normal do jogo não cria
e destrói tarefas a cada fase. A consulta de pilha retorna **palavras de 32 bits**,
então multiplicamos por quatro para obter bytes. Memória BSS do ELF não equivale
ao pico de uso dinâmico; uma margem observada não garante todos os cenários futuros.

### 13. Como foi depurado e validado?

“Separei testes no computador, compilação para ARM e ensaios físicos. Os testes
de host exercitam regras, mapas, desenho, driver e integração simulada. Na placa,
usei ST-LINK para gravar com verificação e ler estado, memória e contadores.”

Há **8348 verificações da suíte de lógica**, além de outras suítes. Não chamar
isso de 8348 testes físicos independentes. Os contadores DWT medem máximos dos
trechos instrumentados em ciclos, incluindo preempções. Os dados finais e o
estado do ensaio contínuo estão em [BANCADA_2026-12-01.md](BANCADA_2026-12-01.md).

### 14. O display é atualizado a cada 33 ms garantidos?

“33 ms é o período nominal configurado, não garantia de que todo desenho termine
nesse tempo. Mudanças de tela podem exigir desenho completo. Uso atualização
parcial durante o movimento e mantive a tarefa de desenho com prioridade menor.”

O SPI da tela é bloqueante no driver, com timeout. As tarefas mais prioritárias
podem preemptar o desenho. Houve máximos de desenho completo acima do período
nominal na bancada; não apresentar o período como latência medida ou FPS garantido.

### 15. O que veio do professor e o que foi desenvolvido?

“A base de inicialização, HAL, CMSIS, FreeRTOS e o driver de display vieram do
material fornecido. A partir dela, a aplicação ganhou regras do labirinto,
mapas, estados, tutorial, tratamento do controle, organização por tarefas/filas,
testes, diagnóstico e melhorias no driver.”

Mostrar os módulos e explicar suas alterações. Não afirmar que implementou
o kernel, a HAL ou todos os drivers do zero. A comparação histórica está em
[COMPARACAO_PROFESSOR.md](COMPARACAO_PROFESSOR.md); os totais desse inventário
são de novembro e não incluem os módulos de áudio/desempenho adicionados depois.

### 16. Como será o buzzer? O requisito de som está concluído?

“O suporte foi preparado para buzzer passivo usando PWM em PA8/TIM1_CH1.
O sequenciador altera as notas sem usar espera bloqueante. O transistor BC547
faz o acionamento da carga. A montagem e a validação sonora ainda precisam
ser realizadas na outra bancada.”

O áudio opcional usa o ciclo da lógica, **não uma quarta tarefa de áudio**.
TIM4 continua como base da HAL. O enunciado exige sons: enquanto não houver
som demonstrável, apresentar isso como pendência, não como requisito cumprido.

### 17. É hard real-time? Usa watchdog?

“O jogo tem requisitos de resposta temporal ligados à jogabilidade, mas não é
um sistema de segurança certificado nem há prova de todos os deadlines.
Temos detecção de atraso/falhas e medições. Watchdog de hardware ainda não foi
implementado como mecanismo de recuperação deste jogo.”

Essa resposta conecta aos slides de tempo real e watchdog sem atribuir ao
projeto recursos que ele não possui.

## Código para deixar aberto no CubeIDE

1. `Core/Src/app_game.c`: `App_Start`, criação de filas/tarefas e seus laços.
2. `Core/Src/main.c`: `PublishAdcPair`, callbacks ADC e inicialização.
3. `Core/Src/joy_input.c`: calibração, filtro, zona morta e botão.
4. `Core/Src/maze_game.c`: `Game_Tick`, `UpdatePlaying`, `UpdatePause` e penalidades.
5. `Core/Src/game_renderer.c`: `Renderer_Draw` e desenho parcial.
6. `Core/Inc/FreeRTOSConfig.h`: preempção, tick, heap e hooks.
7. `Core/Src/app_perf.c`: medição por contador de ciclos, se perguntarem sobre evidências.

Não comece percorrendo milhares de linhas da HAL. Mostre primeiro o fluxo de
uma interação concreta, como “movi o joystick” ou “apertei para pausar”.

## Demonstração em cerca de cinco minutos

- **0:00–0:40:** objetivo, requisitos, MCU/display/joystick e visão geral.
- **0:40–2:00:** menu, movimento, colisão/perda de vida, pausa e retomada.
- **2:00–3:15:** três tarefas, prioridades, filas e caminho ADC/DMA até a tela.
- **3:15–4:15:** uma transição da FSM e organização dos módulos no código.
- **4:15–5:00:** testes, medições, reutilização da base e pendências reais do áudio.

Se o professor pedir, mostre os três grupos de mapas e os estados finais.
Não dependa de terminar nove mapas ao vivo para começar a explicar a arquitetura.

## Frases a evitar

- “As três tarefas rodam ao mesmo tempo no processador.”
- “O FreeRTOS garante qualquer prazo automaticamente.”
- “`volatile` resolve concorrência.”
- “Temos mutex e semáforos” quando o código usa filas e proprietário único.
- “O SPI do display usa DMA” — o DMA desta aplicação é do ADC.
- “A tela sempre atualiza em 33 ms” ou “testamos toda situação possível”.
- “O buzzer está funcionando” antes de montar e testar.

## Fontes da disciplina usadas neste roteiro

- [Enunciado do projeto](../referencias/Projeto_uC_II_2026_02.pdf), página 1.
- [Slides de RTOS](../../materiais/slides/04-rtos.pdf), páginas indicadas acima.
- [Slides ARM Cortex-M3/M4](../../materiais/slides/02-arm-cortex-m3-m4.pdf).
- [Slides de técnicas de programação](../../materiais/slides/01-tecnicas-de-programacao.pdf).
- [Laboratório FreeRTOS](../../laboratorios/freertos/README.md) e seus exemplos.

No ZIP portátil, as fontes da disciplina ficam em `referencias/disciplina/`;
os links `../../materiais` acima se referem à organização do repositório original.

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Relatório](RELATORIO.md) · [Índice](INDEX.md) · [Entrega →](ENTREGA.md)
<!-- docnav:end -->

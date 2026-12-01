<img src="docs/assets/ifsc-logo.png" alt="Instituto Federal de Santa Catarina - Câmpus Florianópolis" width="30%" style="padding: 10px">

# Labirinto de Precisão

<!-- docnav:start -->
[Início](README.md) · [Código](docs/GUIA_ARQUIVOS.md) · [Montagem](docs/HARDWARE.md) · [Apresentação](docs/APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](docs/MIDIA_LINKEDIN.md)

[Índice](docs/INDEX.md) · [Índice →](docs/INDEX.md)
<!-- docnav:end -->

## Jogo de labirinto em C para STM32F411 com FreeRTOS

> Repositório destinado ao desenvolvimento do projeto da disciplina de Microcontroladores II.
>
> Aluno: Mateus Salgado Barboza Costa<br>
> Instituição: Instituto Federal de Santa Catarina<br>
> Professor: identificação a confirmar para a entrega.
>
> Firmware no CubeIDE: **AUDIO v0.5** · Documentação atualizada em **01/12/2026**.

---

### Descrição

**[DOCUMENTAÇÃO COMPLETA — MENU E GUIAS](docs/INDEX.md)** ·
[O que cada arquivo faz](docs/GUIA_ARQUIVOS.md) ·
[Vídeo com áudio para LinkedIn](docs/MIDIA_LINKEDIN.md)

O jogador conduz um ponto por nove labirintos sem tocar nas paredes, com três
dificuldades, três vidas compartilhadas, tempo, pontuação acumulada, pausa e
vitória final. O menu **COMO JOGAR** oferece um tutorial interativo de movimento,
colisão, desvio e pausa, sem penalizar a campanha.

**Tecnologias utilizadas:**

- Linguagem: C, HAL e CMSIS.
- Microcontrolador: STM32F411CEU6, HSI/PLL a 96 MHz.
- Sistema operacional: FreeRTOS, com tarefas de entrada, jogo e desenho.
- Interface: TFT ST7735 SPI 160×128 e joystick analógico com botão.
- Ferramentas: STM32CubeIDE/CubeMX, GNU Arm Embedded e testes de host com sanitizadores.

<p align="center">
  <a href="docs/MIDIA_LINKEDIN.md"><img src="docs/assets/media/previa-perspectiva.gif" alt="Simulação do jogo em perspectiva; clique para acessar o vídeo com áudio" width="360"></a>
  <br>
  <em>Prévia silenciosa. O MP4 contém áudio sintetizado pelo sequenciador. Não é filmagem da placa.</em>
</p>

---

<p align="center"><strong>SUMÁRIO</strong></p>

[**1. ANÁLISE DO SISTEMA**](analise.md)<br>
[**2. PROJETO DO SISTEMA**](projeto.md)<br>
[**3. IMPLEMENTAÇÃO (C / FREERTOS)**](implementacao.md)<br>
[**4. TESTES**](testes.md)<br>

Os guias possuem menu e navegação **Anterior · Índice · Próxima** no próprio GitHub.
A estrutura segue o [projeto de PROGOO](https://github.com/mateusalgado/IFSC_PROGOO_PROJECT),
adaptada ao sistema embarcado em C e à arquitetura FreeRTOS.

---

### Acesso rápido

- [Perguntas e roteiro para apresentar ao professor](docs/APRESENTACAO_E_PERGUNTAS.md).
- [Pacote e instruções para a outra bancada](COMECE_AQUI_BANCADA.md).

- [Comparação com o professor e guia didático de C/RTOS](docs/COMPARACAO_PROFESSOR.md).
- [Inventário de arquivos, funções e tipos](docs/comparacao/INVENTARIO.md).
- [Compilar e testar em outro computador](docs/ENSAIO_FINAL.md#teste-em-outro-computador).
- [O que falta para concluir a entrega](docs/ENTREGA.md#fechamento-da-entrega).
- [Compilar, gravar e testar a versão atual](docs/CAMPANHA.md).
- [Conexões de hardware](docs/HARDWARE.md).
- [Relatório técnico consolidado](docs/RELATORIO.md).
- [Roteiro de entrega e apresentação](docs/ENTREGA.md).
- [Configuração e regeneração CubeMX](docs/REGENERACAO.md).
- [Enunciado da disciplina](referencias/Projeto_uC_II_2026_02.pdf).
- [Materiais, créditos e identidade visual](referencias/ORIGEM.md).

### Situação da entrega

**Bancada em 01/12/2026:** backup realizado, campanha silenciosa gravada e
verificada, instrumentação de tempos adicionada e leituras reais
de pilha/heap coletadas. Após diagnóstico e restauração do jogo, a calibração
concluiu. O aluno confirmou tutorial, partida, pausa/retomada e reinício;
isso não presume conclusão dos nove mapas. O ensaio de 30 minutos foi
interrompido aos 495 segundos após três erros de leitura, com ST-LINK não
detectado; portanto, não foi concluído.
Ver [plano de fechamento](docs/PLANO_FECHAMENTO.md) e
[registro de bancada](docs/BANCADA_2026-12-01.md). Montagem do buzzer adiada pelo aluno.

**Áudio retomado em 01/12/2026:** preparado suporte opcional a buzzer passivo
por PWM no A8, com BC547 previsto para o acionamento. O componente informado
tem dois terminais e não possui modelo. Circuito e teste sonoro continuam
pendentes. Para o teste solicitado, o CubeIDE agora compila **AUDIO v0.5**
por padrão (`APP_AUDIO_ENABLED=1`). Pelo script, usar `--audio`; sem essa opção,
`build/campanha/` continua silencioso. O modelo informado posteriormente foi
**PT-3110P**, piezoelétrico de acionamento externo. Ver [preparação do buzzer](docs/AUDIO.md).
Essa decisão substitui o escopo sem áudio citado nos registros de novembro abaixo.

**Refatoração didática em 24/11/2026:** módulos de entrada, regras, tarefas,
desenho e diagnóstico estão separados; exemplos antigos ficam em `Legacy`.
Veja a [análise comparativa](docs/COMPARACAO_PROFESSOR.md) e a
[validação desta revisão](docs/VALIDACAO_REFATORACAO.md). O relato funcional
e as medições posteriores estão no registro de bancada de 01/12/2026.

**Pasta reorganizada em 24/11/2026:** o jogo agora fica diretamente em
`MIC2/projeto-jogo`, separado dos laboratórios. Execute os scripts a partir
desta pasta e importe `Game_Start2_STM32F411CE` no CubeIDE. A reorganização
preserva o firmware TUTORIAL v0.4; não representa um novo teste na placa.

O relato de conclusão dos nove mapas em novembro refere-se à versão anterior
ao tutorial. Em dezembro, tutorial, partida, pausa/retomada e reinício foram
confirmados pelo aluno. Permanecem a campanha completa da revisão atual,
o ensaio contínuo, o buzzer e as evidências acadêmicas/fotográficas descritas
no [roteiro de entrega](docs/ENTREGA.md).

---

<div align="center">

[Iniciar leitura: 1. Análise do sistema →](analise.md)

</div>

<!-- docnav:start -->
[Início](README.md) · [Código](docs/GUIA_ARQUIVOS.md) · [Montagem](docs/HARDWARE.md) · [Apresentação](docs/APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](docs/MIDIA_LINKEDIN.md)

[Índice](docs/INDEX.md) · [Índice →](docs/INDEX.md)
<!-- docnav:end -->

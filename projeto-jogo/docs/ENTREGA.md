<img src="assets/ifsc-logo.png" alt="IFSC - Câmpus Florianópolis" width="30%">

# Entrega — Labirinto de Precisão

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Índice](INDEX.md) · [Escopo →](ESCOPO.md)
<!-- docnav:end -->

Atualizado em 01/12/2026. CubeIDE configurado para **AUDIO v0.5**, ainda sem
validação sonora. O pacote mantém **TUTORIAL v0.4** silencioso separado; o script
seleciona áudio somente com `--audio`. Ambas as campanhas possuem instrumentação.

[Sumário](../README.md) · [Relatório](RELATORIO.md) ·
[Perguntas e roteiro para o professor](APRESENTACAO_E_PERGUNTAS.md).

## Material organizado

- [Análise](../analise.md), [projeto](../projeto.md),
  [implementação](../implementacao.md) e [testes](../testes.md).
- [Código STM32](../Game_Start2_STM32F411CE), [testes](../tests) e [scripts](../scripts).
- [Hardware](HARDWARE.md), [áudio](AUDIO.md) e [regeneração](REGENERACAO.md).
- [Resultados físicos](BANCADA_2026-12-01.md) e [plano de fechamento](PLANO_FECHAMENTO.md).
- [Pacote portátil e gravação na outra bancada](../COMECE_AQUI_BANCADA.md).
- [Enunciado](../referencias/Projeto_uC_II_2026_02.pdf) e [créditos](../referencias/ORIGEM.md).
- [Verificações e firmwares no GitHub Actions](https://github.com/mateusalgado/IFSC_MIC2/actions/workflows/projeto-jogo.yml).

## Evidências disponíveis

- 8348 verificações da lógica, testes de áudio, desenho, driver e sete cenários
  de integração executados no computador com sanitizadores.
- Três variantes compiladas para ARM; script de gravação testado com programador
  simulado, sem confundir esse teste com acesso real ao hardware.
- Backup de Flash, identificação SWD, gravação verificada e leituras de RAM.
- Relato do aluno em 01/12: tutorial, partida, pausa/retomada e reinício funcionaram.
- Coleta de 60 segundos concluída e tentativa de 30 minutos interrompida aos
  495 segundos, com três erros de leitura e ST-LINK não detectado.
- Relato histórico de nove mapas concluídos em novembro, anterior ao tutorial.
- Imagens geradas pelo renderizador no computador, identificadas como simulação,
  e [foto dos componentes](assets/componentes-aluno.png).

## Fechamento da entrega

- [x] Campanha, tutorial, três tarefas e filas implementados.
- [x] Código, instruções e guia de apresentação preparados.
- [x] Testes de host, builds ARM e verificações de configuração executados.
- [x] Campanha silenciosa gravada/verificada; calibração e funções básicas confirmadas.
- [x] Pilha/heap, contadores de tempo e limites das medições registrados.
- [x] Suporte opcional ao buzzer implementado e testado no computador.
- [ ] Montar BC547/buzzer e validar sons: requisito do enunciado ainda pendente.
- [ ] Completar nove mapas da revisão atual e repetir os 30 minutos sem interrupção.
- [ ] Registrar extremos/orientação do joystick e latência elétrica.
- [ ] Acrescentar fotografia da montagem/MCU e vídeo de demonstração.
- [ ] Completar identificação docente e registro de aprovação da ideia.

A decisão de novembro de excluir sons foi substituída em dezembro. Não tratar
áudio como requisito cumprido até haver montagem e som demonstrável.

## Apresentação

1. Mostrar objetivo, placa, periféricos e versão.
2. Demonstrar movimento, colisão, pausa/retomada e reinício.
3. Explicar entrada, lógica e desenho, suas prioridades e comunicação por filas.
4. Percorrer joystick → ADC/DMA → entrada → lógica → desenho → SPI.
5. Mostrar uma transição da máquina de estados e a separação dos módulos.
6. Distinguir base do professor, alterações próprias e bibliotecas reutilizadas.
7. Apresentar testes, medidas e pendências reais, incluindo áudio e ensaio longo.

O [guia de 17 perguntas](APRESENTACAO_E_PERGUNTAS.md) relaciona essas explicações
com os slides da disciplina e inclui uma demonstração de cinco minutos.

## Registro dos próximos ensaios

Usar uma nova pasta de coleta; preservar a tentativa interrompida. Registrar
data, responsável, commit/hash, montagem, duração, casos executados, métricas,
problemas e fotos/vídeo. Atualizar [bancada](BANCADA_2026-12-01.md) e
[relatório](RELATORIO.md), separando relato funcional, medidas e simulação.

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Índice](INDEX.md) · [Escopo →](ESCOPO.md)
<!-- docnav:end -->

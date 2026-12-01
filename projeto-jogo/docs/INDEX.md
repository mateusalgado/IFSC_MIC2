# Documentação do Labirinto de Precisão

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Visão geral](../README.md) · [Índice](INDEX.md) · [Análise →](../analise.md)
<!-- docnav:end -->

**STM32F411 · C · FreeRTOS · joystick · display SPI · áudio por PWM**

Este é o menu central da documentação. Todos os guias abaixo abrem no próprio
GitHub. Use **Anterior · Índice · Próxima** no início ou no fim de cada página
para seguir a leitura. Não é necessário instalar nada para consultar os textos.

[Ver o projeto](../README.md) · [Baixar firmwares no Actions](https://github.com/mateusalgado/IFSC_MIC2/actions/workflows/projeto-jogo.yml)

## Comece pelo seu objetivo

- **Vou apresentar:** [perguntas do professor](APRESENTACAO_E_PERGUNTAS.md) →
  [guia dos arquivos](GUIA_ARQUIVOS.md) → [ADC, DMA, RTOS e pausa](FLUXO_E_CONCEITOS.md).
- **Vou montar ou gravar:** [outra bancada](../COMECE_AQUI_BANCADA.md) →
  [ligações](HARDWARE.md) → [buzzer PT-3110P](AUDIO.md) → [ensaio](ENSAIO_FINAL.md).
- **Quero entender o projeto:** [análise](../analise.md) → [arquitetura](../projeto.md) →
  [implementação](../implementacao.md) → [testes](../testes.md).
- **Quero ver ou compartilhar:** [vídeo em perspectiva e texto para LinkedIn](MIDIA_LINKEDIN.md).
- **Quero avaliar as evidências:** [registro físico](BANCADA_2026-12-01.md) →
  [relatório](RELATORIO.md) → [pendências de entrega](ENTREGA.md).

## Visão do jogo

[![Prévia animada do jogo em perspectiva; simulação, sem som no GIF](assets/media/previa-perspectiva.gif)](MIDIA_LINKEDIN.md)

O GIF é uma prévia silenciosa. O [MP4 de 30 segundos](assets/media/labirinto-linkedin.mp4)
tem sons sintetizados a partir do sequenciador do projeto. A montagem ilustrada
é conceitual; não é filmagem da placa nem validação acústica do buzzer.

Também disponíveis: **[só a tela](assets/media/labirinto-so-tela.mp4)** e
**[LCD com os componentes em perspectiva](assets/media/labirinto-eletronica.mp4)**,
ambos com áudio. [Comparar versões e baixar capas](MIDIA_LINKEDIN.md).

## Guias atuais

1. [Análise e requisitos](../analise.md)
2. [Projeto do sistema](../projeto.md)
3. [Implementação](../implementacao.md)
4. [Testes e limites da validação](../testes.md)
5. [Guia dos arquivos: o que cada um faz](GUIA_ARQUIVOS.md)
6. [Fluxo dos dados e conceitos da disciplina](FLUXO_E_CONCEITOS.md)
7. [Hardware e alimentação](HARDWARE.md)
8. [Buzzer, transistor e versão AUDIO v0.5](AUDIO.md)
9. [Campanha, nove mapas e regras](CAMPANHA.md)
10. [Gravação e transporte para outra bancada](../COMECE_AQUI_BANCADA.md)
11. [Ensaio físico](ENSAIO_FINAL.md)
12. [Registro de bancada de 01/12/2026](BANCADA_2026-12-01.md)
13. [Relatório técnico](RELATORIO.md)
14. [Perguntas e roteiro de apresentação](APRESENTACAO_E_PERGUNTAS.md)
15. [Entrega e pendências](ENTREGA.md)
16. [Escopo vigente](ESCOPO.md)
17. [Plano de fechamento](PLANO_FECHAMENTO.md)
18. [Regeneração pelo CubeMX](REGENERACAO.md)
19. [Mídia para LinkedIn e reprodução do vídeo](MIDIA_LINKEDIN.md)

## Código, testes e ferramentas

- [Aplicação C e headers](../Game_Start2_STM32F411CE/Core) ·
  [projeto CubeIDE](../Game_Start2_STM32F411CE) ·
  [configuração CubeMX](../Game_Start2_STM32F411CE/Game_Start2_STM32F411CE.ioc).
- [Suítes de testes](../tests) · [scripts](../scripts) · [mapas editáveis](../assets/maps).
- [Gerador do vídeo](../scripts/media/render_video.py) ·
  [exportação dos quadros e notas pelo código C](../scripts/media/export_game.c).
- [Inventário de funções e tipos da revisão de novembro](comparacao/INVENTARIO.md)
  e [dados desse inventário](comparacao/inventario.json). É um registro histórico;
  os módulos de áudio e medição de dezembro estão no guia atual de arquivos.

## Histórico de desenvolvimento

Estes documentos preservam decisões e resultados das datas indicadas. Consulte
o escopo e o registro atuais antes de usar uma instrução antiga de gravação.

- [Leitura da base do professor](BASE_PROFESSOR.md)
- [Primeiro mapa M01 v0.1](PRIMEIRO_MAPA.md)
- [Diagnóstico opcional](TESTE_BANCADA.md)
- [Plano inicial do labirinto](PLANO_LABIRINTO.md)
- [Plano visual](PLANO_VISUAL.md)
- [Comparação e refatoração de novembro](COMPARACAO_PROFESSOR.md)
- [Validação da refatoração](VALIDACAO_REFATORACAO.md)

## Disciplina, autoria e referências

- [Enunciado original](../referencias/Projeto_uC_II_2026_02.pdf)
- [Origem dos materiais e créditos](../referencias/ORIGEM.md)
- [Aulas e laboratório usados na apresentação](APRESENTACAO_E_PERGUNTAS.md#fontes-da-disciplina-usadas-neste-roteiro)

Aluno: **Mateus Salgado Barboza Costa**, Engenharia Eletrônica, IFSC.
HAL, CMSIS, FreeRTOS e a base fornecida pelo professor mantêm seus créditos.

## Situação atual

CubeIDE configurado para AUDIO v0.5; o pacote mantém firmware silencioso e
diagnóstico separados. O aluno confirmou tutorial, partida, pausa/retomada e
reinício na placa. A montagem sonora, a campanha completa da revisão atual e
o ensaio de 30 minutos permanecem pendentes. A tentativa longa anterior foi
interrompida após perda de detecção do ST-LINK. A animação não substitui esses ensaios.

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Visão geral](../README.md) · [Índice](INDEX.md) · [Análise →](../analise.md)
<!-- docnav:end -->

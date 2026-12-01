# Origem dos materiais

<!-- docnav:start -->
[Início](../README.md) · [Código](../docs/GUIA_ARQUIVOS.md) · [Montagem](../docs/HARDWARE.md) · [Apresentação](../docs/APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](../docs/MIDIA_LINKEDIN.md)

[← Validação histórica](../docs/VALIDACAO_REFATORACAO.md) · [Índice](../docs/INDEX.md)
<!-- docnav:end -->

Fornecidos pelo usuário no workspace MIC2 em 27/10/2026:

- `Game_Start2_STM32F411CE.zip`
  SHA-256: `0130a2994b2002d8e184d69a591b900be8716b7981480139348a8c594157b3cb`.
- `Projeto_uC_II_2026_02.pdf`
  SHA-256: `897e9cbee2145e0020de77f9e9681d1fb63def59afa298387af9893afa1a39cd`.

Foram extraídos 154 arquivos de projeto, fontes, bibliotecas e configuração.
Foram omitidos diretórios Debug/Release e metadados de sistema, preservando as
fontes originais e avisos de licença. O ZIP original está em
[`referencias/Game_Start2_STM32F411CE.zip`](Game_Start2_STM32F411CE.zip), junto do
enunciado. A cópia idêntica do PDF que estava na raiz foi preservada em
`MIC2/arquivos/duplicados/` durante a organização de 24/11/2026.
Não se atribui autoria das bibliotecas ou exemplos do professor ao aluno.

A documentação e o script de compilação nesta pasta são novos. O conteúdo
do elevador anterior não integra a base deste jogo.

## Adaptação para bancada

A importação sem alterações está no commit
[`02aed85`](https://github.com/mateusalgado/IFSC_MIC2/tree/02aed85f6b7a55d8cf7fbac0616d6681c7d9a5e9/projeto-jogo/Game_Start2_STM32F411CE).
A adaptação de bancada substituiu a demonstração de soldados por um diagnóstico em uma
única tarefa FreeRTOS, com leitura ADC/DMA e botão. A pinagem SPI1 foi mantida;
o driver usa os nomes de CS/RST/DC definidos em `main.h`. O `.ioc` acompanha o
aumento da pilha da tarefa para 2048 bytes. Não foi feita regeneração pelo CubeMX.

## Implementação M01 v0.1

A partir da base e do diagnóstico, foram adicionados módulos próprios de mapa,
colisão, regras, entrada, renderização e integração RTOS, além de testes e
instruções. As fontes de terceiros permanecem atribuídas aos autores; o driver
ST7735 foi adaptado com limites, timeout e buffer fixo. A pinagem testada foi
mantida. O diagnóstico original é recuperável no commit `4382347` e há opção
de diagnóstico na versão atual. Não se atribui autoria do kernel/HAL ao aluno.

## Campanha 3 FASES v0.2 (03/11/2026)

Mapas próprios 04/Cotovelos e 07/Zig-zag adicionados ao mapa 01 preservado.
JSONs são a fonte da geometria; o gerador valida o percurso para o ponto 5×5
e produz máscaras/metadados constantes. Regras e interface foram ampliadas
para resultado, avanço e vitória final, com testes da campanha. As prévias
em `docs/assets/campanha-renderizada.png` vêm do renderizador do projeto
executado com display simulado. Não são evidência de ensaio na placa.

## Campanha 9 MAPAS v0.3 (03/11/2026)

Adicionados mapas próprios 02, 03, 05, 06, 08 e 09. As máscaras de 01, 04 e 07
foram preservadas; a campanha agora usa todos os nove em ordem. O menu ganhou
ajuda interativa; a interface usa contornos de parede, seleção destacada, relógio,
cores por dificuldade e progresso. Tudo é desenhado com as fontes/primitivas
existentes, sem imagens externas, alocação por quadro ou nova tarefa RTOS.
Testes percorrem a campanha inteira e verificam geometria, menus e restauração
parcial do desenho. O aluno posteriormente confirmou a conclusão dos nove mapas
na placa, sem problemas até o momento. Ver [documentação atual](../docs/CAMPANHA.md).

## Tutorial v0.4 e documentação (03/11/2026)

Arena e etapas interativas próprias adicionadas ao menu COMO JOGAR, usando as
fontes, primitivas, movimento e colisão existentes. Não foram incorporadas novas
imagens externas ou bibliotecas. A prévia do tutorial vem de testes do renderizador.
O `.ioc` e as regiões USER CODE foram reconciliados; a regeneração foi ensaiada
em uma cópia com CubeMX 6.18 e pacote oficial F4 v1.28.3. As bibliotecas originais
do projeto principal foram preservadas. Procedimento e compatibilidade:
[REGENERACAO.md](../docs/REGENERACAO.md).

O README inicial seguiu a organização de apresentação, conexões, imagens e estrutura do
[exemplo OLED de MIC1](https://github.com/mateusalgado/IFSC_MICROCONTROLADORESI/blob/master/apps/oled/README.md),
consultado em 03/11/2026. O texto técnico descreve esta implementação STM32;
não foram transplantados os parâmetros ou periféricos MSP430.
Foram preparados [relatório](../docs/RELATORIO.md) e [índice de entrega](../docs/ENTREGA.md).
A imagem `docs/assets/componentes-aluno.png` é a fotografia enviada pelo aluno
na conversa, copiada sem edição; não representa ensaio de firmware nem montagem final.

## Estrutura documental e logo IFSC (03/11/2026)

Após correção da referência pelo aluno, a documentação passou a seguir o
[projeto de PROGOO](https://github.com/mateusalgado/IFSC_PROGOO_PROJECT):
logo no topo, identificação acadêmica, descrição, imagem, sumário numerado e
quatro páginas com navegação Retroceder/Avançar. Os capítulos são Análise,
Projeto, Implementação e Testes, adaptados ao firmware em C/FreeRTOS.
O repositório de aulas indicado, IFSC_PROGOO, é distinto do repositório do projeto.

`docs/assets/ifsc-logo.png` foi copiado sem edição de
[img/ifsc-logo.png](https://github.com/mateusalgado/IFSC_PROGOO_PROJECT/blob/main/img/ifsc-logo.png).
A marca pertence ao IFSC; sua utilização identifica o trabalho acadêmico,
sem atribuir autoria da marca ao aluno ou indicar aprovação institucional.
Referência institucional: [Identidade Visual do IFSC](https://www.ifsc.edu.br/identidade-visual).
O nome do aluno foi conferido no README do projeto de referência. O professor de
MIC2 permanece a confirmar; o nome do docente de PROGOO não foi transplantado.

<!-- docnav:start -->
[Início](../README.md) · [Código](../docs/GUIA_ARQUIVOS.md) · [Montagem](../docs/HARDWARE.md) · [Apresentação](../docs/APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](../docs/MIDIA_LINKEDIN.md)

[← Validação histórica](../docs/VALIDACAO_REFATORACAO.md) · [Índice](../docs/INDEX.md)
<!-- docnav:end -->

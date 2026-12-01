# Animação do projeto para LinkedIn

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Regeneração](REGENERACAO.md) · [Índice](INDEX.md) · [Base do professor →](BASE_PROFESSOR.md)
<!-- docnav:end -->

Três versões de **30 segundos e 30 fps**, com áudio sincronizado: só a tela,
eletrônica em perspectiva e apresentação vertical. Preparadas para anexar
manualmente a uma postagem; nenhuma publicação no LinkedIn foi realizada.

[![Capa do vídeo do Labirinto de Precisão](assets/media/capa-linkedin.jpg)](assets/media/labirinto-linkedin.mp4)

## Arquivos prontos

### Novas versões: somente tela e eletrônica em perspectiva

- **[Somente a tela do jogo, com áudio](assets/media/labirinto-so-tela.mp4)**:
  30 segundos, 1280×1024, 30 fps. Sem título, moldura ou textos externos;
  pixels do renderizador ampliados mantendo a proporção 160×128.
- **[LCD e componentes em perspectiva, com áudio](assets/media/labirinto-eletronica.mp4)**:
  30 segundos, 1920×1080, 30 fps. TFT vermelho, placa STM32, joystick e
  protoboard com buzzer/BC547 ilustrados; câmera suave, joystick animado pela
  entrada simulada e ondas junto ao buzzer quando o sequenciador produz som.
- [Capa da eletrônica](assets/media/capa-eletronica.jpg) ·
  [Capa só da tela](assets/media/capa-so-tela.png) ·
  [Manifesto das variantes](assets/media/manifest-variantes.json).

[![Montagem ilustrativa em perspectiva](assets/media/capa-eletronica.jpg)](assets/media/labirinto-eletronica.mp4)

O vídeo da eletrônica usa a foto dos componentes como referência de aparência,
sem reproduzir sua disposição física final. Fios, escala e protoboard são
ilustrativos, não um esquema para montagem. A ligação real deve seguir
[HARDWARE.md](HARDWARE.md) e [AUDIO.md](AUDIO.md). A versão só da tela remove os
avisos visuais para manter apenas o jogo; ao publicá-la, manter na legenda a
informação de que é execução do código no computador com áudio sintetizado.

### Versão vertical para apresentação

- **[Baixar MP4 com áudio](assets/media/labirinto-linkedin.mp4)** — abra o arquivo
  no GitHub e use o botão de download/arquivo bruto para salvar e enviar ao LinkedIn.
- [Capa em JPEG](assets/media/capa-linkedin.jpg).
- [Prévia GIF sem áudio](assets/media/previa-perspectiva.gif).
- [Ficha de geração e hashes dos arquivos](assets/media/manifest.json).

GitHub Markdown permite navegar entre os guias e mostrar imagens/GIFs. O MP4
é disponibilizado como arquivo; a prévia animada no README é o GIF silencioso.

## O que o vídeo representa

O exportador compila **maze_game.c, maze_map.c, maze_mapdata.c, game_renderer.c,
game_audio.c e fonts.c** no computador. Entradas de joystick são programadas
para exercitar menu, colisão, pausa, retomada e conclusão do primeiro mapa.
As regras e os pixels vêm do código real. A tela é composta em um painel
ilustrado com projeção em perspectiva e movimento suave de câmera.

O som é sintetizado com as frequências e durações produzidas pelo sequenciador,
com aproximação filtrada de onda quadrada e pequenas rampas nas bordas.
Não é gravação do buzzer. O painel é conceitual, não uma reprodução fotográfica
da montagem. O vídeo traz essa identificação visível durante toda a duração.

Não há emulação da HAL, DMA, periféricos ou escalonador FreeRTOS. A sequência
não representa conclusão dos nove mapas nem um ensaio prolongado da placa.
Montagem e validação sonora continuam sujeitas aos [testes de bancada](ENTREGA.md).

## Texto sugerido para a postagem

Desenvolver um jogo em um microcontrolador foi uma forma de colocar vários
conceitos de sistemas embarcados para trabalhar juntos.

No projeto de Microcontroladores II do IFSC, desenvolvi o Labirinto de Precisão:
um jogo em C para STM32F411, com FreeRTOS, joystick e display TFT SPI.

A aplicação separa entrada, regras e desenho em três tarefas. O ADC utiliza
DMA para adquirir os eixos do joystick; filas transportam dados e eventos;
uma máquina de estados organiza menu, partida, pausa e resultados. São nove
mapas em três dificuldades, com vidas, tempo, pontuação e tutorial interativo.

Também preparei efeitos sonoros por PWM para um buzzer passivo. No vídeo, as
telas são geradas pelo código do jogo e o som é sintetizado pelo sequenciador.
A apresentação em perspectiva é uma simulação, não uma filmagem da placa;
a montagem e validação sonora ainda estão em andamento.

O projeto parte da base fornecida na disciplina, utilizando HAL, CMSIS e
FreeRTOS. Código, decisões de implementação, testes e documentação estão no GitHub:

https://github.com/mateusalgado/IFSC_MIC2/tree/main/projeto-jogo

#SistemasEmbarcados #STM32 #FreeRTOS #LinguagemC #EngenhariaEletronica #IFSC

## Reproduzir ou editar a animação

Ambiente: Linux/WSL, GCC, FFmpeg, Python 3, Pillow e NumPy. A renderização é
separada da compilação do microcontrolador. Na pasta `projeto-jogo`:

```sh
python3 scripts/media/render_video.py
```

O script compila o exportador C, executa a sequência, gera quadros RGB e
frequências, sintetiza WAV e codifica MP4 H.264/AAC com início rápido.
Também produz capa e GIF. Arquivos intermediários ficam em `build/media/`.

Para inspecionar uma composição antes de renderizar tudo:

```sh
python3 scripts/media/render_video.py --preview 12
```

Os arquivos finais ficam em `docs/assets/media/`. `trace.csv`, `tones.csv` e
`media-manifest.json` em `build/media/` permitem conferir estados e áudio.
O exportador exige 900 quadros e verifica colisão, pausa, resultado e avanço
de mapa antes de encerrar. Isso valida o roteiro simulado, não o hardware.

Depois de gerar esses intermediários, criar as duas novas variantes:

```sh
python3 scripts/media/render_electronics.py
```

Para revisar um quadro da montagem ilustrativa antes de renderizar:

```sh
python3 scripts/media/render_electronics.py --preview 12
```

## Como publicar

1. Baixar o MP4 e assistir com o som ligado.
2. Anexar o vídeo a uma nova postagem no LinkedIn.
3. Usar a capa se a interface oferecer seleção de miniatura.
4. Adaptar o texto à sua experiência e manter a identificação de simulação.
5. Se a montagem sonora for validada depois, acrescentar um vídeo real e atualizar o relato.

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Regeneração](REGENERACAO.md) · [Índice](INDEX.md) · [Base do professor →](BASE_PROFESSOR.md)
<!-- docnav:end -->

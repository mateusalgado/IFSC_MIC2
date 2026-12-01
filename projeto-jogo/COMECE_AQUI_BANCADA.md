# Levar o Labirinto de Precisão para outra bancada

<!-- docnav:start -->
[Início](README.md) · [Código](docs/GUIA_ARQUIVOS.md) · [Montagem](docs/HARDWARE.md) · [Apresentação](docs/APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](docs/MIDIA_LINKEDIN.md)

[← Campanha](docs/CAMPANHA.md) · [Índice](docs/INDEX.md) · [Ensaio →](docs/ENSAIO_FINAL.md)
<!-- docnav:end -->

Este pacote contém os arquivos atuais do projeto, identificados pelo commit e pelo estado Git registrados no pacote, os três firmwares compilados, testes, documentação,
registros reais da bancada de 01/12/2026. O ZIP gerado neste PC inclui também
o backup da placa; pacotes do GitHub Actions não possuem esse backup local.

**Comece com o jogo silencioso.** O áudio está preparado, mas a montagem do buzzer
passivo PT-3110P e seu circuito com BC547 ainda precisam de validação física.

## O que levar

- A pasta inteira extraída do ZIP, não apenas o projeto do CubeIDE.
- STM32F411, display, joystick, ST-LINK, cabos e a montagem existente.
- Para a etapa posterior do som: buzzer, BC547, protoboard e os componentes
  descritos em [AUDIO.md](docs/AUDIO.md). Confirmar tipo/tensão do buzzer e
  pinagem do transistor antes de fechar a ligação.

No outro PC, instalar STM32CubeProgrammer ou STM32CubeIDE e o driver do ST-LINK.
Para gravar os binários prontos, não é necessário Python, Git ou recompilar.
Não usar o ZIP original do professor para gravar o jogo atual.

## Gravar no Windows

Abrir PowerShell na pasta extraída `MIC2-bancada`. Os comandos abaixo usam
`-ExecutionPolicy Bypass` apenas no processo iniciado, sem mudar a política
permanente do Windows.

Conferir os nove arquivos de firmware, sem acessar a placa:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\bancada.ps1 -ConferirArquivos
```

Detectar a placa sem gravar:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\bancada.ps1
```

Gravar o jogo silencioso e deixar o joystick solto durante a calibração:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\bancada.ps1 -Gravar -Variante campanha
```

Se o joystick ficar em CALIBRANDO, gravar a tela que mostra X/Y e botão:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\bancada.ps1 -Gravar -Variante diagnostico
```

O script confere hashes e alvo STM32F411/512 KB, salva os 512 KB da Flash em
`build/sessoes/`, grava, verifica e reinicia. Não altera option bytes.
Se qualquer verificação falhar, interrompe o procedimento. O modo padrão usa
SWD a 100 kHz. Não executar outros programadores/debuggers simultaneamente.
Se a instalação estiver fora dos caminhos usuais, passar
`-Programador "C:\caminho\STM32_Programmer_CLI.exe"`.
Com mais de um ST-LINK, informar `-Serial <numero>`.

Alternativa pela interface STM32CubeProgrammer: conectar via ST-LINK/SWD,
selecionar o HEX adequado, habilitar verificação após programação e reiniciar.
Os arquivos HEX já contêm seus endereços; não escolher outro endereço de carga.

## Firmware de cada etapa

- Jogo silencioso: `build/campanha/labirinto-campanha.hex` — TUTORIAL v0.4,
  com instrumentação de desempenho, áudio desabilitado.
- Joystick/tela: `build/diagnostico/diagnostico-spi1.hex` — MIC2 TESTE SPI1,
  exibe ADC X/A1, Y/A0 e estado do botão, sem buzzer.
- Jogo com som: `build/campanha-audio/labirinto-campanha.hex` — AUDIO v0.5.
  **Usar somente depois de conferir o circuito.** Para gravar:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\bancada.ps1 -Gravar -Variante audio
```

Cada pasta contém ELF com símbolos de debug e BIN correspondente. Os hashes
estão em `build/firmware-manifest.json`. O projeto para importar no CubeIDE é
`Game_Start2_STM32F411CE`, sem copiar para outro workspace se quiser editar a
mesma pasta. O CubeIDE agora usa `APP_AUDIO_ENABLED=1` em
`Core/Inc/game_config.h`: Clean/Build gera **AUDIO v0.5**. Para compilar sem som
pelo IDE, definir zero. O script seleciona explicitamente cada variante; sem
`--audio`, continua produzindo a campanha silenciosa.

## Pinagem e pendências físicas

- ST-LINK: SWDIO → PA13, SWCLK → PA14 e GND comum; conferir alimentação/Vref
  de acordo com o programador disponível.
- Joystick: VRY → PA0, VRX → PA1, SW → PC15, GND → GND, alimentação → 3V3,
  inclusive quando o módulo rotula seu terminal como “+5V”.
- Display e demais detalhes: [HARDWARE.md](docs/HARDWARE.md).
- Buzzer: A8 é o sinal PWM para o circuito de acionamento, não a alimentação
  direta do componente desconhecido. Montar com a alimentação desligada.

No diagnóstico, cada eixo deve responder ao seu movimento e o botão deve
alternar entre SOLTO/PRESSIONADO. No jogo, centralização estável precede o menu.
Valores perto de 4095 enquanto a alavanca está solta precisam de conferência
física; não aumentar os limites de calibração para aceitar uma ligação errada.

## Encerrar a entrega

1. Resolver e registrar a centralização/orientação e os extremos X/Y.
2. Completar COMO JOGAR, incluindo colisão, desvio, pausa e retomada.
3. Testar nove mapas, vidas, pontuação, timeout, vitória, derrota e reinício.
4. Fazer os 30 minutos sem reset ou breakpoints e coletar margens de pilha/heap.
5. Montar o buzzer, testar efeitos e repetir a campanha com áudio habilitado.
6. Acrescentar foto/vídeo, dados do professor e aprovação da ideia ao relatório.

O [registro da bancada](docs/BANCADA_2026-12-01.md) distingue testes concluídos,
relatos e pendências. A compilação bem-sucedida não comprova som nem montagem.

Para coletar dados com Python 3.9+ e GNU Arm, usar `scripts/bench_monitor.py
--help`. Informar ELF/BIN/HEX da variante realmente gravada, os caminhos do
programador/toolchain e um diretório de saída novo. `--duration 1800` define
30 minutos. Não fazer esse ensaio com a placa parada na calibração; não
classificar uma coleta nessa tela como campanha validada.

## Recuperação e rastreabilidade

O backup original anterior às gravações fica em
`build/bancada/2026-12-01-01/firmware-anterior.bin` no pacote gerado neste PC.
Ele não está no repositório nem nos pacotes do CI. Ele corresponde à mesma
placa desta sessão. Para restaurá-lo manualmente no STM32CubeProgrammer, usar
endereço **0x08000000**, verificação e reinicialização; os option bytes não
fazem parte desse arquivo e não devem ser modificados.

`MANIFESTO_PACOTE.json` contém hashes dos arquivos empacotados; `STATUS_GIT.txt`
registra o estado local da origem. O ZIP não é uma publicação nem um commit.
Guardar uma cópia fora do computador antes de levar a montagem.

<!-- docnav:start -->
[Início](README.md) · [Código](docs/GUIA_ARQUIVOS.md) · [Montagem](docs/HARDWARE.md) · [Apresentação](docs/APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](docs/MIDIA_LINKEDIN.md)

[← Campanha](docs/CAMPANHA.md) · [Índice](docs/INDEX.md) · [Ensaio →](docs/ENSAIO_FINAL.md)
<!-- docnav:end -->

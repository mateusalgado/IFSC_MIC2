# Plano de fechamento e bancada — 01/12/2026

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Escopo](ESCOPO.md) · [Índice](INDEX.md) · [Regeneração →](REGENERACAO.md)
<!-- docnav:end -->

Escopo desta sessão: concluir o que pode ser verificado com STM32F411, ST-LINK,
display e joystick. O aluno confirmou esses periféricos conectados e decidiu
montar o buzzer depois. Manter `APP_AUDIO_ENABLED=0` durante esta bancada.

## Etapas e critérios

1. **Preservar e identificar:** salvar os 512 KB de Flash antes da gravação;
   registrar MCU, programador, firmware, commit e alterações locais.
2. **Gravar e iniciar:** usar o firmware silencioso recém-validado, verificar
   o conteúdo gravado e reiniciar com joystick centralizado.
3. **Depurar:** conferir inicialização, tarefas, ADC, estado de falha, display,
   margens de pilha/heap e atrasos. Corrigir qualquer falha reproduzida.
4. **Validar interação real:** aluno exercita tutorial, direções, botão, pausa,
   colisão, timeout, nove mapas, vitória/derrota e reinício. Separar observações
   do aluno das leituras feitas pelo programador.
5. **Ensaio contínuo:** 30 minutos sem breakpoints ou reset; registrar começo,
   fim e amostras de saúde. Esse ensaio não comprova sozinho a jogabilidade
   nem a duração/latência de cada tarefa.
6. **Fechar evidências:** atualizar registro de bancada e relatório com os
   resultados reais. Fotos/vídeo e informações acadêmicas dependem do aluno.
7. **Depois, áudio:** conferir circuito BC547/buzzer, gravar variante AUDIO v0.5
   e repetir testes com som. A versão com áudio compilada não está validada
   eletricamente e não será gravada nesta etapa.

## Situação inicial

- Testes de host com sanitizadores, mapas, contrato de configuração e três
  variantes ARM aprovados nesta conversa antes da conexão física.
- ST-LINK reconheceu STM32F411xC/E, ID 0x431, revisão A, Flash de 512 KB.
- A leitura de tensão de 3,25 V é a indicação do programador, não uma medição
  independente de estabilidade da alimentação.
- Tutorial e funções básicas foram confirmados pelo aluno na continuação da sessão.
- Buzzer desconectado, por confirmação do aluno; montagem adiada.

Logs e cópias locais ficam em `build/bancada/2026-12-01-01/`, ignorados pelo Git.
Resultados consolidados serão registrados em `BANCADA_2026-12-01.md`.

## Andamento registrado

- [x] Backup, identificação, gravação e verificação da campanha silenciosa.
- [x] Instrumentação de duração, compilação e leitura real de pilha/heap/ADC.
- [x] Logs e cópia dos fontes/binários utilizados preservados.
- [x] Observar calibração concluída e resposta dos controles após diagnóstico.
- [x] Registrar relato do aluno: tutorial, partida, pausa/retomada e reinício funcionaram.
- [ ] Concluir os nove mapas desta revisão e repetir os 30 minutos com interação.
  Tentativa de 01/12 encerrada incompleta aos 495 s: ST-LINK não detectado.
- [ ] Fotos/vídeo e informações acadêmicas.
- [ ] Montagem e validação do buzzer, adiadas pelo aluno.

Resultados e limites da coleta: [BANCADA_2026-12-01.md](BANCADA_2026-12-01.md).

<!-- docnav:start -->
[Início](../README.md) · [Código](GUIA_ARQUIVOS.md) · [Montagem](HARDWARE.md) · [Apresentação](APRESENTACAO_E_PERGUNTAS.md) · [Vídeo](MIDIA_LINKEDIN.md)

[← Escopo](ESCOPO.md) · [Índice](INDEX.md) · [Regeneração →](REGENERACAO.md)
<!-- docnav:end -->

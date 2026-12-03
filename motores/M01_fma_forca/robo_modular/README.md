# Robô modular FORCA (V21) — candidato, não validado

| Campo | Valor |
|---|---|
| Motor | M01 (F = m·a): regra de **sequência de candles fortes** |
| Ativo / tempo gráfico | WIN, 15 min. O perfil WDO existe como modelo e nunca foi testado |
| Status | **CANDIDATO.** Nada aprovado para dinheiro real. O NTSL não foi compilado no Profit e não passou por replay (G6a), simulador (G6b) nem conta real (G7) |
| Decisão vigente do repositório | a de [`docs/05_TRILHA_ROBO.md`](../../docs/05_TRILHA_ROBO.md). Esta regra ainda não tem hipótese, delta nem linha em `docs/registro/analises.csv` |

Um robô NTSL com todas as etapas (calendário, risco, entrada, saída, diagnóstico) e um laboratório em Python que decide, por portões G0 a G7, se a regra merece dinheiro. Trocar de ativo é trocar o perfil (`perfil_*.json`), não o código.

## Arquivos

| Arquivo | O que é |
|---|---|
| `FORCA_ROBO_MODULAR.md` | manual: construção, portões G0–G7, risco, operação e como trocar de ativo (cap. 0–14, apêndices A–E) |
| `forca_lab.py` | laboratório de pesquisa, só biblioteca padrão (testado na Python 3.13; o repo pede ≥ 3.10). Comandos no Apêndice A do manual |
| `FORCA_WIN_V21.ntsl` | robô NTSL com 33 inputs, fim de linha CRLF como o `FORCA_WIN_V17` |
| `perfil_WIN.json`, `perfil_WDO.json` | perfis de ativo exportados do laboratório (`exportar-perfil`) |

## Como rodar (da raiz do repositório)

```bash
L=motores/M01_fma_forca/robo_modular/forca_lab.py
D=dados/candles
CSV="$D/2020-2021/WINFUT_F_0_15min.csv $D/2022-2023/WINFUT_F_0_15min.csv $D/2024-2025/WINFUT_F_0_15min.csv"

python $L autoteste                                      # confere o próprio laboratório (~25 s)
python $L diag --perfil WIN --dados $CSV                 # G0: saúde dos dados
python $L tudo --perfil WIN --dados $CSV --saida relatorio.md   # G0 a G5 com veredito
```

Só séries padrão: nunca `*_alt` (`dados/README.md`). O `relatorio.md` sai do laboratório e não se edita à mão.

## Estado em 02/12/2026

| Item | Situação |
|---|---|
| Laboratório | `autoteste`: 33 verificações, 0 falhas |
| Leitura dos dados do repo | `diag` nos três `WINFUT_F_0_15min.csv` leu 47.787 candles, de 2020-11-03 a 2025-12-30: 1.286 pregões, 5,16 anos, mediana de 38 candles por dia. O total coincide com o tamanho da amostra citado nos relatórios do candidato |
| G0 a G5 com esses dados | rodados em 03/12/2026: **INCONCLUSIVO** (G1 e G2 falharam; 2026 não confirmou). Detalhe e auditoria por parte do robô em [`RAID_LOG.md`](RAID_LOG.md) |
| G6a, G6b, G7 | não iniciados |

Os números do candidato (101 trades, acerto 57,4%, PF 1,69, +7.378 pts) vêm de relatórios anteriores, sem custos, antes da correção FIX1 e sem ajuste por seleção. Com K = 81 variantes olhadas, o p ajustado é ≈ 0,28 (comando `matematica --K 81`).

## Errata do manual, medida nos dados do repo

O manual conta 5,3 anos de dados (19,1 trades por ano). O `diag` mede **5,16 anos**, o que dá ≈ 19,6 trades por ano e R$ 286 por ano antes de custo (no manual, R$ 278). As tabelas que dependem do número de trades por ano (caps. 8, 9, 11 e 12) mudam um pouco; para refazer: `matematica --p 0.574 --n 101 --pf 1.69 --pnl 7378 --anos 5.16 --K 81`. O cenário de 15 a 17 trades por ano (Apêndice D.2) não se aplica: os dados terminam em 2025-12-30. O texto do manual ficou como foi entregue.

## O que ainda não está alinhado com as convenções do repo

- O laboratório lê o CSV do Profit sozinho e não passa por `src/tradetech/dados.py` (`docs/01_CONVENCOES.md` §3). Só biblioteca padrão foi de propósito; ligar ao leitor canônico é uma pendência.
- O manual cita documentos do projeto de origem que **não estão neste repositório** (`FORCA_WIN_ESTATISTICA.md`, `NORTH_STAR.md`, `HIPOTESE.md`; Apêndice D.1). Os números do candidato não dá para refazer só com o que está aqui.
- O nome `FORCA_WIN_V21.ntsl` segue o de `robos/` (V10–V17), não o padrão `Nome_v<N>_<AAAAMMDD>.ntsl` do M02.

# RAID LOG — Robô modular FORCA_WIN_V21

> **RAID** = Risks · Assumptions · Issues · Decisions, mais o **controle por parte do robô** e o **registro de testes**.
> Regra de uso: toda mudança de lógica ou parâmetro ganha uma linha nova (nunca se apaga linha antiga); todo teste ganha uma linha com o comando que o refaz; todo número vem de um relatório gerado, guardado em `analises/`.
> O RAID log da família V16 continua em [`../robos/RAID_LOG.md`](../robos/RAID_LOG.md).

## 1. Situação em 03/12/2026

| Pergunta | Resposta |
|---|---|
| O robô pode operar dinheiro real? | **Não.** Veredito do laboratório nos dados reais: **INCONCLUSIVO** |
| O que passou | G0 dados, G3 nulo ajustado (p = 0,0225 com K = 81), G4 walk-forward (PF 1,22 fora da amostra), G5 risco |
| O que falhou | G1 fatos (nenhum horizonte com intervalo de confiança acima de zero) e G2 (94 trades, o mínimo é 100) |
| Confirmação fora da amostra | **Não confirmou.** 2026: 8 trades, 3 alvos e 5 stops, −510 pts com custo. Amostra pequena: não confirma nem refuta |
| Outro ativo (WDO) | A direção não se repete (após 4 fortes, o candle seguinte segue em 43,8% das vezes, n = 105). O payoff do WDO não foi medido: perfil sem calibrar (I03) |
| O gatilho vale mais que entrada ao acaso? | **Sim, nesta amostra** (T07): entrada sorteada com a mesma saída perde 27 pts por trade; o candidato ganha 63,8 (percentil 99,4). Sem correção pelas variantes olhadas |
| Com 2026 junto (T12) | 102 trades, PF 1,44, 53,8 pts por trade, mas edge_p −0,63 pp: G2 continua falhando |
| Outros tempos gráficos (T13) | **Não replicou.** Mesma regra em 5, 10 e 20 min perde com custo (PF 0,98, 0,95 e 0,76); 30 e 60 min quase não dão sinal |
| Leitura | três tentativas de replicação (2026, WDO, outros tempos gráficos) e nenhuma confirmou. O resultado do 15 min é mais provável seleção que vantagem |
| Próximo passo | decidir (D06): a regra de 4 fortes fica só como estudo; um robô operável precisa de outra hipótese de lado |

Configuração congelada: a do `FORCA_WIN_V21.ntsl` como está (D01). Nenhum parâmetro foi ajustado depois de ver os dados.

## 2. Controle por parte do robô

Uma linha por parte. "Teste" aponta para a seção 3. Simulador e real ficam em branco até acontecerem.

| ID | Parte | Configuração | Por que é assim | Como se testa | Teste e resultado | Simulador (G6) | Real (G7) |
|---|---|---|---|---|---|---|---|
| P01 | Perfil do ativo | WIN, tick 5, ponto R$ 0,20, 15 min | trocar de ativo sem mexer no código | `diag`: unidade, preço e range coerentes | T01 PASSOU (range mediano 346 pts, sem alerta de unidade) | — | — |
| P02 | Calendário | bloqueia feriado BR, dia parcial, vencimento; feriado US desligado | dias atípicos distorcem volume e range | `autoteste` (tabela de 2026) e conferência com a B3 | T02 PASSOU no autoteste; **B3 não conferida**; cobre só até 2027 (I05) | — | — |
| P03 | Motor F | F = massa × aceleração × 100; forte ≥ 70; média de volume 20 | mede convicção do candle (corpo eficiente com esforço acima do normal) | Fato A com 1 candle forte | T03: 1 forte sozinho **não tem lado** (−0,9 pts, segue 49,9%, n = 5.234). Serve só dentro da sequência | — | — |
| P04 | Gatilho | 4 candles fortes seguidos no mesmo lado; entra a favor | única forma em que o motor mostrou lado nos relatórios anteriores | Fato A por tamanho de sequência; nulo G3 | T03: 4 fortes +54,9 pts, segue 66,0%, t = 1,53 (n = 97); 5 ou mais: −88,2 pts, segue 37,5% (n = 24). **Não significativo.** T05 PASSOU (p ajustado 0,0225). T07 PASSOU (acima de 99% das entradas ao acaso) | — | — |
| P05 | Janela | sinal das 9h às 12h (hora de abertura do candle); sem entrada no último candle | manhã concentra os sinais; tarde já reprovada | Fato B por hora | T03: 10h +32,9 (t 1,35), 11h +28,3 (t 1,08), 9h −3,8; tarde negativa com n ≤ 14. Coerente, **sem significância** | — | — |
| P06 | Stop | 300 pts fixo, ordem OCO, folga de 20 pts no limite | abaixo do range mediano (346), limita a perda a R$ 60 por contrato | grade de SL com custo | T04, com RR 1,2: SL 255 dá PF 1,23; SL 300, 1,55; SL 345, 1,44 a 1,50; SL 405, 1,11 a 1,15 | — | — |
| P07 | Alvo | 360 pts (RR 1,2) | risco/retorno acima de 1 sem exigir alvo raro | grade de RR com custo | T04: RR 1,0 e 1,2 empatam (PF 1,60 e 1,55); RR 0,5 dá 72% de acerto e PF 1,29; RR 2,0 dá PF 1,09 | — | — |
| P08 | Saída por tempo | 6 candles | não carregar posição depois que o impulso acaba | curva de vida do edge | T03 **FALHOU**: a média após o gatilho é +21,8 em 1 candle e −66,0 em 6; nenhum intervalo acima de zero. Na prática quase não atua (2 saídas por tempo em 94) | — | — |
| P09 | Break-even | desligado | sem teste em dados reais | grade com `--bes` | não testado | — | — |
| P10 | Tamanho | 1 contrato; risco 0,6% de R$ 10 mil | sem G7 não se escala | G5 Monte Carlo | T06 PASSOU: prejuízo no ano em 19–20% dos casos; drawdown p95 R$ 381 | — | — |
| P11 | Limites | perda no dia R$ 150; 8 perdas seguidas; drawdown R$ 750 | parar o robô antes de o erro virar prejuízo grande | `matematica` §7 e G5 | T06: drawdown p99 R$ 504, abaixo do limite de R$ 750 | — | — |
| P12 | Ordens | entrada a mercado no fechamento; saídas OCO; `ConfirmoValidacaoLab = false` trava ordens | execução igual ao backtest; trava enquanto não houver validação | compilar; `ModoDiagnostico`; G6a (`espelho` × Profit) | **não testado: não compilado** (I01) | — | — |
| P13 | Custos | cenário `base`: 15 pts em alvo, 20 em stop | sem custo o resultado engana | G7: medir slippage real | **nunca medido** (I04). T04 usa o cenário `base` | — | — |

## 3. Registro de testes

Comandos a partir da raiz do repo, com `L=motores/M01_fma_forca/robo_modular/forca_lab.py` e `CSV` = os três `WINFUT_F_0_15min.csv` de `dados/candles/2020-2021`, `2022-2023` e `2024-2025`.

| ID | Data | O que se testou | Por quê | Comando | Critério (fixado antes) | Resultado | Veredito | Consequência |
|---|---|---|---|---|---|---|---|---|
| T01 | 2026-12-03 | G0: saúde dos dados | sem dado bom nada vale | `python $L tudo --perfil WIN --dados $CSV` | sem buraco grave nem erro de unidade | 47.787 candles, 2020-11-03 a 2025-12-30, 5,16 anos, 1.286 pregões, 38 candles por dia; 6 dias incompletos; 0 duplicatas | PASSOU | segue |
| T02 | 2026-12-02 | laboratório confere a si mesmo | um simulador errado aprova qualquer coisa | `python $L autoteste` | 0 falhas; falso positivo do nulo perto de 10% | 33 verificações, 0 falhas; falso positivo 11,7%; detecção 85% (dados sintéticos) | PASSOU | laboratório utilizável |
| T03 | 2026-12-03 | G1: fatos A, B, C e curva de vida | o lado existe antes de qualquer stop e alvo? | mesmo do T01 | algum horizonte ≤ 6 candles com IC95 inferior > 0 e média > 15 pts | melhor horizonte: 1 candle, +21,8 pts, IC −40,1 a +83,7; MFE/MAE 1,07 (3 candles), 0,98 (6), 0,92 (10) | **FALHOU** | o ganho não vem de deriva fechamento a fechamento; abrir T07 |
| T04 | 2026-12-03 | G2: candidato com custo `base` | o resultado sobrevive ao custo? | mesmo do T01 | PF ≥ 1,20; edge_p > 0; n ≥ 100; ≥ 80% dos anos positivos; DD < R$ 3.000 | PF 1,55; edge_p +0,76 pp; **n = 94**; 6/6 anos; DD R$ 258; 63,8 pts por trade; 18,2 trades por ano; saídas: 45 alvos, 32 stops, 15 fim de janela, 2 tempo | **FALHOU** (só no n) | faltam 6 trades; não se muda a regra para completar |
| T05 | 2026-12-03 | G3: lado embaralhado, corrigido por 81 variantes | o lado escolhido vale mais que moeda? | mesmo do T01 | p ajustado ≤ 0,10 | p bruto 0,0040; p ajustado 0,0225 | PASSOU | o melhor da grade (SL 300, RR 1,0) **não** substitui o candidato |
| T06 | 2026-12-03 | G4 walk-forward e G5 risco | funciona escolhendo só com o passado? o risco cabe na conta? | mesmo do T01 | fora da amostra: expectativa > 0, PF ≥ 1; P(DD ≥ 20%) ≤ 5% | fora da amostra 2023–2025: 62 trades, PF 1,22, 27,7 pts por trade, 3/3 anos; P(DD ≥ 10%) = 0% | PASSOU | expectativa fora da amostra é menos da metade da de dentro (27,7 contra 63,8) |
| T08 | 2026-12-03 | replicação em 2026 (WINM26 + WINQ26), mesma regra | período que não escolheu a regra | `python $L tudo --perfil WIN --dados dados/candles/2026-1S_M26/WINM26_F_0_15min.csv dados/candles/2026-2S_Q26/WINQ26_F_0_15min.csv` | resultado positivo com custo | 146 pregões, **8 trades**, 3 alvos e 5 stops, −510 pts, PF 0,68; G0 falhou (30 ou mais dias incompletos) | **NÃO CONFIRMOU** | com acerto real de 58,5%, 3 ou menos acertos em 8 acontecem 20% das vezes: não refuta. Repetir com export completo de 2026 |
| T09 | 2026-12-03 | replicação do lado no WDO (Fato A) | outro ativo, sem ajuste | `python $L tudo --perfil WDO --dados` (três `WDOFUT_F_0_15min.csv`) | mesmo sinal do WIN | após 4 fortes: segue 43,8% (n = 105); 4 ou mais: 50,0% (n = 154) | **NÃO REPLICOU** | payoff do WDO inválido nesta rodada (I03); não usar |
| T07 | 2026-12-03 | nulo de **entrada aleatória** com a mesma saída: N1 = candle e lado sorteados; N2 = candle sorteado, lado do corpo do candle. Mesmo ano e mesma hora dos trades reais, 2.000 repetições | T03 falhou e T04 deu lucro: o resultado podia vir da saída, não do gatilho (`docs/01_CONVENCOES.md` §4) | `python motores/M01_fma_forca/robo_modular/codigo/t07_nulo_entrada.py` | média do candidato acima do p95 de N1 e de N2 em 2020–2025 | candidato 63,8 pts por trade (acerto 58,5%); N1: média −27,1, p95 +32,2, acerto 43,3%; N2: média −25,4, p95 +33,1; percentil 99,4 e 99,2 (p 0,0065 e 0,0085). Com 2026: 53,8 contra p95 de +29,0 e +28,6 | **PASSOU** | o gatilho acrescenta sobre o acaso nesta amostra. O p **não** está corrigido pelas 81 variantes olhadas; não substitui confirmação em dado novo |
| T12 | 2026-12-03 | G0–G5 com 2020–2025 e 2026 juntos | completar os 100 trades do G2 com dado novo, sem mudar a regra | `tudo` com os cinco CSVs | os do T04 | 102 trades; PF 1,44; **edge_p −0,63 pp**; 6/7 anos; 53,8 pts por trade; 17,7 trades por ano; G3 p ajustado 0,0315; fora da amostra PF 1,14 | **INCONCLUSIVO** (G1 e G2 falham) | o n passou e o edge_p caiu abaixo de zero: falta evidência, não parâmetro |
| T13 | 2026-12-03 | mesma regra em 5, 10, 20, 30 e 60 min e em 2014–2019, sem reajuste (stop = 300/346 × range mediano; alvo = 1,2 × stop), com nulo de entrada sorteada | 18 trades por ano não provam nem pagam; e regra que só existe num tempo gráfico é suspeita de seleção | `python motores/M01_fma_forca/robo_modular/codigo/t13_tempos_graficos.py` | por linha: n ≥ 30, média com custo > 0 e acima do p95 do nulo | 5 min (72 trades): −1,5 pts por trade, PF 0,98; 10 min (100): −5,8, PF 0,95; 20 min (77): −48,1, PF 0,76; 30 min: 11 trades; 60 min: nenhum sinal; 2014–2019: 1 trade em 30 min, 10 em 20 min (2018–2019) | **NÃO REPLICOU** | só o 15 min dá lucro, e os vizinhos (10 e 20 min, mesmo período) perdem: reforça R01. Regra não promovida (D06) |
| T10 | — | compilar o NTSL e 1 pregão com `ModoDiagnostico` | o código nunca rodou no Profit | Profit | compila; formato de `Time()` e reprocessamento respondidos | — | **PENDENTE** | bloqueia G6a |
| T11 | — | G6a: backtest do Profit × `espelho` no mesmo período | o robô faz o que o laboratório mediu? | `python $L espelho --perfil WIN --dados $CSV --custo ideal --csv esperados.csv` | 0 diferenças de sinal, lado e candle de saída | — | **PENDENTE** | — |

Relatórios gerados (não editar à mão): [`analises/relatorio_WIN_2020-2025.md`](analises/relatorio_WIN_2020-2025.md) (T01, T03–T06), [`analises/relatorio_WIN_2026.md`](analises/relatorio_WIN_2026.md) (T08), [`analises/relatorio_WIN_2020-2026.md`](analises/relatorio_WIN_2020-2026.md) (T12) [`analises/T07_nulo_entrada.md`](analises/T07_nulo_entrada.md) (T07) e [`analises/T13_tempos_graficos.md`](analises/T13_tempos_graficos.md) (T13).

## 4. Decisions

| ID | Data | Decisão | Justificativa |
|---|---|---|---|
| D01 | 2026-12-03 | Congelar a configuração do V21 como está: 4 fortes, 9h–12h, SL 300, TP 360, 6 candles, break-even desligado | é a regra escrita antes de ver estes resultados; ajustar agora seria escolher olhando a resposta |
| D02 | 2026-12-03 | Não trocar para o melhor da grade (SL 300, RR 1,0, 8 candles) | a diferença para o candidato (PF 1,61 contra 1,55) é menor que o ruído de 94 trades; vira hipótese nova se alguém quiser testar |
| D03 | 2026-12-03 | Não usar alvo curto ("ganhar pouco e sempre") | RR 0,5 acerta 72% mas o PF cai para 1,29 e o edge_p fica negativo (−4,5 pp): acerta mais e ganha menos |
| D04 | 2026-12-03 | Nada de dinheiro real nem aumento de contratos | veredito INCONCLUSIVO; 2026 não confirmou; T10 e T11 pendentes |
| D06 | 2026-12-03 | A regra de 4 candles fortes **não segue para dinheiro real**; G6 no simulador só serve para validar a mecânica do robô (ordens, calendário, limites) | T08, T09 e T13: nenhuma replicação confirmou; lucro restrito a um tempo gráfico |
| D05 | 2026-12-03 | A decisão do repositório em `docs/05_TRILHA_ROBO.md` não muda | esta regra ainda não tem hipótese congelada nem linha em `docs/registro/analises.csv` |

## 5. Assumptions

| ID | Premissa | Impacto se falsa |
|---|---|---|
| A01 | Custo real ≤ cenário `base` (15 pts em alvo, 20 em stop) | o edge_p é de +0,76 pp: qualquer custo maior zera |
| A02 | O alvo é executado no toque | acerto real menor que o medido |
| A03 | `Time()` devolve HHMM e o reprocessamento não duplica ordem | janela errada ou ordem dupla no Profit (T10 responde) |
| A04 | O contínuo `WINFUT` sem ajuste representa o que se opera | saltos de rolagem (até 8.648 pts) entram como gap; o laboratório bloqueia 20 candles após cada emenda de arquivo, não após cada rolagem |
| A05 | O regime de 2020–2025 continua | 2026 teve ATR e frequência de sinal diferentes (`docs/05_TRILHA_ROBO.md`) |

## 6. Issues

| ID | Status | Descrição | Ação |
|---|---|---|---|
| I01 | Aberto | `FORCA_WIN_V21.ntsl` nunca foi compilado no Profit | T10 |
| I02 | Fechado em 2026-12-03 | G1 falhou e G2 deu lucro: faltava separar o efeito do gatilho do efeito da saída | T07 PASSOU: a saída sozinha perde; o ganho vem do momento e do lado da entrada. O G1 (fechamento a fechamento) não mede o caminho até o alvo |
| I03 | Aberto | `perfil_WDO.json` não calibrado: SL de 5 pts com custos em pontos de WIN deu 112 stops em 112 trades | rodar `calibrar` e definir custos do WDO antes de qualquer conclusão |
| I04 | Aberto | custo de execução nunca medido | G7, só depois de G6 |
| I05 | Aberto | calendário não conferido com a B3 e termina em 31/12/2027 | conferir; gerar 2028 com `calendario` |
| I06 | Aberto | export de 2026 com 30 ou mais dias incompletos e sem o contrato atual | novo lote `dados/candles/2026-atual/` e repetir T08 |
| I07 | Aberto | o laboratório não lê por `src/tradetech/dados.py` nem agrupa o t por pregão (`docs/01_CONVENCOES.md` §3 e §4) | alinhar antes de registrar a hipótese no índice do repo |
| I08 | Aberto | o manual usa 5,3 anos e 19,1 trades por ano; o medido é 5,16 anos e 18,2 trades por ano com a regra corrigida (94 trades, não 101) | atualizar o manual com os números de T04 |

## 7. Risks

| ID | Probabilidade | Impacto | Risco | Mitigação |
|---|---|---|---|---|
| R01 | Alta | Alto | o edge ser fruto de seleção: 2026, WDO e os outros tempos gráficos (T13) não confirmaram | não operar real; qualquer regra nova nasce com hipótese e conjunto de confirmação escritos antes |
| R02 | Média | Alto | custo real acima de `base` zera a margem | medir no G7 com 1 contrato |
| R03 | Alta | Médio | 18 trades por ano: anos no prejuízo em 1 de cada 5 mesmo com o edge medido; evidência nova demora anos | não ler semanas ou meses isolados; limites da P11 |
| R04 | Média | Médio | robô e laboratório divergirem na execução | G6a antes de qualquer ordem |

## 8. Operação (simulador e real)

Preencher uma linha por semana no simulador e por mês no real. Sem linha aqui, não aconteceu.

| Período | Ambiente | Trades | Alvos / stops / outros | Resultado (pts) | Custo médio medido (pts) | Sinais do `espelho` não executados | Incidentes | Decisão |
|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | nada operado até 03/12/2026 |

## 9. Parâmetros ativos — V21 (snapshot)

```
TipoAtivo=1  TickPontos=5.0  PontoValorReais=0.20
ForcaMinimaForte=70.0  ForcaIntensa=85.0  PeriodoMediaVolume=20
CandlesFortesSeq=4  HoraInicio=9  HoraFim=12
StopLoss=300.0  TakeProfit=360.0  MaxBarrasEmPosicao=6  FolgaStopPts=20.0
BEGatilhoPts=0.0  BEOffsetPts=0.0
UsarFiltroDiaUtil=true  UsarFiltroFeriadoBR=true  UsarFiltroDiaParcial=true
UsarFiltroFeriadoUS=false  UsarFiltroVencimento=true
CapitalReais=10000.0  RiscoPorcentagem=1.0  MaxContratos=1
LimitePerdaDiaReais=150.0  MaxPerdasSeguidas=8  LimiteDrawdownReais=750.0
HabilitarOperacoes=true  ConfirmoValidacaoLab=false  ProtegeReprocessamento=false
ModoDiagnostico=false  LogDetalhado=false
```

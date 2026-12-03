# Relatorio do laboratorio FORCA - perfil WIN

Gerado por forca_lab.py 1.0 (2026-12-02) em 2026-12-03. Custos do gate: **base** (entrada 5 / stop 10 / saida 5 / fixo 5 pts).

Candidato: n_fortes=4, janela 9h-12h, SL 300 / TP 360, max 6 candles, break-even desligado, motor `forca_ma`, corte 70.

> Regras de aprovacao fixadas antes do resultado: {"pf_min": 1.2, "edge_p_min": 0.0, "n_min": 100, "anos_pos_frac": 0.8, "dd_max_rs": 3000.0, "p_adj_max": 0.1, "wf_pf_min": 1.0, "custo_gate": "base"}

## G0 - Dados

| item | valor |
|---|---|
| candles | 4909 |
| inicio | 2026-01-02 |
| fim | 2026-08-03 |
| anos | 0.58 |
| dias | 146 |
| candles_por_dia_mediana | 38 |
| primeiro_candle_tipico | 09:00 |
| ultimo_candle_tipico | 18:15 |
| duplicatas_removidas | 1202 |
| n_dias_uteis_sem_dado | 0 |
| volume_zero | 0 |
| range_mediano_pts | 325.0 |
| preco_mediano | 182925.0 |
| fontes | 2 |
| bloqueados_calendario | 97 |
| bloqueados_emenda | 40 |

- ALERTA: 30+ dias incompletos (<80% dos candles tipicos): conferir feriados parciais/falhas de exportacao.

- ALERTA: 2 fontes: os 20 candles apos cada emenda foram bloqueados.

Maiores saltos entre candles (candidatos a emenda de contrato): [('2026-04-08', '09:00', 4865.0), ('2026-03-03', '09:00', 4500.0), ('2026-04-02', '09:00', 2500.0), ('2026-05-15', '09:00', 2320.0), ('2026-01-29', '09:00', 2295.0), ('2026-05-06', '09:00', 2040.0), ('2026-03-16', '09:00', 1955.0), ('2026-03-26', '09:00', 1940.0)]

## G1 - Os fatos nos seus dados

### Fato A - retorno apos k candles fortes (no lado do sinal, em pts, fechamento a fechamento)

| k fortes | n | prox. candle (pts) | segue % | t | +3 candles | +6 candles |
|---|---|---|---|---|---|---|
| 1 | 519 | 11.9 | 47.6 | 0.61 | 10.3 | 74.0 |
| 2 | 142 | 4.9 | 53.5 | 0.15 | -19.1 | 55.7 |
| 3 | 37 | -8.9 | 48.6 | -0.14 | -0.1 | 111.9 |
| 4 | 9 | 57.2 | 44.4 | 0.23 | 226.7 | 198.3 |
| 5+ | 3 | 363.3 | 66.7 | 0.85 | -398.3 | -610.0 |
| 3+ | 49 | 26.0 | 49.0 | 0.37 | 17.1 | 83.6 |
| 4+ | 12 | 133.8 | 50.0 | 0.63 | 70.4 | -3.8 |

Referencia do NORTH_STAR (pre-correcao): 1 forte -7,9 | 2 +12,6 | 3 +31,3 | 4+ +29,4 pts; segue 47/50/57/59%.

### Fato B - por hora do candle do sinal (sequencia >= 3, SEM restringir a janela)

| hora | n sinais | prox. candle (pts) | t | segue % | +3 candles | range medio do candle |
|---|---|---|---|---|---|---|
| 9 | 10 | -111.5 | -0.93 | 30.0 | 107.5 | 635 |
| 10 | 29 | 51.7 | 0.48 | 51.7 | 22.6 | 676 |
| 11 | 10 | 89.0 | 0.93 | 60.0 | -89.0 | 524 |
| 12 | 2 | -280.0 | -1.93 | 0.0 | -577.5 | 390 |
| 13 | 0 | 0.0 | 0.00 | 0.0 | 0.0 | 315 |
| 14 | 2 | -142.5 | -0.26 | 50.0 | -795.0 | 320 |
| 15 | 3 | -388.3 | -1.23 | 33.3 | -413.3 | 298 |
| 16 | 1 | -290.0 | 0.00 | 0.0 | -185.0 | 293 |
| 17 | 1 | -30.0 | 0.00 | 0.0 | -35.0 | 226 |
| 18 | 1 | 0.0 | 0.00 | 0.0 | 0.0 | 214 |

### Fato C - MFE x MAE depois do gatilho (n >= 4 fortes, dentro da janela)

| horizonte (candles) | n | MFE medio | MAE medio | MFE/MAE |
|---|---|---|---|---|
| 3 | 11 | 805 | 588 | 1.37 |
| 6 | 11 | 865 | 724 | 1.20 |
| 10 | 11 | 915 | 788 | 1.16 |

### Curva de vida do edge - retorno acumulado medio depois do gatilho (IC 95%)

| + candles | n | media (pts) | IC95 inf | IC95 sup | t |
|---|---|---|---|---|---|
| 1 | 11 | 138.2 | -315.8 | 592.2 | 0.60 |
| 2 | 11 | 130.0 | -498.6 | 758.6 | 0.41 |
| 3 | 11 | 83.6 | -477.7 | 645.0 | 0.29 |
| 4 | 11 | -5.9 | -527.3 | 515.5 | -0.02 |
| 6 | 11 | -78.2 | -445.3 | 288.9 | -0.42 |
| 8 | 11 | 10.0 | -378.1 | 398.1 | 0.05 |
| 10 | 11 | 138.2 | -329.9 | 606.2 | 0.58 |

Leitura: o `MaxBarras` do robo deve ficar onde a curva para de subir (ou o IC inferior ja nao e positivo).

**G1** (existe horizonte <= 6 candles com IC95 inferior > 0 e media > custo ida-e-volta de 15 pts): **FALHOU**

## Replicacao das 10 variantes do E3 (ja com a correcao da sequencia fantasma e a regra do ultimo candle)

| var | n | PnL | win% | PF | edge_p | DD | anos+ | PnL c/ custo | PF c/ custo | edge_p c/ custo |
|---|---|---|---|---|---|---|---|---|---|---|
| v20_01 | 21 | -2315 | 33.3 | 0.50 | -32.8 | 2705 | 0/1 | -2560 | 0.47 | -34.3 |
| v20_02 | 21 | -2105 | 33.3 | 0.54 | -30.7 | 2585 | 0/1 | -2350 | 0.51 | -32.1 |
| v20_03 | 8 | -1140 | 25.0 | 0.37 | -40.5 | 1500 | 0/1 | -1240 | 0.34 | -42.1 |
| v20_04 | 23 | -2005 | 34.8 | 0.54 | -30.7 | 2685 | 0/1 | -2280 | 0.51 | -32.4 |
| v20_05 | 12 | -3125 | 16.7 | 0.18 | -47.5 | 3475 | 0/1 | -3285 | 0.17 | -48.8 |
| v20_06 | 44 | -2130 | 40.9 | 0.73 | -20.9 | 3875 | 0/1 | -2625 | 0.69 | -22.6 |
| v20_07 | 21 | -1825 | 33.3 | 0.61 | -28.0 | 2575 | 0/1 | -2080 | 0.57 | -29.5 |
| v20_08 | 15 | -495 | 40.0 | 0.78 | -26.1 | 1135 | 0/1 | -660 | 0.73 | -28.0 |
| v20_09 | 8 | -420 | 37.5 | 0.72 | -31.8 | 1200 | 0/1 | -510 | 0.68 | -33.3 |
| v20_10 | 21 | -2315 | 33.3 | 0.50 | -32.8 | 2705 | 0/1 | -2560 | 0.47 | -34.3 |

Compare com a tabela do ESTATISTICA.md (E3): a diferenca e o efeito da correcao do FIX1, da regra do ultimo candle e do gap no stop.

## G2 - Candidato com custos

| criterio | valor | minimo | ok |
|---|---|---|---|
| PF | 0.68 | >= 1.20 | NAO |
| edge_p (Wilson - breakeven, pp) | -33.33 | > 0.0 | NAO |
| n trades | 8 | >= 100 | NAO |
| anos positivos | 0/1 | >= 80% | NAO |
| drawdown R$/contrato | 252.0 | < 3000 | sim |

Trades por ano: **13.7** (1.1 por mes). Resultado medio: -63.8 pts (R$ -12.75) por trade; no ano ~R$ -175 por contrato.
Saidas: {'TP': 3, 'SL': 5, 'TEMPO': 0, 'JANELA': 0, 'BE': 0}. Maior sequencia de perdas: 4. Por ano (pts): {2026: -510}

> **Frequencia baixa (13.7 trades/ano).** Com tao poucos trades a evidencia leva anos para acumular e os alertas de 'zero trades em 3 semanas' do manual de operacao disparam sem motivo. Veja o capitulo de portfolio em FORCA_ROBO_MODULAR.md.

### Grade de payoff (candidato x SL x RR x max barras), custos base

| SL | TP | RR | max barras | n | win% | PF | exp (pts/trade) | edge_p | DD R$ | anos+ |
|---|---|---|---|---|---|---|---|---|---|---|
| 255 | 130 | 0.51 | 4 | 9 | 44.4 | 0.37 | -94.4 | -49.5 | 195 | 0/1 |
| 255 | 130 | 0.51 | 6 | 9 | 44.4 | 0.37 | -94.4 | -49.5 | 195 | 0/1 |
| 255 | 130 | 0.51 | 8 | 9 | 44.4 | 0.37 | -94.4 | -49.5 | 195 | 0/1 |
| 255 | 190 | 0.75 | 4 | 9 | 44.4 | 0.55 | -67.8 | -40.5 | 159 | 0/1 |
| 255 | 190 | 0.75 | 6 | 9 | 44.4 | 0.55 | -67.8 | -40.5 | 159 | 0/1 |
| 255 | 190 | 0.75 | 8 | 9 | 44.4 | 0.55 | -67.8 | -40.5 | 159 | 0/1 |
| 255 | 255 | 1.00 | 4 | 9 | 44.4 | 0.74 | -38.9 | -33.0 | 120 | 0/1 |
| 255 | 255 | 1.00 | 6 | 9 | 44.4 | 0.74 | -38.9 | -33.0 | 120 | 0/1 |
| 255 | 255 | 1.00 | 8 | 9 | 44.4 | 0.74 | -38.9 | -33.0 | 120 | 0/1 |
| 255 | 305 | 1.20 | 4 | 9 | 44.4 | 0.89 | -16.7 | -28.5 | 108 | 0/1 |
| 255 | 305 | 1.20 | 6 | 9 | 44.4 | 0.89 | -16.7 | -28.5 | 108 | 0/1 |
| 255 | 305 | 1.20 | 8 | 9 | 44.4 | 0.89 | -16.7 | -28.5 | 108 | 0/1 |
| 255 | 380 | 1.49 | 4 | 8 | 37.5 | 0.83 | -28.1 | -28.2 | 216 | 0/1 |
| 255 | 380 | 1.49 | 6 | 8 | 37.5 | 0.83 | -28.1 | -28.2 | 216 | 0/1 |
| 255 | 380 | 1.49 | 8 | 8 | 37.5 | 0.83 | -28.1 | -28.2 | 216 | 0/1 |
| 255 | 510 | 2.00 | 4 | 8 | 37.5 | 1.12 | 20.6 | -21.2 | 216 | 1/1 |
| 255 | 510 | 2.00 | 6 | 8 | 37.5 | 1.12 | 20.6 | -21.2 | 216 | 1/1 |
| 255 | 510 | 2.00 | 8 | 8 | 37.5 | 1.12 | 20.6 | -21.2 | 216 | 1/1 |
| 300 | 150 | 0.50 | 4 | 9 | 44.4 | 0.37 | -110.6 | -49.6 | 228 | 0/1 |
| 300 | 150 | 0.50 | 6 | 9 | 44.4 | 0.37 | -110.6 | -49.6 | 228 | 0/1 |
| 300 | 150 | 0.50 | 8 | 9 | 44.4 | 0.37 | -110.6 | -49.6 | 228 | 0/1 |
| 300 | 225 | 0.75 | 4 | 9 | 44.4 | 0.56 | -77.2 | -40.0 | 183 | 0/1 |
| 300 | 225 | 0.75 | 6 | 9 | 44.4 | 0.56 | -77.2 | -40.0 | 183 | 0/1 |
| 300 | 225 | 0.75 | 8 | 9 | 44.4 | 0.56 | -77.2 | -40.0 | 183 | 0/1 |
| 300 | 300 | 1.00 | 4 | 9 | 44.4 | 0.75 | -43.9 | -32.8 | 138 | 0/1 |
| 300 | 300 | 1.00 | 6 | 9 | 44.4 | 0.75 | -43.9 | -32.8 | 138 | 0/1 |
| 300 | 300 | 1.00 | 8 | 9 | 44.4 | 0.75 | -43.9 | -32.8 | 138 | 0/1 |
| 300 | 360 | 1.20 | 4 | 8 | 37.5 | 0.68 | -63.8 | -33.3 | 252 | 0/1 |
| 300 | 360 | 1.20 | 8 | 8 | 37.5 | 0.68 | -63.8 | -33.3 | 252 | 0/1 |
| 300 | 450 | 1.50 | 4 | 8 | 37.5 | 0.85 | -30.0 | -27.8 | 252 | 0/1 |
| 300 | 450 | 1.50 | 6 | 8 | 37.5 | 0.85 | -30.0 | -27.8 | 252 | 0/1 |
| 300 | 450 | 1.50 | 8 | 8 | 37.5 | 0.85 | -30.0 | -27.8 | 252 | 0/1 |
| 300 | 600 | 2.00 | 4 | 8 | 37.5 | 1.13 | 26.2 | -20.9 | 252 | 1/1 |
| 300 | 600 | 2.00 | 6 | 8 | 37.5 | 1.13 | 26.2 | -20.9 | 252 | 1/1 |
| 300 | 600 | 2.00 | 8 | 8 | 37.5 | 1.13 | 26.2 | -20.9 | 252 | 1/1 |
| 345 | 170 | 0.49 | 4 | 9 | 55.6 | 0.57 | -68.3 | -41.9 | 222 | 0/1 |
| 345 | 170 | 0.49 | 6 | 9 | 55.6 | 0.57 | -68.3 | -41.9 | 222 | 0/1 |
| 345 | 170 | 0.49 | 8 | 9 | 55.6 | 0.57 | -68.3 | -41.9 | 222 | 0/1 |
| 345 | 260 | 0.75 | 4 | 9 | 55.6 | 0.89 | -18.3 | -31.9 | 186 | 0/1 |
| 345 | 260 | 0.75 | 6 | 9 | 55.6 | 0.89 | -18.3 | -31.9 | 186 | 0/1 |
| 345 | 260 | 0.75 | 8 | 9 | 55.6 | 0.89 | -18.3 | -31.9 | 186 | 0/1 |
| 345 | 345 | 1.00 | 4 | 9 | 44.4 | 0.76 | -48.9 | -32.6 | 292 | 0/1 |
| 345 | 345 | 1.00 | 6 | 9 | 44.4 | 0.76 | -48.9 | -32.6 | 292 | 0/1 |
| 345 | 345 | 1.00 | 8 | 9 | 44.4 | 0.76 | -48.9 | -32.6 | 292 | 0/1 |
| 345 | 415 | 1.20 | 4 | 8 | 50.0 | 1.14 | 25.0 | -25.2 | 288 | 1/1 |
| 345 | 415 | 1.20 | 6 | 8 | 50.0 | 1.14 | 25.0 | -25.2 | 288 | 1/1 |
| 345 | 415 | 1.20 | 8 | 8 | 50.0 | 1.14 | 25.0 | -25.2 | 288 | 1/1 |
| 345 | 520 | 1.51 | 4 | 8 | 50.0 | 1.19 | 33.8 | -24.2 | 288 | 1/1 |
| 345 | 520 | 1.51 | 6 | 8 | 50.0 | 1.19 | 33.8 | -24.2 | 288 | 1/1 |
| 345 | 520 | 1.51 | 8 | 8 | 50.0 | 1.19 | 33.8 | -24.2 | 288 | 1/1 |
| 345 | 690 | 2.00 | 4 | 8 | 50.0 | 1.54 | 97.5 | -17.8 | 288 | 1/1 |
| 345 | 690 | 2.00 | 6 | 8 | 50.0 | 1.54 | 97.5 | -17.8 | 288 | 1/1 |
| 345 | 690 | 2.00 | 8 | 8 | 50.0 | 1.54 | 97.5 | -17.8 | 288 | 1/1 |
| 405 | 200 | 0.49 | 4 | 9 | 66.7 | 0.93 | -10.0 | -32.9 | 213 | 0/1 |
| 405 | 200 | 0.49 | 6 | 9 | 66.7 | 0.93 | -10.0 | -32.9 | 213 | 0/1 |
| 405 | 200 | 0.49 | 8 | 9 | 66.7 | 0.93 | -10.0 | -32.9 | 213 | 0/1 |
| 405 | 305 | 0.75 | 4 | 9 | 55.6 | 0.89 | -20.0 | -31.7 | 216 | 0/1 |
| 405 | 305 | 0.75 | 6 | 9 | 55.6 | 0.89 | -20.0 | -31.7 | 216 | 0/1 |
| 405 | 305 | 0.75 | 8 | 9 | 55.6 | 0.89 | -20.0 | -31.7 | 216 | 0/1 |
| 405 | 405 | 1.00 | 4 | 8 | 50.0 | 0.95 | -10.0 | -29.7 | 336 | 0/1 |
| 405 | 405 | 1.00 | 6 | 8 | 50.0 | 0.95 | -10.0 | -29.7 | 336 | 0/1 |
| 405 | 405 | 1.00 | 8 | 8 | 50.0 | 0.95 | -10.0 | -29.7 | 336 | 0/1 |
| 405 | 485 | 1.20 | 4 | 8 | 50.0 | 0.96 | -9.4 | -29.6 | 336 | 0/1 |
| 405 | 485 | 1.20 | 6 | 8 | 50.0 | 0.96 | -9.4 | -29.6 | 336 | 0/1 |
| 405 | 485 | 1.20 | 8 | 8 | 50.0 | 0.96 | -9.4 | -29.6 | 336 | 0/1 |
| 405 | 610 | 1.51 | 4 | 8 | 50.0 | 1.18 | 37.5 | -24.4 | 336 | 1/1 |
| 405 | 610 | 1.51 | 6 | 8 | 50.0 | 1.18 | 37.5 | -24.4 | 336 | 1/1 |
| 405 | 610 | 1.51 | 8 | 8 | 50.0 | 1.18 | 37.5 | -24.4 | 336 | 1/1 |
| 405 | 810 | 2.00 | 4 | 8 | 50.0 | 1.54 | 112.5 | -17.9 | 336 | 1/1 |
| 405 | 810 | 2.00 | 6 | 8 | 50.0 | 1.54 | 112.5 | -17.9 | 336 | 1/1 |
| 405 | 810 | 2.00 | 8 | 8 | 50.0 | 1.54 | 112.5 | -17.9 | 336 | 1/1 |

## G3 - Teste de direcao embaralhada, corrigido para K = 81 variacoes olhadas

H0: o lado escolhido pelo gatilho nao tem informacao (moeda justa), dado o mesmo momento de entrada. O p ajustado compara o candidato com o MELHOR de K sob H0.

| variante | n | media liq. (pts) | t | p bruto | p ajustado (max-T) |
|---|---|---|---|---|---|
| g_sl345_rr2.00_mb4 | 8 | 97.5 | 0.53 | 0.4158 | 0.7616 |
| g_sl345_rr2.00_mb6 | 8 | 97.5 | 0.53 | 0.4158 | 0.7616 |
| g_sl345_rr2.00_mb8 | 8 | 97.5 | 0.53 | 0.4158 | 0.7616 |
| g_sl405_rr2.00_mb4 | 8 | 112.5 | 0.52 | 0.4158 | 0.7616 |
| g_sl405_rr2.00_mb6 | 8 | 112.5 | 0.52 | 0.4158 | 0.7616 |
| g_sl405_rr2.00_mb8 | 8 | 112.5 | 0.52 | 0.4158 | 0.7616 |
| g_sl345_rr1.50_mb4 | 8 | 33.8 | 0.22 | 0.4158 | 0.8741 |
| g_sl345_rr1.50_mb6 | 8 | 33.8 | 0.22 | 0.4158 | 0.8741 |
| g_sl345_rr1.50_mb8 | 8 | 33.8 | 0.22 | 0.4158 | 0.8741 |
| g_sl405_rr1.50_mb4 | 8 | 37.5 | 0.21 | 0.3383 | 0.8746 |
| g_sl405_rr1.50_mb6 | 8 | 37.5 | 0.21 | 0.3383 | 0.8746 |
| g_sl405_rr1.50_mb8 | 8 | 37.5 | 0.21 | 0.3383 | 0.8746 |

Candidato: p bruto 0.6822 | p ajustado pelas 81 variacoes olhadas 0.9895 | se voce olhou ~50 variacoes no total (Sidak sobre o p bruto): 1.000

**G3** (p ajustado <= 0.10): **FALHOU**

## G4 - Walk-forward (o procedimento 'escolher o melhor' funciona fora da amostra?)

Walk-forward: dados insuficientes (precisa de >= 3 anos de treino e variantes com n >= 30).

**G4** (OOS: expectativa > 0, PF >= 1.0, metade dos anos positivos): **FALHOU**

## G5 - Risco de operar

Horizonte: 1 ano = 14 trades (a frequencia observada) | 1 contrato(s) | capital R$ 10000 | risco por trade R$ 60 (0.60%)

| cenario | P(prejuizo no periodo) | P(DD>=10%) | P(DD>=20%) | P(DD>=50%) | resultado p5 / p50 / p95 (R$) | DD p50 / p95 / p99 (R$) |
|---|---|---|---|---|---|---|
| bootstrap dos trades | 76% | 0% | 0% | 0.0% | -614 / -212 / 190 | 315 / 614 / 748 |
| incerteza de p (Beta) | 63% | 0% | 0% | 0.0% | -748 / -78 / 458 | 307 / 748 / 882 |
| estresse: -15 pts por trade | 75% | 0% | 0% | 0.0% | -656 / -254 / 148 | 330 / 658 / 790 |

**G5** (P(DD>=20% do capital) <= 5% e P(DD>=50%) <= 1%, com incerteza de p): **PASSOU**

## Veredito

| gate | resultado |
|---|---|
| G0 dados | FALHOU |
| G1 fatos | FALHOU |
| G2 payoff com custo | FALHOU |
| G3 nulo ajustado | FALHOU |
| G4 walk-forward | FALHOU |
| G5 risco | PASSOU |

**PARE: os dados nao passaram no G0 (veja os alertas). Nenhum resultado abaixo e confiavel.**

Proximos gates (nao automaticos): **G6a** replay de fidelidade: rode o robo no backtest do Profit sobre o MESMO periodo do CSV e compare com `espelho --csv`; **G6b** simulador em tempo real por >= 8 semanas, conferindo cada ordem; **G7** 1 contrato por >= 3 meses para MEDIR custos reais (slippage) contra o cenario `base` - nao para confirmar o edge. Veja FORCA_ROBO_MODULAR.md.
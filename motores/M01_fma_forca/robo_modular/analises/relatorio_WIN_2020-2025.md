# Relatorio do laboratorio FORCA - perfil WIN

Gerado por forca_lab.py 1.0 (2026-12-02) em 2026-12-03. Custos do gate: **base** (entrada 5 / stop 10 / saida 5 / fixo 5 pts).

Candidato: n_fortes=4, janela 9h-12h, SL 300 / TP 360, max 6 candles, break-even desligado, motor `forca_ma`, corte 70.

> Regras de aprovacao fixadas antes do resultado: {"pf_min": 1.2, "edge_p_min": 0.0, "n_min": 100, "anos_pos_frac": 0.8, "dd_max_rs": 3000.0, "p_adj_max": 0.1, "wf_pf_min": 1.0, "custo_gate": "base"}

## G0 - Dados

| item | valor |
|---|---|
| candles | 47787 |
| inicio | 2020-11-03 |
| fim | 2025-12-30 |
| anos | 5.16 |
| dias | 1286 |
| candles_por_dia_mediana | 38 |
| primeiro_candle_tipico | 09:00 |
| ultimo_candle_tipico | 18:15 |
| duplicatas_removidas | 0 |
| n_dias_uteis_sem_dado | 11 |
| volume_zero | 0 |
| range_mediano_pts | 346.0 |
| preco_mediano | 160368.0 |
| fontes | 3 |
| bloqueados_calendario | 1188 |
| bloqueados_emenda | 60 |

- ALERTA: 6+ dias incompletos (<80% dos candles tipicos): conferir feriados parciais/falhas de exportacao.

- ALERTA: 3 fontes: os 20 candles apos cada emenda foram bloqueados.

Maiores saltos entre candles (candidatos a emenda de contrato): [('2021-02-22', '09:00', 8648.0), ('2022-10-31', '09:00', 5834.0), ('2021-11-26', '09:00', 5320.0), ('2020-11-09', '09:00', 5110.0), ('2022-10-03', '09:00', 5070.0), ('2022-02-24', '09:00', 3896.0), ('2020-12-21', '09:00', 3683.0), ('2024-08-05', '09:00', 3613.0)]

## G1 - Os fatos nos seus dados

### Fato A - retorno apos k candles fortes (no lado do sinal, em pts, fechamento a fechamento)

| k fortes | n | prox. candle (pts) | segue % | t | +3 candles | +6 candles |
|---|---|---|---|---|---|---|
| 1 | 5234 | -0.9 | 49.9 | -0.18 | 9.6 | -1.0 |
| 2 | 1298 | 9.9 | 51.2 | 1.00 | 28.8 | 32.4 |
| 3 | 341 | 25.5 | 54.3 | 1.33 | 11.1 | 0.1 |
| 4 | 97 | 54.9 | 66.0 | 1.53 | 7.5 | -32.1 |
| 5+ | 24 | -88.2 | 37.5 | -1.30 | -68.9 | -198.1 |
| 3+ | 462 | 25.7 | 55.8 | 1.57 | 6.2 | -16.9 |
| 4+ | 121 | 26.5 | 60.3 | 0.83 | -7.6 | -65.0 |

Referencia do NORTH_STAR (pre-correcao): 1 forte -7,9 | 2 +12,6 | 3 +31,3 | 4+ +29,4 pts; segue 47/50/57/59%.

### Fato B - por hora do candle do sinal (sequencia >= 3, SEM restringir a janela)

| hora | n sinais | prox. candle (pts) | t | segue % | +3 candles | range medio do candle |
|---|---|---|---|---|---|---|
| 9 | 72 | -3.8 | -0.10 | 56.9 | -37.5 | 497 |
| 10 | 244 | 32.9 | 1.35 | 55.7 | -8.9 | 615 |
| 11 | 146 | 28.3 | 1.08 | 55.5 | 52.9 | 525 |
| 12 | 33 | 39.1 | 0.66 | 69.7 | -52.7 | 422 |
| 13 | 2 | -198.0 | -1.07 | 0.0 | -105.5 | 348 |
| 14 | 0 | 0.0 | 0.00 | 0.0 | 0.0 | 353 |
| 15 | 1 | -321.0 | 0.00 | 0.0 | 181.0 | 360 |
| 16 | 14 | -133.5 | -0.98 | 35.7 | 44.4 | 342 |
| 17 | 6 | 27.2 | 0.23 | 33.3 | -46.0 | 300 |
| 18 | 0 | 0.0 | 0.00 | 0.0 | 0.0 | 269 |

### Fato C - MFE x MAE depois do gatilho (n >= 4 fortes, dentro da janela)

| horizonte (candles) | n | MFE medio | MAE medio | MFE/MAE |
|---|---|---|---|---|
| 3 | 113 | 456 | 425 | 1.07 |
| 6 | 113 | 584 | 593 | 0.98 |
| 10 | 113 | 654 | 707 | 0.92 |

### Curva de vida do edge - retorno acumulado medio depois do gatilho (IC 95%)

| + candles | n | media (pts) | IC95 inf | IC95 sup | t |
|---|---|---|---|---|---|
| 1 | 113 | 21.8 | -40.1 | 83.7 | 0.69 |
| 2 | 113 | -25.3 | -133.8 | 83.2 | -0.46 |
| 3 | 113 | 3.8 | -96.8 | 104.3 | 0.07 |
| 4 | 113 | -6.7 | -122.8 | 109.4 | -0.11 |
| 6 | 113 | -66.0 | -191.6 | 59.6 | -1.03 |
| 8 | 113 | -88.0 | -227.0 | 51.0 | -1.24 |
| 10 | 113 | -86.4 | -245.6 | 72.8 | -1.06 |

Leitura: o `MaxBarras` do robo deve ficar onde a curva para de subir (ou o IC inferior ja nao e positivo).

**G1** (existe horizonte <= 6 candles com IC95 inferior > 0 e media > custo ida-e-volta de 15 pts): **FALHOU**

## Replicacao das 10 variantes do E3 (ja com a correcao da sequencia fantasma e a regra do ultimo candle)

| var | n | PnL | win% | PF | edge_p | DD | anos+ | PnL c/ custo | PF c/ custo | edge_p c/ custo |
|---|---|---|---|---|---|---|---|---|---|---|
| v20_01 | 180 | -1124 | 46.7 | 0.96 | -8.2 | 3878 | 3/6 | -3924 | 0.86 | -11.0 |
| v20_02 | 180 | 18 | 46.1 | 1.00 | -7.1 | 3715 | 3/6 | -3502 | 0.88 | -10.4 |
| v20_03 | 49 | 3279 | 57.1 | 1.59 | -3.6 | 1170 | 5/5 | 2804 | 1.47 | -4.2 |
| v20_04 | 201 | -945 | 44.8 | 0.97 | -7.6 | 4165 | 3/6 | -3407 | 0.88 | -9.8 |
| v20_05 | 112 | 1075 | 50.9 | 1.06 | -7.6 | 2154 | 4/6 | -95 | 0.99 | -9.6 |
| v20_06 | 441 | -5291 | 46.3 | 0.92 | -6.7 | 10084 | 2/6 | -10786 | 0.85 | -8.7 |
| v20_07 | 180 | 1619 | 43.9 | 1.06 | -5.7 | 4901 | 4/6 | -1441 | 0.95 | -8.4 |
| v20_08 | 106 | -2040 | 46.2 | 0.86 | -13.0 | 3339 | 2/5 | -3260 | 0.79 | -15.1 |
| v20_09 | 94 | 6956 | 58.5 | 1.67 | 2.7 | 1103 | 6/6 | 5996 | 1.55 | 0.8 |
| v20_10 | 180 | -1124 | 46.7 | 0.96 | -8.2 | 3878 | 3/6 | -3924 | 0.86 | -11.0 |

Compare com a tabela do ESTATISTICA.md (E3): a diferenca e o efeito da correcao do FIX1, da regra do ultimo candle e do gap no stop.

## G2 - Candidato com custos

| criterio | valor | minimo | ok |
|---|---|---|---|
| PF | 1.55 | >= 1.20 | sim |
| edge_p (Wilson - breakeven, pp) | 0.76 | > 0.0 | sim |
| n trades | 94 | >= 100 | NAO |
| anos positivos | 6/6 | >= 80% | sim |
| drawdown R$/contrato | 258.0 | < 3000 | sim |

Trades por ano: **18.2** (1.5 por mes). Resultado medio: 63.8 pts (R$ 12.76) por trade; no ano ~R$ 233 por contrato.
Saidas: {'TP': 45, 'SL': 32, 'TEMPO': 2, 'JANELA': 15, 'BE': 0}. Maior sequencia de perdas: 3. Por ano (pts): {2020: 355, 2021: 71, 2022: 2165, 2023: 939, 2024: 1480, 2025: 986}

> **Frequencia baixa (18.2 trades/ano).** Com tao poucos trades a evidencia leva anos para acumular e os alertas de 'zero trades em 3 semanas' do manual de operacao disparam sem motivo. Veja o capitulo de portfolio em FORCA_ROBO_MODULAR.md.

### Grade de payoff (candidato x SL x RR x max barras), custos base

| SL | TP | RR | max barras | n | win% | PF | exp (pts/trade) | edge_p | DD R$ | anos+ |
|---|---|---|---|---|---|---|---|---|---|---|
| 255 | 130 | 0.51 | 4 | 94 | 71.3 | 1.18 | 13.6 | -6.3 | 360 | 4/6 |
| 255 | 130 | 0.51 | 6 | 94 | 71.3 | 1.18 | 13.6 | -6.3 | 360 | 4/6 |
| 255 | 130 | 0.51 | 8 | 94 | 71.3 | 1.18 | 13.6 | -6.3 | 360 | 4/6 |
| 255 | 190 | 0.75 | 4 | 94 | 62.8 | 1.23 | 21.1 | -5.2 | 275 | 4/6 |
| 255 | 190 | 0.75 | 6 | 94 | 63.8 | 1.23 | 21.7 | -5.1 | 275 | 4/6 |
| 255 | 190 | 0.75 | 8 | 94 | 63.8 | 1.25 | 23.3 | -4.8 | 275 | 4/6 |
| 255 | 255 | 1.00 | 4 | 94 | 56.4 | 1.22 | 24.7 | -5.0 | 314 | 5/6 |
| 255 | 255 | 1.00 | 6 | 94 | 57.4 | 1.23 | 25.3 | -5.0 | 314 | 5/6 |
| 255 | 255 | 1.00 | 8 | 94 | 57.4 | 1.25 | 27.5 | -4.6 | 314 | 5/6 |
| 255 | 305 | 1.20 | 4 | 94 | 52.1 | 1.22 | 26.5 | -4.9 | 252 | 5/6 |
| 255 | 305 | 1.20 | 6 | 94 | 53.2 | 1.23 | 27.1 | -4.8 | 252 | 5/6 |
| 255 | 305 | 1.20 | 8 | 94 | 53.2 | 1.24 | 28.0 | -4.7 | 252 | 5/6 |
| 255 | 380 | 1.49 | 4 | 94 | 47.9 | 1.26 | 33.2 | -4.1 | 214 | 6/6 |
| 255 | 380 | 1.49 | 6 | 94 | 48.9 | 1.26 | 33.7 | -4.1 | 214 | 6/6 |
| 255 | 380 | 1.49 | 8 | 94 | 48.9 | 1.27 | 34.7 | -3.9 | 214 | 6/6 |
| 255 | 510 | 2.00 | 4 | 94 | 37.2 | 0.93 | -10.6 | -10.8 | 437 | 4/6 |
| 255 | 510 | 2.00 | 6 | 94 | 38.3 | 0.93 | -11.2 | -11.0 | 468 | 4/6 |
| 255 | 510 | 2.00 | 8 | 94 | 38.3 | 0.93 | -10.2 | -10.8 | 468 | 4/6 |
| 300 | 150 | 0.50 | 4 | 94 | 71.3 | 1.27 | 21.7 | -4.8 | 257 | 5/6 |
| 300 | 150 | 0.50 | 6 | 94 | 72.3 | 1.29 | 23.4 | -4.5 | 257 | 5/6 |
| 300 | 150 | 0.50 | 8 | 94 | 72.3 | 1.29 | 23.4 | -4.5 | 257 | 5/6 |
| 300 | 225 | 0.75 | 4 | 94 | 64.9 | 1.39 | 38.4 | -2.3 | 246 | 5/6 |
| 300 | 225 | 0.75 | 6 | 94 | 66.0 | 1.40 | 39.1 | -2.2 | 246 | 5/6 |
| 300 | 225 | 0.75 | 8 | 94 | 66.0 | 1.41 | 41.0 | -1.9 | 246 | 5/6 |
| 300 | 300 | 1.00 | 4 | 94 | 61.7 | 1.59 | 62.2 | 1.3 | 217 | 5/6 |
| 300 | 300 | 1.00 | 6 | 94 | 62.8 | 1.60 | 62.9 | 1.4 | 217 | 5/6 |
| 300 | 300 | 1.00 | 8 | 94 | 62.8 | 1.61 | 63.8 | 1.5 | 217 | 5/6 |
| 300 | 360 | 1.20 | 4 | 94 | 57.4 | 1.55 | 63.5 | 0.7 | 256 | 6/6 |
| 300 | 360 | 1.20 | 8 | 94 | 58.5 | 1.56 | 64.8 | 0.9 | 258 | 6/6 |
| 300 | 450 | 1.50 | 4 | 94 | 52.1 | 1.48 | 62.6 | -0.2 | 271 | 6/6 |
| 300 | 450 | 1.50 | 6 | 94 | 52.1 | 1.43 | 57.2 | -1.0 | 299 | 6/6 |
| 300 | 450 | 1.50 | 8 | 94 | 52.1 | 1.44 | 58.3 | -0.9 | 298 | 6/6 |
| 300 | 600 | 2.00 | 4 | 93 | 43.0 | 1.09 | 14.2 | -7.4 | 462 | 4/6 |
| 300 | 600 | 2.00 | 6 | 93 | 43.0 | 1.09 | 14.4 | -7.4 | 421 | 4/6 |
| 300 | 600 | 2.00 | 8 | 93 | 43.0 | 1.11 | 17.9 | -7.0 | 420 | 4/6 |
| 345 | 170 | 0.49 | 4 | 94 | 72.3 | 1.34 | 30.5 | -3.5 | 222 | 5/6 |
| 345 | 170 | 0.49 | 6 | 94 | 73.4 | 1.37 | 32.5 | -3.2 | 222 | 5/6 |
| 345 | 170 | 0.49 | 8 | 94 | 73.4 | 1.37 | 32.5 | -3.2 | 222 | 5/6 |
| 345 | 260 | 0.75 | 4 | 94 | 64.9 | 1.45 | 49.1 | -1.3 | 203 | 5/6 |
| 345 | 260 | 0.75 | 6 | 94 | 66.0 | 1.45 | 49.7 | -1.2 | 203 | 5/6 |
| 345 | 260 | 0.75 | 8 | 94 | 66.0 | 1.47 | 52.0 | -0.9 | 203 | 5/6 |
| 345 | 345 | 1.00 | 4 | 94 | 58.5 | 1.40 | 50.5 | -1.7 | 181 | 5/6 |
| 345 | 345 | 1.00 | 6 | 94 | 59.6 | 1.40 | 50.8 | -1.7 | 183 | 5/6 |
| 345 | 345 | 1.00 | 8 | 94 | 59.6 | 1.41 | 51.8 | -1.6 | 183 | 5/6 |
| 345 | 415 | 1.20 | 4 | 94 | 56.4 | 1.50 | 66.2 | -0.0 | 216 | 6/6 |
| 345 | 415 | 1.20 | 6 | 94 | 56.4 | 1.44 | 59.7 | -1.1 | 216 | 6/6 |
| 345 | 415 | 1.20 | 8 | 94 | 56.4 | 1.44 | 60.7 | -1.0 | 216 | 6/6 |
| 345 | 520 | 1.51 | 4 | 93 | 47.3 | 1.14 | 21.8 | -6.7 | 335 | 5/6 |
| 345 | 520 | 1.51 | 6 | 93 | 47.3 | 1.11 | 17.4 | -7.3 | 464 | 5/6 |
| 345 | 520 | 1.51 | 8 | 93 | 47.3 | 1.11 | 18.5 | -7.2 | 464 | 5/6 |
| 345 | 690 | 2.00 | 4 | 93 | 44.1 | 1.06 | 10.1 | -8.2 | 425 | 4/6 |
| 345 | 690 | 2.00 | 6 | 93 | 44.1 | 1.04 | 7.3 | -8.6 | 588 | 4/6 |
| 345 | 690 | 2.00 | 8 | 93 | 44.1 | 1.06 | 10.8 | -8.1 | 588 | 4/6 |
| 405 | 200 | 0.49 | 4 | 94 | 70.2 | 1.31 | 31.8 | -4.0 | 258 | 5/6 |
| 405 | 200 | 0.49 | 6 | 94 | 71.3 | 1.32 | 32.4 | -3.9 | 258 | 5/6 |
| 405 | 200 | 0.49 | 8 | 94 | 71.3 | 1.33 | 34.1 | -3.6 | 258 | 5/6 |
| 405 | 305 | 0.75 | 4 | 94 | 63.8 | 1.42 | 51.3 | -1.7 | 239 | 5/6 |
| 405 | 305 | 0.75 | 6 | 94 | 64.9 | 1.44 | 53.8 | -1.4 | 239 | 5/6 |
| 405 | 305 | 0.75 | 8 | 94 | 64.9 | 1.45 | 54.7 | -1.3 | 239 | 5/6 |
| 405 | 405 | 1.00 | 4 | 94 | 56.4 | 1.35 | 50.7 | -2.7 | 252 | 5/6 |
| 405 | 405 | 1.00 | 6 | 94 | 57.4 | 1.35 | 50.9 | -2.6 | 252 | 5/6 |
| 405 | 405 | 1.00 | 8 | 94 | 57.4 | 1.36 | 51.9 | -2.5 | 252 | 5/6 |
| 405 | 485 | 1.20 | 4 | 94 | 50.0 | 1.15 | 24.9 | -6.4 | 416 | 4/6 |
| 405 | 485 | 1.20 | 6 | 94 | 50.0 | 1.11 | 18.8 | -7.3 | 378 | 5/6 |
| 405 | 485 | 1.20 | 8 | 94 | 50.0 | 1.12 | 19.8 | -7.2 | 377 | 5/6 |
| 405 | 610 | 1.51 | 4 | 93 | 44.1 | 0.96 | -8.2 | -10.8 | 472 | 4/6 |
| 405 | 610 | 1.51 | 6 | 93 | 44.1 | 0.95 | -8.7 | -10.8 | 536 | 4/6 |
| 405 | 610 | 1.51 | 8 | 93 | 44.1 | 0.97 | -5.3 | -10.4 | 536 | 4/6 |
| 405 | 810 | 2.00 | 4 | 93 | 44.1 | 0.97 | -5.1 | -10.4 | 574 | 4/6 |
| 405 | 810 | 2.00 | 6 | 93 | 43.0 | 0.92 | -14.7 | -11.5 | 637 | 3/6 |
| 405 | 810 | 2.00 | 8 | 93 | 43.0 | 0.96 | -8.0 | -10.6 | 634 | 3/6 |

## G3 - Teste de direcao embaralhada, corrigido para K = 81 variacoes olhadas

H0: o lado escolhido pelo gatilho nao tem informacao (moeda justa), dado o mesmo momento de entrada. O p ajustado compara o candidato com o MELHOR de K sob H0.

| variante | n | media liq. (pts) | t | p bruto | p ajustado (max-T) |
|---|---|---|---|---|---|
| g_sl300_rr1.00_mb8 | 94 | 63.8 | 2.24 | 0.0015 | 0.0095 |
| g_sl300_rr1.00_mb6 | 94 | 62.9 | 2.20 | 0.0015 | 0.0105 |
| g_sl300_rr1.00_mb4 | 94 | 62.2 | 2.18 | 0.0020 | 0.0110 |
| g_sl300_rr1.20_mb8 | 94 | 64.8 | 2.05 | 0.0030 | 0.0205 |
| CANDIDATO (candidato) | 94 | 63.8 | 2.02 | 0.0040 | 0.0225 |
| g_sl300_rr1.20_mb4 | 94 | 63.5 | 2.01 | 0.0040 | 0.0230 |
| g_sl345_rr1.20_mb4 | 94 | 66.2 | 1.85 | 0.0145 | 0.0335 |
| g_sl345_rr0.75_mb8 | 94 | 52.0 | 1.81 | 0.0070 | 0.0365 |
| g_sl300_rr1.50_mb4 | 94 | 62.6 | 1.77 | 0.0030 | 0.0380 |
| g_sl345_rr0.75_mb6 | 94 | 49.7 | 1.74 | 0.0070 | 0.0415 |
| g_sl345_rr0.75_mb4 | 94 | 49.1 | 1.72 | 0.0075 | 0.0450 |
| g_sl405_rr0.75_mb8 | 94 | 54.7 | 1.69 | 0.0035 | 0.0510 |

Candidato: p bruto 0.0040 | p ajustado pelas 81 variacoes olhadas 0.0225 | se voce olhou ~50 variacoes no total (Sidak sobre o p bruto): 0.182

**G3** (p ajustado <= 0.10): **PASSOU**

## G4 - Walk-forward (o procedimento 'escolher o melhor' funciona fora da amostra?)

| ano de teste | variante escolhida (so com anos anteriores) | n | PnL (pts) |
|---|---|---|---|
| 2023 | g_sl300_rr1.50_mb4 | 9 | 206.0 |
| 2024 | g_sl300_rr1.50_mb4 | 16 | 517.0 |
| 2025 | g_sl300_rr1.20_mb8 | 37 | 992.0 |

Out-of-sample agregado: n=62 | PnL 1715 pts | win 51.6% | PF 1.22 | expectativa 27.7 pts/trade | anos+ 3/3

**G4** (OOS: expectativa > 0, PF >= 1.0, metade dos anos positivos): **PASSOU**

## G5 - Risco de operar

Horizonte: 1 ano = 18 trades (a frequencia observada) | 1 contrato(s) | capital R$ 10000 | risco por trade R$ 60 (0.60%)

| cenario | P(prejuizo no periodo) | P(DD>=10%) | P(DD>=20%) | P(DD>=50%) | resultado p5 / p50 / p95 (R$) | DD p50 / p95 / p99 (R$) |
|---|---|---|---|---|---|---|
| bootstrap dos trades | 20% | 0% | 0% | 0.0% | -197 / 229 / 645 | 181 / 370 / 503 |
| incerteza de p (Beta) | 19% | 0% | 0% | 0.0% | -185 / 285 / 637 | 168 / 381 / 504 |
| estresse: -15 pts por trade | 23% | 0% | 0% | 0.0% | -250 / 184 / 596 | 196 / 398 / 524 |

**G5** (P(DD>=20% do capital) <= 5% e P(DD>=50%) <= 1%, com incerteza de p): **PASSOU**

## Veredito

| gate | resultado |
|---|---|
| G0 dados | PASSOU |
| G1 fatos | FALHOU |
| G2 payoff com custo | FALHOU |
| G3 nulo ajustado | PASSOU |
| G4 walk-forward | PASSOU |
| G5 risco | PASSOU |

**INCONCLUSIVO: nao aprovado, mas os dados nao contrariam (expectativa > 0 e PF >= 1). Falharam: G1 fatos, G2 payoff com custo. Costuma ser falta de amostra (n, anos) ou a penalizacao por ter olhado 81 variacoes. INCONCLUSIVO nao e 'quase aprovado': mundos sinteticos SEM edge tambem caem aqui (cap. 9.5). Nao aumente o risco; acumule evidencia (cap. 9 e 12 do manual).**

> **Atencao:** o walk-forward achou uma variante com expectativa positiva fora da amostra, mas ela **nao e o seu candidato** (o candidato falhou em G2 e/ou G3). Trate a variante escolhida como uma **nova hipotese**: registre em HIPOTESE.md e confirme em dados que voce ainda nao olhou (simulador/forward). Nunca confirme no mesmo periodo em que ela foi escolhida.

Proximos gates (nao automaticos): **G6a** replay de fidelidade: rode o robo no backtest do Profit sobre o MESMO periodo do CSV e compare com `espelho --csv`; **G6b** simulador em tempo real por >= 8 semanas, conferindo cada ordem; **G7** 1 contrato por >= 3 meses para MEDIR custos reais (slippage) contra o cenario `base` - nao para confirmar o edge. Veja FORCA_ROBO_MODULAR.md.
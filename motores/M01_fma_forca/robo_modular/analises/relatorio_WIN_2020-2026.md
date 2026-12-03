# Relatorio do laboratorio FORCA - perfil WIN

Gerado por forca_lab.py 1.0 (2026-12-02) em 2026-12-03. Custos do gate: **base** (entrada 5 / stop 10 / saida 5 / fixo 5 pts).

Candidato: n_fortes=4, janela 9h-12h, SL 300 / TP 360, max 6 candles, break-even desligado, motor `forca_ma`, corte 70.

> Regras de aprovacao fixadas antes do resultado: {"pf_min": 1.2, "edge_p_min": 0.0, "n_min": 100, "anos_pos_frac": 0.8, "dd_max_rs": 3000.0, "p_adj_max": 0.1, "wf_pf_min": 1.0, "custo_gate": "base"}

## G0 - Dados

| item | valor |
|---|---|
| candles | 52696 |
| inicio | 2020-11-03 |
| fim | 2026-08-03 |
| anos | 5.75 |
| dias | 1432 |
| candles_por_dia_mediana | 38 |
| primeiro_candle_tipico | 09:00 |
| ultimo_candle_tipico | 18:15 |
| duplicatas_removidas | 1202 |
| n_dias_uteis_sem_dado | 12 |
| volume_zero | 0 |
| range_mediano_pts | 345.0 |
| preco_mediano | 162283.0 |
| fontes | 5 |
| bloqueados_calendario | 1285 |
| bloqueados_emenda | 100 |

- ALERTA: 30+ dias incompletos (<80% dos candles tipicos): conferir feriados parciais/falhas de exportacao.

- ALERTA: 5 fontes: os 20 candles apos cada emenda foram bloqueados.

Maiores saltos entre candles (candidatos a emenda de contrato): [('2021-02-22', '09:00', 8648.0), ('2022-10-31', '09:00', 5834.0), ('2021-11-26', '09:00', 5320.0), ('2020-11-09', '09:00', 5110.0), ('2022-10-03', '09:00', 5070.0), ('2026-04-08', '09:00', 4865.0), ('2026-03-03', '09:00', 4500.0), ('2026-01-02', '09:00', 3958.0)]

## G1 - Os fatos nos seus dados

### Fato A - retorno apos k candles fortes (no lado do sinal, em pts, fechamento a fechamento)

| k fortes | n | prox. candle (pts) | segue % | t | +3 candles | +6 candles |
|---|---|---|---|---|---|---|
| 1 | 5753 | 0.3 | 49.7 | 0.06 | 9.7 | 5.8 |
| 2 | 1440 | 9.4 | 51.4 | 0.99 | 24.0 | 34.7 |
| 3 | 378 | 22.1 | 53.7 | 1.20 | 10.0 | 11.1 |
| 4 | 106 | 55.1 | 64.2 | 1.43 | 26.1 | -12.5 |
| 5+ | 27 | -38.0 | 40.7 | -0.49 | -105.5 | -243.9 |
| 3+ | 511 | 25.8 | 55.2 | 1.58 | 7.2 | -7.3 |
| 4+ | 133 | 36.2 | 59.4 | 1.05 | -0.6 | -59.5 |

Referencia do NORTH_STAR (pre-correcao): 1 forte -7,9 | 2 +12,6 | 3 +31,3 | 4+ +29,4 pts; segue 47/50/57/59%.

### Fato B - por hora do candle do sinal (sequencia >= 3, SEM restringir a janela)

| hora | n sinais | prox. candle (pts) | t | segue % | +3 candles | range medio do candle |
|---|---|---|---|---|---|---|
| 9 | 82 | -16.9 | -0.46 | 53.7 | -19.8 | 510 |
| 10 | 273 | 34.9 | 1.42 | 55.3 | -5.6 | 620 |
| 11 | 156 | 32.2 | 1.27 | 55.8 | 43.8 | 525 |
| 12 | 35 | 20.9 | 0.36 | 65.7 | -82.7 | 419 |
| 13 | 2 | -198.0 | -1.07 | 0.0 | -105.5 | 345 |
| 14 | 2 | -142.5 | -0.26 | 50.0 | -795.0 | 350 |
| 15 | 4 | -371.5 | -1.67 | 25.0 | -264.8 | 354 |
| 16 | 15 | -143.9 | -1.13 | 33.3 | 29.1 | 338 |
| 17 | 7 | 19.0 | 0.19 | 28.6 | -44.2 | 293 |
| 18 | 1 | 0.0 | 0.00 | 0.0 | 0.0 | 261 |

### Fato C - MFE x MAE depois do gatilho (n >= 4 fortes, dentro da janela)

| horizonte (candles) | n | MFE medio | MAE medio | MFE/MAE |
|---|---|---|---|---|
| 3 | 124 | 487 | 439 | 1.11 |
| 6 | 124 | 609 | 605 | 1.01 |
| 10 | 124 | 677 | 715 | 0.95 |

### Curva de vida do edge - retorno acumulado medio depois do gatilho (IC 95%)

| + candles | n | media (pts) | IC95 inf | IC95 sup | t |
|---|---|---|---|---|---|
| 1 | 124 | 32.1 | -36.5 | 100.7 | 0.92 |
| 2 | 124 | -11.5 | -124.1 | 101.1 | -0.20 |
| 3 | 124 | 10.9 | -92.5 | 114.2 | 0.21 |
| 4 | 124 | -6.6 | -121.3 | 108.0 | -0.11 |
| 6 | 124 | -67.1 | -185.6 | 51.5 | -1.11 |
| 8 | 124 | -79.3 | -210.3 | 51.6 | -1.19 |
| 10 | 124 | -66.5 | -217.2 | 84.3 | -0.86 |

Leitura: o `MaxBarras` do robo deve ficar onde a curva para de subir (ou o IC inferior ja nao e positivo).

**G1** (existe horizonte <= 6 candles com IC95 inferior > 0 e media > custo ida-e-volta de 15 pts): **FALHOU**

## Replicacao das 10 variantes do E3 (ja com a correcao da sequencia fantasma e a regra do ultimo candle)

| var | n | PnL | win% | PF | edge_p | DD | anos+ | PnL c/ custo | PF c/ custo | edge_p c/ custo |
|---|---|---|---|---|---|---|---|---|---|---|
| v20_01 | 201 | -3439 | 45.3 | 0.89 | -9.6 | 5670 | 3/7 | -6484 | 0.81 | -12.2 |
| v20_02 | 201 | -2087 | 44.8 | 0.93 | -8.4 | 5248 | 3/7 | -5852 | 0.83 | -11.5 |
| v20_03 | 57 | 2139 | 52.6 | 1.29 | -7.3 | 1770 | 5/6 | 1564 | 1.20 | -8.1 |
| v20_04 | 224 | -2950 | 43.8 | 0.91 | -8.8 | 5269 | 3/7 | -5687 | 0.83 | -10.9 |
| v20_05 | 124 | -2050 | 47.6 | 0.90 | -11.2 | 4609 | 4/7 | -3380 | 0.84 | -13.1 |
| v20_06 | 485 | -7421 | 45.8 | 0.90 | -7.0 | 10084 | 2/7 | -13411 | 0.83 | -9.0 |
| v20_07 | 201 | -206 | 42.8 | 0.99 | -6.8 | 5504 | 4/7 | -3521 | 0.90 | -9.3 |
| v20_08 | 121 | -2535 | 45.5 | 0.85 | -12.7 | 4274 | 2/6 | -3920 | 0.78 | -14.7 |
| v20_09 | 102 | 6536 | 56.9 | 1.55 | 1.3 | 1440 | 6/7 | 5486 | 1.44 | -0.6 |
| v20_10 | 201 | -3439 | 45.3 | 0.89 | -9.6 | 5670 | 3/7 | -6484 | 0.81 | -12.2 |

Compare com a tabela do ESTATISTICA.md (E3): a diferenca e o efeito da correcao do FIX1, da regra do ultimo candle e do gap no stop.

## G2 - Candidato com custos

| criterio | valor | minimo | ok |
|---|---|---|---|
| PF | 1.44 | >= 1.20 | sim |
| edge_p (Wilson - breakeven, pp) | -0.63 | > 0.0 | NAO |
| n trades | 102 | >= 100 | sim |
| anos positivos | 6/7 | >= 80% | sim |
| drawdown R$/contrato | 307.0 | < 3000 | sim |

Trades por ano: **17.7** (1.5 por mes). Resultado medio: 53.8 pts (R$ 10.76) por trade; no ano ~R$ 191 por contrato.
Saidas: {'TP': 48, 'SL': 37, 'TEMPO': 2, 'JANELA': 15, 'BE': 0}. Maior sequencia de perdas: 4. Por ano (pts): {2020: 355, 2021: 71, 2022: 2165, 2023: 939, 2024: 1480, 2025: 986, 2026: -510}

> **Frequencia baixa (17.7 trades/ano).** Com tao poucos trades a evidencia leva anos para acumular e os alertas de 'zero trades em 3 semanas' do manual de operacao disparam sem motivo. Veja o capitulo de portfolio em FORCA_ROBO_MODULAR.md.

### Grade de payoff (candidato x SL x RR x max barras), custos base

| SL | TP | RR | max barras | n | win% | PF | exp (pts/trade) | edge_p | DD R$ | anos+ |
|---|---|---|---|---|---|---|---|---|---|---|
| 255 | 130 | 0.51 | 4 | 103 | 68.9 | 1.05 | 4.1 | -8.4 | 360 | 4/7 |
| 255 | 130 | 0.51 | 6 | 103 | 68.9 | 1.05 | 4.1 | -8.4 | 360 | 4/7 |
| 255 | 130 | 0.51 | 8 | 103 | 68.9 | 1.05 | 4.1 | -8.4 | 360 | 4/7 |
| 255 | 190 | 0.75 | 4 | 103 | 61.2 | 1.14 | 13.4 | -6.6 | 275 | 4/7 |
| 255 | 190 | 0.75 | 6 | 103 | 62.1 | 1.14 | 13.9 | -6.5 | 275 | 4/7 |
| 255 | 190 | 0.75 | 8 | 103 | 62.1 | 1.16 | 15.3 | -6.2 | 275 | 4/7 |
| 255 | 255 | 1.00 | 4 | 103 | 55.3 | 1.17 | 19.1 | -5.7 | 314 | 5/7 |
| 255 | 255 | 1.00 | 6 | 103 | 56.3 | 1.17 | 19.7 | -5.7 | 314 | 5/7 |
| 255 | 255 | 1.00 | 8 | 103 | 56.3 | 1.19 | 21.7 | -5.3 | 314 | 5/7 |
| 255 | 305 | 1.20 | 4 | 103 | 51.5 | 1.19 | 22.7 | -5.2 | 252 | 5/7 |
| 255 | 305 | 1.20 | 6 | 103 | 52.4 | 1.19 | 23.3 | -5.2 | 252 | 5/7 |
| 255 | 305 | 1.20 | 8 | 103 | 52.4 | 1.20 | 24.1 | -5.0 | 252 | 5/7 |
| 255 | 380 | 1.49 | 4 | 102 | 47.1 | 1.22 | 28.4 | -4.6 | 249 | 6/7 |
| 255 | 380 | 1.49 | 6 | 102 | 48.0 | 1.22 | 28.9 | -4.5 | 249 | 6/7 |
| 255 | 380 | 1.49 | 8 | 102 | 48.0 | 1.23 | 29.7 | -4.4 | 249 | 6/7 |
| 255 | 510 | 2.00 | 4 | 102 | 37.3 | 0.95 | -8.2 | -10.0 | 552 | 5/7 |
| 255 | 510 | 2.00 | 6 | 102 | 38.2 | 0.94 | -8.7 | -10.2 | 583 | 5/7 |
| 255 | 510 | 2.00 | 8 | 102 | 38.2 | 0.95 | -7.8 | -10.1 | 583 | 5/7 |
| 300 | 150 | 0.50 | 4 | 103 | 68.9 | 1.11 | 10.1 | -7.2 | 359 | 5/7 |
| 300 | 150 | 0.50 | 6 | 103 | 69.9 | 1.13 | 11.7 | -6.8 | 359 | 5/7 |
| 300 | 150 | 0.50 | 8 | 103 | 69.9 | 1.13 | 11.7 | -6.8 | 359 | 5/7 |
| 300 | 225 | 0.75 | 4 | 103 | 63.1 | 1.27 | 28.3 | -4.0 | 284 | 5/7 |
| 300 | 225 | 0.75 | 6 | 103 | 64.1 | 1.27 | 28.9 | -3.9 | 284 | 5/7 |
| 300 | 225 | 0.75 | 8 | 103 | 64.1 | 1.29 | 30.6 | -3.6 | 284 | 5/7 |
| 300 | 300 | 1.00 | 4 | 103 | 60.2 | 1.48 | 52.9 | -0.0 | 217 | 5/7 |
| 300 | 300 | 1.00 | 6 | 103 | 61.2 | 1.48 | 53.5 | 0.0 | 217 | 5/7 |
| 300 | 300 | 1.00 | 8 | 103 | 61.2 | 1.49 | 54.4 | 0.2 | 217 | 5/7 |
| 300 | 360 | 1.20 | 4 | 102 | 55.9 | 1.44 | 53.5 | -0.7 | 307 | 6/7 |
| 300 | 360 | 1.20 | 8 | 102 | 56.9 | 1.45 | 54.7 | -0.5 | 307 | 6/7 |
| 300 | 450 | 1.50 | 4 | 102 | 51.0 | 1.41 | 55.3 | -1.0 | 294 | 6/7 |
| 300 | 450 | 1.50 | 6 | 102 | 51.0 | 1.37 | 50.4 | -1.8 | 299 | 6/7 |
| 300 | 450 | 1.50 | 8 | 102 | 51.0 | 1.37 | 51.3 | -1.7 | 298 | 6/7 |
| 300 | 600 | 2.00 | 4 | 101 | 42.6 | 1.10 | 15.2 | -7.0 | 595 | 5/7 |
| 300 | 600 | 2.00 | 6 | 101 | 42.6 | 1.10 | 15.4 | -7.0 | 537 | 5/7 |
| 300 | 600 | 2.00 | 8 | 101 | 42.6 | 1.12 | 18.6 | -6.5 | 535 | 5/7 |
| 345 | 170 | 0.49 | 4 | 103 | 70.9 | 1.23 | 21.9 | -5.0 | 372 | 5/7 |
| 345 | 170 | 0.49 | 6 | 103 | 71.8 | 1.25 | 23.7 | -4.6 | 372 | 5/7 |
| 345 | 170 | 0.49 | 8 | 103 | 71.8 | 1.25 | 23.7 | -4.6 | 372 | 5/7 |
| 345 | 260 | 0.75 | 4 | 103 | 64.1 | 1.38 | 43.2 | -2.0 | 338 | 5/7 |
| 345 | 260 | 0.75 | 6 | 103 | 65.0 | 1.38 | 43.8 | -1.9 | 338 | 5/7 |
| 345 | 260 | 0.75 | 8 | 103 | 65.0 | 1.40 | 45.8 | -1.6 | 338 | 5/7 |
| 345 | 345 | 1.00 | 4 | 103 | 57.3 | 1.32 | 41.8 | -2.8 | 372 | 5/7 |
| 345 | 345 | 1.00 | 6 | 103 | 58.3 | 1.32 | 42.1 | -2.8 | 372 | 5/7 |
| 345 | 345 | 1.00 | 8 | 103 | 58.3 | 1.33 | 43.0 | -2.7 | 372 | 5/7 |
| 345 | 415 | 1.20 | 4 | 102 | 55.9 | 1.46 | 63.0 | -0.3 | 350 | 7/7 |
| 345 | 415 | 1.20 | 6 | 102 | 55.9 | 1.41 | 57.0 | -1.2 | 350 | 7/7 |
| 345 | 415 | 1.20 | 8 | 102 | 55.9 | 1.41 | 57.9 | -1.1 | 350 | 7/7 |
| 345 | 520 | 1.51 | 4 | 101 | 47.5 | 1.14 | 22.8 | -6.2 | 456 | 6/7 |
| 345 | 520 | 1.51 | 6 | 101 | 47.5 | 1.11 | 18.7 | -6.8 | 464 | 6/7 |
| 345 | 520 | 1.51 | 8 | 101 | 47.5 | 1.12 | 19.7 | -6.6 | 464 | 6/7 |
| 345 | 690 | 2.00 | 4 | 101 | 44.6 | 1.10 | 17.0 | -7.0 | 498 | 5/7 |
| 345 | 690 | 2.00 | 6 | 101 | 44.6 | 1.08 | 14.4 | -7.3 | 588 | 5/7 |
| 345 | 690 | 2.00 | 8 | 101 | 44.6 | 1.10 | 17.7 | -6.9 | 588 | 5/7 |
| 405 | 200 | 0.49 | 4 | 103 | 69.9 | 1.27 | 28.2 | -4.3 | 309 | 5/7 |
| 405 | 200 | 0.49 | 6 | 103 | 70.9 | 1.27 | 28.7 | -4.2 | 309 | 5/7 |
| 405 | 200 | 0.49 | 8 | 103 | 70.9 | 1.29 | 30.2 | -4.0 | 309 | 5/7 |
| 405 | 305 | 0.75 | 4 | 103 | 63.1 | 1.35 | 45.0 | -2.4 | 395 | 5/7 |
| 405 | 305 | 0.75 | 6 | 103 | 64.1 | 1.37 | 47.3 | -2.1 | 395 | 5/7 |
| 405 | 305 | 0.75 | 8 | 103 | 64.1 | 1.38 | 48.2 | -2.0 | 395 | 5/7 |
| 405 | 405 | 1.00 | 4 | 102 | 55.9 | 1.30 | 45.9 | -3.1 | 428 | 5/7 |
| 405 | 405 | 1.00 | 6 | 102 | 56.9 | 1.31 | 46.1 | -3.0 | 428 | 5/7 |
| 405 | 405 | 1.00 | 8 | 102 | 56.9 | 1.31 | 47.1 | -2.9 | 428 | 5/7 |
| 405 | 485 | 1.20 | 4 | 102 | 50.0 | 1.13 | 22.3 | -6.5 | 656 | 4/7 |
| 405 | 485 | 1.20 | 6 | 102 | 50.0 | 1.10 | 16.5 | -7.3 | 618 | 5/7 |
| 405 | 485 | 1.20 | 8 | 102 | 50.0 | 1.10 | 17.5 | -7.1 | 617 | 5/7 |
| 405 | 610 | 1.51 | 4 | 101 | 44.6 | 0.98 | -4.5 | -9.9 | 687 | 5/7 |
| 405 | 610 | 1.51 | 6 | 101 | 44.6 | 0.97 | -5.1 | -10.0 | 630 | 5/7 |
| 405 | 610 | 1.51 | 8 | 101 | 44.6 | 0.99 | -1.9 | -9.6 | 628 | 5/7 |
| 405 | 810 | 2.00 | 4 | 101 | 44.6 | 1.02 | 4.2 | -8.8 | 749 | 5/7 |
| 405 | 810 | 2.00 | 6 | 101 | 43.6 | 0.98 | -4.6 | -9.9 | 812 | 4/7 |
| 405 | 810 | 2.00 | 8 | 101 | 43.6 | 1.01 | 1.6 | -9.1 | 809 | 4/7 |

## G3 - Teste de direcao embaralhada, corrigido para K = 81 variacoes olhadas

H0: o lado escolhido pelo gatilho nao tem informacao (moeda justa), dado o mesmo momento de entrada. O p ajustado compara o candidato com o MELHOR de K sob H0.

| variante | n | media liq. (pts) | t | p bruto | p ajustado (max-T) |
|---|---|---|---|---|---|
| g_sl300_rr1.00_mb8 | 103 | 54.4 | 1.97 | 0.0010 | 0.0210 |
| g_sl300_rr1.00_mb6 | 103 | 53.5 | 1.93 | 0.0010 | 0.0225 |
| g_sl300_rr1.00_mb4 | 103 | 52.9 | 1.91 | 0.0010 | 0.0245 |
| g_sl345_rr1.20_mb4 | 102 | 63.0 | 1.81 | 0.0110 | 0.0300 |
| g_sl300_rr1.20_mb8 | 102 | 54.7 | 1.79 | 0.0020 | 0.0315 |
| CANDIDATO (candidato) | 102 | 53.8 | 1.76 | 0.0025 | 0.0315 |
| g_sl300_rr1.20_mb4 | 102 | 53.5 | 1.75 | 0.0025 | 0.0345 |
| g_sl345_rr1.20_mb8 | 102 | 57.9 | 1.66 | 0.0130 | 0.0435 |
| g_sl345_rr0.75_mb8 | 103 | 45.8 | 1.65 | 0.0085 | 0.0435 |
| g_sl345_rr1.20_mb6 | 102 | 57.0 | 1.63 | 0.0145 | 0.0445 |
| g_sl300_rr1.50_mb4 | 102 | 55.3 | 1.62 | 0.0015 | 0.0470 |
| g_sl345_rr0.75_mb6 | 103 | 43.8 | 1.58 | 0.0105 | 0.0545 |

Candidato: p bruto 0.0025 | p ajustado pelas 81 variacoes olhadas 0.0315 | se voce olhou ~50 variacoes no total (Sidak sobre o p bruto): 0.118

**G3** (p ajustado <= 0.10): **PASSOU**

## G4 - Walk-forward (o procedimento 'escolher o melhor' funciona fora da amostra?)

| ano de teste | variante escolhida (so com anos anteriores) | n | PnL (pts) |
|---|---|---|---|
| 2023 | g_sl300_rr1.50_mb4 | 9 | 206.0 |
| 2024 | g_sl300_rr1.50_mb4 | 16 | 517.0 |
| 2025 | g_sl300_rr1.20_mb8 | 37 | 992.0 |
| 2026 | g_sl300_rr1.00_mb8 | 9 | -395.0 |

Out-of-sample agregado: n=71 | PnL 1320 pts | win 50.7% | PF 1.14 | expectativa 18.6 pts/trade | anos+ 3/4

**G4** (OOS: expectativa > 0, PF >= 1.0, metade dos anos positivos): **PASSOU**

## G5 - Risco de operar

Horizonte: 1 ano = 18 trades (a frequencia observada) | 1 contrato(s) | capital R$ 10000 | risco por trade R$ 60 (0.60%)

| cenario | P(prejuizo no periodo) | P(DD>=10%) | P(DD>=20%) | P(DD>=50%) | resultado p5 / p50 / p95 (R$) | DD p50 / p95 / p99 (R$) |
|---|---|---|---|---|---|---|
| bootstrap dos trades | 24% | 0% | 0% | 0.0% | -231 / 190 / 617 | 189 / 389 / 518 |
| incerteza de p (Beta) | 23% | 0% | 0% | 0.0% | -191 / 166 / 641 | 170 / 392 / 547 |
| estresse: -15 pts por trade | 30% | 0% | 0% | 0.0% | -296 / 146 / 564 | 198 / 427 / 555 |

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
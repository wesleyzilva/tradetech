# FORCA — Robô modular: como construir, validar e operar

**WIN primeiro, outros ativos depois · versão 1.0 · 02/12/2026**

Pacote: `forca_lab.py` (laboratório), `FORCA_WIN_V21.ntsl` (robô), `perfil_WIN.json` e `perfil_WDO.json` (perfis de ativo) e este manual.
Onde este manual divergir de `FORCA_WIN_ESTATISTICA.md`, `FORCA_WIN_MANUAL_OPERACAO.md` ou do livro, vale este (lista no cap. 13).

## Sumário

0. Leia primeiro
1. A arquitetura: dez módulos e um laboratório
2. "Ganhar pouco e sempre": o que a matemática permite
3. M0 · Perfil do ativo (e como trocar de ativo)
4. Dados
5. M2 · Motor
6. M1, M3 e M4 · Calendário, contexto e gatilho
7. M5 · Payoff e saída
8. M6 · Risco e dimensionamento
9. Os portões G0 a G7
10. O robô V21 (M7 a M9)
11. Operação e monitoramento
12. Portfólio de módulos
13. Correções aos documentos anteriores
14. Roteiro de 90 dias

Apêndices: A Comandos do laboratório · B Fatos da plataforma (NTSL) · C Calendário 2026–2027 · D Rastreabilidade dos números · E Glossário

### Etiquetas de evidência

Toda afirmação importante leva uma etiqueta. Se não tem etiqueta, é definição ou decisão de projeto.

| etiqueta | significa |
|---|---|
| `[REP]` | número que você reportou (resumo do backtest do candidato v20_09; anterior à correção FIX1 e **sem custos**) |
| `[DER]` | conta feita por mim a partir de `[REP]` (comando `matematica`; é aproximação) |
| `[LAB]` | verificado pelo autoteste do laboratório. Prova a **máquina**, não o mercado: os dados do teste são sintéticos |
| `[NTSL]` | verificado no manual oficial da Nelogica (v4.7, 14/10/2026) |
| `[HIP]` | hipótese. Ninguém testou |
| `[?]` | não verificado: precisa ser confirmado na sua plataforma ou nos seus dados |

---

## 0. Leia primeiro

### O que você pediu

Um robô completo, com todas as etapas, em que você troque o que for preciso conforme o ativo analisado. Foco no WIN. Código o mais operacionalizável possível, sempre a favor da probabilidade e com perdas reduzidas: "ganhar pouco e sempre" e/ou entrar com risco/retorno interessante.

### O que está pronto

| item | o que é | para que serve |
|---|---|---|
| `forca_lab.py` | laboratório em Python (só biblioteca padrão) | analisa os seus CSVs do Profit, aplica os portões G0–G5, gera o relatório e a lista de trades esperada do robô |
| `perfil_WIN.json`, `perfil_WDO.json` | perfil de ativo (M0) | um arquivo por ativo; o WDO é só modelo, **não validado** |
| `FORCA_WIN_V21.ntsl` | robô modular para o Profit | o código executável; cada bloco é um módulo |
| este manual | método, decisões, matemática, operação | para refazer ou trocar qualquer camada sem quebrar as outras |

### Veredito honesto

1. **O robô existe; a prova de que ele ganha ainda não.** Nada está aprovado para dinheiro real (o `NORTH_STAR.md` continua valendo). O candidato (4 candles fortes seguidos, janela 9–12h, stop 300 / alvo 360 pts, saída em até 6 candles) reportou n=101, acerto 57,4%, PF 1,69, +7.378 pts — mas antes da correção FIX1, sem custos, e escolhido entre dezenas de variantes `[REP]`.
2. **Quanto rende** `[DER]`: 73 pts por trade ≈ R$ 14,6 por contrato; **19 trades por ano** (não 52); ≈ R$ 280 por ano por contrato antes dos custos (2,8% de R$ 10 mil) e ≈ R$ 240 com 10 pts de custo por trade. É pouco por construção: o stop é de R$ 60 por trade.
3. **Custo é o ponto fraco** `[DER]`. O critério de aprovação (`edge_p > 0`) some quando o custo chega a ~19 pts por trade; o cenário `base` do laboratório custa de 10 a 20 pts por trade, perto de 15 em média. Estamos perto do limite: o resultado dos seus CSVs pode cair de qualquer lado.
4. **A evidência é um indício, não uma prova** `[DER]`. p bruto (unilateral) 0,004; corrigido pelas variantes testadas: K=10 → 0,04, K=50 → 0,18, K=100 → 0,33. O laboratório usa K=81 por padrão. Com 19 trades por ano, confirmar o robô sozinho leva anos, e o próprio portão tem pouco poder nessa frequência: em mundos sintéticos com edge parecido com o reportado, o laboratório aprovou 10 de 20 `[LAB]` (cap. 9.5).
5. **"Ganhar pouco e sempre" não vem de encurtar o alvo.** Alvo curto sobe a taxa de acerto, mas sobe o ponto de equilíbrio junto e deixa o custo fixo comer o resto (cap. 2). "Sempre" é frequência vezes independência: soma de módulos validados, cada um com o seu edge (cap. 12). Hoje existe um só.
6. **O que a arquitetura entrega:** um lugar para cada decisão, um portão para cada mudança e um robô cujo comportamento você confere contra o laboratório trade a trade (`espelho`).

### O que depende de você

| # | passo | por quê |
|---|---|---|
| 1 | rodar `python forca_lab.py tudo --perfil WIN --dados <seus CSVs> --saida relatorio.md` (ou anexar os CSVs na conversa) | o computador não estava ligado à sessão: **não li os seus dados**. Todos os números do WIN neste manual vêm do resumo que você reportou |
| 2 | colar o `FORCA_WIN_V21.ntsl` no Profit, compilar e rodar 1 pregão com `ModoDiagnostico(true)` | **não compilei o NTSL**: só conferi a estrutura e reproduzi a lógica em Python. O console responde três perguntas que o manual da plataforma não responde (cap. 10) |
| 3 | só então simulador, depois 1 contrato | roteiro no cap. 14 |

### Limites desta entrega

- Os testes do laboratório usam dados sintéticos: provam que a **máquina** mede certo (raramente inventa edge quando não existe; detecta quando existe e há trades suficientes), não que o **mercado** tem edge `[LAB]`.
- Custos e slippage nunca foram modelados nos números que você me passou. O laboratório traz quatro cenários; o real só aparece no G7.
- A frequência de 19 trades por ano supõe que os 47.787 candles sejam ~5,3 anos de pregões completos. Se os seus dados cobrem 2020–2026 com dias incompletos, a frequência real é de 15 a 17 por ano e as contas anuais encolhem 12–20% `[?]` (cap. 4.4).
- O preenchimento do alvo (limite) é otimista: o laboratório considera executado quando o preço toca. Na corretora precisa passar `[?]`.
- Calendário de feriados e vencimentos cobre 2026 e 2027 e precisa ser conferido com o calendário oficial da B3 `[?]`.

---

## 1. A arquitetura: dez módulos e um laboratório

### 1.1 O desenho

```
 CSV do Profit ─► G0 dados ─► M2 motor F ─► M4 gatilho (sequência) ─► M5 payoff / saída
                                  ▲                  ▲                       │
                         M0 perfil do ativo   M3 contexto (M1 calendário)    ▼
                                                                     simulador do laboratório
                                                                              │
          G1 fatos · G2 payoff com custo · G3 nulo ajustado · G4 walk-forward · G5 risco
                                                                              │
                                               relatório ─► parâmetros do robô
                                                                              │
              espelho (Python) ◄─ mesma máquina de estados ─► V21 (NTSL)
                                                                              │
                                        G6a replay · G6b simulador · G7 1 contrato
```

A ideia central: **uma camada muda, as outras não**. Cada módulo tem um contrato simples (o que entra, o que sai). O laboratório e o robô têm os mesmos módulos com os mesmos nomes, para que o que foi medido seja o que roda.

### 1.2 Os módulos

| módulo | pergunta | entra → sai | no laboratório | no robô V21 | muda com o ativo? |
|---|---|---|---|---|---|
| **M0** Perfil do ativo | que ativo é este? | — → valor do ponto, tick, janela, SL/TP, custos | `Perfil` (JSON) | inputs `TipoAtivo`, `TickPontos`, `PontoValorReais` | **sim** — único lugar que deve mudar |
| **M1** Calendário | que dias existem? | ano → listas de datas | `calendario` (gera o NTSL) | funções `EhFeriadoBR`, `EhFeriadoUS`, `EhDiaParcial`, `EhVencimentoWIN/WDO` | regra de vencimento sim; **renovar todo ano** |
| **M2** Motor | o candle teve convicção? | OHLCV → F ∈ [−100, 100] | `MOTORES["forca_ma"]` | bloco M2 | pode trocar de motor |
| **M3** Contexto | hoje é dia (ou regime) de operar? | data → dia seguro, peso | `ctx_*`, `S.ok` | bloco M3, `fMultContexto` | sim |
| **M4** Gatilho | houve a sequência? | F → lado (+1, −1, 0) no fechamento | `sequencias()` | `iSeqCompra`, `iSeqVenda` | parâmetros por ativo |
| **M5** Payoff e saída | onde sair? | entrada → stop, alvo, tempo, break-even | `simular()` | bloco M5 + M7 | por ativo |
| **M6** Risco | quanto e quando parar? | capital, stop → quantidade, limites | `kelly`, `risco` | bloco M6 | por conta |
| **M7** Execução | como mandar a ordem? | decisões → ordens | `espelho` | `BuyAtMarket`, `ToCover` | específico da plataforma |
| **M8** Alertas | como me avisar? | zona de força → som e cor | — | bloco M8 | não |
| **M9** Diagnóstico | o robô faz o que penso? | estado → console | — | linha `[DIAG]` | não |

### 1.3 Seis regras da arquitetura

1. **Um número, um lugar.** Todo parâmetro está em M0 ou nos inputs do bloco do módulo. Nenhum número solto no meio do código.
2. **Laboratório e robô fazem a mesma conta.** O `espelho` roda a máquina de estados do NTSL em Python e foi conferido contra o simulador: 6 configurações × 3 cenários de custo (3.415 trades somando os três custos), 0 diferenças `[LAB]`. Num teste de mutação feito à parte, 5 de 6 defeitos plantados no espelho foram pegos (o sexto era um comando redundante).
3. **Todo filtro nasce como peso, não como porteira.** Porteira binária de média móvel já foi reprovada (V21 e V26). O gancho `fMultContexto` existe, vale 1,0 e só muda depois de passar nos portões.
4. **Parâmetro novo é variação nova.** Cada parâmetro que você ajusta entra na contagem K do teste de seleção (cap. 9). "Alargar ajuda; encurtar e adicionar parâmetro destroem" é a lição das famílias V21–V27.
5. **O robô só reduz trades em relação ao laboratório.** Limites de risco e travas desligam operações; nunca criam operações que o laboratório não mediu.
6. **Mudou algo, volta ao portão.** Alterar parâmetro de referência no robô sem rodar o laboratório faz o robô se recusar a operar (trava `ConfirmoValidacaoLab`, cap. 10).

---

## 2. "Ganhar pouco e sempre": o que a matemática permite

Esta é a parte do pedido em que a resposta honesta é diferente da resposta confortável. Vale ler antes de mexer em qualquer alvo.

### 2.1 Três formas de querer a mesma coisa

| perfil | o que é | o que precisa ser verdade |
|---|---|---|
| **A · ganhar pouco e sempre** | alvo curto (TP ≤ 0,5 × SL), acerto de 70–80% | os preços precisam andar o alvo curto **muito** mais vezes do que andam o stop |
| **B · risco/retorno interessante** | alvo ≥ stop (TP/SL de 1,0 a 1,5), acerto de 55–60% | o acerto observado precisa ficar acima do ponto de equilíbrio com folga para os custos |
| **C · portfólio** | vários módulos B independentes | cada módulo tem edge próprio; os resultados não andam juntos |

O candidato atual é um perfil B (TP/SL nominal 1,2; realizado 1,25) `[DER]`.

### 2.2 A conta que decide

Com custo `c` por trade (em pontos), o ponto de equilíbrio da taxa de acerto é

```
p* = (SL + c) / (SL + TP)        expectativa por trade = p·TP − (1−p)·SL − c
```

Encurtar o alvo derruba `p*`? Não: **sobe**. Para o mesmo stop de 300 pts e 10 pts de custo:

| TP | TP/SL | p* (equilíbrio) |
|---|---|---|
| 450 | 1,50 | 41,3% |
| 360 | 1,20 | 47,0% |
| 300 | 1,00 | 51,7% |
| 225 | 0,75 | 59,0% |
| 150 | 0,50 | 68,9% |
| 99 | 0,33 | 77,7% |

Ganhar pouco e sempre quer dizer acertar quase sempre. Para isso o preço precisa ser muito previsível no curtíssimo prazo.

### 2.3 O modelo de deriva `[ILUSTRATIVO]`

Para ver o mecanismo (não para medir o WIN), o laboratório simula uma deriva simples depois do gatilho: cada candle de 15 min tem retorno N(μ, σ), com μ caindo 40% a cada candle. Mesma "verdade", payoffs diferentes (comando `modelo`):

| TP/SL | TP (pts) | acerto (resultado > 0) | equilíbrio com custo | **margem (pp)** | expectativa por trade (pts) | PF | candles em posição |
|---|---|---|---|---|---|---|---|
| 0,33 | 99 | 75,5% | 77,7% | **−2,2** | 2,2 | 1,03 | 2,6 |
| 0,50 | 150 | 69,4% | 68,9% | **+0,5** | 18,9 | 1,25 | 3,2 |
| 0,75 | 225 | 61,1% | 59,0% | **+2,1** | 30,4 | 1,35 | 4,1 |
| 1,00 | 300 | 57,7% | 51,7% | **+6,0** | 39,2 | 1,41 | 4,6 |
| 1,20 | 360 | 56,0% | 47,0% | **+9,0** | 42,6 | 1,44 | 4,9 |
| 1,50 | 450 | 55,5% | 41,3% | **+14,2** | 53,5 | 1,56 | 5,2 |

Leitura: o acerto sobe de 56% para 75% quando o alvo encolhe, parece melhor, e a margem sobre o equilíbrio vira negativa. A expectativa por trade cai de 42,6 para 2,2 pts. Os 10 pts de custo, fixos por trade, pesam cada vez mais.

### 2.4 Por que o gatilho escasso piora isso

Resultado esperado no ano = número de trades × expectativa por trade (identidade de Wald). Com **19 trades por ano** `[DER]`, encurtar o alvo não cria nenhum trade novo: só diminui a expectativa de cada um. O único jeito de ganhar mais vezes é ter mais gatilhos, e afrouxar o gatilho deste robô (menos de 4 candles fortes) já foi testado e dilui o edge `[REP]`.

**A sua própria história confirma o mecanismo `[REP]`:** nas versões V11 a V13 a calibração de win%/RR fez o acerto subir e o RR cair para 1,0, com edge zero; no V27 (scalp curto, stop menor, mais contratos) o edge ficou em −21 pts e 2026 perdeu 2.100 pts. É o que a tabela da seção 2.3 prevê: acerto sobe, margem some.

### 2.5 O que vale tentar, em ordem

1. **Perfil B como está.** É o que o resumo reportado sustenta. Rodar o laboratório com os seus CSVs diz se ele sobrevive aos custos (G2 com `base` e com `duro`).
2. **Variar o payoff na grade, com custo `duro`.** `python forca_lab.py grade --perfil WIN --dados ... --custo duro --rr 0.5,0.75,1,1.2,1.5` mostra cada célula com PF, `edge_p`, anos positivos. Escolha por **planalto** (as células vizinhas também funcionam), nunca pelo pico.
3. **Perfil A só se uma célula com TP/SL < 1 passar G2 sob `duro` e sobreviver ao G3 contando todas as células olhadas** (cap. 9). Se não passar, não existe "ganhar pouco" neste gatilho.
4. **Perfil C: mais módulos independentes** (cap. 12). É a única rota para mais frequência sem diluir o edge.

### 2.6 O que não entra no robô, de propósito

- **Aumentar a mão depois de perder, ou "segurar até voltar":** transformam muitas vitórias pequenas em uma perda grande e deixam a cauda do prejuízo sem limite.
- **Meta diária de ganho (parar no lucro):** não cria edge e corta a cauda positiva de uma estratégia que depende de poucos trades grandes. Não há evidência a favor.
- **Reversão de posição e mais de uma posição:** o robô tem uma posição por vez, uma ordem por vez.

---

## 3. M0 · Perfil do ativo (e como trocar de ativo)

### 3.1 O perfil

Tudo o que muda de um ativo para outro mora em **um arquivo JSON**. O laboratório lê o arquivo; o robô tem os mesmos valores nos inputs do bloco M0. Para ver o perfil de partida: `python forca_lab.py exportar-perfil WIN --saida perfil_WIN.json`.

| campo | significado | WIN | WDO (modelo, **não validado**) |
|---|---|---|---|
| `nome` | rótulo | WIN | WDO |
| `ativo_tipo` | regra de vencimento: `WIN`, `WDO` ou `NENHUM` | WIN | WDO |
| `ponto_rs` | R$ por ponto e por contrato | 0,20 | 10,00 |
| `tick` | menor variação de preço (pts) | 5 | 0,5 |
| `barra_min` | duração do candle | 15 | 15 |
| `janela` | [início, fim) em horas, pela **abertura** do candle | 9–12 | 9–12 (placeholder) |
| `motor`, `motor_prm` | motor e parâmetros (`periodo_vol` 20, `corte` 70, `corte_intenso` 85) | `forca_ma` | `forca_ma` (a calibrar) |
| `n_fortes` | candles fortes seguidos para o gatilho | 4 | 4 (placeholder) |
| `sl`, `tp`, `maxbar` | stop e alvo (pts), saída por tempo (candles) | 300 / 360 / 6 | 5,0 / 6,0 / 6 (placeholders) |
| `be_gatilho`, `be_offset` | break-even (0 = desligado) | 0 / 0 | 0 / 0 |
| `bloqueio_emenda` | candles bloqueados depois de trocar de contrato/fonte | 20 | 20 |
| `usar_feriado_us` | feriado americano bloqueia o dia | não | sim |
| `usar_vencimento` | dia de vencimento bloqueia | sim | sim |
| `permite_ultima_barra` | replica o backtest antigo, que entrava no último candle da janela | não | não |
| `capital_rs`, `risco_pct`, `max_contratos` | dimensionamento (cap. 8) | 10.000 / 1% / 1 | idem |
| `colunas` | posição das colunas do CSV (1 = primeira) | data 1, hora 2, OHLC 3–6, volume 8 | idem |
| `aprovacao` | critérios fixados **antes** do resultado (cap. 9) | PF ≥ 1,2; `edge_p` > 0; n ≥ 100; ≥ 80% dos anos positivos; DD < R$ 3.000; p ajustado ≤ 0,10; PF do walk-forward ≥ 1,0; custo do gate `base` | idem |
| `notas` | texto livre | — | — |

### 3.2 Trocar de ativo, passo a passo

Os dez passos abaixo valem para o WDO e para qualquer outro ativo. A regra de parada está no passo 6.

| # | passo | comando ou ação |
|---|---|---|
| 1 | partir de um perfil existente | `python forca_lab.py exportar-perfil WIN --saida perfil_NOVO.json` |
| 2 | preencher o que é do ativo: `nome`, `ativo_tipo`, `ponto_rs`, `tick`, `janela`, `usar_feriado_us` | confira valor do ponto e tick no site da B3 |
| 3 | exportar o CSV do **contrato específico** (cap. 4) | gráfico de 15 min no Profit |
| 4 | olhar a saúde dos dados | `python forca_lab.py diag --perfil perfil_NOVO.json --dados novo.csv` |
| 5 | calibrar a escala | `python forca_lab.py calibrar --perfil perfil_NOVO.json --dados novo.csv` — dá o range mediano do candle na janela e uma grade de SL em múltiplos desse range |
| 6 | **perguntar se a sequência tem informação nesse ativo** | `python forca_lab.py fatos --perfil perfil_NOVO.json --dados novo.csv`. Se a curva de vida do edge não tem IC95 inferior > 0 acima do custo (G1), **pare**: o motor e o gatilho não valem para esse ativo |
| 7 | varrer o payoff com custo duro | `python forca_lab.py grade ... --custo duro --sls ... --rr 0.5,0.75,1,1.2,1.5 --mbs 4,6,8` |
| 8 | teste de seleção e walk-forward | `python forca_lab.py tudo --perfil perfil_NOVO.json --dados novo.csv --saida rel_novo.md` |
| 9 | espelhar no robô | trocar os inputs de M0, gerar o calendário do ativo, `ConfirmoValidacaoLab(true)` **só depois** do passo 8 |
| 10 | G6a, G6b, G7 | cap. 9 e 14 |

### 3.3 O que nunca se copia de um ativo para o outro

- **SL, TP e janela.** Pontos de um ativo não são pontos de outro: use a grade do `calibrar`.
- **O corte 70/85.** No WIN ele foi varrido por inteiro e 70 foi o pico `[REP]`. Em outro ativo é um parâmetro a calibrar, e cada valor testado conta no K.
- **O calendário.** O vencimento do WDO é o primeiro dia útil do mês; o do WIN é a quarta-feira mais próxima do dia 15 dos meses pares.
- **A conclusão.** "Funcionou no WIN" não prova nada no WDO. O que ajuda é o inverso: se a **mesma** regra mostrar o mesmo efeito em outro ativo sem ajuste, isso é evidência independente do mecanismo (cap. 12).

### 3.4 No robô

Para trocar de ativo no V21: `TipoAtivo`, `TickPontos`, `PontoValorReais`, `StopLoss`, `TakeProfit`, `HoraInicio`/`HoraFim`, `UsarFiltroFeriadoUS(true)` (WDO) e o calendário. Qualquer parâmetro diferente da referência V20 (inclusive `TipoAtivo` ≠ 1) **trava as ordens** até você marcar `ConfirmoValidacaoLab(true)` — de propósito: o robô recusa operar parâmetros que o laboratório não viu.

---

## 4. Dados

### 4.1 Formato aceito

CSV do Profit: separador `;`, ponto de milhar, vírgula decimal, data `dd/mm/aaaa` na coluna 1, hora `hh:mm` na coluna 2, OHLC nas colunas 3–6, quantidade na coluna 8. Pode vir em ordem decrescente; o cabeçalho é opcional. Vários arquivos: `--dados a.csv b.csv`. Para limitar datas de uma fonte: `arquivo.csv@2024-01-01@2025-06-30`.

### 4.2 Contrato específico ou WINFUT?

| situação | como usar | cuidado |
|---|---|---|
| um arquivo contínuo (WINFUT) | `--dados WINFUT.csv` | a emenda de contrato cria um salto de preço que não é movimento do mercado. `diag` lista os 8 maiores saltos; o dia de vencimento já é bloqueado pelo calendário |
| um arquivo por contrato (WINZ25, WING26 …) | recorte cada um na sua janela líquida: `WINZ25.csv@2025-10-20@2025-12-16 WING26.csv@2025-12-17@2026-02-17` | o laboratório bloqueia **20 candles** depois de cada troca de fonte (`bloqueio_emenda`) |
| **na operação** | o contrato vigente (ex.: WINZ26), nunca o WINFUT | o robô lê a série do ativo em que está |

### 4.3 O que o `diag` confere (G0)

| item | alerta quando |
|---|---|
| unidade | range mediano > 5% do preço (provável erro de separador decimal) |
| buracos | > 3% dos dias úteis sem nenhum candle |
| dias incompletos | dia com < 80% dos candles típicos |
| volume zero | qualquer candle (o motor usa volume) |
| **hora do CSV** | `primeiro_candle_tipico` deve ser a abertura (WIN: **09:00**), não o fechamento. Se vier 09:15, o CSV usa a hora de fechamento e a janela e a regra do último candle ficam deslocadas em 15 min |
| fontes | mais de uma: avisa os 20 candles bloqueados por emenda |

Conferência a olho, uma vez: abra um dia no gráfico do Profit e compare o candle das 09:00 com a linha "09:00" do CSV (abertura, máxima, mínima, fechamento, volume).

**G0 passa** quando não há alerta de unidade, os dias úteis sem dado são ≤ 3% e há mais de 5.000 candles.

### 4.4 Quanto dado

O candidato gera ~19 trades por ano `[DER]`: 5 anos ≈ 95–100 trades. Os 47.787 candles que você reportou são ~5,1 a 5,3 anos de pregão completo (36 candles por dia), não 3 `[DER]`. Menos que isso, o critério `n ≥ 100` do G2 não fecha, qualquer que seja o resultado (cap. 9).

**Atenção `[?]`:** os documentos descrevem os dados como "WINFUT 2020–2025 + WINQ26 fev–ago/2026". Se o período for esse, os 47.787 candles incluem dias incompletos e a frequência real é menor, de 15 a 17 trades por ano (101 trades em 6 a 6,6 anos). Todas as contas anuais deste manual encolhem 12–20% nesse caso. O `diag` e o `tudo` com os seus CSVs medem a frequência exata.

---

## 5. M2 · Motor

### 5.1 O cálculo

```
Massa      = (Fechamento − Abertura) / (Máxima − Mínima)          ∈ [−1, +1]
Aceleração = Volume / Média(20, Volume)                           (a média inclui o candle atual)
F          = Massa × Aceleração × 100, limitado a [−100, +100]
Zonas      = forte se |F| ≥ 70; intensa se |F| ≥ 85
```

F é "convicção do candle": corpo que ocupa a maior parte do range, com volume acima do normal. Candle comprador forte dá F positivo; vendedor forte, negativo. A média de volume inclui o candle atual: como a entrada é no **fechamento**, o candle já está completo, e o laboratório faz a mesma conta.

### 5.2 O que os dados dizem sobre F (Fatos A, B e C)

O comando `fatos` reproduz estas medidas nos seus CSVs. Referência (pré-correção `[REP]`, retorno do candle seguinte no lado do sinal):

| candles fortes seguidos | retorno médio do próximo candle | segue na direção |
|---|---|---|
| 1 | −7,9 pts | 47% |
| 2 | +12,6 pts | 50% |
| 3 | +31,3 pts | 57% |
| 4 ou mais | +29,4 pts | 59% |

- **Fato A — o edge está na sequência, não no candle isolado.** Um candle forte sozinho reverte um pouco; três ou quatro seguidos continuam. É por isso que o gatilho é 4 seguidos e a lista "Proibido" inclui entrar no primeiro candle forte.
- **Fato B — por hora.** `fatos` mostra o retorno por hora do candle do sinal sem restringir a janela, para você ver se a tarde se comporta diferente. A tarde foi testada e reprovada (V21–V27) `[REP]`.
- **Fato C — MFE e MAE** (quanto o trade andou a favor e contra) até 3, 6 e 10 candles. Dá a razão MFE/MAE que sustenta o payoff. Referência `[REP]`: MFE/MAE real de **1,03 a 1,08**: depois do gatilho o movimento a favor é só um pouco maior que o movimento contra. É por isso que RR 2:1 ou 3:1 não funciona (o alvo quase nunca é alcançado em 6 candles) e por isso o edge é fino e sensível a custo.
- **Curva de vida do edge:** retorno médio acumulado depois do gatilho, com IC95, por horizonte. **`maxbar` deve ficar onde a curva para de subir** (ou onde o IC inferior deixa de ser positivo).

### 5.3 Motores disponíveis e como trocar

| motor | o que faz | status |
|---|---|---|
| `forca_ma` | Massa × Aceleração, volume relativo à média dos últimos 20 candles | **o do candidato** |
| `forca_ma_hora` | aceleração relativa ao volume médio do **mesmo horário** nos 20 dias anteriores | candidato, não validado `[HIP]` |
| `corpo_atr` | corpo / (k × ATR), sem volume | candidato, não validado `[HIP]` |

**Contrato de um motor:** uma função `f(S, prm)` que devolve uma lista F, uma por candle, em [−100, +100], positivo = pressão compradora. Registre com `@motor("nome")` e escolha com `"motor": "nome"` no perfil.

**Regras para aceitar um motor novo:**

1. Passar o **G1 sozinho** (curva de vida do edge com IC95 inferior > 0 acima do custo) antes de qualquer discussão de payoff.
2. Não trazer parâmetros além de `corte`. Cada parâmetro entra no K.
3. Ser portável para NTSL com as funções que existem (o laboratório não gera NTSL do motor): reescreva o bloco M2 e confira com a tabela do `espelho --csv-candles` (cap. 10).
4. Se o motor novo substituir o atual no mesmo gatilho, **não** reaproveite SL/TP/janela otimizados para o anterior.

---

## 6. M1, M3 e M4 · Calendário, contexto e gatilho

### 6.1 O gatilho, em seis linhas

1. Em cada candle fechado, dentro da janela e em dia seguro: se F ≥ 70, a contagem de compra sobe 1; senão zera. Idem para venda com F ≤ −70.
2. Fora da janela, em dia inseguro ou na virada do dia: as duas contagens zeram.
3. Quando a contagem chega a **4** e não há posição aberta, entra a mercado **no fechamento** daquele candle (compra se for a de compra, venda se for a de venda).
4. Não entra no **último candle da janela**: o candle que abre às 11:45 fecha às 12:00 e o trade teria zero candles inteiros antes da saída por janela.
5. Não entra no candle em que uma posição acabou de sair (a próxima entrada possível é a do fechamento do candle seguinte).
6. Uma posição por vez, uma ordem por vez.

Janela, em horas pela **abertura** do candle: `[9:00, 12:00)`. O último candle que pode gerar entrada abre às 11:30 e fecha às 11:45.

### 6.2 Dia seguro (M3)

Um dia é inseguro, e o robô não conta nem opera, quando:

| regra | WIN | WDO | observação |
|---|---|---|---|
| sábado e domingo | sim | sim | |
| feriado da B3 | sim | sim | lista no apêndice C |
| dias parciais: Quarta de Cinzas (abre 13h), 24/12 e 31/12 | sim | sim | |
| feriado da NYSE | opcional (desligado) | **ligado** | o WDO anda com o dólar |
| dia de vencimento | quarta mais próxima do dia 15, meses pares | primeiro dia útil do mês | a liquidez migra para o contrato seguinte |

Estas regras são **prudência**, não resultado medido `[HIP]`: o laboratório aplica o mesmo calendário aos dados (candles de dia inseguro não geram sinal), então o que você mede já os inclui. O calendário foi gerado por código e conferido nos testes unitários contra a tabela de 2026 do V20.4 `[LAB]`, que **não é fonte oficial**; **precisa ser conferido com o calendário da B3 `[?]`**.

**Renovação:** `python forca_lab.py calendario --anos 2028 > calendario_2028.txt`. Cole as funções geradas no lugar do bloco "CALENDARIO GERADO" do NTSL (o bloco indica os anos). Depois de 31/12/2027 o filtro deixa de proteger **sem dar erro**: marque a renovação na agenda de novembro.

### 6.3 Contexto (M3): peso, não porteira

O laboratório aceita uma função de contexto `ctx(S, i, lado)` que devolve um peso `w`: `w = 0` bloqueia o trade, `w > 0` entra com esse peso. Existem duas prontas, usadas para replicar as dez variantes do E3:

- `ctx_sma_inclinada(per)`: preço do lado certo da média de `per` períodos e média inclinada na mesma direção;
- `ctx_volume_acima_media`: volume do candle do sinal acima da média.

No robô, o gancho é `fMultContexto` (vale 1,0): `0` não opera; acima de 0, multiplica a quantidade. **Atenção:** com `MaxContratos = 1` um peso entre 0 e 1 não muda nada (a quantidade mínima é 1). Peso só vale a pena com 2 contratos ou mais; com 1 contrato o contexto só atua como porteira.

**Porteira binária de média móvel foi reprovada (V21 e V26) `[REP]`.** Os contextos de médias móveis em vários tempos gráficos estão em `MEDIAS_MOVEIS_CONTEXTO_MACRO.md` como hipóteses `[HIP]`. Protocolo para testar um contexto novo:

1. Escreva o `ctx` no laboratório (uma função, sem parâmetros novos se possível).
2. Acrescente-o como variante em `preparar_universo` (o K sobe).
3. Compare PF, `edge_p` e anos positivos **com e sem** o contexto, nos mesmos dados.
4. Exija o G3 e o G4 contando o K novo.
5. Só então porte para o NTSL: como peso se houver 2 contratos ou mais; como porteira só se o G3 o sustentar.

### 6.4 Alertas (M8)

Som e cor a cada mudança de zona de F, o dia todo, **sem decidir nada** (mesmo fora da janela e em dia inseguro). Cores das barras: verde-escuro (F ≥ 85), verde-claro (70 a 85), vermelho-escuro (F ≤ −85), vermelho-claro (−85 a −70), branco (neutro). `AlertarMudancaDeCor(false)` silencia sem afetar o resto. O alerta soa só na primeira execução de cada candle (o robô trata reprocessamentos, cap. 10).

---

## 7. M5 · Payoff e saída

### 7.1 O que acontece depois da entrada

Prioridade das saídas (a primeira que valer):

| prioridade | saída | quando | no laboratório | no robô |
|---|---|---|---|---|
| 1 | **risco** | limite de perda do dia, de sequência ou de drawdown | não existe (só reduz trades) | `ClosePosition` |
| 2 | **fim da janela** | o candle atual fecha às 12:00 ou depois | abertura do candle seguinte | `ClosePosition` no fechamento do candle das 11:45 |
| 3 | **tempo** | 6 candles depois da entrada | fechamento do 6º candle | `ClosePosition` no fechamento do 6º candle |
| 4 | **dia inseguro** | o dia deixou de ser seguro com posição aberta | abertura do candle | `ClosePosition` |
| 5 | **rede de segurança** | o preço furou o stop em vigor e a ordem não executou (gap) | — | `ClosePosition` no fechamento |
| ordens | **stop** e **alvo** | entrada ∓ 300 pts / entrada ± 360 pts | dentro do candle; em gap, o stop sai na abertura | OCO enviado pelo código (`ToCover`) a cada execução |

Stop e alvo são ancorados no preço **real de entrada** (`BuyPrice` ou `SellPrice`), não no fechamento do sinal. Quando tempo e fim da janela coincidem, vale o tempo (igual no laboratório).

### 7.2 As convenções do simulador (conservadoras de propósito)

- Entrada a mercado no fechamento do candle do sinal, mais slippage.
- Se stop e alvo cabem no mesmo candle, **vale o stop**.
- Stop que abre em gap executa na **abertura** (pior que o nível do stop), mais slippage de stop.
- O alvo (ordem limite) executa **quando o preço toca**: isso é otimista. Na corretora o preço pode tocar e voltar sem executar. Quem mede o tamanho dessa diferença é o G7 `[?]`.

Cenários de custo, em pontos (comando `--custo`):

| cenário | slippage de entrada | slippage de stop | slippage de saída (tempo/janela) | fixo por trade | custo típico por trade |
|---|---|---|---|---|---|
| `ideal` | 0 | 0 | 0 | 0 | 0 |
| `leve` | 5 | 5 | 5 | 2,5 | 7,5 (alvo) a 12,5 (stop) |
| `base` | 5 | 10 | 5 | 5 | **10 (alvo), 15 (tempo/janela), 20 (stop)** |
| `duro` | 10 | 20 | 10 | 5 | 15 (alvo), 25 (tempo/janela), 35 (stop) |

"Fixo" é corretagem e taxas por trade em pontos (5 pts = R$ 1,00 por contrato). **Troque pelos seus custos reais.** O G2 usa `base` por padrão; teste também com `--custo duro`.

Conversão útil `[DER]`: 1 ponto percentual de taxa de acerto vale ≈ 5,6 pts por trade neste candidato. **Um tick de slippage (5 pts) por trade custa quase 1 pp de acerto.**

### 7.3 Como escolher o payoff (stop, alvo, tempo)

O payoff **não se escolhe pelo maior lucro**. Procedimento:

1. Rode a grade com custo duro: `python forca_lab.py grade --perfil WIN --dados ... --custo duro` (padrão: 4 stops em torno de 300 × 7 relações alvo/stop × 3 limites de tempo). Rode de novo com `--custo base`.
2. Descarte as células que reprovam no G2 (a tabela marca **OK** nas que passam).
3. Escolha por **planalto**: a célula escolhida e as vizinhas (um passo de SL, de RR e de tempo) devem ter PF e `edge_p` parecidos. Pico isolado cercado de células ruins é ruído.
4. Conte o K: **cada célula olhada é uma variação**. O `tudo` já conta: K = 81 (o candidato, 9 variantes distintas do E3 e 71 células da grade; a 10ª variante do E3 e a célula 300/360/6 são o próprio candidato). O universo do `tudo` usa 4 stops × 6 relações (0,5 a 2,0) × 3 tempos; o comando `grade` usa 7 relações (inclui 0,33).
5. Congele. Mexer em SL/TP depois de ver o G3 ou o G4 obriga a refazer a contagem.

Lição das famílias V21–V27 `[REP]`: **alargar ajuda; encurtar e adicionar parâmetro destroem.**

### 7.4 Break-even `[HIP]`

O laboratório e o robô têm break-even opcional: quando o lucro máximo chega a `BEGatilhoPts`, o stop vai para a entrada ± `BEOffsetPts`.

- **Nunca foi testado em dados reais.** Só a mecânica foi testada `[LAB]`: o lucro máximo é medido no fechamento de cada candle depois da entrada e o stop novo vale a partir do candle seguinte (sem olhar o futuro). A saída aparece como `BE` no relatório.
- **Como testar:** `python forca_lab.py grade ... --bes 0,150,200` põe o break-even como uma dimensão da grade (o K sobe). Adote só se PF e drawdown melhorarem **em planalto** e o G3 e o G4 se mantiverem.
- **Hipótese de trabalho:** o break-even transforma alguns perdedores em trades de resultado ~zero e alguns vencedores também. O efeito líquido depende da curva de vida do edge e não dá para adivinhar.
- No robô, `BEGatilhoPts > 0` **trava as ordens** até o laboratório confirmar (`ConfirmoValidacaoLab`).

### 7.5 Lista "Proibido" (V21 a V27)

Nove tentativas já mortas pelos dados `[REP]`. **Não re-teste sem premissa nova** (documente a premissa em `HIPOTESE.md` antes de rodar).

| # | o que foi tentado | o dado que matou |
|---|---|---|
| 1 | entrar no 1º candle forte | Fato A: reverte −7,9 pts em média (V17: PF 0,83, −32.000 pts) |
| 2 | RR 2:1 ou 3:1 como padrão | Fato C: MFE/MAE real de 1,03 a 1,08 |
| 3 | confluência de vários tempos gráficos como gatilho | sem olhar o futuro, 36,7% de acerto |
| 4 | exaustão (F ≥ 85) como sinal isolado | 34,4% de acerto, edge ~zero |
| 5 | operar à tarde (13h–17h) | Fato B: ~0 pts, range sem direção |
| 6 | mover os cortes 70/85 | V22: 70 é o pico |
| 7 | stop adaptativo por ATR | V25: piora o longo prazo, ajustado ao recente |
| 8 | média móvel como porteira binária | V21 e V26: corta amostra, reprovado duas vezes |
| 9 | scalp curto / stop menor + mais contratos | V27: edge −21 pts, 2026 −2.100 pts |

---

## 8. M6 · Risco e dimensionamento

### 8.1 Quantidade de contratos

```
quantidade = piso( Capital × Risco% ÷ (StopLoss × ValorDoPonto) ) × pesoDoContexto
             limitada a [1, MaxContratos]
```

Com os valores de fábrica: R$ 10.000 × 1% = R$ 100, e o stop de 300 pts custa R$ 60 por contrato: 100 ÷ 60 = 1,67 → **1 contrato** (risco real de **0,6% do capital**). `MaxContratos` vale 1 no robô e no perfil: os dois têm o mesmo teto, para o laboratório medir o que o robô faz.

Capital necessário para 1% de risco por trade: 1 contrato ≈ R$ 6.000, 2 contratos ≈ R$ 12.000, 3 contratos ≈ R$ 18.000 (stop de R$ 60 por contrato).

### 8.2 Por que 0,6% e não 5% (Kelly com incerteza) `[DER]`

| p usado | valor | Kelly pleno | ¼ Kelly | 1/10 Kelly |
|---|---|---|---|---|
| p observado | 57,4% | 23,4% | 5,86% | 2,34% |
| limite inferior (Wilson 95%) | 47,7% | 5,9% | 1,48% | 0,59% |

Kelly pleno com o acerto observado dá 23% por trade, número que ninguém deve usar: ele assume que o acerto observado é a verdade. Com o pior valor plausível, Kelly é 5,9%, e **0,6% de risco é cerca de 1/10 dele**. Sem custo no cálculo, e escolhido entre muitas variantes, o acerto observado é otimista; por isso o risco fica no piso.

### 8.3 Quando aumentar a mão

Passar de 1 para 2 contratos exige **tudo** isto:

1. G7 concluído: custos reais medidos e iguais ou melhores que o cenário `base`.
2. Pelo menos **30 trades reais** com expectativa líquida > 0 e drawdown dentro do p95 do G5 com os seus trades (isso leva ~1,6 ano de operação do candidato, 82 semanas; veja a tabela 9.5).
3. Capital de pelo menos R$ 12.000 (1% de risco).

Se você acha longa a espera, a saída é **mais módulos validados** (cap. 12), não mais contratos num módulo que ainda não provou nada.

### 8.4 Os limites do robô e quanto eles disparam

| limite | valor de fábrica | função |
|---|---|---|
| `LimitePerdaDiaReais` | R$ 150 (2,5 stops de 1 contrato) | bloqueia o resto do dia; na prática só dispara se algo estiver errado (ordem duplicada, quantidade errada) |
| `MaxPerdasSeguidas` | 8 | pausa o robô até você reiniciar |
| `LimiteDrawdownReais` | R$ 750 (por conta, não por contrato) | pausa o robô até você reiniciar |

Os valores de fábrica vêm da simulação de dois resultados (+312 / −249 pts, custo de 10 pts, 1 contrato). Chance de o limite disparar (comando `matematica`, seção 7) `[DER]`:

| limite | mundo | em 1 ano | em 3 anos | em 5 anos |
|---|---|---|---|---|
| 8 perdas seguidas | edge observado (57,4%) | 0,8% | 3,1% | 5,4% |
| | pior plausível (47,7%) | 3,7% | 13,6% | 22,1% |
| | sem edge (44,4%) | 5,5% | 20,0% | 31,7% |
| drawdown ≥ R$ 750 | edge observado | 0,0% | 0,3% | 0,8% |
| | pior plausível | 0,1% | 7,9% | 20,9% |
| | sem edge | 0,3% | 16,9% | 39,7% |

**Leitura honesta:** se o edge for o observado, os limites quase nunca disparam por engano (≤ 1% para drawdown, ~5% para sequência em 5 anos). Mas, **se não houver edge, eles também demoram**: em 3 anos disparam em 17–20% dos casos, ou seja, na maioria dos casos o robô seguiria operando. **Limite de risco limita dano; não detecta que o edge acabou.** Para detectar, ver 8.6.

Estes números são aproximação por dois resultados. Quando houver trades reais, `python forca_lab.py risco ...` faz o mesmo com os seus trades (bootstrap com incerteza de p) e é ele que **substitui** os valores de fábrica (use o p99 do G5).

### 8.5 O que esperar de 1 e de 5 anos `[DER]`

1 contrato, custo de 10 pts por trade, número de trades fixo (19 por ano). Gerado pelo comando `matematica`.

| horizonte | mundo | P(prejuízo) | resultado p5 / p50 / p95 (R$) | DD p50 / p95 / p99 (R$) | maior sequência de perdas p50 / p95 / p99 | P(seq ≥ 6) | P(DD ≥ R$ 400) |
|---|---|---|---|---|---|---|---|
| 1 ano (19 trades) | edge observado (57,4%) | 13% | −198 / 250 / 586 | 155 / 345 / 448 | 3 / 6 / 7 | 5% | 2% |
| 1 ano (19 trades) | pior plausível (47,7%) | 40% | −310 / 26 / 474 | 207 / 465 / 603 | 4 / 7 / 9 | 15% | 11% |
| 1 ano (19 trades) | sem edge (44,4%) | 52% | −422 / −86 / 362 | 250 / 517 / 646 | 4 / 8 / 10 | 20% | 16% |
| 5 anos (95 trades) | edge observado (57,4%) | 1% | 354 / 1251 / 2035 | 302 / 569 / 732 | 5 / 8 / 10 | 27% | 23% |
| 5 anos (95 trades) | pior plausível (47,7%) | 37% | −766 / 130 / 1027 | 517 / 1068 / 1335 | 6 / 10 / 12 | 62% | 73% |
| 5 anos (95 trades) | sem edge (44,4%) | 61% | −1102 / −206 / 690 | 663 / 1318 / 1611 | 7 / 11 / 14 | 73% | 87% |

Três leituras:

- **Em 1 ano, com edge, ainda há 13% de chance de fechar no prejuízo** e uma sequência de 6 perdas aparece em 5% dos anos. Com o edge ausente, o ano é prejuízo em 52% das vezes, e o intervalo de resultado se sobrepõe ao do mundo com edge. **Um ano não distingue os dois mundos.**
- **Em 5 anos, com edge, o p50 é R$ 1.251** (12,5% do capital em cinco anos) e o drawdown mediano é R$ 302. É um robô de **ganho pequeno**: o stop de R$ 60 e 19 trades por ano fixam o teto.
- **Uma sequência de 6 perdas aparece em 1 de cada 4 períodos de 5 anos mesmo com edge** (27%). Não é, sozinha, sinal de que o robô quebrou. Em média, 3 perdas seguidas acontecem a cada ~1,2 ano, 4 a cada ~2,8 anos e 5 a cada ~6,5 anos.

### 8.6 Como saber que o edge acabou

Detectar a perda de edge exige amostra: o laboratório estima ~**100 trades (≈ 5 anos)** para separar 57% de 47% com confiança razoável (tabela 9.5). Até lá, só há dois sinais confiáveis:

1. **Divergência de execução:** o robô fez trades diferentes dos que o `espelho` previu nos mesmos dados. Isso é bug ou mudança de mercado na execução, e se mede toda semana (cap. 11).
2. **Custo real acima do cenário `base`:** medido no G7. Se o slippage médio é 2× o `base`, o `edge_p` já é negativo (a ~19 pts de custo por trade) mesmo que o mercado não tenha mudado.

### 8.7 Risco operacional (o que não é estatística)

Quantidade errada, ordem duplicada, queda de conexão, posição órfã, mão humana. O robô tem: `MaxContratos` e a Posição máxima da plataforma (que manda mais que o código), `LimitePerdaDiaReais`, `ModoDiagnostico`, a trava de parâmetros e o fechamento por tempo e por janela. **Regra humana, do livro:** se o robô não entrou, você não entra: 1 a 3 candles fortes não têm edge (Fato A).

---

## 9. Os portões G0 a G7

Um portão é uma pergunta com **critério fixado antes de ver o resultado**. Se reprova, o robô não avança, e a explicação não é "ajustar até passar": ou existe premissa nova (e vai para o `HIPOTESE.md`), ou arquiva.

### 9.1 Visão geral

| portão | pergunta | comando | critério | se reprovar |
|---|---|---|---|---|
| **G0** dados | os dados servem? | `diag` | sem alerta de unidade; ≤ 3% dos dias úteis sem dado; > 5.000 candles | corrigir a exportação; nada abaixo vale |
| **G1** fatos | existe edge de sequência nestes dados? | `fatos` | algum horizonte ≤ `maxbar` com IC95 inferior > 0 e média > custo de ida e volta | **pare**: o motor/gatilho não vale neste ativo ou período |
| **G2** payoff com custo | o candidato sobrevive ao custo? | `grade`, `tudo` | PF ≥ 1,2 · `edge_p` > 0 · n ≥ 100 · ≥ 80% dos anos positivos · DD < R$ 3.000 por contrato (custo `base`) | só ajuste com premissa nova |
| **G3** nulo ajustado | a direção tem informação, descontando "o melhor de K"? | `nulo` | p ajustado ≤ 0,10 | trate como hipótese; confirme em dados novos |
| **G4** walk-forward | escolher o melhor funciona fora da amostra? | `wf` | expectativa fora da amostra > 0, PF ≥ 1,0, metade dos anos positivos | idem |
| **G5** risco | dá para suportar o risco? | `risco` | P(DD ≥ 20% do capital) ≤ 5% e P(DD ≥ 50%) ≤ 1%, com incerteza de p | reduzir quantidade ou arquivar |
| **G6a** replay | o robô faz o que o laboratório faz? | `espelho` + backtest do Profit | mesmos sinais, lados e saídas | corrigir o NTSL |
| **G6b** simulador | o robô se comporta ao vivo? | simulador do Profit, ≥ 8 semanas | cada ordem conferida | corrigir; não ir ao G7 |
| **G7** 1 contrato | quanto custa de verdade? | conta real, ≥ 3 meses | slippage médio ≤ cenário `base`; zero incidente | parar e recalcular |

`python forca_lab.py tudo --perfil WIN --dados <CSVs> --saida relatorio.md` roda G0 a G5 de uma vez (leva segundos) e imprime o veredito. G6a a G7 não são automáticos.

### 9.2 Os cinco portões do laboratório, em português

**G1 · Os fatos.** Mede o retorno depois do gatilho, por horizonte, com IC95. Passa quando, em algum horizonte até `maxbar`, o intervalo inferior é positivo **e** a média supera o custo de ida e volta do cenário. É o teste mais barato e o que mais economiza tempo: se não passa, nenhum ajuste de payoff salva.

**G2 · Payoff com custo.** Roda o candidato trade a trade com custos. `edge_p` é o limite inferior de Wilson (95%) da taxa de acerto menos o ponto de equilíbrio dado pelo ganho e pela perda médios já líquidos de custo: positivo quer dizer "mesmo no pior valor plausível, o acerto ainda paga o payoff".

**G3 · Teste de seleção.** A pergunta: *se o gatilho não tivesse nenhuma informação sobre a direção, qual a chance de o **melhor de K variantes** parecer tão bom quanto o meu candidato?* O laboratório sorteia, para cada candle de sinal, se o lado é compra ou venda (moeda justa, **a mesma moeda para todas as variantes**, o que preserva a dependência entre elas), recalcula o t de todas as K variantes e guarda o maior. Repete 2.000 vezes. O p ajustado é a fração de vezes em que o maior t sorteado iguala ou passa o do candidato. É o p-valor **depois de descontar a escolha**.

**G4 · Walk-forward.** Mede o **procedimento** "escolher a melhor variante" em vez do candidato: a cada ano Y, escolhe (só com os anos anteriores) a variante de maior `edge_p` e opera o ano Y. Soma os anos operados fora da amostra e mede. Se o procedimento não funciona fora da amostra, a variante escolhida na amostra provavelmente era sorte.

**G5 · Risco.** Monte Carlo de um ano de trades (na frequência observada): reamostra os seus trades, sorteia o acerto de uma Beta que carrega a incerteza do acerto observado e aplica um estresse de −15 pts por trade. Mede a chance de prejuízo no ano e de drawdown ≥ 10%, 20% e 50% do capital. **Com 1 contrato e R$ 10.000 o G5 passa quase sempre** (um drawdown de R$ 2.000 em um ano pediria ~33 stops seguidos): ele só pesa com mais contratos ou menos capital. O uso mais útil do G5 é o **p99 do drawdown**, que calibra os limites do robô (8.4).

### 9.3 O problema do K (por que o p bruto engana)

Se você testa 81 variantes, a melhor sempre parece boa. O p bruto (unilateral) do candidato reportado é ≈ 0,004 `[DER]`. Corrigido pelo número de variantes olhadas (Šidák, que supõe variantes independentes e portanto exagera um pouco):

| variantes olhadas (K) | 10 | 25 | 50 | 81 | 100 |
|---|---|---|---|---|---|
| p ajustado `[DER]` | 0,04 | 0,10 | 0,18 | 0,28 | 0,33 |

O laboratório usa K = 81 (a lista de variantes está em 7.3) e o max-T, que aproveita a correlação entre as variantes (é menos conservador que Šidák). Se você já olhou outras variantes **fora** do laboratório, elas contam: informe com `--k-historico`.

### 9.4 Como ler o relatório

| seção | o que olhar |
|---|---|
| G0 | alertas, `primeiro_candle_tipico` (deve ser 09:00), saltos de emenda |
| G1 | a curva de vida do edge: onde ela para de subir define o `maxbar` |
| "Replicação das 10 variantes" | compare com a tabela E3 do `FORCA_WIN_ESTATISTICA.md`: a diferença é o efeito do FIX1, da regra do último candle e do gap no stop |
| G2 | a tabela de critérios (qual falhou?) e "trades por ano" |
| grade | planaltos, não picos |
| G3 | p bruto, p ajustado e o aviso sobre variantes olhadas fora do laboratório |
| G4 | quais variantes o procedimento escolheu e o resultado fora da amostra |
| G5 | percentis de drawdown: servem para trocar os limites de fábrica do robô (8.4) |
| veredito | ver 9.7 |

### 9.5 Quanto tempo leva para saber `[DER]`

Trades necessários para distinguir um acerto verdadeiro do ponto de equilíbrio (unilateral, poder de 80%; **anos** = n ÷ 19,1 trades por ano):

| acerto verdadeiro | custo (pts) | equilíbrio | n com α = 5% | n com α = 0,5% (seleção entre ~10) |
|---|---|---|---|---|
| 52,0% | 0 | 44,4% | 263 (14 anos) | 496 (26 anos) |
| 52,0% | 10 | 46,1% | 449 (24 anos) | 848 (44 anos) |
| 54,0% | 0 | 44,4% | 165 (9 anos) | 311 (16 anos) |
| 54,0% | 10 | 46,1% | 250 (13 anos) | 471 (25 anos) |
| 56,0% | 0 | 44,4% | 113 (6 anos) | 213 (11 anos) |
| 56,0% | 10 | 46,1% | 158 (8 anos) | 299 (16 anos) |
| 57,4% | 0 | 44,4% | 90 (5 anos) | 170 (9 anos) |
| 57,4% | 10 | 46,1% | 121 (6 anos) | 229 (12 anos) |

Marcos de calendário do candidato (19,1 trades por ano): **30 trades = 1,6 ano (82 semanas)** · 100 trades = 5,2 anos · 200 trades = 10,5 anos.

Consequência: **o robô, sozinho, leva anos para confirmar a si mesmo.** E o próprio portão tem pouco poder com a frequência real. O comando `estudo-poder` mede isso `[LAB]`: gera mundos sintéticos de 6 anos na frequência do WIN (mediana de 18,2 trades por ano, n mediano 109), uns **com** edge de tamanho parecido com o reportado (PF mediano 1,61 já com custo `base`) e outros **sem** edge, roda o pipeline G0 a G5 inteiro em cada um e conta os vereditos:

| mundos (20 de cada) | APROVADO | INCONCLUSIVO | REPROVADO | G3 passou | PF mediano |
|---|---|---|---|---|---|
| com edge | 10 | 9 | 1 | 12 | 1,61 |
| sem edge | 0 | 12 | 8 | 0 | 1,12 |

(`python forca_lab.py estudo-poder --mundos 20`; leva uns 3 minutos.)

- **Mesmo com edge de verdade, o laboratório aprova só metade das vezes** (10 de 20). Nos mundos com edge que não passaram, os critérios que mais falharam foram o `edge_p` (custo), os anos positivos (menos de 80%) e o p ajustado acima de 0,10; a falta de trades (n < 100) falhou em poucos.
- **INCONCLUSIVO aparece dos dois lados** (9 de 20 com edge, 12 de 20 sem): não é "quase aprovado". Quer dizer só que os dados não contrariam a hipótese.
- **Nenhum mundo sem edge foi aprovado** (0 de 20). Com 20 mundos isso só garante que a taxa de falso aprovado é menor que uns 15%; todas as contagens têm margem de erro de ±20 pontos percentuais.
- Nos seus dados reais o resultado pode cair em qualquer coluna. Se o edge for real, APROVADO e INCONCLUSIVO são quase igualmente prováveis; **INCONCLUSIVO, sozinho, não é evidência a favor**.

### 9.6 G6a, G6b e G7

**G6a · Replay de fidelidade.** Objetivo: provar que o NTSL faz o mesmo que o laboratório. Não depende de mercado ao vivo.

1. Gere o que o robô deve fazer (use `--custo ideal`: o backtest do Profit não aplica slippage):

   ```
   python forca_lab.py espelho --perfil WIN --dados <seus CSVs> --custo ideal --csv esperados.csv --csv-candles candles.csv
   ```

2. Rode o V21 no backtest do Profit sobre o **mesmo contrato e período** do CSV, com os limites de risco zerados (`LimitePerdaDiaReais`, `MaxPerdasSeguidas`, `LimiteDrawdownReais` = 0) e exporte o relatório de operações.
3. Compare, nesta ordem: **(a)** data, candle, lado do sinal e candle de saída, que devem coincidir; **(b)** motivo da saída; **(c)** preços. Diferença de preço de entrada (fechamento do sinal × abertura seguinte, conforme o modo de execução do backtest) é diferença de **execução**, não de lógica: registre e siga. Diferença de sinal, lado ou candle é de **lógica**: corrija o NTSL.
4. **Teste de mecânica** (só no replay ou no simulador): o laboratório gera tantos trades com parâmetros "frequentes" que os casos raros (gap, tempo, janela, entrada logo depois de sair) aparecem todos. Faça uma cópia do perfil com `n_fortes` = 1, `motor_prm.corte` = 40, `janela` = [9, 17], `sl` = 150, `tp` = 180, `maxbar` = 3; rode o `espelho` com ele (`--perfil perfil_mecanica.json`); no robô use `CandlesFortesSeq(1)`, `ForcaMinimaForte(40)`, `HoraFim(17)`, `StopLoss(150)`, `TakeProfit(180)`, `MaxBarrasEmPosicao(3)` e `ConfirmoValidacaoLab(true)`. Compare do mesmo jeito. **Nunca deixe estes parâmetros em conta real.**

**G6b · Simulador em tempo real**, por pelo menos 8 semanas. Atenção: com 19 trades por ano, 8 semanas dão ~3 sinais (a chance de 0 sinal é 5,3%). O objetivo aqui é **integridade operacional**, não estatística:

- **Todo pregão:** compare as linhas `[DIAG]` do console (`LogDetalhado(true)`) com a tabela `candles.csv` do mesmo dia: F e as contagens de sequência devem bater candle a candle. Isso testa M2 e M4 com centenas de candles por dia, mesmo sem sinal.
- **Em cada sinal:** confira entrada, OCO, saída e o texto `[ENTRADA]`/`[SAIDA]`.
- **Teste de mecânica** (acima) no simulador por alguns dias: gera dezenas de ordens para conferir.
- **Eventos reais:** reinício do Profit com posição aberta, queda de conexão, leilão. Observe o que o robô faz.

**G7 · 1 contrato por pelo menos 3 meses.** Com ~5 trades em 13 semanas, **G7 não confirma edge**: mede custo e integridade. Registre, por trade: preço do fechamento do sinal, preço real de entrada, stop e alvo enviados, preço real de saída, motivo, taxas em R$. O custo por trade é a soma dos deslizamentos de entrada e de saída (em pontos, no sentido adverso) mais as taxas em pontos; compare com 10 / 15 / 20 do cenário `base`. Se o médio passar de ~19, o critério `edge_p` já falha (8.6).

### 9.7 O veredito do laboratório

| veredito | significa | o que fazer |
|---|---|---|
| **PARE** | G0 falhou | corrija a exportação dos dados; nada do relatório é confiável |
| **APROVADO PARA G6a E G6b** | passou G0 a G5 | siga para o replay e o simulador. **Não é aprovação para dinheiro real.** |
| **INCONCLUSIVO** | não aprovou, mas expectativa > 0 e PF ≥ 1 | falta amostra ou a penalização do K pesa. **Não é "quase aprovado"**: mundos sem edge também caem aqui (9.5). **Não aumente o risco.** Acumule evidência: simulador/forward, outros ativos (cap. 12) |
| **REPROVADO** | os dados contrariam (expectativa ≤ 0 ou PF < 1 com custo) | arquive em `HIPOTESE.md`; não re-teste sem premissa nova |

Se o G4 passa mas o candidato não passa em G2 ou G3, o laboratório avisa: a variante que o walk-forward preferiu é **uma nova hipótese**. Registre e confirme em dados que você ainda **não olhou**. Nunca confirme no mesmo período em que a variante foi escolhida.

### 9.8 A máquina foi medida (e o que isso não prova) `[LAB]`

- 33 verificações unitárias, 0 falhas (leitura do CSV, Wilson, custos, calendário, motor, sequências, simulador, break-even, espelho).
- **Falso positivo.** Em 60 mundos sintéticos **sem edge**, o G3 rejeitou H0 em 11,7% (7 de 60; alvo 10%; o IC95 de 7/60 vai de ~6% a ~22%). Uma execução menor (`--rapido`, 24 mundos) deu 8%.
- **Detecção.** Em 40 mundos com edge (momentum 0,12), o G3 detectou 85% (34 de 40). A execução rápida deu 75%. **Esses mundos têm ~190 sinais cada, quase o dobro dos ~100 do WIN real:** com a frequência real o poder é menor (tabela de 9.5: 12 de 20 no G3, 10 de 20 no veredito completo).
- **Espelho.** O espelho do robô reproduziu o simulador trade a trade: 6 configurações × 3 cenários de custo (3.415 trades somando os três custos), 0 diferenças, cobrindo as saídas SL, TP, TEMPO, JANELA e BE (696, 700, 1.150, 743 e 126 saídas).
- **O que isso não prova:** que o mercado tem edge. Os dados são sintéticos, e geradores de rajadas de candles fortes têm artefatos (por exemplo, rajadas de comprimento fixo tornam variantes com menos candles fortes lucrativas mesmo sem momentum). A máquina mede direito; o mercado é outra conversa.

---

## 10. O robô V21 (M7 a M9)

`FORCA_WIN_V21.ntsl` tem ~530 linhas, 33 inputs e uma ordem de blocos que é a ordem dos módulos. **Foi escrito, conferido estruturalmente (parênteses, begin/end, variáveis declaradas e usadas) e reproduzido em Python; não foi compilado por mim `[?]`.** Se o compilador do Profit reclamar de algo, mande a mensagem exata.

### 10.1 Mapa do código

| bloco | módulo | o que faz |
|---|---|---|
| comentário inicial | — | status, regra, plataforma, renovação do calendário |
| `input` | M0–M8 | os 33 parâmetros (10.2) |
| `var` | — | variáveis agrupadas por módulo |
| funções `MinutosHHMM`, `HHMMdeMinutos`, `ArredTick`, `NivelStop` | M7 | conversões de hora, arredondamento ao tick, nível do stop (com break-even) |
| funções `EhFeriadoBR`, `EhFeriadoUS`, `EhDiaParcial`, `EhVencimentoWIN`, `EhVencimentoWDO` | M1 | **geradas** por `forca_lab.py calendario` (2026 e 2027) |
| **M7a** identidade do candle | M7 | decide se esta execução é a **primeira** do candle (`bNovo`), por (data, hora) |
| **M2** motor | M2 | F, zona, `PaintBar` |
| **M3** dia seguro | M3 | calendário e gancho `fMultContexto` |
| **M4** gatilho | M4 | contagem de candles fortes (só em `bNovo`) |
| **M8** alertas | M8 | som e cor na mudança de zona |
| **M9** diagnóstico | M9 | linha `[DIAG]` por execução |
| **M6** estado e limites | M6 | posição, perdas seguidas, drawdown, perda do dia |
| **M5 + M7** saídas e cobertura | M5, M7 | fechamentos pelo código, break-even, OCO de stop/alvo |
| entrada | M4, M6, M7 | trava de parâmetros, quantidade, `BuyAtMarket` / `SellShortAtMarket` |
| fim | M7 | só a primeira execução do candle avança a memória |

### 10.2 Os 33 inputs

| módulo | input | padrão | o que faz (e equivalente no laboratório) |
|---|---|---|---|
| M0 | `TipoAtivo` | 1 | 1 = WIN, 2 = WDO (escolhe a regra de vencimento). Perfil: `ativo_tipo` |
| M0 | `TickPontos` | 5,0 | arredondamento das ordens. Perfil: `tick` |
| M0 | `PontoValorReais` | 0,20 | R$ por ponto e contrato. Perfil: `ponto_rs` |
| M2 | `ForcaMinimaForte` | 70 | corte de F. Perfil: `motor_prm.corte` |
| M2 | `ForcaIntensa` | 85 | só colore e alerta; não decide trade |
| M2 | `PeriodoMediaVolume` | 20 | média de volume. Perfil: `motor_prm.periodo_vol` |
| M4 | `CandlesFortesSeq` | 4 | candles fortes seguidos. Perfil: `n_fortes` |
| M4 | `HoraInicio`, `HoraFim` | 9, 12 | janela, pela abertura do candle. Perfil: `janela` |
| M5 | `StopLoss`, `TakeProfit` | 300, 360 | pts a partir do **preço real de entrada**. Perfil: `sl`, `tp` |
| M5 | `MaxBarrasEmPosicao` | 6 | saída por tempo. Perfil: `maxbar` |
| M5 | `FolgaStopPts` | 20 | o limite do stop-limit fica 20 pts além do stop (e a rede de segurança só age além disso) |
| M5 | `BEGatilhoPts`, `BEOffsetPts` | 0, 0 | break-even (0 = desligado). Perfil: `be_gatilho`, `be_offset` |
| M3 | `UsarFiltroDiaUtil` | sim | bloqueia sábado e domingo |
| M3 | `UsarFiltroFeriadoBR` | sim | feriados da B3 |
| M3 | `UsarFiltroDiaParcial` | sim | Quarta de Cinzas, 24/12, 31/12 |
| M3 | `UsarFiltroFeriadoUS` | não | ligar para o WDO |
| M3 | `UsarFiltroVencimento` | sim | dia de vencimento (regra por `TipoAtivo`) |
| M6 | `CapitalReais`, `RiscoPorcentagem` | 10.000, 1,0 | dimensionamento (8.1) |
| M6 | `MaxContratos` | 1 | teto de contratos |
| M6 | `LimitePerdaDiaReais` | 150 | 0 = desligado |
| M6 | `MaxPerdasSeguidas` | 8 | 0 = desligado (8.4) |
| M6 | `LimiteDrawdownReais` | 750 | 0 = desligado (8.4) |
| M7 | `HabilitarOperacoes` | sim | não = só observa |
| M7 | `ConfirmoValidacaoLab` | não | libera parâmetros diferentes da referência (10.6) |
| M7 | `ProtegeReprocessamento` | não | proteção opcional contra reprocessamento no meio do candle (10.5) |
| M7 | `ModoDiagnostico` | não | **não envia ordem**; só escreve no console |
| M7 | `LogDetalhado` | não | uma linha por execução, **com ordens ligadas** (para o simulador) |
| M8 | `MostrarAlertas`, `AlertarMudancaDeCor` | sim, sim | sons e cores |

### 10.3 Lógica do robô × lógica do laboratório

| tema | no laboratório | no robô |
|---|---|---|
| entrada | a mercado no **fechamento** do candle do sinal, mais slippage | `BuyAtMarket` / `SellShortAtMarket` na execução do fechamento |
| stop e alvo | em cima do preço de entrada (já com slippage) | em cima de `BuyPrice` / `SellPrice` (preço real da posição) |
| último candle da janela | não entra | não entra: `fMinFe < HoraFim × 60` |
| fim da janela | saída na abertura do candle seguinte | `ClosePosition` na execução do candle das 11:45 (≈ a mesma hora) |
| tempo | fechamento do 6º candle | `ClosePosition` quando `iBarras ≥ MaxBarrasEmPosicao` |
| prioridade tempo × janela | tempo prevalece | tempo prevalece |
| depois de uma saída | a próxima entrada possível é no fechamento do candle seguinte ao da saída | `bSaiuNoCandle` bloqueia a entrada no candle da saída |
| repetição de processamento | não existe | idempotência por chave inteira (data, hora): só a primeira execução do candle conta |
| limites de risco | não existem (**só reduzem trades**) | existem; zere-os nos testes de fidelidade |
| break-even | lucro máximo medido no fechamento de cada candle; stop novo vale no candle seguinte | idem, reenviando o stop |

O `espelho` (Python) executa **a mesma máquina de estados** do NTSL, com os mesmos nomes de variável, e foi conferido contra o simulador `[LAB]`. O que o espelho não prova: que o compilador do Profit interpreta cada função como eu li no manual, e como a plataforma entrega os candles. Esses dois pontos são o trabalho de G6a e G6b.

### 10.4 Configuração da plataforma (confira antes de ligar) `[NTSL]`

1. Ativo = **contrato vigente** (ex.: WINZ26), gráfico de 15 minutos.
2. Automação em **"enviar ordens no fechamento do candle"** (o padrão, o mais próximo do backtest). O modo "condição satisfeita" **não** é compatível com o backtest. Se a automação oferecer a opção de executar o código **uma vez por candle**, deixe ligada: desligada, o código pode rodar várias vezes por candle (o robô tolera, mas o console fica maior).
3. **Quantidade por ordem = 1 e Posição máxima = 1.** A Posição máxima da plataforma manda mais que o código.
4. **Não configure OCO na automação.** Se configurar, as coberturas do código são ignoradas.
5. Rode 1 pregão com `ModoDiagnostico(true)` e leia o console (10.5).
6. Para comparar com o laboratório, zere os três limites de risco.

### 10.5 O console diagnóstico: três perguntas que o manual da plataforma não responde

Cada execução escreve uma linha como esta:

```
[DIAG] data=1261202 time=1445 hhmm=1445 dur=15 agora=1500 novo=true close=127340 F=82.3 seqC=2 seqV=0 janela=false seguro=true pos=false barras=0
```

| campo | significado |
|---|---|
| `data` | `Date()` no formato 1AAMMDD (`1261202` = 02/12/2026) |
| `time` | `Time()` como a plataforma entrega |
| `hhmm` | a hora **normalizada** pelo robô (se `Time()` vier com segundos, o robô divide por 100) |
| `dur` | `BarDuration()`: deve ser 15 |
| `agora` | `CurrentTime()`: o relógio da máquina |
| `novo` | `true` na primeira execução do candle |
| `F`, `seqC`, `seqV` | força e contagens de sequência |
| `janela`, `seguro`, `pos`, `barras` | estado de janela, dia seguro, posição e candles desde a entrada |

**Pergunta 1 — qual é o formato do `Time()` e que candle ele nomeia?** Compare `time` e `hhmm`: deve ser `time=1445` para o candle das 14:45 (abertura). Se aparecer `144500`, o robô normaliza e `hhmm` sai certo. Confira também que o candle das 09:00 do gráfico é o `hhmm=900` do console: o manual da plataforma não diz o formato `[?]`.

**Pergunta 2 — quantas execuções por candle?** Conte as linhas por `hhmm`. Com "fechamento do candle" deve aparecer **uma** linha com `novo=true` por candle. Se aparecerem várias com `novo=true` para o mesmo `hhmm`, a idempotência falhou: **mande o console**.

**Pergunta 3 — a linha do tempo dos sinais bate?** Compare `F`, `seqC` e `seqV` com a tabela `candles.csv` do `espelho --csv-candles` (a data do console é 1AAMMDD; a do CSV é AAAA-MM-DD: `1261202` ↔ `2026-12-02`). Se `F` divergir, o cálculo do motor no NTSL (por exemplo, a média de volume incluir ou não o candle atual) não é o do laboratório.

**Pergunta extra, só no simulador com ordens (`LogDetalhado(true)`) — o que a plataforma faz depois que uma ordem executa?** O manual diz que, quando uma ordem executa, o código é **reprocessado** (possivelmente no meio do candle) para enviar as coberturas, e que nesse reprocessamento não saem ordens novas de exposição. O manual **não diz** que dados de candle o reprocessamento vê `[?]`. Procure uma linha com `novo=true` logo depois de uma entrada, com `agora` anterior ao fechamento do candle (candle parcial). Se existir, ligue `ProtegeReprocessamento(true)`, que ignora execuções anteriores ao fechamento do candle.

Outras linhas do console: `[SINAL-DIAG]` (sinal detectado em modo diagnóstico; **nenhuma ordem enviada**), `[ENTRADA]` e `[SAIDA]` (ordens enviadas) e `[TRAVA]` (parâmetros diferentes da referência: o robô se recusa a operar).

### 10.6 A trava de parâmetros

O robô só opera com a **referência** (`ForcaMinimaForte` 70, `CandlesFortesSeq` 4, janela 9–12, `StopLoss` 300, `TakeProfit` 360, `MaxBarrasEmPosicao` 6, `BEGatilhoPts` 0, `TipoAtivo` 1). Qualquer outro valor imprime `[TRAVA]` (uma vez por dia) e **não opera** até você marcar `ConfirmoValidacaoLab(true)`, o que significa "rodei o laboratório com estes parâmetros". Mudar de ativo, de payoff ou ligar o break-even exige, portanto, passar pelo laboratório. `ConfirmoValidacaoLab` não aprova nada: apenas registra que você olhou.

### 10.7 Limitações conhecidas

- **Não compilado** por mim; o formato de `Time()` e o reprocessamento precisam do console (10.5).
- O alvo é uma ordem limite: o laboratório o executa no toque; a corretora pode não executar `[?]`.
- Os limites de perda seguida e drawdown contam **trades fechados** (`AutomationResult(false)`) e só são avaliados quando o robô está sem posição. O drawdown parte do momento em que o robô foi ligado; reiniciar a estratégia zera pico e contador.
- Sem tratamento de execução parcial (1 contrato não parcializa), de intervenção manual no meio do trade ou de virada de contrato com posição aberta (o vencimento é dia bloqueado).
- Calendário até 31/12/2027. O filtro não avisa quando acaba.
- O gancho `fMultContexto` só tem efeito acima de 1 contrato (6.3).
- Pregões com candles faltando na plataforma (queda de conexão) quebram a contagem de sequência: a sequência de 4 candles pode ser "emendada" por cima de um buraco. O `diag` do dia seguinte mostra buracos.

---

## 11. Operação e monitoramento

### 11.1 A rotina

**Antes do pregão (5 min)**

1. Contrato vigente no gráfico (não o vencido).
2. Calendário do ano atual no NTSL (novembro: renovar o do ano seguinte).
3. Automação em "fechamento do candle", quantidade 1, Posição máxima 1, **sem OCO**.
4. `ModoDiagnostico(false)`, `HabilitarOperacoes(true)`, sem posição aberta.
5. Se mexeu em qualquer parâmetro, o robô vai imprimir `[TRAVA]`: leia o console.

**Durante**

- **Não intervenha.** O som e a cor de mudança de zona avisam, não mandam.
- **Se o robô não entrou, você não entra** (Fato A: 1 a 3 candles fortes não têm edge).
- Em dúvida: `HabilitarOperacoes(false)`. O robô continua desenhando e alertando; só deixa de mandar ordens.

**Depois**

- Anote no diário (11.7): data, sinal, lado, preços reais, motivo da saída, custo.
- Se algo saiu do esperado, **salve o console do dia** antes de fechar a plataforma.

### 11.2 A reconciliação semanal (o detector de bugs de verdade)

Uma vez por semana: exporte o CSV da semana, rode `forca_lab.py espelho ... --custo ideal --csv esperados.csv --csv-candles candles.csv` e compare com o que o robô fez.

| o que o espelho mostra | o que o robô fez | leitura |
|---|---|---|
| sinal | entrou | ok |
| sinal | **não entrou** | **incidente** (trava de parâmetros? limite? plataforma?) |
| nenhum sinal | **entrou** | **incidente** (reprocessamento? contagem de sequência?) |
| saída em outro candle ou motivo | — | investigue (gap? ordem não executada?) |

Esta é a única vigilância que funciona com 19 trades por ano.

### 11.3 Indicadores e alarmes (substituem a tabela antiga)

A tabela de alarmes do `FORCA_WIN_MANUAL_OPERACAO.md` usa 4–5 trades por mês e janelas de "2 a 3 semanas". Com a frequência real, **ela dispara sem motivo** ou não dispara nunca.

| tema | antes | agora |
|---|---|---|
| trades por mês | ~4–5 | **~1,6** (19 por ano) |
| "0 trades em 3 semanas" | alarme | acontece em **33%** das vezes sem nada de errado |
| PF e win% em janela de 20 trades por 2–3 semanas | alarme | 20 trades são ~1 ano; em 3 semanas há ~1 trade. **Descartar** |
| "10 ou mais trades em 1 semana" | alarme | vale como incidente: **4 ou mais na mesma semana** acontece em ~0,06% das semanas |

Probabilidade de ficar sem nenhum trade, só por sorte (Poisson, 19,06 por ano; comando `matematica`, seção 8) `[DER]`:

| semanas sem trade | 3 | 6 | 8 | 13 |
|---|---|---|---|---|
| chance sem nada de errado | 33,3% | 11,1% | 5,3% | 0,9% |

**Regra:** investigar "sem trades" só **depois de 13 semanas**, ou antes disso se o espelho mostrar sinais que o robô não executou (11.2). Os indicadores úteis são outros:

| indicador | esperado | investigue quando |
|---|---|---|
| divergência robô × espelho | 0 | qualquer uma |
| custo médio por trade (G7, acumulado) | ≤ 15 pts | > 19 pts (o `edge_p` falha) |
| drawdown (R$ por contrato) | < p95 do G5 | passou do p99 do G5 |
| sequência de perdas | ≤ 5 (é normal) | ≥ 8 (o robô pausa sozinho) |
| entradas no mesmo dia | ≤ 2 | ≥ 3 |

### 11.4 Quando parar

- **Automático:** os três limites (8.4). Depois de uma pausa (`bHalt`) o robô só volta quando você reiniciar a estratégia.
- **Manual, imediato:** divergência de execução, custo médio > 19 pts, qualquer incidente de ordem (duplicada, quantidade errada, posição órfã).
- **Antes de reiniciar depois de uma pausa:** leia o console do dia, rode o `espelho` da semana, confira o drawdown contra o p99 do G5. Se o drawdown estava dentro do p99, o robô pausou por azar plausível; se estava fora, trate como evidência contra o edge.
- **Nunca** mude parâmetros no meio de uma série de trades. Mudou, começou outra série e outro G6a.

### 11.5 Calendário de manutenção

| quando | o quê |
|---|---|
| toda semana | reconciliação (11.2) |
| todo mês | custos reais do mês vs `base`; atualizar o diário |
| trimestre | G7: custo médio acumulado; rodar `tudo` com os dados novos; revisar limites com o p99 do G5 |
| novembro | gerar o calendário do ano seguinte (`calendario --anos AAAA`) e conferir com a B3 |
| 30, 100 e 200 trades reais | rodar o `tudo` incluindo os trades novos; só 100+ trades permitem falar em edge |

### 11.6 O que **não** fazer

- Mudar o payoff porque os últimos três trades perderam.
- Operar manualmente os sinais que o robô perdeu.
- Subir a quantidade porque o mês foi bom.
- Rodar o robô em outro ativo só mudando o gráfico (a trava existe para isso).

### 11.7 Diário de operação (modelo)

| data | candle do sinal | lado | fechamento do sinal | entrada real | stop / alvo enviados | saída real | motivo | desliz. entrada | desliz. saída | taxas (R$) | pts líquidos | divergiu do espelho? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | | | | |

---

## 12. Portfólio de módulos: o caminho para o "sempre"

### 12.1 A matemática

Se existissem N módulos independentes, cada um com o edge do candidato (expectativa de 63 pts líquidos por trade com 10 pts de custo, 19 trades por ano, desvio de ~277 pts por trade) `[DER]`:

- cada módulo rende em média **≈ R$ 240 por ano** por contrato, com desvio de **≈ R$ 242**;
- N módulos independentes: a média multiplica por N e o desvio por √N.

| módulos (N) | média no ano (R$) | desvio no ano (R$) | chance de ano no prejuízo |
|---|---|---|---|
| 1 | 240 | 242 | 16% |
| 2 | 481 | 342 | 8,0% |
| 4 | 961 | 484 | 2,3% |
| 9 | 2.163 | 726 | 0,14% |

(aproximação normal; comando `matematica`, seção 9)

**Isso só vale com três condições**, e hoje nenhuma está provada:

1. cada módulo tem edge próprio (somar módulos sem edge dá zero);
2. os módulos são independentes (o mesmo movimento de mercado não aciona todos);
3. cada módulo foi validado nos portões G0–G7 com os seus próprios custos.

Hoje existe **um** módulo, ainda sem G7. E mesmo com 9 módulos validados, R$ 2.163 por ano são 21,6% de R$ 10.000 **se** a conta aguentar o risco somado: cada módulo arrisca R$ 60 por trade e vários podem estar posicionados ao mesmo tempo (veja o limite agregado, no fim deste capítulo). É ganho moderado em quase todos os anos, não renda. Escala é decisão separada, e vem depois do G7 (8.3).

### 12.2 A ficha de um módulo

Um módulo novo só existe depois de preencher esta ficha **antes** de rodar qualquer dado:

| campo | conteúdo |
|---|---|
| mecanismo | uma frase: por que isso deveria acontecer? (sem mecanismo, é só padrão) |
| ativo, janela, motor, gatilho, payoff | M0 a M5 |
| fonte de informação | o que ele observa que os outros módulos não observam |
| critério de morte | o resultado do G1 que mata a ideia |
| K | quantas variações serão olhadas (vai para a correção do G3) |
| custos | o custo (em pts) que zera o `edge_p` |
| sobreposição com os módulos existentes | dias e horas em que ambos operam |
| plano G6a, G6b, G7 | datas e critérios |

### 12.3 Como saber se dois módulos são mesmo independentes

- **Sobreposição de dias:** em que fração dos dias com trade os dois operam? Perto de zero é bom.
- **Correlação do resultado diário** (com zero nos dias sem trade) no período comum, a partir das listas de trades de cada módulo (`espelho --csv`). Como cada módulo faz ~19 trades por ano, a correlação é dominada por zeros: leve em conta principalmente a sobreposição.
- **Regra prática:** se a sobreposição passa de ~30% dos dias ou a correlação passa de 0,3, trate como **o mesmo módulo** na conta do portfólio.
- Mesmo motor em outro tempo gráfico do mesmo ativo (por exemplo 5 min × 15 min) anda junto: quase nunca é módulo novo.

### 12.4 Candidatos `[HIP]` (nenhum foi testado)

| ordem | candidato | por quê | como matar rápido |
|---|---|---|---|
| 1 | **a mesma regra em outro ativo** (WDO é o primeiro; o perfil já existe como modelo) | é a **única evidência independente** disponível: dados que não foram usados para escolher a regra. Se o efeito aparece sem ajuste, sustenta o mecanismo **e** vira um segundo módulo | passos 1–6 do cap. 3.2: se o G1 não passa, pare |
| 2 | gatilho de outra natureza (por exemplo, comportamento na abertura, gap, dia de volatilidade extrema) | informação diferente da sequência de convicção | precisa de premissa escrita em `HIPOTESE.md`. O laboratório só tem o gatilho de sequência: outro gatilho exige uma função no lugar de `sequencias()`, mantendo `simular`, `metricas` e os portões |
| — | já mortos, não repetir: 1º candle forte, exaustão isolada, tarde, confluência de vários tempos, RR 2:1 ou 3:1, scalp curto | 7.5 | — |

### 12.5 Ordem recomendada

1. Terminar G0–G5 do WIN **com os dados reais** (passo único e barato).
2. Em paralelo, G6a e G6b do WIN (integridade do robô).
3. Replicar no WDO até o G1. Se falhar, arquive e anote.
4. Só depois, pensar em gatilhos novos.

**Limitação do robô:** cada módulo roda como uma estratégia separada no Profit, e os limites de risco (`LimitePerdaDiaReais`, `MaxPerdasSeguidas`, `LimiteDrawdownReais`) são **por estratégia**, não por conta. Com mais de um módulo, o limite agregado da conta é por sua conta, e é bom definir um (por exemplo, perda semanal máxima) antes de ligar o segundo.

---

## 13. Correções aos documentos anteriores

Onde este manual diverge de `FORCA_WIN_ESTATISTICA.md`, `FORCA_WIN_MANUAL_OPERACAO.md`, `FORCA_WIN_MANUAL_CONSTRUCAO.md` ou do livro, vale este.

| tema | o que os documentos diziam | o que vale | origem |
|---|---|---|---|
| tamanho da amostra | "backtest de 3 anos, 47.787 candles" | 47.787 candles de 15 min são **~5 anos de pregão** (5,1 a 5,3). Os critérios "3 anos completos" e "novo backtest de 3 anos" valem como **5 anos e ≥ 100 trades** | `[DER]` |
| frequência | "~4–5 trades por mês", "~52 trades por ano" | **~1,6 por mês, 19 por ano** (101 trades em ~5,3 anos) | `[DER]` |
| projeção do primeiro ano | 30 × 360 − 22 × 300 = +4.200 pts, **R$ 840** | ≈ **1.390 pts ≈ R$ 278** por contrato antes de custo; ≈ **R$ 240** com 10 pts de custo por trade. Os R$ 840 estavam ~3× acima | `[DER]` |
| pior caso do primeiro ano | "24 × 360 − 28 × 300, R$ 48" | com 19 trades, **13% dos anos fecham no prejuízo mesmo com o edge observado** (40% se o acerto for o pior plausível) | tabela 8.5 |
| alarme "0 trades em 3 semanas" | alarme | acontece em **33%** das vezes sem nada de errado; investigar após **13 semanas** (0,9%) ou quando o espelho mostrar sinais não executados | 11.3 |
| PF e win% "rolling de 20 trades por 2–3 semanas" | alarme e "desligar" | 20 trades são ~1 ano; em 3 semanas há ~1 trade. Inutilizável | 11.3 |
| drawdown "alerta > R$ 281, desligar > R$ 562" | R$ 281 era o drawdown do backtest | com o edge intacto, R$ 281 é ultrapassado em ~10–12% dos anos e em **53–60%** dos períodos de 5 anos; R$ 562, em 0,1% dos anos e 3–5% dos períodos de 5 anos. Use p95 e p99 do G5 | `[DER]` |
| sequências de perdas, coluna "frequência esperada" | 3 seguidas "a cada 3 meses"; 6 ou mais "a cada 3 anos" | as probabilidades (7,7% … 0,6%) valem, mas o calendário foi calculado com 52 trades por ano. Com 19: **3 perdas a cada ~1,2 ano, 4 a cada ~2,8, 5 a cada ~6,5, 6 ou mais a cada ~15 anos** (em 5 anos, 27% de chance de ver 6) | `[DER]` |
| estimativa de custo | 5–10 pts por lado | continua válida, e **é a faixa em que o critério `edge_p` zera** (~19 pts por trade). Nunca foi medida | `[DER]` |
| números do candidato | PF 1,69 etc. | **pré-FIX1 e sem custos**. O laboratório replica as 10 variantes do E3 já com a correção, a regra do último candle e o gap no stop; a diferença é esperada | cap. 9 |
| V20.4 | robô anterior | usava `Ano`, `Mes`, `Dia` e `DiaDaSemana`, nomes que o manual v4.7 da plataforma **não lista** (ele lista `Year`, `Month`, `DayOfMonth`, `DayOfWeek`), convenção de dia da semana trocada (a plataforma usa **domingo = 0 … sábado = 6**), saídas por Low/High só avaliadas no fechamento (em vez de OCO) e stop dinâmico por ATR (já reprovado no V25). **O V21 substitui o V20.4** | `[NTSL]` |
| entrada no último candle da janela | o backtest antigo entrava no candle das 11:45 | trade de zero candles inteiros. O V21 e o laboratório **não entram** nele (`--legado` replica o antigo) | 6.1 |
| aprovação | "APROVADO — PF 1,69, 6/6 anos" | aprovado **na amostra**, sem custos, sem correção de seleção. Nada está aprovado para dinheiro real | cap. 0 |

---

## 14. Roteiro dos primeiros 90 dias (até a decisão sobre o G7)

Cada fase tem uma saída. **Se o critério não passa, a próxima fase não começa.**

| quando | fase | o que fazer | critério para passar |
|---|---|---|---|
| **semana 0** | G0 a G5 com os seus dados | `python forca_lab.py tudo --perfil WIN --dados <CSVs> --saida relatorio.md` (ou anexe os CSVs na conversa) | G0 passa. Leia G1 e G2. Com 19 trades por ano, APROVADO e INCONCLUSIVO são os resultados comuns se o edge for real (9.5 e 9.7); REPROVADO muda tudo |
| **semana 1** | console diagnóstico | colar o V21 no Profit, compilar, `ModoDiagnostico(true)` por **1 pregão** completo; mandar o console | as três perguntas do 10.5 respondidas; compilou sem erro |
| **semana 2** | G6a, replay | `espelho --custo ideal --csv esperados.csv --csv-candles candles.csv`; backtest do V21 no mesmo período; comparar; fazer o **teste de mecânica** | 0 diferenças de lógica (sinais, lados, candles de saída) |
| **semanas 3 a 10** | G6b, simulador | 8 semanas com `LogDetalhado(true)`; comparação diária das linhas `[DIAG]` com `candles.csv`; reconciliação semanal; teste de mecânica por alguns dias | `F` e sequências batem candle a candle; todas as ordens corretas; nenhum incidente |
| **semanas 3 a 10, em paralelo** | replicar no WDO até o G1 | passos 1–6 do cap. 3.2 | G1 do WDO passa? Se não, arquive e anote em `HIPOTESE.md` |
| **semanas 11 a 13** | decisão sobre o G7 | juntar os números: G0 a G5, G6a, G6b e o custo esperado | G7 só com (a) veredito não REPROVADO, (b) G6a e G6b limpos e (c) custo esperado ≤ cenário `base`. A decisão é sua, com os números na mesa |
| depois | G7 | 1 contrato por 3 meses, medindo custo e integridade | custo médio ≤ `base`, zero incidente (9.6) |

### O que me mandar em cada fase

| fase | mande |
|---|---|
| semana 0 | `relatorio.md` (ou os CSVs) |
| semana 1 | o texto do console do pregão e o erro de compilação, se houver |
| semana 2 | os dois arquivos comparados (esperados × relatório do Profit) |
| semanas 3 a 10 | o console do dia em que algo divergiu |

---

## Apêndice A · Comandos do laboratório

Todos os comandos: `python forca_lab.py <comando> [opções]`. Só biblioteca padrão, nada de pip. Testado aqui na Python 3.13; não usa recursos novos e deve rodar da 3.9 em diante `[?]`. Ajuda: `python forca_lab.py --ajuda`.

| comando | para quê | exemplo |
|---|---|---|
| `diag` | G0: saúde dos dados | `diag --perfil WIN --dados WIN.csv` |
| `fatos` | G1: Fatos A, B, C e curva de vida do edge | `fatos --perfil WIN --dados WIN.csv` |
| `grade` | varrer SL × RR × tempo (× break-even) com custos | `grade --perfil WIN --dados WIN.csv --custo duro --sls 255,300,345 --rr 0.5,0.75,1,1.2,1.5 --mbs 4,6,8 --bes 0,150,200` |
| `nulo` | G3: teste de direção embaralhada, com correção de K | `nulo --perfil WIN --dados WIN.csv --B 2000` |
| `wf` | G4: walk-forward | `wf --perfil WIN --dados WIN.csv` |
| `risco` | G5: Monte Carlo de um ano | `risco --perfil WIN --dados WIN.csv` |
| `tudo` | G0 a G5 e relatório `.md` com veredito | `tudo --perfil WIN --dados a.csv b.csv --saida relatorio.md` |
| `calibrar` | ativo novo: range mediano e grade de SL | `calibrar --perfil perfil_NOVO.json --dados novo.csv` |
| `calendario` | gerar as funções de calendário em NTSL | `calendario --anos 2028 > cal2028.txt` |
| `espelho` | G6a: roda a lógica do V21 em Python, confere com o simulador e grava as listas | `espelho --perfil WIN --dados WIN.csv --custo ideal --csv esperados.csv --csv-candles candles.csv` |
| `matematica` | o que os números já reportados sustentam, sem dados: evidência, custos, n necessário, Kelly, 1 e 5 anos, disparo dos limites, calendário (semanas sem trade, sequências de perdas) e portfólio de N módulos | `matematica --p 0.574 --n 101 --pf 1.69 --pnl 7378 --anos 5.3 --K 81` |
| `modelo` | modelo de deriva: perfis de payoff (ilustrativo) | `modelo --mu 0.2 --sigma 130 --custo-pts 10` |
| `sintetico` | gera CSV sintético (só para testar o laboratório) | `sintetico --saida teste.csv --anos 2020 2021 2022 --momentum 0.12 --rajadas 0.2 --seed 1` |
| `estudo-poder` | quantos mundos sintéticos com edge e sem edge o pipeline aprova na frequência real do WIN (leva uns 3 minutos com 20 mundos) | `estudo-poder --mundos 20 --momentum 0.12 --rajadas 0.2` |
| `exportar-perfil` | grava um perfil em JSON para editar | `exportar-perfil WIN --saida perfil.json` |
| `autoteste` | testes unitários e calibração do teste nulo (`--rapido` é mais curto) | `autoteste` |

**Opções comuns:** `--perfil` (`WIN`, `WDO` ou `arquivo.json`) · `--dados` (um ou mais CSV; `arquivo.csv@AAAA-MM-DD@AAAA-MM-DD` limita datas) · `--custo` (`ideal`, `leve`, `base`, `duro`) · `--nf` (candles fortes) · `--sl`, `--tp`, `--maxbar` · `--corte` (corte de F) · `--be`, `--be-off` (break-even) · `--legado` (replica a entrada no último candle) · `--B` (embaralhamentos; padrão 2000) · `--seed` · `--k-historico` (variantes olhadas fora do laboratório, para o Šidák impresso no G3; padrão 50).

---

## Apêndice B · Fatos da plataforma (NTSL) usados no robô

Do manual oficial da Nelogica (v4.7, 14/10/2026) `[NTSL]`, exceto onde marcado `[?]`.

| tema | fato | onde importa |
|---|---|---|
| `Date()` | formato `1AAMMDD`: `1250401` = 01/04/2025 | M1 |
| `DayOfWeek(Date)` | domingo = 0 … sábado = 6 | M3 |
| `Time()` | hora de **abertura** do candle atual. O **formato não é dito** (as funções relacionadas usam HHMM) `[?]` | M7a, 10.5 |
| `CurrentTime()`, `Today()` | hora (HHMM) e data do sistema | guarda opcional |
| `BarDuration()` | duração do candle em minutos | M7a |
| `BuyAtMarket(Quantity)`, `SellShortAtMarket(Quantity)` | `Quantity` é `Float` e opcional (padrão = a da aba Execução); deve ser múltiplo do lote | M7 |
| Posição máxima | manda mais que o código | 10.4 |
| `ClosePosition` | cancela as ordens enviadas antes e as abertas, e fecha a posição | M5 |
| `SellToCoverLimit(Limit; Qty)`, `SellToCoverStop(Stop; Limit; Qty)`, `BuyToCoverLimit`, `BuyToCoverStop` | sempre OCO; nunca revertem a posição; enviadas ou atualizadas a cada candle novo (mesma quantidade: edita o OCO; quantidade diferente: cancela e envia outro). Nas chamadas, os argumentos vão **separados por vírgula** | M7 |
| OCO configurado na automação | as coberturas do código são desconsideradas | 10.4 |
| execução de ordem | o código é **reprocessado** (possivelmente no meio do candle) para enviar as coberturas; no reprocessamento não saem ordens novas de exposição. O manual não diz que dados de candle o reprocessamento vê `[?]` | 10.5 |
| modos de execução | "fechamento do candle" (padrão, o mais próximo do backtest) × "condição satisfeita" (não compatível com o backtest) | 10.4 |
| ordens pendentes sem execução | canceladas no fechamento do candle seguinte, a menos que reenviadas | M7 |
| `DailyResult(OpenResult)` | resultado do dia em R$ (padrão `true`: inclui a posição aberta) | M6 |
| `AutomationResult(OpenResult)` | resultado acumulado da automação (padrão `false`) | M6 |
| `ConsoleLog(Texto; Cor)` | aceita concatenar texto e número | M9 |
| atribuição Float → Integer | permitida; trunca a parte decimal | tipos |
| funções do usuário | `Function Nome(p : Tipo; ...) : Tipo; begin ... end;` depois do `var`; o retorno é a atribuição ao nome; **variáveis globais não são visíveis** dentro da função (passe como parâmetro) | M1, M7 |
| inputs | `Nome(padrão);` entre `input` e `var` | M0 |
| estilo Pascal | sem `;` antes de `else`; comentários `//` e `{ }` | geral |

---

## Apêndice C · Calendário 2026–2027

Gerado por `python forca_lab.py calendario --anos 2026 2027` e embutido no NTSL. **Confira com o calendário oficial da B3 antes de operar `[?]`.** O formato interno de data do NTSL é `1AAMMDD` (`1261216` = 16/12/2026).

### Feriados da B3 (dias úteis)

| data | motivo |
|---|---|
| 01/01/2026 (qui) | Confraternização Universal |
| 16/02/2026 (seg) | Carnaval (segunda) |
| 17/02/2026 (ter) | Carnaval (terça) |
| 03/04/2026 (sex) | Sexta-feira Santa |
| 21/04/2026 (ter) | Tiradentes |
| 01/05/2026 (sex) | Dia do Trabalho |
| 04/06/2026 (qui) | Corpus Christi |
| 07/09/2026 (seg) | Independência |
| 12/10/2026 (seg) | Nossa Senhora Aparecida |
| 02/11/2026 (seg) | Finados |
| 20/11/2026 (sex) | Consciência Negra |
| 25/12/2026 (sex) | Natal |
| 01/01/2027 (sex) | Confraternização Universal |
| 08/02/2027 (seg) | Carnaval (segunda) |
| 09/02/2027 (ter) | Carnaval (terça) |
| 26/03/2027 (sex) | Sexta-feira Santa |
| 21/04/2027 (qua) | Tiradentes |
| 27/05/2027 (qui) | Corpus Christi |
| 07/09/2027 (ter) | Independência |
| 12/10/2027 (ter) | Nossa Senhora Aparecida |
| 02/11/2027 (ter) | Finados |
| 15/11/2027 (seg) | Proclamação da República |

### Dias parciais (o robô não opera)

| data | motivo |
|---|---|
| 18/02/2026 (qua) | Quarta de Cinzas (abre 13h) |
| 24/12/2026 (qui) | Véspera de Natal (parcial) |
| 31/12/2026 (qui) | Fim de ano (parcial) |
| 10/02/2027 (qua) | Quarta de Cinzas (abre 13h) |
| 24/12/2027 (sex) | Véspera de Natal (parcial) |
| 31/12/2027 (sex) | Fim de ano (parcial) |

### Feriados da NYSE (só filtram se `UsarFiltroFeriadoUS`)

| data | motivo |
|---|---|
| 01/01/2026 (qui) | New Year's Day |
| 19/01/2026 (seg) | MLK Day |
| 16/02/2026 (seg) | Presidents Day |
| 03/04/2026 (sex) | Good Friday |
| 25/05/2026 (seg) | Memorial Day |
| 19/06/2026 (sex) | Juneteenth |
| 03/07/2026 (sex) | Independence Day |
| 07/09/2026 (seg) | Labor Day |
| 26/11/2026 (qui) | Thanksgiving |
| 25/12/2026 (sex) | Christmas |
| 01/01/2027 (sex) | New Year's Day |
| 18/01/2027 (seg) | MLK Day |
| 15/02/2027 (seg) | Presidents Day |
| 26/03/2027 (sex) | Good Friday |
| 31/05/2027 (seg) | Memorial Day |
| 18/06/2027 (sex) | Juneteenth |
| 05/07/2027 (seg) | Independence Day |
| 06/09/2027 (seg) | Labor Day |
| 25/11/2027 (qui) | Thanksgiving |
| 24/12/2027 (sex) | Christmas |

### Vencimento do WIN (quarta-feira mais próxima do dia 15, meses pares)

| data | contrato |
|---|---|
| 18/02/2026 (qua) | WING26 |
| 15/04/2026 (qua) | WINJ26 |
| 17/06/2026 (qua) | WINM26 |
| 12/08/2026 (qua) | WINQ26 |
| 14/10/2026 (qua) | WINV26 |
| 16/12/2026 (qua) | WINZ26 |
| 17/02/2027 (qua) | WING27 |
| 14/04/2027 (qua) | WINJ27 |
| 16/06/2027 (qua) | WINM27 |
| 18/08/2027 (qua) | WINQ27 |
| 13/10/2027 (qua) | WINV27 |
| 15/12/2027 (qua) | WINZ27 |

### Vencimento do WDO (primeiro dia útil do mês)

| contrato | data | contrato | data |
|---|---|---|---|
| WDOF26 | 02/01/2026 (sex) | WDOF27 | 04/01/2027 (seg) |
| WDOG26 | 02/02/2026 (seg) | WDOG27 | 01/02/2027 (seg) |
| WDOH26 | 02/03/2026 (seg) | WDOH27 | 01/03/2027 (seg) |
| WDOJ26 | 01/04/2026 (qua) | WDOJ27 | 01/04/2027 (qui) |
| WDOK26 | 04/05/2026 (seg) | WDOK27 | 03/05/2027 (seg) |
| WDOM26 | 01/06/2026 (seg) | WDOM27 | 01/06/2027 (ter) |
| WDON26 | 01/07/2026 (qua) | WDON27 | 01/07/2027 (qui) |
| WDOQ26 | 03/08/2026 (seg) | WDOQ27 | 02/08/2027 (seg) |
| WDOU26 | 01/09/2026 (ter) | WDOU27 | 01/09/2027 (qua) |
| WDOV26 | 01/10/2026 (qui) | WDOV27 | 01/10/2027 (sex) |
| WDOX26 | 03/11/2026 (ter) | WDOX27 | 01/11/2027 (seg) |
| WDOZ26 | 01/12/2026 (ter) | WDOZ27 | 01/12/2027 (qua) |

Casos que merecem atenção: **18/02/2026** é, ao mesmo tempo, vencimento do WING26 e Quarta de Cinzas (a B3 abre às 13h); o robô não opera em nenhuma das duas condições.

---

## Apêndice D · Rastreabilidade dos números

Cada número importante do manual vem de um destes lugares. As seções `§` são as do comando `python forca_lab.py matematica --K 81` (a saída vem em inglês de computador: ponto decimal, "pts"). Tudo o que está marcado `[DER]` ou `[LAB]` você pode refazer com o comando indicado.

### D.1 Veio de você `[REP]` (o laboratório não consegue refazer sem os seus CSVs)

| número | valor | onde está |
|---|---|---|
| candidato v20_09 | n = 101 · +7.378 pts · acerto 57,4% · PF 1,69 · drawdown 1.403 pts · 6 de 6 anos | `FORCA_WIN_ESTATISTICA.md`, tabela E3, linha v20_09. Anterior à correção FIX1 e sem custos |
| tamanho da amostra | 47.787 candles de 15 min | `FORCA_WIN_ESTATISTICA.md` (cabeçalho: "WINFUT 2020-2025 + WINQ26 fev-ago/2026") |
| Fato A | −7,9 / +12,6 / +31,3 / +29,4 pts; segue 47 / 50 / 57 / 59% | `NORTH_STAR.md` (o relatório do laboratório imprime a mesma linha, para você comparar) |
| Fato C | MFE/MAE de 1,08 (3 candles) a 1,03 (10 candles) | `FORCA_WIN_ESTATISTICA.md`, tabela do Fato C |
| lista "Proibido" | PF 0,83 e −32 mil pts (V17); 36,7%; 34,4%; V27: edge −21 pts e −2.100 pts em 2026; corte 70 como pico (V22) | `FORCA_WIN_ESTATISTICA.md`, tabela de proibições |
| projeção antiga | +4.200 pts, R$ 840, ~52 trades por ano | `FORCA_WIN_MANUAL_OPERACAO.md` (linha 120) e o livro (linha 842) |

### D.2 Conta feita a partir de D.1 `[DER]`

| número | valor | como obter |
|---|---|---|
| ganho médio e perda média | 312 e 249 pts | `matematica` §1: resolvidos de acerto, PF e PnL reportados |
| RR realizado | 1,25 (nominal 1,20) | §1 |
| expectativa por trade | 73,0 pts = R$ 14,61 por contrato | §1: 7.378 ÷ 101 |
| trades por ano | 19,06 (19,1) | §1: 101 ÷ 5,3 anos. **Supõe** que 47.787 candles sejam 5,3 anos de pregões completos (36 candles por dia, ~250 dias). Se os dados cobrem 2020–2026 com dias incompletos, a frequência real é de 15 a 17 por ano e as contas anuais encolhem 12–20% `[?]`. O `diag` e o `tudo` com os seus CSVs medem isso |
| resultado por ano | R$ 278 sem custo (2,8% de R$ 10 mil); R$ 240 com 10 pts de custo | §1 e §9 (N = 1) |
| intervalo do acerto | 47,7% a 66,6% (Wilson 95%); equilíbrio 44,4% | §2 |
| t, desvio, p bruto | 2,65 · 277 pts por trade · 0,0040 (unilateral) | §2 |
| p ajustado por K | 0,04 (K = 10) · 0,10 (25) · 0,18 (50) · 0,28 (81) · 0,33 (100) | §2 (use `--K 81` para ver o K = 81) |
| composição de K = 81 | candidato + 9 variantes do E3 + 71 células da grade (4 stops × 6 relações × 3 tempos = 72, menos a que é o candidato) | `tudo`, linha "K =" da seção G3 |
| custo que zera o `edge_p` / a expectativa | ~19 pts / 73 pts por trade | §3 |
| 1 pp de acerto ≈ 5,6 pts por trade | (312 + 249) ÷ 100 | §1 |
| trades para confirmar (n e anos) | tabela 9.5 | §4 |
| Kelly | 23,4% (acerto observado) e 5,9% (Wilson inferior); risco de 0,6% | §5 |
| 1 e 5 anos (prejuízo, resultado, DD, sequências) | tabela 8.5 | §6 |
| chance de os limites dispararem | tabela 8.4 | §7 |
| semanas sem trade, 4 trades na semana, anos até 30, 100 e 200 trades, sequências de perdas | 9.5 e 11.3 | §8 |
| portfólio de N módulos | tabela 12.1 | §9 |
| modelo de deriva (payoffs) | tabela 2.3 `[ILUSTRATIVO]` | §10, ou o comando `modelo` |
| pontos de equilíbrio do cap. 2.2 | (SL + c) ÷ (SL + TP) com SL 300 e c = 10 | aritmética direta |
| capital por contrato para 1% de risco | R$ 6.000 | R$ 60 (300 pts × R$ 0,20) ÷ 1% |
| cenários de custo | 10 / 15 / 20 pts (`base`) etc. | tabela do cap. 7.2; `CENARIOS_CUSTO` no código |

### D.3 Medido pelo laboratório `[LAB]` (dados sintéticos)

| número | valor | como refazer |
|---|---|---|
| verificações unitárias | 33, 0 falhas | `python forca_lab.py autoteste` |
| falso positivo do G3 | 11,7% (7 de 60 mundos sem edge; ~189 sinais por mundo) | `autoteste` (e 8% com `autoteste --rapido`, 24 mundos) |
| detecção do G3 | 85% (34 de 40 mundos com edge; ~197 sinais por mundo) | `autoteste` (75% com `--rapido`) |
| espelho × simulador | 6 configurações × 3 custos, 3.415 trades, 0 diferenças | faz parte do `autoteste` (os testes unitários chamam `teste_espelho`) |
| saídas cobertas pelo teste do espelho | SL 696, TP 700, TEMPO 1.150, JANELA 743, BE 126 | contagem feita à parte com um script curto (não incluído); as configurações são as de `teste_espelho` |
| poder na frequência real | com edge: 10 APROVADO / 9 INCONCLUSIVO / 1 REPROVADO; sem edge: 0 / 12 / 8 (20 mundos de cada, 18,2 trades por ano) | `python forca_lab.py estudo-poder --mundos 20` |
| teste de mutação | 5 de 6 defeitos plantados no espelho foram pegos (o sexto era um comando redundante) | feito uma vez, durante a construção; **o script não está no pacote e não dá para refazer por comando** |
| calendário de 2026 | feriados do Brasil e dos EUA, dias parciais e vencimentos do WIN e do WDO batem com a tabela de 2026 do V20.4 | teste unitário do `autoteste`. A tabela do V20.4 não é fonte oficial: **não substitui** a conferência com a B3 |

### D.4 Vem da documentação da plataforma `[NTSL]`

Manual da Nelogica v4.7 (14/10/2026): Apêndice B. O que o manual não diz está marcado `[?]` e só o console do seu Profit responde (10.5).

### D.5 O que nenhuma fonte sustenta

| afirmação | situação |
|---|---|
| "o candidato dá R$ 240 por ano" | **condicional** a: edge real, custo de 10 pts por trade, frequência de 19 trades por ano e 1 contrato |
| "custo base de 10 a 20 pts" | **estimativa**; nunca foi medido (G7) |
| preenchimento do alvo no toque | **otimista**; só a conta real diz |
| contexto, break-even, motores alternativos | `[HIP]`, sem teste em dados reais |
| calendário de 2028 em diante | não existe; gere com `calendario` e confira com a B3 |

---

## Apêndice E · Glossário

| termo | o que é |
|---|---|
| **acerto (win%)** | fração dos trades com resultado líquido positivo |
| **α (alfa)** | chance de falso positivo que o teste aceita (5% ou 10% neste manual) |
| **aceleração** | volume do candle ÷ média do volume dos últimos 20 candles (a média inclui o candle atual) |
| **bNovo** | variável do robô: `true` só na primeira execução de cada candle; o resto da lógica de contagem só avança nela |
| **bootstrap** | reamostrar os próprios trades, com reposição, para ver como o resultado variaria com outra ordem ou outra amostra |
| **break-even (BE)** | mover o stop para a entrada depois que o trade andou X pontos a favor `[HIP]` |
| **candle forte / intenso** | `\|F\|` ≥ 70 / ≥ 85 |
| **contrato vigente** | o contrato de mini-índice em liquidez no momento (por exemplo WINZ26); o WINFUT é a série contínua usada para análise |
| **corte** | limite de `\|F\|` que define "forte" (70) |
| **custo (c)** | o que cada trade perde para slippage e taxas, em pontos (cap. 7.2) |
| **DD (drawdown)** | maior queda do resultado acumulado, do pico até o vale seguinte |
| **edge** | vantagem estatística: expectativa líquida positiva que sobrevive ao custo e à seleção entre variantes |
| **`edge_p`** | limite inferior de Wilson (95%) do acerto menos o ponto de equilíbrio líquido de custo, em pontos percentuais. Positivo: o acerto paga o payoff mesmo no pior valor plausível |
| **emenda** | troca de contrato dentro de um CSV contínuo; cria um salto de preço que não é movimento do mercado |
| **espelho** | o robô V21 reescrito em Python, com a mesma máquina de estados; serve para conferir o NTSL contra o laboratório |
| **expectativa** | resultado médio por trade (em pontos ou em R$) |
| **F (força)** | Massa × Aceleração × 100, limitada a ±100 |
| **Fatos A, B e C** | A: o retorno depois do candle forte depende do tamanho da sequência. B: o retorno por hora. C: MFE e MAE depois do gatilho |
| **FIX1** | correção anterior do backtest do projeto (documentada em `NORTH_STAR.md` e `HIPOTESE.md`). Os números reportados do candidato antecedem essa correção |
| **G0 a G7** | os portões do cap. 9 |
| **gap** | abertura longe do fechamento anterior; o stop executa na abertura, não no nível do stop |
| **IC95** | intervalo de confiança de 95% |
| **idempotência** | o código pode rodar mais de uma vez no mesmo candle e o resultado é o mesmo: só a primeira execução conta |
| **K** | número de variantes olhadas até chegar ao candidato; entra na correção do teste de seleção |
| **Kelly** | fração do capital que maximiza o crescimento se o acerto e o payoff fossem conhecidos; com incerteza, usa-se uma pequena fração dela (8.2) |
| **laboratório** | `forca_lab.py` |
| **MAE, MFE** | maior movimento contra (MAE) e a favor (MFE) do trade, desde a entrada |
| **massa** | (fechamento − abertura) ÷ (máxima − mínima) do candle, de −1 a +1 |
| **max-T** | correção de múltiplos testes: compara o candidato com o **maior** t entre as K variantes sob o nulo |
| **módulo (M0 a M9)** | uma camada do robô com contrato próprio (cap. 1.2) |
| **NTSL** | a linguagem de automação do Profit (Nelogica) |
| **OCO** | "uma cancela a outra": stop e alvo enviados juntos; quando um executa, o outro é cancelado |
| **p bruto / p ajustado** | probabilidade de um resultado tão bom sob "nenhuma informação" / a mesma probabilidade depois de descontar que o candidato foi o melhor de K |
| **perfil** | arquivo JSON com tudo que muda de um ativo para outro (M0) |
| **PF (profit factor)** | soma dos ganhos ÷ soma das perdas |
| **planalto** | região do espaço de parâmetros em que as células vizinhas dão resultados parecidos; é onde se escolhe, nunca no pico |
| **Poisson** | modelo para a contagem de eventos raros (trades por semana) |
| **ponto de equilíbrio** | acerto mínimo para a expectativa ser zero: (stop + custo) ÷ (stop + alvo) |
| **portão (gate)** | pergunta com critério fixado antes do resultado |
| **reprocessamento** | execução do código fora do fechamento do candle, causada pela execução de uma ordem (Apêndice B) |
| **RR** | relação alvo ÷ stop |
| **Šidák** | p ajustado = 1 − (1 − p)^K; supõe variantes independentes |
| **slippage** | diferença entre o preço esperado e o executado |
| **sequência** | candles fortes seguidos no mesmo lado (`seqC` compra, `seqV` venda) |
| **tick** | menor variação de preço; no WIN, 5 pontos |
| **trava de parâmetros** | o robô só opera com a referência; outro valor exige `ConfirmoValidacaoLab(true)` (10.6) |
| **Wald (identidade)** | resultado esperado do período = número esperado de trades × expectativa por trade |
| **walk-forward** | escolher os parâmetros só com o passado e operar o ano seguinte, repetindo ano a ano |
| **Wilson** | intervalo de confiança para uma proporção; melhor que o normal quando n é pequeno |
| **WINFUT** | série contínua do mini-índice no Profit |

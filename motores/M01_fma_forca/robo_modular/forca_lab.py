#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
forca_lab.py - Laboratorio de pesquisa do robo FORCA (modular, por perfil de ativo).

So biblioteca padrao. Testado na Python 3.13; nao usa recursos novos e deve rodar da 3.9 em diante. Nada de pip.

Pergunta que responde, com regras de aprovacao fixadas ANTES de ver o resultado:
  "O edge existe? Resiste a custos? Resiste a ter sido escolhido entre varias
   variacoes? Funciona fora da amostra? Qual o risco de operar?"

Camadas do robo que o laboratorio espelha (ver FORCA_ROBO_MODULAR.md):
  PERFIL -> DADOS -> MOTOR -> CONTEXTO -> GATILHO -> PAYOFF/SAIDA -> RISCO -> RELATORIO

Uso rapido:   python forca_lab.py --ajuda
"""
from __future__ import annotations

import sys
import os
import json
import math
import random
import argparse
import datetime as dt
from collections import namedtuple, defaultdict, deque
from dataclasses import dataclass, field, asdict, replace
from types import SimpleNamespace

VERSAO = "1.0 (2026-12-02)"

# =============================================================================
# 0. PERFIL DO ATIVO  (tudo que muda de um ativo para outro mora aqui)
# =============================================================================


@dataclass
class Custos:
    nome: str = "ideal"
    slip_entrada: float = 0.0   # pts adversos na entrada a mercado
    slip_stop: float = 0.0      # pts adversos quando o stop executa (stop a mercado)
    slip_saida: float = 0.0     # pts adversos em saida a mercado (tempo/janela)
    fixo_pts: float = 0.0       # corretagem + emolumentos por contrato (ida e volta), em pts


# Cenarios de custo. SAO HIPOTESES: troque pelos numeros reais da sua corretora.
# Em WIN, 1 pt = R$0,20 -> R$1,00 de custo fixo = 5 pts.
CENARIOS_CUSTO = {
    "ideal": Custos("ideal", 0.0, 0.0, 0.0, 0.0),
    "leve": Custos("leve", 5.0, 5.0, 5.0, 2.5),
    "base": Custos("base", 5.0, 10.0, 5.0, 5.0),
    "duro": Custos("duro", 10.0, 20.0, 10.0, 5.0),
}


@dataclass
class Perfil:
    nome: str = "WIN"
    ativo_tipo: str = "WIN"            # regra de vencimento: WIN | WDO | NENHUM
    ponto_rs: float = 0.20             # R$ por ponto por contrato
    tick: float = 5.0
    barra_min: int = 15
    janela: tuple = (9, 12)            # (hora_inicio, hora_fim) em horas cheias
    motor: str = "forca_ma"
    motor_prm: dict = field(default_factory=lambda: dict(
        periodo_vol=20, corte=70.0, corte_intenso=85.0))
    n_fortes: int = 4
    sl: float = 300.0
    tp: float = 360.0
    maxbar: int = 6
    be_gatilho: float = 0.0            # 0 = desligado; >0 = apos o lucro maximo atingir X pts, o stop vai para a entrada + be_offset
    be_offset: float = 0.0
    bloqueio_emenda: int = 20          # candles bloqueados apos troca de fonte/contrato
    usar_feriado_us: bool = False
    usar_vencimento: bool = True
    permite_ultima_barra: bool = False  # True = replica o backtest antigo (entrava no ultimo candle)
    capital_rs: float = 10000.0
    risco_pct: float = 1.0
    max_contratos: int = 1             # igual ao input MaxContratos do robo; so aumente depois do G7
    colunas: dict = field(default_factory=lambda: dict(
        data=1, hora=2, o=3, h=4, l=5, c=6, vol=8))
    aprovacao: dict = field(default_factory=lambda: dict(
        pf_min=1.2, edge_p_min=0.0, n_min=100, anos_pos_frac=0.8,
        dd_max_rs=3000.0, p_adj_max=0.10, wf_pf_min=1.0, custo_gate="base"))
    notas: str = ""

    def salvar(self, caminho):
        d = asdict(self)
        d["janela"] = list(self.janela)
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2, ensure_ascii=False)

    @staticmethod
    def carregar(caminho):
        with open(caminho, encoding="utf-8") as f:
            d = json.load(f)
        base = asdict(Perfil())
        base.update(d)
        base["janela"] = tuple(base["janela"])
        return Perfil(**base)


def perfil_win():
    return Perfil(notas="WIN mini-indice, 15min. Parametros validados SO na amostra "
                        "(ver NORTH_STAR). Nada aprovado para dinheiro real.")


def perfil_wdo():
    # MODELO NAO VALIDADO: unidades do WDO diferem do WIN (preco ~5.xxx; ponto = R$10).
    # sl/tp aqui sao PLACEHOLDERS: calibre com o comando 'calibrar' antes de qualquer teste.
    return Perfil(nome="WDO", ativo_tipo="WDO", ponto_rs=10.0, tick=0.5,
                  sl=5.0, tp=6.0, maxbar=6, usar_feriado_us=True,
                  notas="MODELO NAO VALIDADO. Confirme valor do ponto e tick no site da B3; "
                        "calibre sl/tp pela volatilidade do proprio ativo (comando 'calibrar').")


PERFIS = {"WIN": perfil_win, "WDO": perfil_wdo}


def obter_perfil(arg):
    if arg is None:
        return perfil_win()
    if arg.upper() in PERFIS:
        return PERFIS[arg.upper()]()
    return Perfil.carregar(arg)


# =============================================================================
# 1. CALENDARIO (B3 + EUA) - gerado por regra; CONFIRME no calendario oficial da B3
# =============================================================================

LETRA_MES = {1: "F", 2: "G", 3: "H", 4: "J", 5: "K", 6: "M",
             7: "N", 8: "Q", 9: "U", 10: "V", 11: "X", 12: "Z"}


def pascoa(y):
    a = y % 19
    b, c = divmod(y, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l_ = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l_) // 451
    mes = (h + l_ - 7 * m + 114) // 31
    dia = ((h + l_ - 7 * m + 114) % 31) + 1
    return dt.date(y, mes, dia)


def _nesimo_dia_semana(y, m, wd, n):
    """n-esimo dia da semana wd (0=seg) do mes; n<0 -> ultimo."""
    if n > 0:
        d = dt.date(y, m, 1)
        d += dt.timedelta(days=(wd - d.weekday()) % 7)
        return d + dt.timedelta(weeks=n - 1)
    ult = dt.date(y + (m == 12), (m % 12) + 1, 1) - dt.timedelta(days=1)
    return ult - dt.timedelta(days=(ult.weekday() - wd) % 7)


def feriados_br(y):
    """Feriados em que a B3 nao opera (regra). Consciencia Negra: nacional desde 2024."""
    p = pascoa(y)
    h = {
        dt.date(y, 1, 1): "Confraternizacao Universal",
        p - dt.timedelta(days=48): "Carnaval (segunda)",
        p - dt.timedelta(days=47): "Carnaval (terca)",
        p - dt.timedelta(days=2): "Sexta-feira Santa",
        dt.date(y, 4, 21): "Tiradentes",
        dt.date(y, 5, 1): "Dia do Trabalho",
        p + dt.timedelta(days=60): "Corpus Christi",
        dt.date(y, 9, 7): "Independencia",
        dt.date(y, 10, 12): "Nossa Senhora Aparecida",
        dt.date(y, 11, 2): "Finados",
        dt.date(y, 11, 15): "Proclamacao da Republica",
        dt.date(y, 12, 25): "Natal",
    }
    if y >= 2024:
        h[dt.date(y, 11, 20)] = "Consciencia Negra"
    return h


def dias_parciais(y):
    """Dias com pregao parcial/atipico: evitar (conservador)."""
    p = pascoa(y)
    out = {p - dt.timedelta(days=46): "Quarta de Cinzas (abre 13h)"}
    for dia, nome in ((24, "Vespera de Natal (parcial)"), (31, "Fim de ano (parcial)")):
        d = dt.date(y, 12, dia)
        if d.weekday() < 5:
            out[d] = nome
    return out


def feriados_us(y):
    """Feriados da NYSE (regra de 'observado': sab->sex, dom->seg)."""
    h = {}

    def obs(d, nome):
        if d.weekday() == 5:
            d -= dt.timedelta(days=1)
        elif d.weekday() == 6:
            d += dt.timedelta(days=1)
        h[d] = nome

    d = dt.date(y, 1, 1)
    if d.weekday() == 6:
        h[d + dt.timedelta(days=1)] = "New Year's Day (observado)"
    elif d.weekday() != 5:          # NYSE nao folga na sexta se 1/jan cai no sabado
        h[d] = "New Year's Day"
    h[_nesimo_dia_semana(y, 1, 0, 3)] = "MLK Day"
    h[_nesimo_dia_semana(y, 2, 0, 3)] = "Presidents Day"
    h[pascoa(y) - dt.timedelta(days=2)] = "Good Friday"
    h[_nesimo_dia_semana(y, 5, 0, -1)] = "Memorial Day"
    if y >= 2022:
        obs(dt.date(y, 6, 19), "Juneteenth")
    obs(dt.date(y, 7, 4), "Independence Day")
    h[_nesimo_dia_semana(y, 9, 0, 1)] = "Labor Day"
    h[_nesimo_dia_semana(y, 11, 3, 4)] = "Thanksgiving"
    obs(dt.date(y, 12, 25), "Christmas")
    return h


def _util(d, fer):
    return d.weekday() < 5 and d not in fer


def vencimentos_win(y, fer=None):
    """WIN: quarta-feira mais proxima do dia 15 dos meses pares; se nao for dia util, o proximo."""
    fer = feriados_br(y) if fer is None else fer
    out = {}
    for m in (2, 4, 6, 8, 10, 12):
        d15 = dt.date(y, m, 15)
        wd = d15.weekday()
        prox = d15 + dt.timedelta(days=(2 - wd) % 7)
        ant = d15 - dt.timedelta(days=(wd - 2) % 7)
        d = prox if (prox - d15) < (d15 - ant) else ant
        while not _util(d, fer):
            d += dt.timedelta(days=1)
        out[d] = "WIN%s%02d (vencimento)" % (LETRA_MES[m], y % 100)
    return out


def vencimentos_wdo(y, fer=None):
    """WDO: primeiro dia util de cada mes (contrato do proprio mes)."""
    fer = feriados_br(y) if fer is None else fer
    out = {}
    for m in range(1, 13):
        d = dt.date(y, m, 1)
        while not _util(d, fer):
            d += dt.timedelta(days=1)
        out[d] = "WDO%s%02d (vencimento)" % (LETRA_MES[m], y % 100)
    return out


def info_dia(d, perfil, cache):
    """Retorna (seguro: bool, motivo: str) para a data d."""
    y = d.year
    if y not in cache:
        fb = feriados_br(y)
        cache[y] = dict(br=fb, us=feriados_us(y), par=dias_parciais(y),
                        win=vencimentos_win(y, fb), wdo=vencimentos_wdo(y, fb))
    c = cache[y]
    if d.weekday() >= 5:
        return False, "fim de semana"
    if d in c["br"]:
        return False, c["br"][d]
    if d in c["par"]:
        return False, c["par"][d]
    if perfil.usar_feriado_us and d in c["us"]:
        return False, "EUA: " + c["us"][d]
    if perfil.usar_vencimento:
        if perfil.ativo_tipo == "WIN" and d in c["win"]:
            return False, c["win"][d]
        if perfil.ativo_tipo == "WDO" and d in c["wdo"]:
            return False, c["wdo"][d]
    return True, ""


def data_ntsl(d):
    """Formato de data da NTSL: 1AAMMDD (ex.: 2026-02-18 -> 1260218). Fonte: manual NTSL v4.7."""
    return 1000000 + (d.year - 2000) * 10000 + d.month * 100 + d.day


def gerar_calendario_ntsl(anos):
    """Gera as funcoes de calendario em NTSL para colar no robo (datas no formato 1AAMMDD)."""
    br, par, us, win, wdo = {}, {}, {}, {}, {}
    for y in anos:
        fb = feriados_br(y)
        br.update({d: n for d, n in fb.items() if d.weekday() < 5})
        par.update(dias_parciais(y))
        us.update({d: n for d, n in feriados_us(y).items() if d.weekday() < 5})
        win.update(vencimentos_win(y, fb))
        wdo.update(vencimentos_wdo(y, fb))

    def func(nome, itens, titulo):
        out = ["// %s" % titulo,
               "Function %s(iD : Integer): Boolean;" % nome, "begin",
               "  %s :=" % nome]
        itens = sorted(itens.items())
        for j, (d, desc) in enumerate(itens):
            fim = ";" if j == len(itens) - 1 else " or"
            out.append("    (iD = %d)%s   // %s" % (data_ntsl(d), fim, desc))
        out += ["end;", ""]
        return "\n".join(out)

    cab = ("// ===== CALENDARIO GERADO por forca_lab.py (%s) - anos %s =====\n"
           "// Datas no formato NTSL 1AAMMDD. CONFIRME no calendario oficial da B3 antes de operar.\n"
           % (VERSAO, ",".join(str(a) for a in anos)))
    return cab + "\n" + "\n".join([
        func("EhFeriadoBR", br, "Feriados B3 (dias uteis)"),
        func("EhDiaParcial", par, "Dias atipicos: Quarta de Cinzas, vesperas de Natal/Ano Novo"),
        func("EhFeriadoUS", us, "Feriados NYSE (dias uteis)"),
        func("EhVencimentoWIN", win, "Vencimento WIN: quarta mais proxima do dia 15, meses pares"),
        func("EhVencimentoWDO", wdo, "Vencimento WDO: 1o dia util do mes"),
    ])


# =============================================================================
# 2. DADOS
# =============================================================================


def _pnum(s):
    s = s.strip().replace(".", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return 0.0


def ler_csv(caminho, cols):
    """Formato Profit: ';' como separador, '.' milhar, ',' decimal; com ou sem cabecalho."""
    out = []
    ncol = max(cols.values())
    with open(caminho, encoding="latin-1") as f:
        for ln in f:
            p = ln.rstrip("\r\n").split(";")
            if len(p) <= ncol:
                continue
            ds = p[cols["data"]].strip()
            if not ds or not ds[0].isdigit():
                continue
            try:
                dd, mm, yy = ds.split("/")
                hs = p[cols["hora"]].strip()
                if ":" in hs:
                    hh, mi = hs.split(":")[:2]
                else:
                    hs = hs.zfill(4)
                    hh, mi = hs[:2], hs[2:4]
                data = dt.date(int(yy), int(mm), int(dd))
                tm = int(hh) * 60 + int(mi)
            except (ValueError, IndexError):
                continue
            o, h, l_, c = (_pnum(p[cols[k]]) for k in ("o", "h", "l", "c"))
            if h <= 0 or l_ <= 0:
                continue
            out.append((data, tm, o, h, l_, c, _pnum(p[cols["vol"]])))
    return out


def parse_fonte(txt):
    """'arquivo.csv' ou 'arquivo.csv@2026-06-18@2026-08-11' (janela de datas da fonte)."""
    p = txt.split("@")
    ini = dt.date.fromisoformat(p[1]) if len(p) > 1 and p[1] else None
    fim = dt.date.fromisoformat(p[2]) if len(p) > 2 and p[2] else None
    return p[0], ini, fim


def montar_serie(specs, perfil):
    """specs: lista de (caminho, ini, fim). Junta, ordena, remove duplicatas e marca bloqueios."""
    todos = []
    brutos = 0
    for si, (cam, ini, fim) in enumerate(specs):
        for r in ler_csv(cam, perfil.colunas):
            brutos += 1
            if (ini and r[0] < ini) or (fim and r[0] > fim):
                continue
            todos.append((r[0], r[1], si) + r[2:])
    todos.sort(key=lambda r: (r[0], r[1], r[2]))
    return serie_de_linhas(todos, perfil, brutos)


def serie_de_linhas(todos, perfil, brutos=None):
    """todos: (data, tm, src, o, h, l, c, v) ja ordenado."""
    S = SimpleNamespace(data=[], tm=[], src=[], o=[], h=[], l=[], c=[], v=[], dia=[], ano=[])
    ult = None
    dup = 0
    for r in todos:
        chave = (r[0], r[1])
        if chave == ult:
            dup += 1
            continue
        ult = chave
        S.data.append(r[0]); S.tm.append(r[1]); S.src.append(r[2])
        S.o.append(r[3]); S.h.append(r[4]); S.l.append(r[5]); S.c.append(r[6]); S.v.append(r[7])
        S.dia.append(r[0].toordinal()); S.ano.append(r[0].year)
    S.n = len(S.data)
    S.duplicatas = dup
    S.brutos = brutos if brutos is not None else len(todos)
    marcar(S, perfil)
    return S


def marcar(S, perfil):
    cache, memo = {}, {}
    S.seguro = []
    for d in S.data:
        if d not in memo:
            memo[d] = info_dia(d, perfil, cache)[0]
        S.seguro.append(memo[d])
    S.emenda = [False] * S.n
    nb = max(perfil.bloqueio_emenda, int(perfil.motor_prm.get("periodo_vol", 20)))
    for j in range(min(nb, S.n)):
        S.emenda[j] = True
    for i in range(1, S.n):
        if S.src[i] != S.src[i - 1]:
            for j in range(i, min(i + perfil.bloqueio_emenda, S.n)):
                S.emenda[j] = True
    S.ok = [a and not b for a, b in zip(S.seguro, S.emenda)]


def anos_de_dados(S):
    if S.n < 2:
        return 0.0
    return (S.data[-1] - S.data[0]).days / 365.25


def diagnostico(S, perfil):
    """Retorna dict com a saude dos dados (buracos, dias incompletos, saltos, volume)."""
    d = {}
    d["candles"] = S.n
    d["brutos"] = S.brutos
    d["duplicatas_removidas"] = S.duplicatas
    if S.n == 0:
        return d
    d["inicio"], d["fim"] = str(S.data[0]), str(S.data[-1])
    d["anos"] = round(anos_de_dados(S), 2)
    por_dia = defaultdict(int)
    for x in S.data:
        por_dia[x] += 1
    cont = sorted(por_dia.values())
    med = cont[len(cont) // 2]
    d["dias"] = len(por_dia)
    d["candles_por_dia_mediana"] = med
    # convencao da hora do CSV: o 1o candle do dia deve ser o da ABERTURA (WIN 09:00), nao o do fechamento
    prim, ult = {}, {}
    for x, tm_ in zip(S.data, S.tm):
        if x not in prim or tm_ < prim[x]:
            prim[x] = tm_
        if x not in ult or tm_ > ult[x]:
            ult[x] = tm_

    def _moda(dic):
        c_ = defaultdict(int)
        for v_ in dic.values():
            c_[v_] += 1
        return max(c_.items(), key=lambda kv: (kv[1], -kv[0]))[0]
    d["primeiro_candle_tipico"] = "%02d:%02d" % divmod(_moda(prim), 60)
    d["ultimo_candle_tipico"] = "%02d:%02d" % divmod(_moda(ult), 60)
    d["dias_incompletos"] = sorted(str(k) for k, v in por_dia.items() if v < 0.8 * med)[:30]
    # dias uteis esperados sem nenhum candle (dentro do periodo)
    cache, faltam = {}, []
    dd = S.data[0]
    while dd <= S.data[-1]:
        if dd.weekday() < 5 and dd not in por_dia and dd not in feriados_br(dd.year):
            faltam.append(str(dd))
        dd += dt.timedelta(days=1)
    d["dias_uteis_sem_dado"] = faltam[:40]
    d["n_dias_uteis_sem_dado"] = len(faltam)
    # candles por ano
    pa = defaultdict(int)
    for a in S.ano:
        pa[a] += 1
    d["candles_por_ano"] = dict(sorted(pa.items()))
    # volume zerado e range suspeito
    d["volume_zero"] = sum(1 for v in S.v if v <= 0)
    rngs = sorted(h - l_ for h, l_ in zip(S.h, S.l))
    d["range_mediano_pts"] = round(rngs[len(rngs) // 2], 2)
    precos = sorted(S.c)
    d["preco_mediano"] = round(precos[len(precos) // 2], 2)
    d["alerta_unidade"] = bool(d["preco_mediano"] > 0 and d["range_mediano_pts"] > 0.05 * d["preco_mediano"])
    # saltos entre candles consecutivos do mesmo dia e entre dias (candidatos a emenda de contrato)
    saltos = []
    for i in range(1, S.n):
        gap = abs(S.o[i] - S.c[i - 1])
        saltos.append((gap, i))
    saltos.sort(reverse=True)
    gmed = sorted(g for g, _ in saltos)[len(saltos) // 2]
    d["gap_mediano_pts"] = round(gmed, 2)
    d["maiores_saltos"] = [(str(S.data[i]), "%02d:%02d" % divmod(S.tm[i], 60), round(g, 1))
                           for g, i in saltos[:8]]
    d["fontes"] = len(set(S.src))
    d["bloqueados_calendario"] = sum(1 for x in S.seguro if not x)
    d["bloqueados_emenda"] = sum(1 for x in S.emenda if x)
    return d


# =============================================================================
# 3. MOTOR (registro: troque o motor sem mexer no resto)
# =============================================================================

MOTORES = {}


def motor(nome):
    def deco(f):
        MOTORES[nome] = f
        return f
    return deco


def _clamp(x, lo=-100.0, hi=100.0):
    return hi if x > hi else (lo if x < lo else x)


def _prefixo(vs):
    p = [0.0]
    for x in vs:
        p.append(p[-1] + x)
    return p


@motor("forca_ma")
def _forca_ma(S, prm):
    """F = Massa x Aceleracao x 100. Massa=(C-O)/(H-L); Aceleracao=Volume/Media(20,Volume)."""
    pv = int(prm.get("periodo_vol", 20))
    pref = _prefixo(S.v)
    F = [0.0] * S.n
    for i in range(S.n):
        rng = S.h[i] - S.l[i]
        if rng <= 0:
            rng = 0.0001
        vm = (pref[i + 1] - pref[i + 1 - pv]) / pv if i + 1 >= pv else 1.0
        if vm <= 0:
            vm = 1.0
        F[i] = _clamp((S.c[i] - S.o[i]) / rng * (S.v[i] / vm) * 100.0)
    return F


@motor("forca_ma_hora")
def _forca_ma_hora(S, prm):
    """CANDIDATO (nao validado): aceleracao = volume / media do MESMO horario nos dias anteriores."""
    dias = int(prm.get("dias_ref", 20))
    hist = defaultdict(lambda: deque(maxlen=dias))
    F = [0.0] * S.n
    for i in range(S.n):
        q = hist[S.tm[i]]
        vm = (sum(q) / len(q)) if len(q) >= 5 else 0.0
        if vm <= 0:
            vm = S.v[i] if S.v[i] > 0 else 1.0
        rng = max(S.h[i] - S.l[i], 0.0001)
        F[i] = _clamp((S.c[i] - S.o[i]) / rng * (S.v[i] / vm) * 100.0)
        q.append(S.v[i])
    return F


@motor("corpo_atr")
def _corpo_atr(S, prm):
    """CANDIDATO (nao validado, sem volume): corpo / (k x ATR simples)."""
    per = int(prm.get("periodo_atr", 14))
    k = float(prm.get("k", 1.0))
    rng = [h - l_ for h, l_ in zip(S.h, S.l)]
    pref = _prefixo(rng)
    F = [0.0] * S.n
    for i in range(S.n):
        atr = (pref[i + 1] - pref[i + 1 - per]) / per if i + 1 >= per else 0.0
        if atr <= 0:
            continue
        F[i] = _clamp((S.c[i] - S.o[i]) / (k * atr) * 100.0)
    return F


def calcular_motor(S, perfil):
    if perfil.motor not in MOTORES:
        raise SystemExit("Motor desconhecido: %s (disponiveis: %s)" % (perfil.motor, ", ".join(MOTORES)))
    return MOTORES[perfil.motor](S, perfil.motor_prm)


# =============================================================================
# 4. CONTEXTO (opcional; padrao = nenhum)
# =============================================================================


def ctx_sma_inclinada(S, per):
    """Replica o filtro de media do teste antigo: preco do lado certo da SMA(per) e SMA inclinada."""
    pref = _prefixo(S.c)

    def sma(i):
        return (pref[i + 1] - pref[i + 1 - per]) / per if i + 1 >= per else None

    def f(S_, i, lado):
        m = sma(i)
        mp = sma(i - per) if i - per >= 0 else None
        if m is None or mp is None:
            return 0.0
        c = S_.c[i]
        ok = (c > m and m > mp) if lado == 1 else (c < m and m < mp)
        return 1.0 if ok else 0.0
    return f


def ctx_volume_acima_media(S, per=20):
    pref = _prefixo(S.v)

    def f(S_, i, lado):
        vm = (pref[i + 1] - pref[i + 1 - per]) / per if i + 1 >= per else 0.0
        return 1.0 if S_.v[i] >= vm else 0.0
    return f


def combinar_ctx(*fs):
    fs = [f for f in fs if f is not None]
    if not fs:
        return None

    def g(S_, i, lado):
        w = 1.0
        for f in fs:
            w *= f(S_, i, lado)
            if w <= 0:
                return 0.0
        return w
    return g


# =============================================================================
# 5. GATILHO (sequencia) e PAYOFF/SAIDA (simulador)
# =============================================================================


def _janela_min(perfil):
    return perfil.janela[0] * 60, perfil.janela[1] * 60


def sequencias(S, F, perfil, livre=False):
    """sc[i]/sv[i] = n. de candles fortes consecutivos terminando em i.
    Conta so dentro da janela (ou em qualquer hora, se livre) e em dia seguro; nunca cruza dias."""
    corte = float(perfil.motor_prm.get("corte", 70.0))
    w0, w1 = _janela_min(perfil)
    n = S.n
    sc = [0] * n
    sv = [0] * n
    for i in range(n):
        if not S.ok[i]:
            continue
        if not livre and not (w0 <= S.tm[i] < w1):
            continue
        mesmo_dia = i > 0 and S.dia[i] == S.dia[i - 1]
        if F[i] >= corte:
            sc[i] = (sc[i - 1] + 1) if mesmo_dia else 1
        if F[i] <= -corte:
            sv[i] = (sv[i - 1] + 1) if mesmo_dia else 1
    return sc, sv


def entrada_ok(S, i, perfil):
    """Pode entrar no fechamento do candle i? (mesma regra do robo)."""
    w0, w1 = _janela_min(perfil)
    if not S.ok[i] or not (w0 <= S.tm[i] < w1):
        return False
    if not perfil.permite_ultima_barra and S.tm[i] + perfil.barra_min >= w1:
        return False  # entrar no ultimo candle da janela = trade de zero candles inteiros
    return True


Trade = namedtuple("Trade", "i k lado pts motivo mfe mae data ano w")


def simular(S, i, lado, sl, tp, maxbar, perfil, custos, be=None, be_off=0.0):
    """Entrada a mercado no fechamento do candle i. Convencoes CONSERVADORAS:
    - se SL e TP caem no mesmo candle, vale o SL;
    - stop a mercado que abre em gap executa na abertura (pior que o nivel);
    - saida por tempo no fechamento do ultimo candle; saida por janela/dia na abertura do 1o candle fora.
    Retorna (pts_liquidos, k_saida, motivo, mfe, mae)."""
    _, w1 = _janela_min(perfil)
    n = S.n
    if be is None and getattr(perfil, "be_gatilho", 0.0) > 0:
        be, be_off = perfil.be_gatilho, perfil.be_offset
    e = S.c[i] + lado * custos.slip_entrada
    stop = e - lado * sl
    alvo = e + lado * tp
    mfe = mae = 0.0
    kmax = min(i + maxbar, n - 1)
    k = i
    movido = False
    px = None
    motivo = None
    for k in range(i + 1, kmax + 1):
        if S.dia[k] != S.dia[i] or S.tm[k] >= w1:
            px = S.o[k] - lado * custos.slip_saida
            motivo = "JANELA"
            break
        hi, lo = S.h[k], S.l[k]
        if lado == 1:
            fav, adv = hi - e, e - lo
            hit_sl, hit_tp = lo <= stop, hi >= alvo
        else:
            fav, adv = e - lo, hi - e
            hit_sl, hit_tp = hi >= stop, lo <= alvo
        if fav > mfe:
            mfe = fav
        if adv > mae:
            mae = adv
        if hit_sl:
            nivel = min(stop, S.o[k]) if lado == 1 else max(stop, S.o[k])
            px = nivel - lado * custos.slip_stop
            motivo = "BE" if movido else "SL"
            break
        if hit_tp:
            px = alvo
            motivo = "TP"
            break
        if be is not None and not movido and mfe >= be:
            stop = e + lado * be_off      # vale a partir do proximo candle (sem lookahead)
            movido = True
    else:
        k = kmax
        px = S.c[k] - lado * custos.slip_saida
        motivo = "TEMPO"
    pts = lado * (px - e) - custos.fixo_pts
    return pts, k, motivo, mfe, mae


def gerar_trades(S, sc, sv, perfil, custos, ctx=None, be=None, be_off=0.0):
    """Varre a serie; um trade por vez; apos a saida no candle k, volta a olhar em k+1."""
    out = []
    n = S.n
    nf = perfil.n_fortes
    i = 1
    while i < n - 1:
        if not entrada_ok(S, i, perfil):
            i += 1
            continue
        lado = 1 if sc[i] >= nf else (-1 if sv[i] >= nf else 0)
        if lado == 0:
            i += 1
            continue
        w = 1.0
        if ctx is not None:
            w = ctx(S, i, lado)
            if w <= 0:
                i += 1
                continue
        pts, k, mot, mfe, mae = simular(S, i, lado, perfil.sl, perfil.tp, perfil.maxbar,
                                        perfil, custos, be, be_off)
        out.append(Trade(i, k, lado, pts, mot, mfe, mae, S.data[i], S.ano[i], w))
        i = k + 1
    return out


# =============================================================================
# 6. METRICAS
# =============================================================================


def wilson_inf(p, n, z=1.96):
    if n <= 0:
        return 0.0
    den = 1 + z * z / n
    ctr = (p + z * z / (2 * n)) / den
    mar = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return ctr - mar


def wilson_sup(p, n, z=1.96):
    if n <= 0:
        return 1.0
    den = 1 + z * z / n
    ctr = (p + z * z / (2 * n)) / den
    mar = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return ctr + mar


def media_dp(xs):
    n = len(xs)
    if n == 0:
        return 0.0, 0.0
    m = sum(xs) / n
    if n < 2:
        return m, 0.0
    v = sum((x - m) ** 2 for x in xs) / (n - 1)
    return m, math.sqrt(v)


def tstat(xs):
    n = len(xs)
    if n < 2:
        return 0.0
    m, sd = media_dp(xs)
    return m / (sd / math.sqrt(n)) if sd > 0 else 0.0


def phi(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def pvalor_unilateral(t):
    """P(Z >= t) com aproximacao normal (ok para n >= 30)."""
    return 1.0 - phi(t)


def maior_sequencia_perdas(pts):
    mx = cur = 0
    for x in pts:
        if x < 0:
            cur += 1
            mx = max(mx, cur)
        else:
            cur = 0
    return mx


def metricas(trades, perfil, anos_dados=None):
    n = len(trades)
    if n == 0:
        return None
    pts = [t.pts for t in trades]
    wins = [x for x in pts if x > 0]
    loss = [x for x in pts if x < 0]
    pnl = sum(pts)
    wr = len(wins) / n
    gw, gl = sum(wins), -sum(loss)
    pf = gw / gl if gl > 0 else float("inf")
    aw = gw / len(wins) if wins else 0.0
    al = gl / len(loss) if loss else 0.0
    rr = aw / al if al > 0 else 0.0
    be = 1 / (1 + rr) if rr > 0 else 1.0
    wl = wilson_inf(wr, n)
    edge_p = (wl - be) * 100
    eq = peak = dd = 0.0
    for x in pts:
        eq += x
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
    anos = defaultdict(float)
    for t in trades:
        anos[t.ano] += t.pts
    m, sd = media_dp(pts)
    t_ = (m / (sd / math.sqrt(n))) if sd > 0 and n > 1 else 0.0
    res = dict(
        n=n, pnl=pnl, wr=wr * 100, pf=pf, aw=aw, al=al, rr=rr, be=be * 100,
        wilson_inf=wl * 100, edge_p=edge_p, dd=dd, dd_rs=dd * perfil.ponto_rs,
        exp_pts=m, exp_rs=m * perfil.ponto_rs, dp=sd, t=t_,
        anos=dict(sorted(anos.items())),
        anos_pos=sum(1 for v in anos.values() if v > 0), anos_tot=len(anos),
        perdas_seguidas=maior_sequencia_perdas(pts),
        motivos={k: sum(1 for t in trades if t.motivo == k) for k in ("TP", "SL", "TEMPO", "JANELA", "BE")},
    )
    if anos_dados and anos_dados > 0:
        res["trades_ano"] = n / anos_dados
        res["pnl_ano_pts"] = pnl / anos_dados
        res["pnl_ano_rs"] = pnl / anos_dados * perfil.ponto_rs
    return res


def avaliar_aprovacao(m, perfil):
    """Gate G2 (payoff com custo). Retorna lista (criterio, valor, minimo, ok)."""
    a = perfil.aprovacao
    if not m:
        return [("trades", 0, ">=1", False)]
    frac = m["anos_pos"] / m["anos_tot"] if m["anos_tot"] else 0.0
    return [
        ("PF", round(m["pf"], 2), ">= %.2f" % a["pf_min"], m["pf"] >= a["pf_min"]),
        ("edge_p (Wilson - breakeven, pp)", round(m["edge_p"], 2), "> %.1f" % a["edge_p_min"], m["edge_p"] > a["edge_p_min"]),
        ("n trades", m["n"], ">= %d" % a["n_min"], m["n"] >= a["n_min"]),
        ("anos positivos", "%d/%d" % (m["anos_pos"], m["anos_tot"]), ">= %.0f%%" % (a["anos_pos_frac"] * 100), frac >= a["anos_pos_frac"]),
        ("drawdown R$/contrato", round(m["dd_rs"], 0), "< %.0f" % a["dd_max_rs"], m["dd_rs"] < a["dd_max_rs"]),
    ]


# =============================================================================
# 7. ANALISES  (fatos, grade, variantes, teste nulo, walk-forward, risco, matematica)
# =============================================================================


def tabela_md(cab, linhas):
    out = ["| " + " | ".join(str(c) for c in cab) + " |",
           "|" + "|".join("---" for _ in cab) + "|"]
    for r in linhas:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def f1(x, nd=1):
    if x is None:
        return "-"
    if isinstance(x, float) and (math.isinf(x) or math.isnan(x)):
        return "inf" if x > 0 else "-"
    return ("%." + str(nd) + "f") % x


# ---------- Fatos A / B / C ----------

def _ret_frente(S, i, lado, horizontes):
    out = {}
    for h in horizontes:
        j = i + h
        if j < S.n and S.dia[j] == S.dia[i]:
            out[h] = lado * (S.c[j] - S.c[i])
    return out


def _mfe_mae(S, i, lado, h):
    mfe = mae = 0.0
    ok = False
    for k in range(i + 1, min(i + h, S.n - 1) + 1):
        if S.dia[k] != S.dia[i]:
            break
        ok = True
        if lado == 1:
            mfe = max(mfe, S.h[k] - S.c[i])
            mae = max(mae, S.c[i] - S.l[k])
        else:
            mfe = max(mfe, S.c[i] - S.l[k])
            mae = max(mae, S.h[k] - S.c[i])
    return (mfe, mae) if ok else None


def _eventos(sc, sv, cond):
    ev = []
    for i in range(len(sc)):
        if cond(sc[i]):
            ev.append((i, 1))
        elif cond(sv[i]):
            ev.append((i, -1))
    return ev


def fatos(S, F, perfil, horizontes=(1, 2, 3, 4, 6, 8, 10)):
    """Fatos A (sequencia), B (hora) e C (MFE/MAE) + curva de vida do edge. Retornos em pts, no lado do sinal."""
    nf = perfil.n_fortes
    sc, sv = sequencias(S, F, perfil)
    scl, svl = sequencias(S, F, perfil, livre=True)
    res = {}
    # Fato A
    cats = [("1", lambda k: k == 1), ("2", lambda k: k == 2), ("3", lambda k: k == 3),
            ("4", lambda k: k == 4), ("5+", lambda k: k >= 5), ("3+", lambda k: k >= 3),
            ("4+", lambda k: k >= 4)]
    A = []
    for nome, cond in cats:
        ev = _eventos(sc, sv, cond)
        por_h = defaultdict(list)
        for i, lado in ev:
            for h, v in _ret_frente(S, i, lado, horizontes).items():
                por_h[h].append(v)
        r1 = por_h.get(1, [])
        m1, _ = media_dp(r1)
        A.append(dict(cat=nome, n=len(r1), media1=m1,
                      segue1=(100.0 * sum(1 for x in r1 if x > 0) / len(r1)) if r1 else 0.0,
                      t1=tstat(r1), medias={h: media_dp(v)[0] for h, v in por_h.items()}))
    res["A"] = A
    # Fato B (sem janela: precisa enxergar a tarde)
    ev = _eventos(scl, svl, lambda k: k >= 3)
    por_hora = defaultdict(list)
    for i, lado in ev:
        r = _ret_frente(S, i, lado, (1, 3))
        if 1 in r:
            por_hora[S.tm[i] // 60].append((r[1], r.get(3)))
    rng_h = defaultdict(list)
    for i in range(S.n):
        if S.ok[i]:
            rng_h[S.tm[i] // 60].append(S.h[i] - S.l[i])
    B = []
    for hh in sorted(set(por_hora) | set(rng_h)):
        v = por_hora.get(hh, [])
        r1 = [a for a, _ in v]
        r3 = [b for _, b in v if b is not None]
        B.append(dict(hora=hh, n=len(r1), media1=media_dp(r1)[0], t1=tstat(r1),
                      segue1=(100.0 * sum(1 for x in r1 if x > 0) / len(r1)) if r1 else 0.0,
                      media3=media_dp(r3)[0],
                      range_candle=media_dp(rng_h.get(hh, []))[0]))
    res["B"] = B
    # Fato C + curva (eventos que viram trade: sequencia >= nf, dentro da janela, entrada permitida)
    ev = [(i, l_) for i, l_ in _eventos(sc, sv, lambda k: k >= nf) if entrada_ok(S, i, perfil)]
    C = []
    for h in (3, 6, 10):
        v = [_mfe_mae(S, i, l_, h) for i, l_ in ev]
        v = [x for x in v if x]
        if v:
            mf = media_dp([a for a, _ in v])[0]
            ma = media_dp([b for _, b in v])[0]
            C.append(dict(h=h, n=len(v), mfe=mf, mae=ma, razao=(mf / ma) if ma > 0 else 0.0))
    res["C"] = C
    curva = []
    for h in horizontes:
        v = [_ret_frente(S, i, l_, (h,)).get(h) for i, l_ in ev]
        v = [x for x in v if x is not None]
        if len(v) >= 2:
            m, sd = media_dp(v)
            se = sd / math.sqrt(len(v))
            curva.append(dict(h=h, n=len(v), media=m, ic_inf=m - 1.96 * se, ic_sup=m + 1.96 * se, t=tstat(v)))
    res["curva"] = curva
    res["n_eventos"] = len(ev)
    return res


def fmt_fatos(d, nf):
    out = []
    out.append("### Fato A - retorno apos k candles fortes (no lado do sinal, em pts, fechamento a fechamento)\n")
    out.append(tabela_md(["k fortes", "n", "prox. candle (pts)", "segue %", "t", "+3 candles", "+6 candles"],
                         [[a["cat"], a["n"], f1(a["media1"]), f1(a["segue1"]), f1(a["t1"], 2),
                           f1(a["medias"].get(3)), f1(a["medias"].get(6))] for a in d["A"]]))
    out.append("\nReferencia do NORTH_STAR (pre-correcao): 1 forte -7,9 | 2 +12,6 | 3 +31,3 | 4+ +29,4 pts; segue 47/50/57/59%.\n")
    out.append("### Fato B - por hora do candle do sinal (sequencia >= 3, SEM restringir a janela)\n")
    out.append(tabela_md(["hora", "n sinais", "prox. candle (pts)", "t", "segue %", "+3 candles", "range medio do candle"],
                         [[b["hora"], b["n"], f1(b["media1"]), f1(b["t1"], 2), f1(b["segue1"]),
                           f1(b["media3"]), f1(b["range_candle"], 0)] for b in d["B"]]))
    out.append("\n### Fato C - MFE x MAE depois do gatilho (n >= %d fortes, dentro da janela)\n" % nf)
    out.append(tabela_md(["horizonte (candles)", "n", "MFE medio", "MAE medio", "MFE/MAE"],
                         [[c["h"], c["n"], f1(c["mfe"], 0), f1(c["mae"], 0), f1(c["razao"], 2)] for c in d["C"]]))
    out.append("\n### Curva de vida do edge - retorno acumulado medio depois do gatilho (IC 95%)\n")
    out.append(tabela_md(["+ candles", "n", "media (pts)", "IC95 inf", "IC95 sup", "t"],
                         [[c["h"], c["n"], f1(c["media"]), f1(c["ic_inf"]), f1(c["ic_sup"]), f1(c["t"], 2)] for c in d["curva"]]))
    out.append("\nLeitura: o `MaxBarras` do robo deve ficar onde a curva para de subir (ou o IC inferior ja nao e positivo).")
    return "\n".join(out)


# ---------- Grade de payoff ----------

def _arred_tick(x, tick):
    return round(x / tick) * tick if tick > 0 else x


def grade(S, F, perfil, custos, sls, rrs, maxbars, anos_dados=None, bes=(0.0,)):
    """Varre SL x RR x maxbar (x break-even) com o gatilho do perfil. Cada linha e uma 'variacao tentada' (conta no K).
    bes: gatilhos de break-even em pts (0 = sem break-even)."""
    sc, sv = sequencias(S, F, perfil)
    linhas = []
    for sl in sls:
        for rr in rrs:
            for mb in maxbars:
                for be in bes:
                    pv = replace(perfil, sl=float(sl), tp=_arred_tick(sl * rr, perfil.tick), maxbar=int(mb),
                                 be_gatilho=float(be))
                    tr = gerar_trades(S, sc, sv, pv, custos)
                    m = metricas(tr, pv, anos_dados)
                    linhas.append((pv, m, tr))
    return linhas


def fmt_grade(linhas, perfil):
    com_be = any(pv.be_gatilho > 0 for pv, _, _ in linhas)
    rows = []
    for pv, m, _ in linhas:
        be_txt = [("%d" % pv.be_gatilho) if pv.be_gatilho > 0 else "-"] if com_be else []
        if not m:
            rows.append([int(pv.sl), int(pv.tp), "%.2f" % (pv.tp / pv.sl), pv.maxbar] + be_txt + [0, "-", "-", "-", "-", "-", "-"])
            continue
        ok = all(c[3] for c in avaliar_aprovacao(m, perfil))
        rows.append([int(pv.sl), int(pv.tp), "%.2f" % (pv.tp / pv.sl), pv.maxbar] + be_txt + [
                     m["n"], f1(m["wr"]), f1(m["pf"], 2),
                     f1(m["exp_pts"]), f1(m["edge_p"], 1), f1(m["dd_rs"], 0),
                     "%d/%d" % (m["anos_pos"], m["anos_tot"]) + (" **OK**" if ok else "")])
    cab = ["SL", "TP", "RR", "max barras"] + (["BE"] if com_be else []) + ["n", "win%", "PF", "exp (pts/trade)", "edge_p", "DD R$", "anos+"]
    return tabela_md(cab, rows)


# ---------- Variantes (replica as 10 do E3 do NORTH_STAR) ----------

VARIANTES_V20 = {
    "v20_01": dict(n_fortes=3, janela=(9, 12), sl=300, tp=330, maxbar=4, ma=(20,), vol=False),
    "v20_02": dict(n_fortes=3, janela=(9, 12), sl=300, tp=360, maxbar=6, ma=(20,), vol=False),
    "v20_03": dict(n_fortes=4, janela=(9, 12), sl=300, tp=330, maxbar=4, ma=(20,), vol=False),
    "v20_04": dict(n_fortes=3, janela=(9, 13), sl=260, tp=300, maxbar=4, ma=(20,), vol=False),
    "v20_05": dict(n_fortes=3, janela=(9, 12), sl=350, tp=350, maxbar=5, ma=(20, 50), vol=False),
    "v20_06": dict(n_fortes=2, janela=(10, 12), sl=300, tp=330, maxbar=4, ma=(20,), vol=False),
    "v20_07": dict(n_fortes=3, janela=(9, 12), sl=300, tp=450, maxbar=6, ma=(20,), vol=False),
    "v20_08": dict(n_fortes=3, janela=(9, 11), sl=280, tp=300, maxbar=3, ma=(20,), vol=False),
    "v20_09": dict(n_fortes=4, janela=(9, 12), sl=300, tp=360, maxbar=6, ma=(), vol=False),
    "v20_10": dict(n_fortes=3, janela=(9, 12), sl=300, tp=330, maxbar=4, ma=(20,), vol=True),
}


def variantes_v20(S, perfil):
    out = {}
    for nome, c in VARIANTES_V20.items():
        pv = replace(perfil, n_fortes=c["n_fortes"], janela=c["janela"], sl=float(c["sl"]),
                     tp=float(c["tp"]), maxbar=c["maxbar"])
        fs = [ctx_sma_inclinada(S, p) for p in c["ma"]]
        if c["vol"]:
            fs.append(ctx_volume_acima_media(S))
        out[nome] = (pv, combinar_ctx(*fs))
    return out


def preparar_variante(S, F, pv, custos, ctx=None):
    """Roda a variante e, para cada trade, simula os DOIS lados (base do teste nulo de direcao)."""
    sc, sv = sequencias(S, F, pv)
    trades = gerar_trades(S, sc, sv, pv, custos, ctx)
    sinais = []
    for t in trades:
        rL = simular(S, t.i, 1, pv.sl, pv.tp, pv.maxbar, pv, custos)[0]
        rS = simular(S, t.i, -1, pv.sl, pv.tp, pv.maxbar, pv, custos)[0]
        sinais.append((t.i, t.lado, rL, rS))
    return trades, sinais


# ---------- Teste nulo: direcao embaralhada + correcao de multiplos testes (max-T) ----------

def teste_nulo(sinais_por_var, B=2000, seed=12345):
    """H0: o lado escolhido pelo gatilho nao tem informacao (moeda justa), dado o MESMO momento de entrada.
    Estatistica: t do ganho medio liquido por trade. O embaralhamento e COMUM entre variantes (mesmo candle
    -> mesma moeda), o que preserva a dependencia entre elas; p_adj usa o maximo do t entre as variantes
    (corrige a escolha do 'melhor de K'). Retorna dict por variante."""
    nomes = [k for k, v in sinais_por_var.items() if len(v) >= 2]
    if not nomes:
        return {}
    obs = {}
    for k in nomes:
        xs = [(rL if lado == 1 else rS) for (_, lado, rL, rS) in sinais_por_var[k]]
        obs[k] = tstat(xs)
    U = sorted({i for k in nomes for (i, _, _, _) in sinais_por_var[k]})
    pos = {i: j for j, i in enumerate(U)}
    rng = random.Random(seed)
    cont_raw = {k: 0 for k in nomes}
    cont_adj = {k: 0 for k in nomes}
    listas = {k: [(pos[i], rL, rS) for (i, _, rL, rS) in sinais_por_var[k]] for k in nomes}
    for _ in range(B):
        bits = rng.getrandbits(len(U))
        stats = {}
        mx = -1e18
        for k in nomes:
            xs = [(rL if (bits >> p) & 1 else rS) for (p, rL, rS) in listas[k]]
            n = len(xs)
            s1 = sum(xs)
            s2 = sum(x * x for x in xs)
            m = s1 / n
            var = (s2 - n * m * m) / (n - 1)
            t = m / math.sqrt(var / n) if var > 0 else 0.0
            stats[k] = t
            if t > mx:
                mx = t
        for k in nomes:
            if stats[k] >= obs[k]:
                cont_raw[k] += 1
            if mx >= obs[k]:
                cont_adj[k] += 1
    out = {}
    for k in nomes:
        xs = [(rL if lado == 1 else rS) for (_, lado, rL, rS) in sinais_por_var[k]]
        out[k] = dict(n=len(xs), media=media_dp(xs)[0], t=obs[k],
                      p_raw=(1 + cont_raw[k]) / (B + 1), p_adj=(1 + cont_adj[k]) / (B + 1))
    return out


def sidak(p, m):
    return 1.0 - (1.0 - min(max(p, 0.0), 1.0)) ** m


# ---------- Walk-forward ----------

def walk_forward(trades_por_var, perfil, min_treino=3, n_min_treino=30, anos_dados=None):
    """A cada ano Y: escolhe (so com anos < Y) a variante de maior edge_p e opera Y. Mede o PROCEDIMENTO."""
    anos = sorted({t.ano for tr in trades_por_var.values() for t in tr})
    escolhas, oos = [], []
    for y in anos:
        if len([a for a in anos if a < y]) < min_treino:
            continue
        melhor = None
        for nome, tr in trades_por_var.items():
            tt = [t for t in tr if t.ano < y]
            if len(tt) < n_min_treino:
                continue
            m = metricas(tt, perfil)
            if melhor is None or m["edge_p"] > melhor[0]:
                melhor = (m["edge_p"], nome)
        if melhor is None:
            continue
        teste = [t for t in trades_por_var[melhor[1]] if t.ano == y]
        oos.extend(teste)
        escolhas.append((y, melhor[1], len(teste), sum(t.pts for t in teste)))
    return dict(escolhas=escolhas, oos=oos, metricas=metricas(oos, perfil, None))


# ---------- Risco (Monte Carlo) e dimensionamento ----------

def _pct(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))]


def _resumo_mc(finais, dds, cap):
    n = len(finais)
    return dict(
        p_prejuizo=sum(1 for x in finais if x < 0) / n,
        p_dd10=sum(1 for x in dds if x >= 0.10 * cap) / n,
        p_dd20=sum(1 for x in dds if x >= 0.20 * cap) / n,
        p_dd50=sum(1 for x in dds if x >= 0.50 * cap) / n,
        final_p5=_pct(finais, 0.05), final_p50=_pct(finais, 0.50), final_p95=_pct(finais, 0.95),
        dd_p50=_pct(dds, 0.50), dd_p95=_pct(dds, 0.95), dd_p99=_pct(dds, 0.99))


def mc_bootstrap(pts_list, perfil, n_trades, B=5000, seed=7, haircut=0.0, qtd=1):
    """Reamostra os trades observados (R$ por contrato x qtd). haircut = pts descontados de cada trade (estresse)."""
    rng = random.Random(seed)
    cap = perfil.capital_rs
    k = perfil.ponto_rs * qtd
    finais, dds = [], []
    for _ in range(B):
        eq = peak = dd = 0.0
        for _ in range(n_trades):
            eq += (rng.choice(pts_list) - haircut) * k
            if eq > peak:
                peak = eq
            if peak - eq > dd:
                dd = peak - eq
        finais.append(eq)
        dds.append(dd)
    return _resumo_mc(finais, dds, cap)


def mc_beta(wins, losses, aw, al, perfil, n_trades, B=5000, seed=11, qtd=1):
    """Incerteza do parametro: p ~ Beta(wins+1, losses+1) a cada trajetoria; ganho/perda medios fixos."""
    rng = random.Random(seed)
    cap = perfil.capital_rs
    k = perfil.ponto_rs * qtd
    finais, dds = [], []
    for _ in range(B):
        p = rng.betavariate(wins + 1, losses + 1)
        eq = peak = dd = 0.0
        for _ in range(n_trades):
            eq += (aw if rng.random() < p else -al) * k
            if eq > peak:
                peak = eq
            if peak - eq > dd:
                dd = peak - eq
        finais.append(eq)
        dds.append(dd)
    return _resumo_mc(finais, dds, cap)


def fmt_mc(r, titulo):
    return tabela_md(["cenario", "P(prejuizo no periodo)", "P(DD>=10%)", "P(DD>=20%)", "P(DD>=50%)",
                      "resultado p5 / p50 / p95 (R$)", "DD p50 / p95 / p99 (R$)"],
                     [[titulo, f1(100 * r["p_prejuizo"], 0) + "%", f1(100 * r["p_dd10"], 0) + "%",
                       f1(100 * r["p_dd20"], 0) + "%", f1(100 * r["p_dd50"], 1) + "%",
                       "%s / %s / %s" % (f1(r["final_p5"], 0), f1(r["final_p50"], 0), f1(r["final_p95"], 0)),
                       "%s / %s / %s" % (f1(r["dd_p50"], 0), f1(r["dd_p95"], 0), f1(r["dd_p99"], 0))]])


def qtd_por_risco(perfil, sl=None):
    sl = perfil.sl if sl is None else sl
    if sl <= 0 or perfil.ponto_rs <= 0:
        return 1
    q = math.floor(perfil.capital_rs * (perfil.risco_pct / 100.0) / (sl * perfil.ponto_rs))
    return int(max(1, min(q, perfil.max_contratos)))


def kelly(p, rr):
    """Fracao de Kelly para ganho/perda = rr e probabilidade p."""
    return p - (1.0 - p) / rr if rr > 0 else 0.0


def ppf(p):
    lo, hi = -10.0, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def n_necessario(p1, p0, alpha=0.05, poder=0.80):
    """n de trades para distinguir p1 de p0 (unilateral, aproximacao normal)."""
    if p1 <= p0:
        return float("inf")
    za, zb = ppf(1 - alpha), ppf(poder)
    return ((za * math.sqrt(p0 * (1 - p0)) + zb * math.sqrt(p1 * (1 - p1))) / (p1 - p0)) ** 2


def mc_dois_resultados(p, aw, al, custo, n_trades, ponto_rs=0.20, B=20000, seed=3, dd_rs=400.0, seq_alvo=6):
    """Monte Carlo de dois resultados (+aw ou -al pts, menos custo por trade), n_trades fixo.
    Mede o resultado do periodo, o drawdown e a maior sequencia de perdas. Usa o resumo reportado,
    nao os trades: com os seus CSVs o comando `risco` faz o mesmo com os trades reais."""
    rng = random.Random(seed)
    finais, dds, seqs = [], [], []
    for _ in range(B):
        eq = peak = dd = 0.0
        seq = mx = 0
        for _ in range(n_trades):
            if rng.random() < p:
                eq += (aw - custo) * ponto_rs
                seq = 0
            else:
                eq -= (al + custo) * ponto_rs
                seq += 1
                if seq > mx:
                    mx = seq
            if eq > peak:
                peak = eq
            if peak - eq > dd:
                dd = peak - eq
        finais.append(eq)
        dds.append(dd)
        seqs.append(mx)
    return dict(p_prej=sum(1 for x in finais if x < 0) / B,
                fin=(_pct(finais, 0.05), _pct(finais, 0.50), _pct(finais, 0.95)),
                dd=(_pct(dds, 0.50), _pct(dds, 0.95), _pct(dds, 0.99)),
                seq=(_pct(seqs, 0.50), _pct(seqs, 0.95), _pct(seqs, 0.99)),
                p_seq=sum(1 for x in seqs if x >= seq_alvo) / B,
                p_dd=sum(1 for x in dds if x >= dd_rs) / B)


# ---------- Matematica (sem dados): o que os numeros ja reportados sustentam ----------

def matematica(p=0.574, n=101, pf=1.69, pnl=7378.0, sl=300.0, tp=360.0, anos=5.3, K=10,
               ponto_rs=0.20, capital=10000.0):
    """Reconstroi, a partir do resumo reportado (win%, n, PF, PnL), ganho/perda medios e mede a
    forca da evidencia, a sensibilidade a custos e o tamanho de amostra necessario. E APROXIMACAO:
    o laboratorio calcula tudo isso exato, trade a trade, quando voce rodar com os CSVs."""
    exp = pnl / n
    al = exp / ((pf - 1.0) * (1.0 - p))
    aw = pf * (1.0 - p) * al / p
    sd = (aw + al) * math.sqrt(p * (1 - p))
    out = []
    out.append("## 1. O que o resumo reportado implica\n")
    out.append(tabela_md(["item", "valor", "como foi obtido"], [
        ["ganho medio / perda media", "%s / %s pts" % (f1(aw, 0), f1(al, 0)), "de win%, PF e PnL reportados"],
        ["RR realizado", f1(aw / al, 2), "ganho medio / perda medio (o TP/SL nominal e %s)" % f1(tp / sl, 2)],
        ["expectativa por trade", "%s pts = R$ %s por contrato" % (f1(exp, 1), f1(exp * ponto_rs, 2)), "PnL / n"],
        ["trades por ano", f1(n / anos, 1), "n=%d em ~%s anos de dados (47.787 candles de 15min = ~5,1 anos de pregao)" % (n, anos)],
        ["trades por mes / por semana", "%s / %s" % (f1(n / anos / 12, 1), f1(n / anos / 52, 2)), "o ESTATISTICA.md fala em 4-5/mes e 52/ano"],
        ["resultado esperado por ano (1 contrato, sem custo)", "R$ %s (%s%% de R$ %s)" % (f1(exp * n / anos * ponto_rs, 0), f1(exp * n / anos * ponto_rs / capital * 100, 1), f1(capital, 0)), "trades/ano x expectativa"],
    ]))
    be0 = al / (aw + al)
    wl = wilson_inf(p, n)
    out.append("\n## 2. Quanta evidencia\n")
    t = exp / (sd / math.sqrt(n))
    pr = pvalor_unilateral(t)
    linhas = [["win% IC95 (Wilson)", "%s%% a %s%%" % (f1(wilson_inf(p, n) * 100), f1(wilson_sup(p, n) * 100)), "breakeven pelo RR realizado: %s%%" % f1(be0 * 100)],
              ["t da expectativa (aprox.)", f1(t, 2), "sd por trade estimado = %s pts" % f1(sd, 0)],
              ["p-valor unilateral bruto", f1(pr, 4), "so a variante vencedora, sem considerar que foi escolhida"]]
    for k_ in (K, 25, 50, 100):
        nota_k = ""
        if k_ == K:
            nota_k = "K do --K (padrao 10 = as 10 variantes do E3; o laboratorio usa 81)"
        elif k_ == 50:
            nota_k = "50-100 = tudo que foi testado nas familias V20-V27"
        linhas.append(["p-valor ajustado por %d variacoes (Sidak)" % k_, f1(sidak(pr, k_), 3), nota_k])
    out.append(tabela_md(["medida", "valor", "nota"], linhas))
    out.append("\n## 3. Custos: quando o edge some\n")
    rows = []
    for c in (0, 5, 10, 15, 20, 25, 30):
        awc, alc = aw - c, al + c
        bec = alc / (awc + alc) if awc + alc > 0 else 1
        pf_c = p * awc / ((1 - p) * alc) if alc > 0 else 0
        ex_c = exp - c
        tc = ex_c / (sd / math.sqrt(n))
        rows.append([c, "R$ %s" % f1(c * ponto_rs, 2), f1(ex_c, 1), f1(pf_c, 2), f1((wl - bec) * 100, 2), f1(tc, 2),
                     f1(sidak(pvalor_unilateral(tc), K), 3)])
    out.append(tabela_md(["custo/trade (pts)", "em R$/contrato", "expectativa liquida (pts)", "PF", "edge_p (pp)",
                          "t", "p ajustado (K=%d)" % K], rows))
    # custo de equilibrio
    c_exp = exp
    c_edge = None
    for c in range(0, 400):
        awc, alc = aw - c, al + c
        if awc <= 0:
            break
        if (wl - alc / (awc + alc)) <= 0:
            c_edge = c
            break
    out.append("\nCusto que zera a expectativa: **%s pts/trade**. Custo que zera o edge_p (criterio de aprovacao): **%s pts/trade**."
               % (f1(c_exp, 0), str(c_edge)))
    out.append("O ESTATISTICA.md estima 5-10 pts por LADO (10-20 por trade): faixa onde o criterio de aprovacao ja esta no limite.")
    out.append("\n## 4. Quantos trades para confirmar (unilateral, poder 80%)\n")
    rows = []
    for p1 in (0.52, 0.54, 0.56, 0.574):
        for c in (0, 10):
            awc, alc = aw - c, al + c
            bec = alc / (awc + alc)
            row = [f1(p1 * 100, 1) + "%", c, f1(bec * 100, 1) + "%"]
            for a_ in (0.05, 0.005):
                nn = n_necessario(p1, bec, a_, 0.80)
                row.append("inviavel" if math.isinf(nn) else "%d (%s anos)" % (math.ceil(nn), f1(nn / (n / anos), 0)))
            rows.append(row)
    out.append(tabela_md(["win% verdadeiro", "custo (pts)", "breakeven", "n p/ alfa=5%", "n p/ alfa=0,5% (selecao entre ~10)"], rows))
    out.append("\n(anos = n / trades por ano atual: sozinho, o robo leva anos para confirmar a si mesmo.)")
    out.append("\n## 5. Kelly com incerteza (por que o risco por trade e ~0,6% e nao 5%)\n")
    rr = aw / al
    rows = []
    for nome, pp in (("p observado", p), ("limite inferior Wilson", wl)):
        k_ = kelly(pp, rr)
        rows.append([nome, f1(pp * 100, 1) + "%", f1(k_ * 100, 1) + "%", f1(k_ * 25, 2) + "%", f1(k_ * 10, 2) + "%"])
    out.append(tabela_md(["p usado", "valor", "Kelly pleno", "1/4 Kelly", "1/10 Kelly"], rows))
    out.append("\nRisco real do robo: R$ %s por contrato = %s%% de R$ %s." %
               (f1(sl * ponto_rs, 0), f1(sl * ponto_rs / capital * 100, 2), f1(capital, 0)))
    # --- 6. risco do ano e de 5 anos (dois resultados) ---
    out.append("\n## 6. O que esperar de 1 e de 5 anos (1 contrato, custo 10 pts/trade, n fixo)\n")
    out.append("Dois resultados por trade: +%s ou -%s pts (menos o custo). Tres mundos: o edge e o observado, o edge e o pior "
               "plausivel (limite inferior Wilson) e nao ha edge (win%% = breakeven sem custo). Limiares: sequencia >= 6 perdas e drawdown >= R$ 400.\n"
               % (f1(aw, 0), f1(al, 0)))
    mundos = (("edge observado (%s%%)" % f1(p * 100, 1), p),
              ("pior plausivel (%s%%)" % f1(wl * 100, 1), wl),
              ("sem edge (%s%%)" % f1(be0 * 100, 1), be0))
    rows = []
    for anos_h in (1, 5):
        nt = int(round(n / anos * anos_h))
        for nome, pp in mundos:
            r_ = mc_dois_resultados(pp, aw, al, 10.0, nt, ponto_rs)
            rows.append(["%d ano(s) = %d trades" % (anos_h, nt), nome, f1(100 * r_["p_prej"], 0) + "%",
                         "%s / %s / %s" % tuple(f1(x, 0) for x in r_["fin"]),
                         "%s / %s / %s" % tuple(f1(x, 0) for x in r_["dd"]),
                         "%d / %d / %d" % r_["seq"], f1(100 * r_["p_seq"], 0) + "%", f1(100 * r_["p_dd"], 0) + "%"])
    out.append(tabela_md(["horizonte", "mundo", "P(prejuizo)", "resultado p5 / p50 / p95 (R$)", "DD p50 / p95 / p99 (R$)",
                          "maior sequencia de perdas p50 / p95 / p99", "P(seq >= 6)", "P(DD >= R$ 400)"], rows))
    out.append("\nLeitura: em 1 ano o mundo COM edge e o mundo SEM edge se sobrepoem muito (os intervalos de resultado se cruzam e a "
               "sequencia de perdas 'ruim' aparece nos dois). Limite de risco detecta DANO, nao detecta se o edge acabou.")
    # --- 7. limites do robo: chance de disparar ---
    out.append("\n## 7. Limites do robo: chance de disparar (8 perdas seguidas; drawdown >= R$ 750; 1 contrato, custo 10 pts)\n")
    res_l = {}
    for anos_h in (1, 3, 5):
        nt_l = int(round(n / anos * anos_h))
        for nome, pp in mundos:
            res_l[(nome, anos_h)] = mc_dois_resultados(pp, aw, al, 10.0, nt_l, ponto_rs, dd_rs=750.0, seq_alvo=8)
    linhas_l = []
    for lim, chave in (("8 perdas seguidas", "p_seq"), ("drawdown >= R$ 750", "p_dd")):
        for nome, pp in mundos:
            linhas_l.append([lim, nome] + [f1(100.0 * res_l[(nome, a_)][chave], 1) + "%" for a_ in (1, 3, 5)])
    out.append(tabela_md(["limite", "mundo", "em 1 ano", "em 3 anos", "em 5 anos"], linhas_l))
    out.append("\nSao os valores de fabrica do robo (MaxPerdasSeguidas 8, LimiteDrawdownReais 750). Disparar nao quer dizer que o edge acabou, "
               "e nao disparar nao quer dizer que ele existe.")
    # --- 8. calendario: o que e normal com a frequencia real ---
    tpa = n / anos
    lam_sem = tpa / 52.0
    out.append("\n## 8. Calendario: o que e normal com %s trades por ano\n" % f1(tpa, 1))
    out.append("Semanas seguidas sem nenhum trade, so por sorte (Poisson, %s trades por semana):\n" % f1(lam_sem, 3))
    out.append(tabela_md(["semanas sem trade", "chance, sem nada de errado"],
                         [[sem, f1(100.0 * math.exp(-lam_sem * sem), 1) + "%"] for sem in (3, 6, 8, 13)]))
    p4_sem = 1.0 - math.exp(-lam_sem) * (1.0 + lam_sem + lam_sem ** 2 / 2.0 + lam_sem ** 3 / 6.0)
    out.append("\n4 ou mais trades na mesma semana (Poisson): %s%% das semanas.\n" % f1(100.0 * p4_sem, 2))
    out.append(tabela_md(["trades acumulados", "anos", "semanas"],
                         [[k_, f1(k_ / tpa, 1), f1(k_ / tpa * 52.0, 0)] for k_ in (30, 100, 200)]))
    out.append("\nSequencias de perdas com o p observado (%s%%). Frequencia esperada = trades por ano x p x (1-p)^k "
               "(uma sequencia de k ou mais perdas comeca depois de um ganho).\n" % f1(p * 100, 1))
    linhas_seq = []
    for k_ in (3, 4, 5, 6):
        pk = (1.0 - p) ** k_
        linhas_seq.append([">= %d perdas" % k_, f1(100.0 * pk, 1) + "%", "a cada ~%s anos" % f1(1.0 / (tpa * p * pk), 1)])
    out.append(tabela_md(["sequencia", "chance de k perdas seguidas a partir de um trade", "frequencia esperada"], linhas_seq))
    # --- 9. portfolio de N modulos independentes ---
    out.append("\n## 9. Portfolio de N modulos independentes (cada um com o edge observado; 1 contrato; custo 10 pts)\n")
    media_m = tpa * (exp - 10.0) * ponto_rs
    dp_m = math.sqrt(tpa) * sd * ponto_rs
    linhas_n = []
    for N_ in (1, 2, 4, 9):
        mu_, sg_ = media_m * N_, dp_m * math.sqrt(N_)
        linhas_n.append([N_, f1(mu_, 0), f1(sg_, 0), f1(100.0 * phi(-mu_ / sg_), 2) + "%"])
    out.append(tabela_md(["modulos (N)", "media no ano (R$)", "desvio no ano (R$)", "chance de ano no prejuizo"], linhas_n))
    out.append("\nAproximacao normal, numero de trades fixo. So vale se cada modulo tiver edge proprio, se os modulos forem "
               "independentes e se cada um tiver passado nos portoes G0-G7.")
    return "\n".join(out)


def modelo_payoff(mu_sigma=0.2, sigma=130.0, perfis=None, maxbar=6, custo_pts=10.0, B=4000, seed=5, sl=300.0):
    """Modelo de DERIVA (nao e dado): depois do gatilho cada candle de 15min tem retorno N(mu, sigma);
    mu decai a cada candle. Compara perfis de payoff (TP em multiplo do SL) para a mesma 'verdade'.
    Mostra que acertar mais vezes (TP curto) nao e de graca: o breakeven sobe junto."""
    perfis = perfis or (0.33, 0.5, 0.75, 1.0, 1.2, 1.5)
    rng = random.Random(seed)
    sub = 5
    rows = []
    for rr in perfis:
        tp = sl * rr
        wins = 0
        tot = 0.0
        tempo = 0.0
        pos = []
        for _ in range(B):
            x = 0.0
            res = None
            for k in range(maxbar):
                mu = mu_sigma * sigma * (0.6 ** k)
                for s in range(sub):
                    x += rng.gauss(mu / sub, sigma / math.sqrt(sub))
                    if x <= -sl:
                        res = -sl
                        break
                    if x >= tp:
                        res = tp
                        break
                if res is not None:
                    tempo += (k + 1)
                    break
            if res is None:
                res = x
                tempo += maxbar
            res -= custo_pts
            tot += res
            pos.append(res)
            if res > 0:
                wins += 1
        m = tot / B
        gw = sum(x for x in pos if x > 0)
        gl = -sum(x for x in pos if x < 0)
        be = (sl + custo_pts) / (sl + tp)
        rows.append(["%.2f" % rr, int(tp), f1(100 * wins / B, 1) + "%", f1(100 * be, 1) + "%",
                     f1(m, 1), f1(gw / gl if gl > 0 else float('inf'), 2), f1(tempo / B, 1)])
    return tabela_md(["TP/SL", "TP (pts)", "resultado > 0", "breakeven (c/ custo)", "expectativa/trade (pts)", "PF", "candles em posicao"], rows)


# =============================================================================
# 8. DADOS SINTETICOS (so para testar o laboratorio; NAO representam o mercado)
# =============================================================================

def _sazonal(tm):
    h = tm / 60.0
    if h < 9.5:
        return 1.5
    if h < 10.5:
        return 1.25
    if h < 12.0:
        return 1.0
    if h < 14.0:
        return 0.75
    if h < 16.0:
        return 0.9
    return 0.95


def gerar_sintetico(anos=(2020, 2021, 2022), seed=1, momentum=0.0, sigma0=110.0, perfil=None, rajadas=0.0):
    """Mundo sintetico com cara de WIN 15min. momentum=0 -> H0 (sem edge). momentum>0 -> H1: depois de
    n_fortes candles fortes no mesmo lado dentro da janela, os proximos 6 candles ganham deriva de
    momentum x sigma por candle. rajadas>0 -> em media 'rajadas' sequencias por dia de exatamente n_fortes
    candles fortes no mesmo lado (frequencia de gatilhos parecida com a do WIN real, ~19/ano com 0,2); a rajada
    termina sempre no n-esimo candle, entao SEM momentum nao ha edge depois dela. Retorna linhas
    (data, tm, src, o, h, l, c, v)."""
    perfil = perfil or perfil_win()
    rng = random.Random(seed)
    corte = float(perfil.motor_prm.get("corte", 70.0))
    nf = perfil.n_fortes
    w0, w1 = _janela_min(perfil)
    tick = perfil.tick
    linhas = []
    preco = 120000.0
    lv = 0.0
    vols = deque(maxlen=20)
    for y in anos:
        fer = feriados_br(y)
        d = dt.date(y, 1, 1)
        while d.year == y:
            if d.weekday() < 5 and d not in fer:
                lv = 0.9 * lv + 0.25 * rng.gauss(0, 1)
                sd_dia = sigma0 * math.exp(lv)
                run_c = run_v = 0
                resto = 0
                dir_ = 0
                raj_resta = 0
                raj_dir = 1
                for tm in range(9 * 60, 18 * 60, perfil.barra_min):
                    u = _sazonal(tm)
                    sig = sd_dia * u
                    em_raj = False
                    if rajadas > 0:
                        if raj_resta == 0 and rng.random() < rajadas / 36.0 * (1.6 if tm < 12 * 60 else 0.6):
                            raj_resta = nf
                            raj_dir = rng.choice((-1, 1))
                        if raj_resta > 0:
                            em_raj = True
                            raj_resta -= 1
                    deriva = 0.0
                    if resto > 0:
                        if not em_raj:
                            deriva = dir_ * momentum * sig
                        resto -= 1
                    z = rng.gauss(0, 1)
                    if em_raj:
                        r = raj_dir * sig * (1.3 + 0.5 * rng.random())
                        z = r / sig
                        wu = rng.expovariate(1.0 / (0.04 * abs(r) + 0.02 * sig))
                        wd = rng.expovariate(1.0 / (0.04 * abs(r) + 0.02 * sig))
                    else:
                        r = sig * z + deriva
                        wu = rng.expovariate(1.0 / (0.3 * abs(r) + 0.2 * sig))
                        wd = rng.expovariate(1.0 / (0.3 * abs(r) + 0.2 * sig))
                    gap = rng.gauss(0, 0.4 * sd_dia) if tm == 9 * 60 else 0.0
                    o = preco + gap
                    c = o + r
                    h = max(o, c) + wu
                    l_ = min(o, c) - wd
                    o, h, l_, c = (round(x / tick) * tick for x in (o, h, l_, c))
                    h = max(h, o, c)
                    l_ = min(l_, o, c)
                    v = 8000.0 * u * math.exp(0.35 * rng.gauss(0, 1) + 0.45 * abs(z)) * (2.2 if em_raj else 1.0)
                    v = float(round(v))
                    vols.append(v)
                    vm = sum(vols) / len(vols) if len(vols) >= 20 else v
                    rg = max(h - l_, 0.0001)
                    f = _clamp((c - o) / rg * (v / max(vm, 1.0)) * 100.0)
                    em = w0 <= tm < w1
                    run_c = run_c + 1 if (em and f >= corte) else 0
                    run_v = run_v + 1 if (em and f <= -corte) else 0
                    if momentum > 0 and resto == 0:
                        if run_c >= nf:
                            dir_, resto = 1, 6
                        elif run_v >= nf:
                            dir_, resto = -1, 6
                    preco = c
                    linhas.append((d, tm, 0, o, h, l_, c, v))
            d += dt.timedelta(days=1)
    return linhas


def _fmt_ptbr(x):
    return ("{:,.0f}".format(x)).replace(",", ".")


def escrever_csv_profit(linhas, caminho, ativo="WINFUT"):
    """Escreve no formato do Profit (cabecalho, ordem DECRESCENTE, '.' milhar, ',' decimal)."""
    with open(caminho, "w", encoding="latin-1", newline="") as f:
        f.write("Ativo;Data;Hora;Abertura;Maximo;Minimo;Fechamento;Volume;Quantidade\n")
        for (d, tm, _, o, h, l_, c, v) in sorted(linhas, key=lambda r: (r[0], r[1]), reverse=True):
            f.write("%s;%s;%02d:%02d;%s,00;%s,00;%s,00;%s,00;%s;%s\n" % (
                ativo, d.strftime("%d/%m/%Y"), tm // 60, tm % 60, _fmt_ptbr(o), _fmt_ptbr(h), _fmt_ptbr(l_),
                _fmt_ptbr(c), _fmt_ptbr(v * 20), _fmt_ptbr(v)))


# =============================================================================
# 9. AUTOTESTE (testes unitarios + calibracao do teste nulo)
# =============================================================================

class _Falhas:
    def __init__(self):
        self.n = 0
        self.falhas = []

    def ok(self, cond, msg):
        self.n += 1
        if not cond:
            self.falhas.append(msg)
            print("  [FALHOU] " + msg)


def _serie_manual(candles, perfil, dia0=dt.date(2026, 3, 3), aquecimento=0):
    """candles: lista de (dia_offset, tm, o, h, l, c, v). Ignora calendario; bloqueia os 'aquecimento' primeiros."""
    linhas = []
    for (do, tm, o, h, l_, c, v) in candles:
        linhas.append((dia0 + dt.timedelta(days=do), tm, 0, o, h, l_, c, v))
    S = serie_de_linhas(linhas, perfil)
    S.ok = [i >= aquecimento for i in range(S.n)]
    return S


def testes_unitarios():
    T = _Falhas()
    cust0 = CENARIOS_CUSTO["ideal"]
    p = perfil_win()
    # --- calendario x tabela 2026 do V20.4 ---
    D = dt.date
    br26 = {D(2026, 1, 1), D(2026, 2, 16), D(2026, 2, 17), D(2026, 4, 3), D(2026, 4, 21), D(2026, 5, 1),
            D(2026, 6, 4), D(2026, 9, 7), D(2026, 10, 12), D(2026, 11, 2), D(2026, 11, 20), D(2026, 12, 24),
            D(2026, 12, 25), D(2026, 12, 31)}
    gen = {d for d in feriados_br(2026) if d.weekday() < 5} | set(dias_parciais(2026))
    extra = gen - br26
    T.ok(br26 <= gen, "calendario BR 2026: falta no gerador %s" % sorted(br26 - gen))
    T.ok(extra <= {D(2026, 2, 18)}, "calendario BR 2026: sobra no gerador %s (esperado so a Quarta de Cinzas)" % sorted(extra))
    us26 = {D(2026, 1, 1), D(2026, 1, 19), D(2026, 2, 16), D(2026, 4, 3), D(2026, 5, 25), D(2026, 6, 19),
            D(2026, 7, 3), D(2026, 9, 7), D(2026, 11, 26), D(2026, 12, 25)}
    T.ok({d for d in feriados_us(2026) if d.weekday() < 5} == us26, "feriados EUA 2026 diferem da tabela do V20.4")
    win26 = {D(2026, 2, 18), D(2026, 4, 15), D(2026, 6, 17), D(2026, 8, 12), D(2026, 10, 14), D(2026, 12, 16)}
    T.ok(set(vencimentos_win(2026)) == win26, "vencimentos WIN 2026 diferem da tabela do V20.4: %s" % sorted(vencimentos_win(2026)))
    wdo26 = {D(2026, 1, 2), D(2026, 2, 2), D(2026, 3, 2), D(2026, 4, 1), D(2026, 5, 4), D(2026, 6, 1), D(2026, 7, 1),
             D(2026, 8, 3), D(2026, 9, 1), D(2026, 10, 1), D(2026, 11, 3), D(2026, 12, 1)}
    T.ok(set(vencimentos_wdo(2026)) == wdo26, "vencimentos WDO 2026 diferem da tabela do V20.4")
    T.ok(pascoa(2026) == D(2026, 4, 5) and pascoa(2027) == D(2027, 3, 28) and pascoa(2024) == D(2024, 3, 31)
         and pascoa(2025) == D(2025, 4, 20), "calculo da Pascoa errado")
    T.ok(data_ntsl(D(2025, 4, 1)) == 1250401 and data_ntsl(D(2026, 2, 18)) == 1260218, "formato de data NTSL 1AAMMDD errado")
    # --- Estatistica contra o NORTH_STAR: o IC95 reportado (47,8-67,1%) e Wald; o edge_p (+2,2) e Wilson - breakeven do RR 1,2 ---
    pp, nn = 0.574, 101
    se = math.sqrt(pp * (1 - pp) / nn)
    T.ok(abs((pp - 1.96 * se) - 0.478) < 0.002 and abs((pp + 1.96 * se) - 0.671) < 0.002,
         "IC Wald nao reproduz 47,8-67,1%%: %.4f %.4f" % (pp - 1.96 * se, pp + 1.96 * se))
    T.ok(abs((wilson_inf(pp, nn) - 1 / (1 + 1.2)) * 100 - 2.2) < 0.1,
         "edge_p (Wilson - breakeven RR1,2) deveria dar +2,2: %.2f" % ((wilson_inf(pp, nn) - 1 / 2.2) * 100))
    # --- simulador: candles de 15min, sinal no candle 10:00 (tm=600), entrada no fechamento = 100000 ---
    def mk(extra):
        base = [(0, 600, 99900, 100100, 99800, 100000, 1000)]
        return _serie_manual(base + extra, p)
    S = mk([(0, 615, 100000, 100400, 99950, 100300, 1)])
    r = simular(S, 0, 1, 300, 360, 6, p, cust0)
    T.ok(r[0] == 360 and r[2] == "TP", "TP long: %s" % (r,))
    S = mk([(0, 615, 100000, 100100, 99650, 99800, 1)])
    r = simular(S, 0, 1, 300, 360, 6, p, cust0)
    T.ok(r[0] == -300 and r[2] == "SL", "SL long: %s" % (r,))
    S = mk([(0, 615, 100000, 100500, 99600, 100000, 1)])
    r = simular(S, 0, 1, 300, 360, 6, p, cust0)
    T.ok(r[0] == -300 and r[2] == "SL", "SL e TP no mesmo candle deve valer o SL: %s" % (r,))
    S = mk([(0, 615, 99600, 99700, 99500, 99650, 1)])
    r = simular(S, 0, 1, 300, 360, 6, p, cust0)
    T.ok(r[0] == -400 and r[2] == "SL", "gap abaixo do stop executa na abertura (-400): %s" % (r,))
    S = mk([(0, 615, 100000, 100100, 99900, 100000, 1)] * 1 + [(0, 630, 100000, 100100, 99900, 100000, 1),
                                                              (0, 645, 100000, 100100, 99900, 100000, 1),
                                                              (0, 660, 100000, 100100, 99900, 100000, 1),
                                                              (0, 675, 100000, 100100, 99900, 100000, 1),
                                                              (0, 690, 100000, 100150, 99900, 100100, 1)])
    r = simular(S, 0, 1, 300, 360, 6, p, cust0)
    T.ok(r[0] == 100 and r[2] == "TEMPO" and r[1] == 6, "saida por tempo no fechamento do 6o candle: %s" % (r,))
    S = mk([(0, 615, 100000, 100100, 99900, 100000, 1)] * 1)
    r = simular(S, 0, -1, 300, 360, 6, p, cust0)
    T.ok(r[2] in ("TEMPO",) and r[0] == 0, "short sem movimento: %s" % (r,))
    S = _serie_manual([(0, 600, 1, 1, 1, 100000, 1), (0, 615, 100000, 100100, 99640, 99700, 1)], p)
    r = simular(S, 0, -1, 300, 360, 6, p, cust0)
    T.ok(r[0] == 360 and r[2] == "TP", "TP short: %s" % (r,))
    S = _serie_manual([(0, 600, 1, 1, 1, 100000, 1), (0, 615, 100000, 100350, 99900, 100300, 1)], p)
    r = simular(S, 0, -1, 300, 360, 6, p, cust0)
    T.ok(r[0] == -300 and r[2] == "SL", "SL short: %s" % (r,))
    # saida por janela: sinal 11:30 (690); 11:45 dentro; 12:00 fora -> sai na abertura de 12:00
    S = _serie_manual([(0, 690, 100000, 100100, 99900, 100000, 1), (0, 705, 100000, 100100, 99900, 100000, 1),
                       (0, 720, 100050, 100200, 99900, 100100, 1)], p)
    r = simular(S, 0, 1, 300, 360, 6, p, cust0)
    T.ok(r[0] == 50 and r[2] == "JANELA", "saida por janela na abertura do 1o candle fora: %s" % (r,))
    # custos (SL/TP ancorados no preco de entrada ja com slip, como o robo ancora no preco de fill):
    # TP: +360 - fixo 5 = 355 ; SL: -300 - slip_stop 10 - fixo 5 = -315
    cb = CENARIOS_CUSTO["base"]
    S = mk([(0, 615, 100000, 100500, 99950, 100400, 1)])
    r = simular(S, 0, 1, 300, 360, 6, p, cb)
    T.ok(r[0] == 360 - 5 and r[2] == "TP", "custos no TP: %s" % (r,))
    S = mk([(0, 615, 100000, 100100, 99600, 99700, 1)])
    r = simular(S, 0, 1, 300, 360, 6, p, cb)
    T.ok(r[0] == -300 - 10 - 5 and r[2] == "SL", "custos no SL: %s" % (r,))
    # break-even: candle 1 anda +200 (be=150) sem tocar TP; candle 2 volta ao preco de entrada
    S = mk([(0, 615, 100000, 100200, 99950, 100150, 1), (0, 630, 100100, 100100, 99980, 100000, 1)])
    r = simular(S, 0, 1, 300, 360, 6, p, cust0, be=150, be_off=0)
    T.ok(r[2] == "BE" and r[0] == 0, "break-even (so vale no candle seguinte): %s" % (r,))
    # --- entrada_ok / ultimo candle da janela ---
    S = _serie_manual([(0, 690, 1, 1, 1, 1, 1), (0, 705, 1, 1, 1, 1, 1), (0, 540, 1, 1, 1, 1, 1)], p)
    T.ok(entrada_ok(S, 0, p) and not entrada_ok(S, 1, p) and entrada_ok(S, 2, p),
         "regra do ultimo candle da janela (11:30 entra, 11:45 nao, 09:00 entra)")
    p_leg = replace(p, permite_ultima_barra=True)
    T.ok(entrada_ok(S, 1, p_leg), "permite_ultima_barra=True deve liberar o 11:45")
    # --- sequencia nunca atravessa dias (pregao que termina antes das 12h + novo dia comecando forte) ---
    forte = (100000, 100300, 99990, 100290, 5000)   # o, h, l, c, v: corpo grande e volume grande
    neutro = (100000, 100100, 99900, 100010, 1000)
    cs = []
    for do in (-3, -2, -1):                           # historico neutro para a media de volume
        cs += [(do, 540 + 15 * i) + neutro for i in range(36)]
    cs += [(0, 540 + 15 * i) + neutro for i in range(9)]            # dia 0: 09:00..11:00 neutro
    cs += [(0, 675) + forte, (0, 690) + forte, (0, 705) + forte]    # ... e 3 fortes no fim (11:15..11:45)
    cs += [(1, 540 + 15 * i) + forte for i in range(4)]             # dia 1: 4 fortes de 09:00 a 09:45
    cs += [(1, 600, 100290, 100700, 100250, 100600, 1000)]          # 10:00 sobe 410 -> TP de +360
    S2 = _serie_manual(cs, p, aquecimento=20)
    F2 = calcular_motor(S2, p)
    sc2, sv2 = sequencias(S2, F2, p)
    i_d1 = [i for i in range(S2.n) if S2.data[i] == dt.date(2026, 3, 4)]
    T.ok([sc2[i] for i in i_d1[:5]] == [1, 2, 3, 4, 0],
         "sequencia do dia 1 deveria ser 1,2,3,4,0 (sem fantasma do dia 0): %s" % [sc2[i] for i in i_d1[:5]])
    tr2 = gerar_trades(S2, sc2, sv2, p, cust0)
    T.ok(len(tr2) == 1 and tr2[0].lado == 1 and tr2[0].i == i_d1[3] and abs(tr2[0].pts - 360) < 1e-9 and tr2[0].motivo == "TP",
         "gerar_trades: esperado 1 trade long com TP de +360 no 4o forte do dia 1, veio %s" % (tr2,))
    # --- motor: valores conhecidos ---
    S3 = _serie_manual([(0, 540 + 15 * i) + neutro for i in range(20)] + [(0, 840, 100000, 100100, 100000, 100100, 1000)], p)
    F3 = calcular_motor(S3, p)
    T.ok(abs(F3[-1] - 100.0) < 1e-9 or F3[-1] == 100.0, "motor: candle de corpo cheio e volume na media deve dar F=100 (clamp): %s" % F3[-1])
    S4 = _serie_manual([(0, 540 + 15 * i) + neutro for i in range(20)] + [(0, 840, 100000, 100100, 99900, 100050, 1000)], p)
    F4 = calcular_motor(S4, p)
    T.ok(abs(F4[-1] - 25.0) < 1.0, "motor: massa 0,25 e aceleracao ~1 deve dar F~25: %s" % F4[-1])
    # --- consistencia lado a lado: preparar_variante reproduz o pts de cada trade ---
    L = gerar_sintetico((2020,), seed=3, momentum=0.10, perfil=replace(p, n_fortes=3, motor_prm=dict(p.motor_prm, corte=45.0)))
    pv = replace(p, n_fortes=3, motor_prm=dict(p.motor_prm, corte=45.0))
    S5 = serie_de_linhas(L, pv)
    F5 = calcular_motor(S5, pv)
    tr, sinais = preparar_variante(S5, F5, pv, cb)
    T.ok(len(tr) > 5, "sintetico deveria gerar sinais (gerou %d)" % len(tr))
    T.ok(all(abs((rL if lado == 1 else rS) - t.pts) < 1e-9 for t, (_, lado, rL, rS) in zip(tr, sinais)),
         "preparar_variante nao reproduz o resultado dos trades")
    # --- ida e volta pelo CSV no formato Profit ---
    tmp = os.path.join(os.environ.get("TMPDIR", "/tmp"), "forca_lab_selftest.csv")
    escrever_csv_profit(L, tmp)
    S6 = montar_serie([(tmp, None, None)], pv)
    T.ok(S6.n == len(L) and all(abs(a - b) < 1e-9 for a, b in zip(S6.c, [r[6] for r in sorted(L, key=lambda r: (r[0], r[1]))])),
         "leitura do CSV no formato Profit nao reproduz as linhas")
    try:
        os.remove(tmp)
    except OSError:
        pass
    # --- gerador de calendario NTSL: sintaxe basica ---
    txt = gerar_calendario_ntsl((2026, 2027))
    T.ok("Function EhVencimentoWIN(iD : Integer): Boolean;" in txt and "(iD = 1260218)" in txt and "(iD = 1271215)" in txt,
         "calendario NTSL sem as datas esperadas (1260218, 1271215)")
    # --- espelho do robo NTSL x simulador do laboratorio: mesmos trades, candle a candle ---
    n_tr, difs = teste_espelho()
    T.ok(n_tr >= 100, "espelho: poucos trades para o teste (%d)" % n_tr)
    T.ok(not difs, "espelho do robo difere do laboratorio: %s" % (difs[:2],))
    return T


def calibracao(rapido=False, B=300, verbose=True):
    """Roda o pipeline do teste nulo em mundos SEM edge (H0) e COM edge (H1).
    Esperado: rejeicao ~<= alfa em H0 (erro tipo I) e alta em H1 (poder)."""
    base = replace(perfil_win(), n_fortes=3, motor_prm=dict(corte=45.0, periodo_vol=20, corte_intenso=85.0))
    n_h0, n_h1 = (24, 16) if rapido else (60, 40)
    cust = CENARIOS_CUSTO["base"]
    grade_v = []
    for nf in (3, 4):
        for rr in (0.5, 1.2, 2.0):
            grade_v.append(replace(base, n_fortes=nf, tp=300.0 * rr, sl=300.0, maxbar=6))
    alfa = 0.10
    res = {}
    for nome, mom, nn, seed0 in (("H0 (sem edge)", 0.0, n_h0, 1000), ("H1 (com edge, momentum=0,12)", 0.12, n_h1, 5000)):
        rej = 0
        sinais_med = 0
        pmin_list = []
        for s in range(nn):
            L = gerar_sintetico((2020, 2021, 2022), seed=seed0 + s, momentum=mom, perfil=base)
            S = serie_de_linhas(L, base)
            F = calcular_motor(S, base)
            sinais = {}
            for j, pv in enumerate(grade_v):
                _, sg = preparar_variante(S, F, pv, cust)
                sinais["v%d" % j] = sg
            nul = teste_nulo(sinais, B=B, seed=777 + s)
            pm = min(v["p_adj"] for v in nul.values()) if nul else 1.0
            pmin_list.append(pm)
            sinais_med += max(len(v) for v in sinais.values())
            if pm <= alfa:
                rej += 1
        res[nome] = (rej / nn, sinais_med / nn, nn, pmin_list)
        if verbose:
            print("  %-30s rejeita H0 em %5.1f%% dos %d mundos (alfa=%d%%); sinais por mundo ~%d"
                  % (nome, 100 * rej / nn, nn, int(alfa * 100), sinais_med / nn))
    return res


def comando_autoteste(args):
    print("== Testes unitarios ==")
    T = testes_unitarios()
    print("  %d verificacoes, %d falhas" % (T.n, len(T.falhas)))
    if T.falhas:
        for f in T.falhas:
            print("   - " + f)
    print("== Calibracao do teste nulo (dados sinteticos) ==")
    r = calibracao(rapido=args.rapido)
    h0 = r["H0 (sem edge)"][0]
    h1 = r["H1 (com edge, momentum=0,12)"][0]
    print("  Leitura: em mundos sem edge a taxa de falso positivo deve ficar perto de 10%% ou menos (deu %.0f%%);" % (100 * h0))
    print("           com edge de verdade o teste deve detectar na maioria (deu %.0f%%)." % (100 * h1))
    ok = (not T.falhas) and h0 <= 0.20 and h1 >= 0.50
    print("RESULTADO DO AUTOTESTE: %s" % ("OK" if ok else "ATENCAO - revise as linhas acima"))
    return 0 if ok else 1


# =============================================================================
# 9b. ESPELHO DO ROBO NTSL (maquina de estados do FORCA_WIN_V21.ntsl, em Python)
# =============================================================================

def espelho_v21(S, F, perfil, custos):
    """Roda, candle a candle, a MESMA maquina de estados do FORCA_WIN_V21.ntsl (modo 'fechamento do candle'),
    com os mesmos nomes de variavel. O 'corretor' e simulado com as convencoes do laboratorio: entrada a mercado
    no fechamento do sinal (com slip), OCO de stop/alvo executando dentro dos candles seguintes, saidas do
    codigo (tempo/janela) a mercado. Nao inclui os limites de risco (eles so REDUZEM trades).
    Serve para provar que a LOGICA do robo (contadores, janela, regras de saida, pular o candle de saida)
    reproduz o simulador do laboratorio trade a trade."""
    n = S.n
    w0, w1 = _janela_min(perfil)
    nf = perfil.n_fortes
    corte = float(perfil.motor_prm.get("corte", 70.0))
    out = []
    pos = 0
    ent = None
    fMFE = 0.0
    bBEAtivo = False
    iSeqCompra = iSeqVenda = iBarras = 0
    bTinhaPos = False
    iDataAnt = None

    def fechar(k, px, motivo):
        pts = ent["lado"] * (px - ent["e"]) - custos.fixo_pts
        out.append(Trade(ent["i"], k, ent["lado"], pts, motivo, 0.0, 0.0, S.data[ent["i"]], S.ano[ent["i"]], 1.0))

    for j in range(n):
        # ---- corretor: o OCO executa DENTRO do candle j (posicao aberta antes dele) ----
        if pos != 0 and j > ent["i"]:
            hi, lo = S.h[j], S.l[j]
            if pos == 1:
                fav = hi - ent["e"]
                hit_sl, hit_tp = lo <= ent["stop"], hi >= ent["alvo"]
            else:
                fav = ent["e"] - lo
                hit_sl, hit_tp = hi >= ent["stop"], lo <= ent["alvo"]
            if fav > fMFE:
                fMFE = fav                                    # M5: lucro maximo desde a entrada (inclui este candle)
            if hit_sl:
                nivel = min(ent["stop"], S.o[j]) if pos == 1 else max(ent["stop"], S.o[j])
                fechar(j, nivel - pos * custos.slip_stop, "BE" if bBEAtivo else "SL")
                pos = 0
            elif hit_tp:
                fechar(j, ent["alvo"], "TP")
                pos = 0
            elif perfil.be_gatilho > 0 and (not bBEAtivo) and fMFE >= perfil.be_gatilho:
                # no robo: no fechamento deste candle o codigo reenvia o stop em entrada + offset (vale a partir do proximo)
                ent["stop"] = ent["e"] + pos * perfil.be_offset
                bBEAtivo = True

        # ---- avaliacao do codigo no fechamento do candle j ----
        iData = S.dia[j]
        if iData != iDataAnt:                       # M7a: reset diario
            iSeqCompra = iSeqVenda = 0
        fMinAb = S.tm[j]
        fMinFe = fMinAb + perfil.barra_min
        bDiaSeguro = S.ok[j]                         # M3 (no robo: calendario; no lab inclui aquecimento/emenda)
        bJanela = (fMinAb >= w0) and (fMinAb < w1)   # M4
        if bJanela and bDiaSeguro:
            iSeqCompra = iSeqCompra + 1 if F[j] >= corte else 0
            iSeqVenda = iSeqVenda + 1 if F[j] <= -corte else 0
        else:
            iSeqCompra = iSeqVenda = 0

        bPos = pos != 0                              # M6
        bSaiuNoCandle = bTinhaPos and (not bPos)
        bTinhaPos = bPos
        iBarras = iBarras + 1 if bPos else 0

        if bPos:                                     # M5 + M7
            bFecharAgora = False
            motivo = None
            if fMinFe >= w1:
                bFecharAgora, motivo = True, "JANELA"
            if perfil.maxbar > 0 and iBarras >= perfil.maxbar:
                bFecharAgora, motivo = True, "TEMPO"      # tempo prevalece (igual ao laboratorio)
            if not bDiaSeguro:
                bFecharAgora, motivo = True, (motivo or "DIA")
            if bFecharAgora:
                if motivo == "TEMPO":
                    fechar(j, S.c[j] - pos * custos.slip_saida, "TEMPO")
                elif j + 1 < n:
                    fechar(j + 1, S.o[j + 1] - pos * custos.slip_saida, "JANELA")
                else:
                    fechar(j, S.c[j] - pos * custos.slip_saida, "TEMPO")
                pos = 0
                bTinhaPos = False
                iBarras = 0

        if (not bPos) and 1 <= j < n - 1:            # M4 + M6 + M7: entrada
            if bJanela and bDiaSeguro and (fMinFe < w1) and (not bSaiuNoCandle):
                lado = 1 if iSeqCompra >= nf else (-1 if iSeqVenda >= nf else 0)
                if lado != 0:
                    e = S.c[j] + lado * custos.slip_entrada
                    ent = dict(i=j, lado=lado, e=e, stop=e - lado * perfil.sl, alvo=e + lado * perfil.tp)
                    fMFE = 0.0
                    bBEAtivo = False
                    pos = lado
                    bTinhaPos = True
                    iBarras = 0
        iDataAnt = iData
    if pos != 0:                                      # fim dos dados: como o laboratorio, sai no ultimo candle
        fechar(n - 1, S.c[n - 1] - pos * custos.slip_saida, "TEMPO")
    return out


def comparar_espelho(tr_lab, tr_esp):
    """Retorna lista de diferencas entre o simulador do laboratorio e o espelho do robo."""
    difs = []
    if len(tr_lab) != len(tr_esp):
        difs.append("n de trades: laboratorio %d x espelho %d" % (len(tr_lab), len(tr_esp)))
    for a, b in zip(tr_lab, tr_esp):
        if (a.i, a.k, a.lado, a.motivo) != (b.i, b.k, b.lado, b.motivo) or abs(a.pts - b.pts) > 1e-9:
            difs.append("trade em i=%d: lab (k=%d, lado=%d, %s, %.1f) x espelho (k=%d, lado=%d, %s, %.1f)" % (
                a.i, a.k, a.lado, a.motivo, a.pts, b.k, b.lado, b.motivo, b.pts))
            if len(difs) >= 8:
                break
    return difs


def lista_esperada_csv(S, trades, perfil, custos, caminho):
    """Grava a lista de trades que o robo DEVE fazer (para conferir com o relatorio do simulador do Profit)."""
    ponto_rs = perfil.ponto_rs
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        f.write("data;candle_sinal;lado;fechamento_sinal;stop;alvo;saida_data;saida_candle;motivo;pts_liquidos;reais_por_contrato\n")
        for t in trades:
            e = S.c[t.i] + t.lado * custos.slip_entrada
            f.write("%s;%02d:%02d;%s;%.0f;%.0f;%.0f;%s;%02d:%02d;%s;%.1f;%.2f\n" % (
                S.data[t.i].isoformat(), S.tm[t.i] // 60, S.tm[t.i] % 60, "COMPRA" if t.lado == 1 else "VENDA",
                S.c[t.i], e - t.lado * perfil.sl, e + t.lado * perfil.tp,
                S.data[t.k].isoformat(), S.tm[t.k] // 60, S.tm[t.k] % 60, t.motivo, t.pts, t.pts * ponto_rs))


def candles_esperados_csv(S, F, perfil, caminho):
    """Grava, candle a candle, o que a linha [DIAG] do robo deve mostrar (F e contadores da sequencia).
    Serve para conferir o calculo do motor e a contagem no NTSL contra o console do Profit.
    lab_ok = false nos primeiros candles (aquecimento da media de volume) e apos emenda de contrato: o laboratorio
    nao opera ali; o robo, que nao tem esses bloqueios, pode mostrar F diferente nos 20 primeiros candles do arquivo."""
    w0, w1 = _janela_min(perfil)
    corte = float(perfil.motor_prm.get("corte", 70.0))
    sc_ = sv_ = 0
    dia_ant = None
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        f.write("data;hhmm;fechamento;F;seqC;seqV;janela;seguro;lab_ok\n")
        for j in range(S.n):
            if S.dia[j] != dia_ant:
                sc_ = sv_ = 0
            dia_ant = S.dia[j]
            jan = w0 <= S.tm[j] < w1
            seg = bool(S.seguro[j])
            if jan and seg:
                sc_ = sc_ + 1 if F[j] >= corte else 0
                sv_ = sv_ + 1 if F[j] <= -corte else 0
            else:
                sc_ = sv_ = 0
            f.write("%s;%02d%02d;%.0f;%.1f;%d;%d;%s;%s;%s\n" % (
                S.data[j].isoformat(), S.tm[j] // 60, S.tm[j] % 60, S.c[j], F[j], sc_, sv_,
                "true" if jan else "false", "true" if seg else "false", "true" if S.ok[j] else "false"))
    return S.n


def teste_espelho(verbose=False):
    """Mundos sinteticos com muitos gatilhos: o espelho do robo tem de dar os MESMOS trades do laboratorio."""
    total = 0
    todas = []
    base = perfil_win()
    cfgs = [
        (dict(), 0.6, 5),
        (dict(n_fortes=3), 0.9, 6),
        (dict(n_fortes=2, maxbar=2), 1.2, 7),
        (dict(n_fortes=4, maxbar=3, sl=150.0, tp=180.0), 0.8, 8),
        (dict(n_fortes=3, be_gatilho=150.0, be_offset=0.0), 0.9, 9),
        (dict(n_fortes=3, be_gatilho=200.0, be_offset=20.0, maxbar=8), 0.9, 10),
    ]
    for kw, raj, seed in cfgs:
        p = replace(base, **kw)
        L = gerar_sintetico((2021, 2022), seed=seed, momentum=0.05, perfil=p, rajadas=raj)
        S = serie_de_linhas(L, p)
        F = calcular_motor(S, p)
        sc, sv = sequencias(S, F, p)
        for cn in ("ideal", "base", "duro"):
            cust = CENARIOS_CUSTO[cn]
            lab = gerar_trades(S, sc, sv, p, cust)
            esp = espelho_v21(S, F, p, cust)
            dif = comparar_espelho(lab, esp)
            total += len(lab)
            if dif:
                todas.append("cfg %s custo %s: %s" % (kw, cn, "; ".join(dif[:3])))
            if verbose:
                print("  cfg %-48s custo %-5s trades lab=%3d espelho=%3d %s" % (kw, cn, len(lab), len(esp), "OK" if not dif else "DIFERE"))
    return total, todas


# =============================================================================
# 10. COMANDOS, RELATORIO E LINHA DE COMANDO
# =============================================================================

AJUDA = """
forca_lab.py - laboratorio do robo FORCA (modular, por perfil de ativo)

Comandos (todos aceitam --perfil WIN|WDO|arquivo.json):
  diag        saude dos dados (buracos, dias incompletos, saltos de emenda, unidade)
  fatos       Fatos A (sequencia), B (hora), C (MFE/MAE) e curva de vida do edge
  grade       varre SL x RR x maxbar com custos (cada linha conta como variacao tentada)
  nulo        teste de direcao embaralhada com correcao de multiplos testes (max-T)
  wf          walk-forward: mede o PROCEDIMENTO de escolher a melhor variante
  risco       Monte Carlo de drawdown/prejuizo no ano (bootstrap + incerteza de p)
  tudo        pipeline completo G0..G5 e relatorio .md com veredito
  calibrar    sugere grade de SL/TP pela volatilidade do ativo (para ativo novo)
  calendario  gera as funcoes de calendario em NTSL (feriados BR/EUA, vencimentos WIN/WDO)
  espelho     roda a logica do FORCA_WIN_V21.ntsl em Python, confere com o simulador e grava a
              lista esperada de trades (--csv) e F/sequencias candle a candle (--csv-candles) para
              comparar com o Profit (gate G6a; use --custo ideal: o backtest do Profit nao tem slippage)
  matematica  o que os numeros ja reportados sustentam (sem dados)
  modelo      modelo de deriva: perfis de payoff 'ganha pouco' x 'risco/retorno'
  sintetico   gera CSV sintetico (so para testar o laboratorio; --rajadas 0.2 imita a frequencia de gatilhos do WIN)
  exportar-perfil   grava o perfil em JSON para voce editar
  estudo-poder  quanto poder o pipeline tem na frequencia real: N mundos sinteticos COM edge e N SEM edge, conta os vereditos
  autoteste   testes unitarios + calibracao do teste nulo

Dados (--dados): um ou mais CSV do Profit; para limitar datas de uma fonte use arquivo.csv@AAAA-MM-DD@AAAA-MM-DD.
Exemplos:
  python forca_lab.py tudo --perfil WIN --dados WINFUT_2020_22.csv WINFUT_2022_24.csv WINFUT_2024_26.csv --saida relatorio.md
  python forca_lab.py calendario --anos 2027 2028
  python forca_lab.py autoteste --rapido
"""


def preparar(args):
    perfil = obter_perfil(getattr(args, "perfil", None))
    if getattr(args, "nf", None):
        perfil = replace(perfil, n_fortes=args.nf)
    if getattr(args, "sl", None) and not isinstance(args.sl, str):
        perfil = replace(perfil, sl=float(args.sl))
    if getattr(args, "tp", None):
        perfil = replace(perfil, tp=float(args.tp))
    if getattr(args, "maxbar", None) and not isinstance(args.maxbar, str):
        perfil = replace(perfil, maxbar=int(args.maxbar))
    if getattr(args, "corte", None):
        perfil = replace(perfil, motor_prm=dict(perfil.motor_prm, corte=float(args.corte)))
    if getattr(args, "be", None):
        perfil = replace(perfil, be_gatilho=float(args.be), be_offset=float(getattr(args, "be_off", 0.0) or 0.0))
    if getattr(args, "legado", False):
        perfil = replace(perfil, permite_ultima_barra=True)
    if not getattr(args, "dados", None):
        raise SystemExit("Informe --dados arquivo.csv [...] (ou use 'sintetico' para gerar dados de teste).")
    specs = [parse_fonte(x) for x in args.dados]
    S = montar_serie(specs, perfil)
    if S.n == 0:
        raise SystemExit("Nenhum candle lido. Confira --dados e as colunas do perfil.")
    F = calcular_motor(S, perfil)
    cn = getattr(args, "custo", None) or perfil.aprovacao.get("custo_gate", "base")
    custos = CENARIOS_CUSTO[cn]
    return perfil, S, F, custos, anos_de_dados(S)


def _lista(txt, tipo=float):
    return [tipo(x) for x in str(txt).split(",") if x.strip()]


def _assinatura(pv, ctx_nome):
    return (pv.n_fortes, pv.janela, pv.sl, pv.tp, pv.maxbar, pv.be_gatilho, pv.be_offset, ctx_nome)


def preparar_universo(S, F, perfil, custos, sls=None, rrs=None, mbs=None, incluir_v20=True):
    """Todas as variacoes olhadas (replicacao das 10 + grade + candidato). K = len(resultado)."""
    uni = {}
    vistos = {}

    def add(nome, pv, ctx, ctx_nome):
        sig = _assinatura(pv, ctx_nome)
        if sig in vistos:
            return vistos[sig]
        tr, sg = preparar_variante(S, F, pv, custos, ctx)
        uni[nome] = dict(pv=pv, ctx=ctx, trades=tr, sinais=sg)
        vistos[sig] = nome
        return nome

    nome_cand = add("CANDIDATO", perfil, None, "")
    if incluir_v20:
        for nome, (pv, ctx) in variantes_v20(S, perfil).items():
            add(nome, pv, ctx, nome if ctx else "")
    sls = sls or [perfil.sl * f for f in (0.85, 1.0, 1.15, 1.35)]
    rrs = rrs or [0.5, 0.75, 1.0, 1.2, 1.5, 2.0]
    mbs = mbs or [4, 6, 8]
    for sl in sls:
        for rr in rrs:
            for mb in mbs:
                pv = replace(perfil, sl=float(sl), tp=_arred_tick(sl * rr, perfil.tick), maxbar=int(mb))
                add("g_sl%d_rr%.2f_mb%d" % (sl, rr, mb), pv, None, "")
    return uni, nome_cand


def cmd_diag(args):
    perfil, S, F, custos, anos = preparar(args)
    d = diagnostico(S, perfil)
    print("== DIAGNOSTICO DOS DADOS ==")
    for k, v in d.items():
        print("%-28s %s" % (k, v))
    for al in alertas_dados(d):
        print("[ALERTA] " + al)
    return 0


def alertas_dados(d):
    al = []
    if d.get("alerta_unidade"):
        al.append("range mediano > 5% do preco: provavel erro de unidade/separador decimal na leitura do CSV.")
    if d.get("n_dias_uteis_sem_dado", 0) > 0.03 * max(d.get("dias", 1), 1):
        al.append("mais de 3%% dos dias uteis sem dado (%d): buracos na serie." % d["n_dias_uteis_sem_dado"])
    if d.get("volume_zero", 0) > 0:
        al.append("%d candles com volume zero (o motor usa volume)." % d["volume_zero"])
    if d.get("dias_incompletos"):
        al.append("%d+ dias incompletos (<80%% dos candles tipicos): conferir feriados parciais/falhas de exportacao." % len(d["dias_incompletos"]))
    if d.get("fontes", 1) > 1:
        al.append("%d fontes: os %d candles apos cada emenda foram bloqueados." % (d["fontes"], 20))
    return al


def cmd_fatos(args):
    perfil, S, F, custos, anos = preparar(args)
    print(fmt_fatos(fatos(S, F, perfil), perfil.n_fortes))
    return 0


def cmd_grade(args):
    perfil, S, F, custos, anos = preparar(args)
    sls = _lista(args.sls) if args.sls else [perfil.sl * f for f in (0.85, 1.0, 1.15, 1.35)]
    rrs = _lista(args.rr) if args.rr else [0.33, 0.5, 0.75, 1.0, 1.2, 1.5, 2.0]
    mbs = _lista(args.mbs, int) if args.mbs else [4, 6, 8]
    bes = _lista(args.bes) if args.bes else [perfil.be_gatilho]
    lin = grade(S, F, perfil, custos, sls, rrs, mbs, anos, bes)
    print("Custos: %s | K = %d variacoes olhadas (nao esqueca de contar na correcao)\n" % (custos.nome, len(lin)))
    print(fmt_grade(lin, perfil))
    return 0


def cmd_nulo(args):
    perfil, S, F, custos, anos = preparar(args)
    uni, cand = preparar_universo(S, F, perfil, custos)
    nul = teste_nulo({k: v["sinais"] for k, v in uni.items()}, B=args.B, seed=args.seed)
    print("K = %d variacoes | B = %d embaralhamentos | custos: %s" % (len(uni), args.B, custos.nome))
    print(fmt_nulo(nul, cand, args.k_historico))
    return 0


def fmt_nulo(nul, cand, k_hist=50, topo=12):
    ordem = sorted(nul.items(), key=lambda kv: -kv[1]["t"])[:topo]
    rows = [[k + (" (candidato)" if k == cand else ""), v["n"], f1(v["media"]), f1(v["t"], 2),
             f1(v["p_raw"], 4), f1(v["p_adj"], 4)] for k, v in ordem]
    txt = tabela_md(["variante", "n", "media liq. (pts)", "t", "p bruto", "p ajustado (max-T)"], rows)
    if cand in nul:
        c = nul[cand]
        txt += ("\n\nCandidato: p bruto %.4f | p ajustado pelas %d variacoes olhadas %.4f | "
                "se voce olhou ~%d variacoes no total (Sidak sobre o p bruto): %.3f"
                % (c["p_raw"], len(nul), c["p_adj"], k_hist, sidak(c["p_raw"], k_hist)))
    return txt


def cmd_wf(args):
    perfil, S, F, custos, anos = preparar(args)
    uni, cand = preparar_universo(S, F, perfil, custos)
    wf = walk_forward({k: v["trades"] for k, v in uni.items()}, perfil)
    print(fmt_wf(wf, perfil))
    return 0


def fmt_wf(wf, perfil):
    if not wf["escolhas"]:
        return "Walk-forward: dados insuficientes (precisa de >= 3 anos de treino e variantes com n >= 30)."
    rows = [[y, nome, n, f1(p)] for (y, nome, n, p) in wf["escolhas"]]
    txt = tabela_md(["ano de teste", "variante escolhida (so com anos anteriores)", "n", "PnL (pts)"], rows)
    m = wf["metricas"]
    if m:
        txt += ("\n\nOut-of-sample agregado: n=%d | PnL %s pts | win %s%% | PF %s | expectativa %s pts/trade | anos+ %d/%d"
                % (m["n"], f1(m["pnl"], 0), f1(m["wr"]), f1(m["pf"], 2), f1(m["exp_pts"]), m["anos_pos"], m["anos_tot"]))
    return txt


def cmd_risco(args):
    perfil, S, F, custos, anos = preparar(args)
    sc, sv = sequencias(S, F, perfil)
    tr = gerar_trades(S, sc, sv, perfil, custos)
    m = metricas(tr, perfil, anos)
    if not m:
        print("Sem trades.")
        return 1
    txt, _ = fmt_risco(tr, m, perfil, anos)
    print(txt)
    return 0


def fmt_risco(tr, m, perfil, anos):
    pts = [t.pts for t in tr]
    n_ano = max(10, int(round(m["n"] / anos))) if anos else 20
    q = qtd_por_risco(perfil)
    wins = sum(1 for x in pts if x > 0)
    loss = sum(1 for x in pts if x < 0)
    out = ["Horizonte: 1 ano = %d trades (a frequencia observada) | %d contrato(s) | capital R$ %s | risco por trade R$ %s (%s%%)"
           % (n_ano, q, f1(perfil.capital_rs, 0), f1(perfil.sl * perfil.ponto_rs * q, 0),
              f1(perfil.sl * perfil.ponto_rs * q / perfil.capital_rs * 100, 2)), ""]
    r1 = mc_bootstrap(pts, perfil, n_ano, qtd=q)
    r2 = mc_beta(wins, loss, m["aw"], m["al"], perfil, n_ano, qtd=q)
    r3 = mc_bootstrap(pts, perfil, n_ano, haircut=15.0, qtd=q, seed=9)
    out.append(fmt_mc(r1, "bootstrap dos trades"))
    out.append(fmt_mc(r2, "incerteza de p (Beta)").split("\n")[-1])
    out.append(fmt_mc(r3, "estresse: -15 pts por trade").split("\n")[-1])
    return "\n".join(out), r2


def relatorio_completo(perfil, S, F, custos, anos, args):
    out = []
    P = out.append
    print("[1/7] dados...", flush=True)
    d = diagnostico(S, perfil)
    al = alertas_dados(d)
    P("# Relatorio do laboratorio FORCA - perfil %s\n" % perfil.nome)
    P("Gerado por forca_lab.py %s em %s. Custos do gate: **%s** (%s).\n" %
      (VERSAO, dt.date.today().isoformat(), custos.nome,
       "entrada %g / stop %g / saida %g / fixo %g pts" % (custos.slip_entrada, custos.slip_stop, custos.slip_saida, custos.fixo_pts)))
    P("Candidato: n_fortes=%d, janela %dh-%dh, SL %g / TP %g, max %d candles, break-even %s, motor `%s`, corte %g.\n" %
      (perfil.n_fortes, perfil.janela[0], perfil.janela[1], perfil.sl, perfil.tp, perfil.maxbar,
       ("apos +%g pts (stop em entrada %+g)" % (perfil.be_gatilho, perfil.be_offset)) if perfil.be_gatilho > 0 else "desligado",
       perfil.motor, perfil.motor_prm.get("corte", 70)))
    P("> Regras de aprovacao fixadas antes do resultado: %s\n" % json.dumps(perfil.aprovacao, ensure_ascii=False))
    P("## G0 - Dados\n")
    P(tabela_md(["item", "valor"], [[k, d[k]] for k in ("candles", "inicio", "fim", "anos", "dias", "candles_por_dia_mediana",
                                                         "primeiro_candle_tipico", "ultimo_candle_tipico", "duplicatas_removidas", "n_dias_uteis_sem_dado", "volume_zero",
                                                         "range_mediano_pts", "preco_mediano", "fontes",
                                                         "bloqueados_calendario", "bloqueados_emenda") if k in d]))
    for a in al:
        P("\n- ALERTA: " + a)
    P("\nMaiores saltos entre candles (candidatos a emenda de contrato): %s\n" % d.get("maiores_saltos"))
    g0 = (not d.get("alerta_unidade")) and d.get("n_dias_uteis_sem_dado", 0) <= 0.03 * max(d.get("dias", 1), 1) and S.n > 5000

    print("[2/7] fatos A/B/C...", flush=True)
    ft = fatos(S, F, perfil)
    P("## G1 - Os fatos nos seus dados\n")
    P(fmt_fatos(ft, perfil.n_fortes))
    custo_rt = custos.slip_entrada + custos.slip_saida + custos.fixo_pts
    g1 = any(c["ic_inf"] > 0 and c["media"] > custo_rt for c in ft["curva"] if c["h"] <= perfil.maxbar)
    P("\n**G1** (existe horizonte <= %d candles com IC95 inferior > 0 e media > custo ida-e-volta de %g pts): **%s**\n"
      % (perfil.maxbar, custo_rt, "PASSOU" if g1 else "FALHOU"))

    print("[3/7] universo de variacoes (replicacao + grade)...", flush=True)
    uni, cand = preparar_universo(S, F, perfil, custos)
    K = len(uni)
    sc, sv = sequencias(S, F, perfil)
    ideal = CENARIOS_CUSTO["ideal"]
    P("## Replicacao das 10 variantes do E3 (ja com a correcao da sequencia fantasma e a regra do ultimo candle)\n")
    rows = []
    for nome, (pv, ctx) in variantes_v20(S, perfil).items():
        sc_, sv_ = sequencias(S, F, pv)
        mi = metricas(gerar_trades(S, sc_, sv_, pv, ideal, ctx), pv, anos)
        mb = metricas(gerar_trades(S, sc_, sv_, pv, custos, ctx), pv, anos)
        rows.append([nome,
                     mi["n"] if mi else 0, f1(mi["pnl"], 0) if mi else "-", f1(mi["wr"]) if mi else "-", f1(mi["pf"], 2) if mi else "-",
                     f1(mi["edge_p"], 1) if mi else "-", f1(mi["dd"], 0) if mi else "-", ("%d/%d" % (mi["anos_pos"], mi["anos_tot"])) if mi else "-",
                     f1(mb["pnl"], 0) if mb else "-", f1(mb["pf"], 2) if mb else "-", f1(mb["edge_p"], 1) if mb else "-"])
    P(tabela_md(["var", "n", "PnL", "win%", "PF", "edge_p", "DD", "anos+", "PnL c/ custo", "PF c/ custo", "edge_p c/ custo"], rows))
    P("\nCompare com a tabela do ESTATISTICA.md (E3): a diferenca e o efeito da correcao do FIX1, da regra do ultimo candle e do gap no stop.\n")

    P("## G2 - Candidato com custos\n")
    tr_c = uni[cand]["trades"]
    m_c = metricas(tr_c, perfil, anos)
    g2 = False
    if m_c:
        crit = avaliar_aprovacao(m_c, perfil)
        g2 = all(c[3] for c in crit)
        P(tabela_md(["criterio", "valor", "minimo", "ok"], [[c[0], c[1], c[2], "sim" if c[3] else "NAO"] for c in crit]))
        P("\nTrades por ano: **%s** (%s por mes). Resultado medio: %s pts (R$ %s) por trade; no ano ~R$ %s por contrato."
          % (f1(m_c["trades_ano"], 1), f1(m_c["trades_ano"] / 12, 1), f1(m_c["exp_pts"]), f1(m_c["exp_rs"], 2), f1(m_c["pnl_ano_rs"], 0)))
        P("Saidas: %s. Maior sequencia de perdas: %d. Por ano (pts): %s\n" % (m_c["motivos"], m_c["perdas_seguidas"], {a: round(v) for a, v in m_c["anos"].items()}))
        if m_c["trades_ano"] < 30:
            P("> **Frequencia baixa (%s trades/ano).** Com tao poucos trades a evidencia leva anos para acumular e os alertas de 'zero trades em 3 semanas' do manual de operacao disparam sem motivo. Veja o capitulo de portfolio em FORCA_ROBO_MODULAR.md.\n" % f1(m_c["trades_ano"], 1))
    else:
        P("Sem trades no candidato.\n")

    P("### Grade de payoff (candidato x SL x RR x max barras), custos %s\n" % custos.nome)
    lin = [(v["pv"], metricas(v["trades"], v["pv"], anos), v["trades"]) for k, v in uni.items() if k.startswith("g_")]
    P(fmt_grade(sorted(lin, key=lambda x: (x[0].sl, x[0].tp / x[0].sl, x[0].maxbar)), perfil))

    print("[4/7] teste nulo (%d variacoes, B=%d)..." % (K, args.B), flush=True)
    nul = teste_nulo({k: v["sinais"] for k, v in uni.items()}, B=args.B, seed=args.seed)
    P("\n## G3 - Teste de direcao embaralhada, corrigido para K = %d variacoes olhadas\n" % K)
    P("H0: o lado escolhido pelo gatilho nao tem informacao (moeda justa), dado o mesmo momento de entrada. "
      "O p ajustado compara o candidato com o MELHOR de K sob H0.\n")
    P(fmt_nulo(nul, cand, args.k_historico))
    g3 = bool(cand in nul and nul[cand]["p_adj"] <= perfil.aprovacao["p_adj_max"])
    P("\n**G3** (p ajustado <= %.2f): **%s**\n" % (perfil.aprovacao["p_adj_max"], "PASSOU" if g3 else "FALHOU"))

    print("[5/7] walk-forward...", flush=True)
    wf = walk_forward({k: v["trades"] for k, v in uni.items()}, perfil)
    P("## G4 - Walk-forward (o procedimento 'escolher o melhor' funciona fora da amostra?)\n")
    P(fmt_wf(wf, perfil))
    mw = wf["metricas"]
    g4 = bool(mw and mw["exp_pts"] > 0 and mw["pf"] >= perfil.aprovacao["wf_pf_min"]
              and mw["anos_pos"] >= max(1, mw["anos_tot"] / 2.0))
    P("\n**G4** (OOS: expectativa > 0, PF >= %.1f, metade dos anos positivos): **%s**\n" % (perfil.aprovacao["wf_pf_min"], "PASSOU" if g4 else "FALHOU"))

    print("[6/7] risco...", flush=True)
    g5 = False
    P("## G5 - Risco de operar\n")
    if m_c:
        txt, r_beta = fmt_risco(tr_c, m_c, perfil, anos)
        P(txt)
        g5 = r_beta["p_dd20"] <= 0.05 and r_beta["p_dd50"] <= 0.01
        P("\n**G5** (P(DD>=20%% do capital) <= 5%% e P(DD>=50%%) <= 1%%, com incerteza de p): **%s**\n" % ("PASSOU" if g5 else "FALHOU"))
    print("[7/7] veredito...", flush=True)
    gates = [("G0 dados", g0), ("G1 fatos", g1), ("G2 payoff com custo", g2), ("G3 nulo ajustado", g3),
             ("G4 walk-forward", g4), ("G5 risco", g5)]
    falhas = [n for n, g in gates if not g]
    contra = (not m_c) or m_c["exp_pts"] <= 0 or m_c["pf"] < 1.0      # os dados apontam CONTRA a hipotese
    if not g0:
        ver = "PARE: os dados nao passaram no G0 (veja os alertas). Nenhum resultado abaixo e confiavel."
    elif not falhas:
        ver = "APROVADO PARA G6a (replay de fidelidade) e G6b (simulador). Nao e aprovacao para dinheiro real."
    elif contra:
        ver = ("REPROVADO: os dados contrariam esta configuracao com custos (expectativa <= 0 ou PF < 1). "
               "Arquive em HIPOTESE.md; nao re-teste sem premissa nova.")
    else:
        ver = ("INCONCLUSIVO: nao aprovado, mas os dados nao contrariam (expectativa > 0 e PF >= 1). Falharam: %s. "
               "Costuma ser falta de amostra (n, anos) ou a penalizacao por ter olhado %d variacoes. "
               "INCONCLUSIVO nao e 'quase aprovado': mundos sinteticos SEM edge tambem caem aqui (cap. 9.5). "
               "Nao aumente o risco; acumule evidencia (cap. 9 e 12 do manual)." % (", ".join(falhas), K))
    P("## Veredito\n")
    P(tabela_md(["gate", "resultado"], [[n, "PASSOU" if g else "FALHOU"] for n, g in gates]))
    P("\n**%s**\n" % ver)
    if g4 and not (g2 and g3):
        P("> **Atencao:** o walk-forward achou uma variante com expectativa positiva fora da amostra, mas ela **nao e o seu candidato** "
          "(o candidato falhou em G2 e/ou G3). Trate a variante escolhida como uma **nova hipotese**: registre em HIPOTESE.md e confirme "
          "em dados que voce ainda nao olhou (simulador/forward). Nunca confirme no mesmo periodo em que ela foi escolhida.\n")
    P("Proximos gates (nao automaticos): **G6a** replay de fidelidade: rode o robo no backtest do Profit sobre o MESMO periodo do CSV "
      "e compare com `espelho --csv`; **G6b** simulador em tempo real por >= 8 semanas, conferindo cada ordem; "
      "**G7** 1 contrato por >= 3 meses para MEDIR custos reais (slippage) contra o cenario `base` - nao para confirmar o edge. "
      "Veja FORCA_ROBO_MODULAR.md.")
    return "\n".join(out), dict(gates=gates, veredito=ver)


def cmd_tudo(args):
    perfil, S, F, custos, anos = preparar(args)
    txt, ver = relatorio_completo(perfil, S, F, custos, anos, args)
    saida = args.saida or ("relatorio_forca_%s_%s.md" % (perfil.nome, dt.date.today().strftime("%Y%m%d")))
    with open(saida, "w", encoding="utf-8") as f:
        f.write(txt)
    print("\nVEREDITO: %s" % ver["veredito"])
    for n, g in ver["gates"]:
        print("  %-22s %s" % (n, "PASSOU" if g else "FALHOU"))
    print("Relatorio gravado em: %s" % saida)
    return 0


def cmd_espelho(args):
    perfil, S, F, custos, anos = preparar(args)
    sc, sv = sequencias(S, F, perfil)
    lab = gerar_trades(S, sc, sv, perfil, custos)
    esp = espelho_v21(S, F, perfil, custos)
    dif = comparar_espelho(lab, esp)
    print("Candidato: n_fortes=%d janela %dh-%dh SL %g / TP %g / max %d candles / BE %s | custos %s" % (
        perfil.n_fortes, perfil.janela[0], perfil.janela[1], perfil.sl, perfil.tp, perfil.maxbar,
        ("+%g (off %+g)" % (perfil.be_gatilho, perfil.be_offset)) if perfil.be_gatilho > 0 else "off", custos.nome))
    print("Trades: simulador do laboratorio %d | espelho do robo %d" % (len(lab), len(esp)))
    if dif:
        print("DIFERENCAS (a logica do robo nao reproduz o simulador):")
        for d in dif:
            print("  - " + d)
    else:
        print("OK: o espelho do robo reproduz o simulador trade a trade (entrada, saida, motivo e pontos).")
    if args.csv:
        lista_esperada_csv(S, esp, perfil, custos, args.csv)
        print("Lista esperada de trades gravada em %s (%d linhas). Compare com o relatorio do simulador do Profit." % (args.csv, len(esp)))
    if getattr(args, "csv_candles", None):
        nc = candles_esperados_csv(S, F, perfil, args.csv_candles)
        print("Tabela candle a candle (F e sequencias) gravada em %s (%d linhas). Compare com as linhas [DIAG] do console do robo." % (args.csv_candles, nc))
    return 1 if dif else 0


def cmd_calibrar(args):
    perfil, S, F, custos, anos = preparar(args)
    w0, w1 = _janela_min(perfil)
    rg = sorted(S.h[i] - S.l[i] for i in range(S.n) if S.ok[i] and w0 <= S.tm[i] < w1)
    if not rg:
        print("Sem candles na janela.")
        return 1
    med = rg[len(rg) // 2]
    q = lambda p_: rg[min(len(rg) - 1, int(p_ * len(rg)))]
    print("Range do candle na janela %dh-%dh: mediana %.2f | p75 %.2f | p90 %.2f (unidade do ativo)" %
          (perfil.janela[0], perfil.janela[1], med, q(0.75), q(0.90)))
    print("Perfil atual: SL %g = %.2f x a mediana do range; TP %g = %.2f x a mediana." % (perfil.sl, perfil.sl / med, perfil.tp, perfil.tp / med))
    print("\nGrade sugerida em MULTIPLOS DA MEDIANA (use a mesma razao SL/mediana do WIN como centro):")
    ks = (1.5, 2.0, 2.5, 3.0, 4.0)
    print("  SL: %s" % ", ".join("%g" % _arred_tick(k * med, perfil.tick) for k in ks))
    print("  RR: 0.5, 0.75, 1.0, 1.2, 1.5")
    print("  max barras: 4, 6, 8")
    print("Rode: forca_lab.py grade --sls %s --rr 0.5,0.75,1,1.2,1.5 --mbs 4,6,8 ..." %
          ",".join("%g" % _arred_tick(k * med, perfil.tick) for k in ks))
    return 0


def cmd_calendario(args):
    anos = [int(a) for a in args.anos]
    print(gerar_calendario_ntsl(anos))
    return 0


def cmd_matematica(args):
    print("# Matematica do WIN a partir dos numeros ja reportados (v20_09)\n")
    print(matematica(p=args.p, n=args.n, pf=args.pf, pnl=args.pnl, anos=args.anos, K=args.K))
    print("\n## 10. Modelo de deriva: perfis de payoff para a mesma 'verdade' (ILUSTRATIVO, nao e dado)\n")
    print(modelo_payoff())
    return 0


def cmd_modelo(args):
    print(modelo_payoff(mu_sigma=args.mu, sigma=args.sigma, custo_pts=args.custo_pts))
    return 0


def cmd_sintetico(args):
    perfil = perfil_win()
    L = gerar_sintetico(tuple(int(a) for a in args.anos), seed=args.seed, momentum=args.momentum, perfil=perfil,
                        rajadas=args.rajadas)
    escrever_csv_profit(L, args.saida)
    print("Gravado %s (%d candles). momentum=%g (%s); rajadas/dia=%g" % (
        args.saida, len(L), args.momentum, "COM edge injetado" if args.momentum > 0 else "SEM edge", args.rajadas))
    return 0


def cmd_estudo_poder(args):
    """Poder do pipeline na frequencia real: gera N mundos sinteticos COM edge (momentum) e N SEM edge,
    roda o pipeline G0-G5 em cada um e conta os vereditos. Prova a MAQUINA, nao o mercado."""
    import io
    import tempfile
    from contextlib import redirect_stdout
    perfil0 = perfil_win()
    anos_l = tuple(int(a) for a in args.anos)
    quadro = {}
    with tempfile.TemporaryDirectory() as tmp:
        caminho = os.path.join(tmp, "mundo.csv")
        for rotulo, mom in (("com edge", args.momentum), ("sem edge", 0.0)):
            linhas = []
            cont = defaultdict(int)
            for seed in range(1, args.mundos + 1):
                L = gerar_sintetico(anos_l, seed=seed, momentum=mom, perfil=perfil0, rajadas=args.rajadas)
                escrever_csv_profit(L, caminho)
                a = SimpleNamespace(perfil="WIN", dados=[caminho], custo=None, B=args.B, seed=12345, k_historico=50)
                perfil, S, F, custos, anos = preparar(a)
                buf = io.StringIO()
                with redirect_stdout(buf):
                    txt, ver = relatorio_completo(perfil, S, F, custos, anos, a)
                classe = ver["veredito"].split(":")[0].split(" ")[0]
                cont[classe] += 1
                sc, sv = sequencias(S, F, perfil)
                tr = gerar_trades(S, sc, sv, perfil, custos)
                m_ = metricas(tr, perfil, anos)
                linhas.append((len(tr), m_["pf"] if m_ else 0.0, dict(ver["gates"]).get("G3 nulo ajustado", False), len(tr) / max(anos, 1e-9)))
                print("  [%s] mundo %d/%d: %s" % (rotulo, seed, args.mundos, classe), flush=True)
            ns = sorted(x[0] for x in linhas)
            pfs = sorted(x[1] for x in linhas)
            tp_ = sorted(x[3] for x in linhas)
            quadro[rotulo] = (cont, ns[len(ns) // 2], pfs[len(pfs) // 2], sum(1 for x in linhas if x[2]), tp_[len(tp_) // 2])
    print("\n## Poder do pipeline: %d mundos por grupo, %d anos de dados, %s trades por ano (mediana), custo `base`, momentum %g\n" % (
        args.mundos, len(anos_l), f1(quadro["com edge"][4], 1), args.momentum))
    print(tabela_md(["mundos", "APROVADO", "INCONCLUSIVO", "REPROVADO", "PARE", "n mediano", "PF mediano", "G3 passou"],
                    [[r, "%d de %d" % (q[0]["APROVADO"], args.mundos), "%d de %d" % (q[0]["INCONCLUSIVO"], args.mundos),
                      "%d de %d" % (q[0]["REPROVADO"], args.mundos), q[0]["PARE"], q[1], f1(q[2], 2), "%d de %d" % (q[3], args.mundos)]
                     for r, q in quadro.items()]))
    print("\nLeitura: com poucos mundos a margem de erro e grande (+-20 pontos percentuais com 20 mundos). "
          "INCONCLUSIVO aparece dos dois lados: nao e 'quase aprovado'. Dados sinteticos provam a maquina, nao o mercado.")
    return 0


def cmd_exportar(args):
    perfil = obter_perfil(args.nome)
    perfil.salvar(args.saida)
    print("Perfil %s gravado em %s" % (perfil.nome, args.saida))
    return 0


def construir_parser():
    ap = argparse.ArgumentParser(add_help=False, prog="forca_lab.py")
    ap.add_argument("--ajuda", "-h", action="store_true")
    sub = ap.add_subparsers(dest="cmd")

    def comum(p, dados=True):
        p.add_argument("--perfil", default="WIN")
        if dados:
            p.add_argument("--dados", nargs="+")
        p.add_argument("--custo", choices=list(CENARIOS_CUSTO))
        p.add_argument("--nf", type=int)
        p.add_argument("--sl", type=float)
        p.add_argument("--tp", type=float)
        p.add_argument("--maxbar", type=int)
        p.add_argument("--corte", type=float)
        p.add_argument("--be", type=float, help="break-even: apos lucro maximo >= X pts, stop vai para a entrada + --be-off")
        p.add_argument("--be-off", dest="be_off", type=float, default=0.0)
        p.add_argument("--legado", action="store_true", help="replica o backtest antigo (entra no ultimo candle da janela)")
        p.add_argument("--B", type=int, default=2000)
        p.add_argument("--seed", type=int, default=12345)
        p.add_argument("--k-historico", dest="k_historico", type=int, default=50)

    for nome, fn in (("diag", cmd_diag), ("fatos", cmd_fatos), ("nulo", cmd_nulo), ("wf", cmd_wf),
                     ("risco", cmd_risco), ("calibrar", cmd_calibrar), ("tudo", cmd_tudo), ("espelho", cmd_espelho)):
        p = sub.add_parser(nome, add_help=False)
        comum(p)
        if nome == "tudo":
            p.add_argument("--saida")
        if nome == "espelho":
            p.add_argument("--csv")
            p.add_argument("--csv-candles", dest="csv_candles", help="grava F e as sequencias candle a candle (para conferir com o console [DIAG])")
        p.set_defaults(fn=fn)
    p = sub.add_parser("grade", add_help=False)
    comum(p)
    p.add_argument("--sls")
    p.add_argument("--rr")
    p.add_argument("--mbs")
    p.add_argument("--bes", help="gatilhos de break-even em pts, ex.: 0,150,200 (0 = sem break-even)")
    p.set_defaults(fn=cmd_grade)
    p = sub.add_parser("calendario", add_help=False)
    p.add_argument("--anos", nargs="+", required=True)
    p.set_defaults(fn=cmd_calendario)
    p = sub.add_parser("matematica", add_help=False)
    p.add_argument("--p", type=float, default=0.574)
    p.add_argument("--n", type=int, default=101)
    p.add_argument("--pf", type=float, default=1.69)
    p.add_argument("--pnl", type=float, default=7378.0)
    p.add_argument("--anos", type=float, default=5.3)
    p.add_argument("--K", type=int, default=10)
    p.set_defaults(fn=cmd_matematica)
    p = sub.add_parser("modelo", add_help=False)
    p.add_argument("--mu", type=float, default=0.2)
    p.add_argument("--sigma", type=float, default=130.0)
    p.add_argument("--custo-pts", dest="custo_pts", type=float, default=10.0)
    p.set_defaults(fn=cmd_modelo)
    p = sub.add_parser("sintetico", add_help=False)
    p.add_argument("--saida", default="dados_sinteticos.csv")
    p.add_argument("--anos", nargs="+", default=["2020", "2021", "2022"])
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--momentum", type=float, default=0.0)
    p.add_argument("--rajadas", type=float, default=0.0,
                   help="media de sequencias de n_fortes candles fortes por dia (0,2 ~ 19 gatilhos/ano no WIN)")
    p.set_defaults(fn=cmd_sintetico)
    p = sub.add_parser("estudo-poder", add_help=False)
    p.add_argument("--mundos", type=int, default=20, help="mundos por grupo (com edge e sem edge)")
    p.add_argument("--momentum", type=float, default=0.12)
    p.add_argument("--rajadas", type=float, default=0.2)
    p.add_argument("--anos", nargs="+", default=["2018", "2019", "2020", "2021", "2022", "2023"])
    p.add_argument("--B", type=int, default=2000)
    p.set_defaults(fn=cmd_estudo_poder)
    p = sub.add_parser("exportar-perfil", add_help=False)
    p.add_argument("nome")
    p.add_argument("--saida", default="perfil.json")
    p.set_defaults(fn=cmd_exportar)
    p = sub.add_parser("autoteste", add_help=False)
    p.add_argument("--rapido", action="store_true")
    p.set_defaults(fn=comando_autoteste)
    return ap


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = construir_parser()
    args = ap.parse_args(argv)
    if args.ajuda or not getattr(args, "cmd", None):
        print(AJUDA)
        return 0
    return args.fn(args) or 0


if __name__ == "__main__":
    sys.exit(main())

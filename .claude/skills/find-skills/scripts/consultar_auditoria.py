#!/usr/bin/env python3
"""Consulta as auditorias externas de uma skill no skills.sh, sem depender da CLI.

Uso:
    python3 consultar_auditoria.py DONO/REPO SLUG

SLUG é o último trecho do link da skill no skills.sh.
Usa apenas a biblioteca padrão e respeita o proxy do ambiente.

Código de saída:
    0  auditada, sem apontamento
    1  auditada, com apontamento: explicar pela leitura do código
    2  risco crítico: não instalar
    3  erro de uso
    4  sem auditoria publicada, ou consulta impossível: registrar "não verificado"
"""
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://skills.sh/api/v1/skills/audit"
RUINS = {"MEDIUM", "HIGH", "CRITICAL"}


def limpo(valor, limite=160):
    """Resposta externa é dado: remove controle de terminal e corta o excesso."""
    return re.sub(r"[^\x20-\x7e\u00a0-\u024f\u00b7]", " ", str(valor or ""))[:limite].strip()


def avaliar(auditorias):
    """Devolve (código de saída, linhas do relatório)."""
    if not auditorias:
        return 4, ["Nenhuma auditoria publicada: não verificado."]
    pior, linhas = 0, []
    for a in auditorias:
        estado, risco = limpo(a.get("status")).lower(), limpo(a.get("riskLevel")).upper()
        nivel = 2 if risco == "CRITICAL" else 1 if estado != "pass" or risco in RUINS else 0
        pior = max(pior, nivel)
        marca = ("ok", "APONTAMENTO", "CRITICO")[nivel]
        linhas.append(f"[{marca}] {limpo(a.get('provider'), 40)}: {estado or 'sem estado'}"
                      f"{', risco ' + risco if risco else ''}, em {limpo(a.get('auditedAt'), 10) or 'data ausente'}"
                      f"\n    {limpo(a.get('summary'))}")
    return pior, linhas


def main():
    if len(sys.argv) != 3 or not re.fullmatch(r"[\w.-]+/[\w.-]+", sys.argv[1]):
        print(__doc__, file=sys.stderr)
        return 3
    origem, slug = sys.argv[1:]
    url = f"{BASE}/{urllib.parse.quote(origem, safe='')}/{urllib.parse.quote(slug, safe='')}"
    try:
        pedido = urllib.request.Request(url, headers={"User-Agent": "auditoria-skills/1.0"})
        with urllib.request.urlopen(pedido, timeout=15) as resposta:
            dados = json.load(resposta)
        auditorias = dados.get("audits")
        saida, linhas = avaliar(auditorias if isinstance(auditorias, list) else [])
    except urllib.error.HTTPError as erro:
        saida = 4
        linhas = ["Nenhuma auditoria publicada: não verificado." if erro.code == 404
                  else f"Consulta recusada (HTTP {erro.code}): não verificado."]
    except (OSError, ValueError, AttributeError) as erro:
        saida, linhas = 4, [f"Consulta impossível ({type(erro).__name__}): não verificado."]
    print(f"Auditoria externa de {origem}, skill {slug}")
    print("\n".join(linhas))
    return saida


if __name__ == "__main__":
    sys.exit(main())

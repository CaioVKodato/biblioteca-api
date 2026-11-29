"""Gera um resumo em Markdown a partir de relatórios JUnit XML.

Uso: python scripts/resumo_testes.py reports/*.xml >> "$GITHUB_STEP_SUMMARY"
"""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def resumir(caminho):
    raiz = ET.parse(caminho).getroot()
    suites = [raiz] if raiz.tag == "testsuite" else raiz.findall("testsuite")
    total = sum(int(s.get("tests", 0)) for s in suites)
    falhas = sum(int(s.get("failures", 0)) + int(s.get("errors", 0)) for s in suites)
    pulados = sum(int(s.get("skipped", 0)) for s in suites)
    tempo = sum(float(s.get("time", 0)) for s in suites)
    return total, falhas, pulados, tempo


def main(arquivos):
    print("### Resultado dos testes\n")
    print("| Suíte | Testes | Aprovados | Falhas | Tempo (s) |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for arquivo in arquivos:
        caminho = Path(arquivo)
        if not caminho.exists():
            continue
        total, falhas, pulados, tempo = resumir(caminho)
        aprovados = total - falhas - pulados
        status = "✅" if falhas == 0 else "❌"
        print(f"| {status} {caminho.stem} | {total} | {aprovados} | {falhas} | {tempo:.2f} |")


if __name__ == "__main__":
    main(sys.argv[1:])

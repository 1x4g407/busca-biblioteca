#!/usr/bin/env python3
"""
buscar_referencias.py — coleta metadados bibliográficos sobre o assunto
configurado em config.json e gera o CSV de referências (branch generalizada).

ONDE MUDAR O ESCOPO/ASSUNTO: edite config.json (tema, termos multilíngues,
fontes, limite, saída, pausa) — sem editar a lógica deste arquivo.
Exemplo pronto de outro assunto: config.exemplo-outro-assunto.json
(uso: python3 buscar_referencias.py --config config.exemplo-outro-assunto.json).

Fontes públicas consultadas (somente metadados e links; nenhum PDF é baixado):
  - Crossref  (https://api.crossref.org/works)
  - OpenAlex  (https://api.openalex.org/works)

Uso:
  python3 buscar_referencias.py                 # usa config.json
  python3 buscar_referencias.py --config outro.json
  python3 buscar_referencias.py --limite 5      # sobrescreve o config
  python3 buscar_referencias.py --testes        # roda os testes unitários

Respeita rate limit: pausa entre requisições e User-Agent identificado.
Somente biblioteca padrão do Python 3.
"""

import argparse
import csv
import json
import logging
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

# Padrões usados só se config.json não existir/for incompleto.
# O escopo de verdade fica em config.json — mude lá, não aqui.
TERMOS = [
    "API inventory",
    "API discovery",
    "API security",
    "shadow API",
    "API governance",
    "inventário de APIs",
    "descoberta de APIs",
    "segurança de APIs",
    "API-Inventar",
    "API-Sicherheit",
    "inventario de API",
    "seguridad de API",
]

USER_AGENT = "busca-biblioteca/1.0 (pesquisa bibliografica; metadados publicos)"
PAUSA_SEGUNDOS = 1.0  # pausa entre requisições (rate limit)
SAIDA_PADRAO = "referencias.csv"
CONFIG_PADRAO = "config.json"
FONTES_CONHECIDAS = ("crossref", "openalex")
LOG_PADRAO = "buscar-referencias.log"

CAMPOS = ["numero", "titulo", "ano", "objetivo", "fonte", "link", "idioma"]


def config_padrao():
    return {"tema": "", "termos": list(TERMOS), "fontes": list(FONTES_CONHECIDAS),
            "limite_por_termo_fonte": 10, "saida": SAIDA_PADRAO,
            "pausa_segundos": PAUSA_SEGUNDOS, "user_agent": USER_AGENT}


def carregar_config(caminho=CONFIG_PADRAO):
    """Lê config.json e funde com os padrões; valida termos e fontes."""
    config = config_padrao()
    caminho = Path(caminho)
    if caminho.exists():
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        if not isinstance(dados, dict):
            raise ValueError(f"{caminho}: o conteúdo deve ser um objeto JSON")
        config.update(dados)
    termos = [str(t).strip() for t in config.get("termos") or [] if str(t).strip()]
    if not termos:
        raise ValueError("config: 'termos' precisa de ao menos um termo de busca")
    config["termos"] = termos
    fontes = [str(f).strip().lower() for f in config.get("fontes") or []]
    desconhecidas = [f for f in fontes if f not in FONTES_CONHECIDAS]
    if desconhecidas or not fontes:
        raise ValueError(
            f"config: 'fontes' deve listar só {FONTES_CONHECIDAS}; veio {fontes}")
    config["fontes"] = fontes
    config["limite_por_termo_fonte"] = int(config["limite_por_termo_fonte"])
    config["pausa_segundos"] = float(config["pausa_segundos"])
    return config


def configurar_log(caminho_log=LOG_PADRAO):
    logger = logging.getLogger("buscar_referencias")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    formato = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    tela = logging.StreamHandler(sys.stdout)
    tela.setFormatter(formato)
    logger.addHandler(tela)
    if caminho_log:
        arquivo = logging.FileHandler(caminho_log, encoding="utf-8")
        arquivo.setFormatter(formato)
        logger.addHandler(arquivo)
    return logger


def buscar_json(url, timeout=30, user_agent=None):
    """GET de leitura em fonte pública, devolvendo o JSON como dict."""
    pedido = urllib.request.Request(url, headers={"User-Agent": user_agent or USER_AGENT})
    with urllib.request.urlopen(pedido, timeout=timeout) as resposta:
        return json.loads(resposta.read().decode("utf-8"))


def limpar_texto(texto, limite=400):
    """Remove marcação/quebras e corta o resumo do objetivo."""
    if not texto:
        return ""
    texto = re.sub(r"<[^>]+>", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    if len(texto) > limite:
        texto = texto[: limite - 1].rstrip() + "…"
    return texto


def reconstruir_abstract(indice_invertido):
    """OpenAlex entrega o abstract como índice invertido palavra -> posições."""
    if not indice_invertido:
        return ""
    posicoes = []
    for palavra, lugares in indice_invertido.items():
        for lugar in lugares:
            posicoes.append((lugar, palavra))
    posicoes.sort()
    return " ".join(palavra for _, palavra in posicoes)


def normalizar_titulo(titulo):
    """Chave de deduplicação: minúsculas, sem acento, só letras/números/espaço."""
    titulo = unicodedata.normalize("NFKD", titulo or "")
    titulo = "".join(c for c in titulo if not unicodedata.combining(c))
    titulo = re.sub(r"[^a-z0-9 ]", " ", titulo.lower())
    return re.sub(r"\s+", " ", titulo).strip()


def item_crossref(obra):
    titulos = obra.get("title") or []
    titulo = limpar_texto(titulos[0]) if titulos else ""
    if not titulo:
        return None
    ano = ""
    for campo in ("published-print", "published-online", "issued", "created"):
        partes = ((obra.get(campo) or {}).get("date-parts") or [[None]])[0]
        if partes and partes[0]:
            ano = str(partes[0])
            break
    doi = obra.get("DOI") or ""
    link = obra.get("URL") or (f"https://doi.org/{doi}" if doi else "")
    return {
        "titulo": titulo,
        "ano": ano,
        "objetivo": limpar_texto(obra.get("abstract") or ""),
        "fonte": "Crossref",
        "link": link,
        "idioma": obra.get("language") or "",
    }


def item_openalex(obra):
    titulo = limpar_texto(obra.get("title") or obra.get("display_name") or "")
    if not titulo:
        return None
    link = obra.get("doi") or obra.get("id") or ""
    return {
        "titulo": titulo,
        "ano": str(obra.get("publication_year") or ""),
        "objetivo": limpar_texto(
            reconstruir_abstract(obra.get("abstract_inverted_index"))
        ),
        "fonte": "OpenAlex",
        "link": link,
        "idioma": obra.get("language") or "",
    }


def consultar_crossref(termo, limite, buscar=buscar_json):
    consulta = urllib.parse.urlencode(
        {"query.bibliographic": termo, "rows": limite}
    )
    dados = buscar(f"https://api.crossref.org/works?{consulta}")
    itens = []
    for obra in (dados.get("message") or {}).get("items") or []:
        item = item_crossref(obra)
        if item:
            itens.append(item)
    return itens


def consultar_openalex(termo, limite, buscar=buscar_json):
    consulta = urllib.parse.urlencode(
        {"search": termo, "per-page": limite, "select": "title,display_name,publication_year,doi,id,language,abstract_inverted_index"}
    )
    dados = buscar(f"https://api.openalex.org/works?{consulta}")
    itens = []
    for obra in dados.get("results") or []:
        item = item_openalex(obra)
        if item:
            itens.append(item)
    return itens


def deduplicar(itens):
    """Mantém a primeira ocorrência de cada título normalizado."""
    vistos = set()
    unicos = []
    for item in itens:
        chave = normalizar_titulo(item["titulo"])
        if chave and chave not in vistos:
            vistos.add(chave)
            unicos.append(item)
    return unicos


FONTES = (("Crossref", consultar_crossref), ("OpenAlex", consultar_openalex))


def coletar(termos, limite, logger, pausa=PAUSA_SEGUNDOS, fontes=FONTES):
    coletados = []
    for termo in termos:
        for nome, consultar in fontes:
            try:
                itens = consultar(termo, limite)
                logger.info("%s | termo %r: %d itens", nome, termo, len(itens))
                coletados.extend(itens)
            except Exception as erro:  # rede/fonte indisponível: registra e segue
                logger.warning("%s | termo %r falhou: %s", nome, termo, erro)
            if pausa:
                time.sleep(pausa)
    return deduplicar(coletados)


def gravar_csv(itens, caminho):
    with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=CAMPOS)
        escritor.writeheader()
        for numero, item in enumerate(itens, start=1):
            linha = {"numero": numero}
            linha.update({campo: item.get(campo, "") for campo in CAMPOS[1:]})
            escritor.writerow(linha)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=CONFIG_PADRAO,
                        help=f"arquivo de configuração do escopo (padrão: {CONFIG_PADRAO})")
    parser.add_argument("--limite", type=int, default=None,
                        help="resultados por termo e fonte (sobrescreve o config)")
    parser.add_argument("--saida", default=None,
                        help="arquivo CSV de saída (sobrescreve o config)")
    parser.add_argument("--termos", nargs="*", default=None,
                        help="termos de busca (sobrescreve o config)")
    parser.add_argument("--fontes", nargs="*", default=None,
                        choices=list(FONTES_CONHECIDAS),
                        help="fontes a consultar (sobrescreve o config)")
    parser.add_argument("--testes", action="store_true",
                        help="roda os testes unitários e sai")
    args = parser.parse_args(argv)

    if args.testes:
        return rodar_testes()

    try:
        config = carregar_config(args.config)
    except (ValueError, json.JSONDecodeError) as erro:
        print(f"Erro de configuração: {erro}", file=sys.stderr)
        return 2
    termos = args.termos or config["termos"]
    limite = args.limite if args.limite is not None else config["limite_por_termo_fonte"]
    saida = args.saida or config["saida"]
    nomes_fontes = args.fontes or config["fontes"]
    fontes = tuple(f for f in FONTES if f[0].lower() in nomes_fontes)

    logger = configurar_log()
    logger.info("Tema: %s", config.get("tema") or "(sem tema no config)")
    logger.info("Início: %d termos, limite %d por termo/fonte, fontes %s",
                len(termos), limite, ", ".join(nomes_fontes))
    itens = coletar(termos, limite, logger, pausa=config["pausa_segundos"],
                    fontes=fontes)
    gravar_csv(itens, saida)
    logger.info("Gerado %s com %d referências únicas", saida, len(itens))
    logger.info("Processamento concluído com SUCESSO")
    return 0


# ---------------------------------------------------------------- testes
def rodar_testes():
    import unittest

    class Testes(unittest.TestCase):
        def test_limpar_texto_remove_marcacao(self):
            self.assertEqual(limpar_texto("<jats:p>API  inventory</jats:p>"),
                             "API inventory")

        def test_reconstruir_abstract(self):
            indice = {"API": [0], "inventory": [1], "methods": [2]}
            self.assertEqual(reconstruir_abstract(indice), "API inventory methods")
            self.assertEqual(reconstruir_abstract(None), "")

        def test_normalizar_titulo(self):
            self.assertEqual(normalizar_titulo("Inventário de APIs!"),
                             "inventario de apis")

        def test_item_crossref(self):
            item = item_crossref({
                "title": ["API Discovery at Scale"],
                "DOI": "10.1000/xyz",
                "abstract": "<jats:p>Objetivo do estudo.</jats:p>",
                "language": "en",
                "issued": {"date-parts": [[2023, 5, 1]]},
            })
            self.assertEqual(item["titulo"], "API Discovery at Scale")
            self.assertEqual(item["ano"], "2023")
            self.assertEqual(item["objetivo"], "Objetivo do estudo.")
            self.assertEqual(item["link"], "https://doi.org/10.1000/xyz")
            self.assertIsNone(item_crossref({"title": []}))

        def test_item_openalex(self):
            item = item_openalex({
                "title": "Shadow APIs",
                "publication_year": 2024,
                "doi": "https://doi.org/10.1000/abc",
                "language": "en",
                "abstract_inverted_index": {"Shadow": [0], "APIs": [1]},
            })
            self.assertEqual(item["ano"], "2024")
            self.assertEqual(item["objetivo"], "Shadow APIs")
            self.assertEqual(item["fonte"], "OpenAlex")

        def test_deduplicar(self):
            itens = [{"titulo": "API Inventory"}, {"titulo": "api inventory!"},
                     {"titulo": "Outro"}]
            self.assertEqual(len(deduplicar(itens)), 2)

        def test_consultar_com_busca_falsa(self):
            def busca_falsa(url):
                if "crossref" in url:
                    return {"message": {"items": [
                        {"title": ["Um"], "issued": {"date-parts": [[2020]]}}]}}
                return {"results": [{"title": "Dois", "publication_year": 2021}]}

            self.assertEqual(len(consultar_crossref("x", 1, busca_falsa)), 1)
            self.assertEqual(len(consultar_openalex("x", 1, busca_falsa)), 1)

        def test_carregar_config_outro_assunto(self):
            import tempfile
            with tempfile.TemporaryDirectory() as pasta:
                caminho = Path(pasta) / "config.json"
                caminho.write_text(json.dumps({
                    "tema": "Dados abertos",
                    "termos": ["open data", "dados abertos"],
                    "fontes": ["crossref"],
                    "saida": "outro.csv",
                }), encoding="utf-8")
                config = carregar_config(caminho)
                self.assertEqual(config["tema"], "Dados abertos")
                self.assertEqual(config["termos"], ["open data", "dados abertos"])
                self.assertEqual(config["fontes"], ["crossref"])
                self.assertEqual(config["saida"], "outro.csv")
                self.assertEqual(config["limite_por_termo_fonte"], 10)  # padrão

        def test_carregar_config_sem_arquivo_usa_padrao(self):
            config = carregar_config("nao-existe-config.json")
            self.assertEqual(config["termos"], TERMOS)
            self.assertEqual(config["fontes"], list(FONTES_CONHECIDAS))

        def test_carregar_config_invalida(self):
            import tempfile
            with tempfile.TemporaryDirectory() as pasta:
                caminho = Path(pasta) / "config.json"
                caminho.write_text('{"termos": [], "fontes": ["crossref"]}',
                                   encoding="utf-8")
                with self.assertRaises(ValueError):
                    carregar_config(caminho)
                caminho.write_text('{"termos": ["x"], "fontes": ["google"]}',
                                   encoding="utf-8")
                with self.assertRaises(ValueError):
                    carregar_config(caminho)

        def test_gravar_csv(self):
            import tempfile
            with tempfile.TemporaryDirectory() as pasta:
                caminho = Path(pasta) / "referencias.csv"
                gravar_csv([{"titulo": "T", "ano": "2024", "objetivo": "O",
                             "fonte": "Crossref", "link": "https://exemplo",
                             "idioma": "en"}], caminho)
                linhas = caminho.read_text(encoding="utf-8").strip().splitlines()
                self.assertEqual(linhas[0], ",".join(CAMPOS))
                self.assertTrue(linhas[1].startswith("1,T,2024"))

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Testes)
    resultado = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if resultado.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())

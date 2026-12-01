#!/usr/bin/env python3
"""Referência de mercado para o SALÁRIO-BASE: média salarial do estado no site salario.com.br (dados do Novo CAGED,
salário-base em carteira, últimos 12 meses). Não é parâmetro normativo.

Decisão do especialista (01/12/2026): o parâmetro principal do salário é o piso da convenção coletiva (CCT) da categoria e da
base territorial. Esta referência serve só quando a administração adota salário-base MAIOR que o piso da CCT: compara-se então
salário-base (planilha) × salário-base médio de mercado (site), ajustado à jornada, para ver se o valor maior é compatível.
Nunca se compara o custo total da planilha (Módulos 1 a 4 ou preço do posto) com salário + encargos do site.

Entrada: JSON de postos (saída de extrair-postos.py): {"uf": "RJ", "postos": [{"funcao", "cbo", "uf", "salario_base",
"jornada_semanal", "custo_total_mensal", "quantidade"}]}
Saída: mesmo JSON com "referencia" em cada posto e a situação da comparação.

Uso: python3 scripts/agente/salarios.py postos.json saida.json [--uf RJ]
"""
import difflib, html as htmllib, json, re, sys, time, unicodedata, urllib.request

BASE = "https://www.salario.com.br"
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0 Safari/537.36",
     "Accept": "text/html,application/xhtml+xml", "Accept-Language": "pt-BR,pt;q=0.9"}
UFS = set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())
TOLERANCIA = 0.05  # até 5% acima da média: ponto de atenção; acima disso: acima da referência


def baixar(url):
    for t in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=40) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return ""
            time.sleep(3 * (t + 1))
        except Exception:
            time.sleep(3 * (t + 1))
    return ""


def norm(s):
    s = unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def texto(h):
    h = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", h)
    return re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", h)))


def valor(s):
    return float(s.replace(".", "").replace(",", "."))


def paginas_do_cbo(cbo):
    """Links /profissao/<slug>-cbo-<cbo>/ listados na página de cargos do CBO."""
    h = baixar(f"{BASE}/ocupacao/cargos/cbo-{cbo}-cargos/")
    links = re.findall(r'href="(?:https://www\.salario\.com\.br)?(/profissao/([a-z0-9-]+)-cbo-(\d{6})/)"[^>]*>\s*([^<]{2,120})<', h)
    por_url = {}
    for url, slug, c, nome in links:
        if c != cbo:
            continue
        nome = htmllib.unescape(nome).strip()
        atual = por_url.setdefault(url, {"url": url, "slug": slug, "nome": slug.replace("-", " ").capitalize()})
        if nome and not re.search(r"(?i)pesquisa|salari|ver |saiba", nome):
            atual["nome"] = nome
    return list(por_url.values())


def escolher(cands, funcao):
    if not cands:
        return None
    alvo = norm(funcao)
    def nota(c):
        nome = norm(c["nome"]); slug = norm(c["slug"].replace("-", " "))
        palavras = set(alvo.split())
        comum = len(palavras & set((nome + " " + slug).split())) / max(1, len(palavras))
        return comum + max(difflib.SequenceMatcher(None, alvo, nome).ratio(), difflib.SequenceMatcher(None, alvo, slug).ratio())
    return max(cands, key=nota)


def media_estado(url_prof, uf):
    t = texto(baixar(f"{BASE}{url_prof}{uf.lower()}/"))
    m = re.search(r"ganha em média R\$\s*([\d\.]+,\d{2})\s*por mês(?:,\s*para uma jornada de\s*(\d+)\s*horas semanais)?", t)
    if not m:
        return None
    ref = {"media": valor(m.group(1)), "jornada": int(m.group(2)) if m.group(2) else None,
           "url": f"{BASE}{url_prof}{uf.lower()}/"}
    m2 = re.search(r"[Cc]usto (?:total )?(?:para|da|à) (?:a )?empresa\D{0,80}?R\$\s*([\d\.]+(?:,\d{2})?)", t)
    if m2:
        ref["custo_empresa"] = valor(m2.group(1))
    m3 = re.search(r"[Aa]tualizado em (\d{1,2} de [a-zç]+ de \d{4})", t)
    if m3:
        ref["atualizado"] = m3.group(1)
    m4 = re.search(r"média nacional de R\$\s*([\d\.]+(?:,\d{2})?)", t)
    if m4:
        ref["media_nacional"] = valor(m4.group(1))
    return ref


def comparar(p, ref):
    """Salário-base da planilha × salário-base médio do estado (salario.com.br), ajustado à jornada da planilha.
    Mesma base dos dois lados (salário em carteira, sem adicionais, encargos ou benefícios)."""
    base = p.get("salario_base")
    if not base or not ref or not ref.get("media"):
        return None, None
    ref_sal = ref["media"]
    if ref.get("jornada") and p.get("jornada_semanal"):
        ref_sal = ref_sal * float(p["jornada_semanal"]) / ref["jornada"]
    desvio = float(base) / ref_sal - 1
    sit = "acima" if desvio > TOLERANCIA else ("atencao" if desvio > 0 else "compativel")
    return sit, {"salario_referencia_ajustado": round(ref_sal, 2), "desvio": round(desvio, 4)}


ARQUIVO = ("não analisado: {o_que} no arquivo fornecido, em razão da qualidade da digitalização; a análise não foi realizada para "
           "não presumir valores. Cabe a quem forneceu o arquivo apresentar versão legível")


def main():
    dados = json.load(open(sys.argv[1], encoding="utf-8"))
    # UF do órgão contratante (PNCP ou extração dos itens), quando conhecida: prevalece sobre a sigla lida na planilha
    uf_orgao = sys.argv[sys.argv.index("--uf") + 1].upper() if "--uf" in sys.argv else ""
    if uf_orgao in UFS:
        dados["uf"] = uf_orgao
    else:
        uf_orgao = ""
    cache = {}
    for p in dados.get("postos", []):
        cbo = re.sub(r"\D", "", str(p.get("cbo") or ""))[:6]
        uf = (uf_orgao or p.get("uf") or dados.get("uf") or "").upper()
        p["referencia"], p["situacao"] = None, "sem_referencia"
        if p.get("legivel") is False or len(cbo) != 6:
            p["situacao"] = "nao_analisado_arquivo"
            p["motivo"] = ARQUIVO.format(o_que="o CBO ou os valores do posto não puderam ser lidos com segurança")
            continue
        if uf not in UFS:
            p["motivo"] = "UF da prestação não identificada"
            continue
        if not p.get("salario_base"):
            p["situacao"] = "nao_analisado_arquivo"
            p["motivo"] = ARQUIVO.format(o_que="o salário-base do posto não pôde ser lido com segurança")
            continue
        if cbo not in cache:
            cache[cbo] = paginas_do_cbo(cbo)
        prof = escolher(cache[cbo], p.get("funcao", ""))
        if not prof:
            p["motivo"] = (f"o CBO {cbo}, tal como lido no arquivo, não foi localizado na base do site; não é possível confirmar se há erro "
                           "de leitura do arquivo digitalizado ou ausência de pesquisa para a ocupação. Posto não analisado; cabe a quem "
                           "forneceu o arquivo confirmar o CBO em versão legível")
            continue
        ref = media_estado(prof["url"], uf)
        if not ref or not ref.get("media"):
            p["motivo"] = "o site não informa a média salarial da ocupação no estado"
            continue
        ref["ocupacao_site"] = prof["nome"]
        p["referencia"] = ref
        sit, comp = comparar(p, ref)
        if sit:
            p["situacao"] = sit
            p.update(comp)
        time.sleep(1)
    dados["fonte"] = {"nome": "Salario.com.br — pesquisa salarial (dados do Novo CAGED/MTE, últimos 12 meses): salário-base médio do estado",
                      "uso": "só para avaliar salário-base adotado acima do piso da convenção coletiva",
                      "url": BASE, "tolerancia": TOLERANCIA}
    json.dump(dados, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for p in dados.get("postos", []):
        print(f"posto {p.get('funcao','')[:40]} · CBO {p.get('cbo')} · {p['situacao']} · {p.get('desvio')}")


if __name__ == "__main__":
    main()

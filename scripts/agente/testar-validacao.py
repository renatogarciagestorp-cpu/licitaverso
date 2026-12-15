#!/usr/bin/env python3
"""Testes do Parecerista sem chamar a API: trecho literal (cortado, sem a expressão decisiva), gravidade coerente com a regra 14,
documento ausente como não verificável e anexos embutidos no edital (TR → itens tr-* e cx-*).
Uso: python3 scripts/agente/testar-validacao.py [texto_do_edital.txt]"""
import importlib.util, os, pathlib, sys

os.environ["AGENTE_SEM_VARREDURA"] = "1"
RAIZ = pathlib.Path(__file__).resolve().parents[2]
_sp = importlib.util.spec_from_file_location("analisar", RAIZ / "scripts" / "agente" / "analisar.py")
an = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(an)

DOC = ("8.19. Os documentos de habilitação deverão ter data de emissão até a data da sessão pública, sendo vedada a juntada posterior. "
       "8.20. O licitante deverá apresentar garrafões fabricados em resina transparente (PET ou PP), com tampa e lacre de segurança. "
       "12.10. Será inabilitado o licitante, conforme art. 64 da lei, cujo cadastro no SICAF estiver indisponível na data da sessão.")
N, C = an._n(DOC), an._n_caixa(DOC)
falhas = 0

def confere(nome, cond, info=""):
    global falhas
    print(("ok   " if cond else "FALHA") + " " + nome + (f" -> {info}" if info and not cond else ""))
    falhas += 0 if cond else 1

# 1. trecho inteiro: fica como está
t, av = an.ajustar_trecho("Os documentos de habilitação deverão ter data de emissão até a data da sessão pública, sendo vedada a juntada posterior.", N, C)
confere("trecho completo mantido", av is None and t.startswith("Os documentos"), (t, av))
# 2. cortado no meio da frase (termina em conector) → completado até o ponto final
t, av = an.ajustar_trecho("Os documentos de habilitação deverão ter data de emissão até a data da", N, C)
confere("fim cortado é completado", t and t.endswith("juntada posterior.") and av and "completado" in av, (t, av))
# 3. cortado no meio da palavra, no início → estendido até o início do período
t, av = an.ajustar_trecho("cumentos de habilitação deverão ter data de emissão até a data da sessão pública", N, C)
confere("início cortado é completado", t and t.startswith("Os documentos") and av, (t, av))
# 4. começo no meio da frase (minúscula após vírgula) → início do período
t, av = an.ajustar_trecho("sendo vedada a juntada posterior.", N, C)
confere("começo no meio da frase é completado", t and t.startswith("Os documentos") and t.endswith("posterior."), (t, av))
# 5. sem a expressão decisiva citada na constatação → período que a contém
t, av = an.ajustar_trecho("O licitante deverá apresentar garrafões fabricados em resina", N, C, an._aspas('A exigência de material "transparente (PET ou PP)" exclui o policarbonato.'))
confere("expressão decisiva ausente → período com a expressão", t and "(PET ou PP)" in t and av and "decisiva" in av, (t, av))
# 6. trecho inexistente → removido
t, av = an.ajustar_trecho("Os documentos serão entregues em via original autenticada em cartório.", N, C)
confere("trecho inexistente removido", t is None and "não localizado" in av, (t, av))
# 7. ponto de abreviação ("art. 64") não é fim de frase
t, av = an.ajustar_trecho("Será inabilitado o licitante, conforme", N, C)
confere("abreviação 'art.' não encerra o período", t and t.endswith("na data da sessão."), (t, av))

# gravidade coerente com a regra 14
confere("fora do rol na habilitação → alta", an.gravidade_coerente({"constatacao": "Exige certidão de IPTU, fora do rol do art. 68.", "gravidade": "baixa"}, "media") == "alta")
confere("sem restrição mantém a gravidade", an.gravidade_coerente({"constatacao": "Não há restrição à competição; ajuste redacional.", "gravidade": "baixa"}, "media") == "baixa")
# exigência baseada em regulamento local citado no documento: mantém a gravidade e acrescenta a ressalva
loc = {"titulo": "Vedação por vínculo funcional anterior", "constatacao": "O item 8.10 veda a participação de ex-servidores, restringindo a competição.",
       "trecho": "8.10. É vedada a participação de ex-servidores, conforme o art. 2º do Decreto Municipal nº 921/2022.", "porque": "Não há base na lei geral.", "gravidade": "media"}
confere("regulamento local identificado", an.regulamento_local(loc) is not None)
confere("regulamento local: gravidade mantida", an.gravidade_coerente(loc, "media") == "media")
DOC_LOC = DOC + " 8.10. É vedada a participação de ex-servidores, conforme o art. 2º do Decreto Municipal nº 921/2022."
saida, avisos = an.validar_outros([dict(loc)], DOC_LOC)
confere("regulamento local: nota acrescentada e aviso", saida[0]["gravidade"] == "media" and "regulamento local" in saida[0]["porque"]
        and any("regulamento local" in a for a in avisos), (saida, avisos))
sem_loc = {k: v for k, v in loc.items() if k != "trecho"}
confere("sem regulamento local: elevada para alta", an.gravidade_coerente(sem_loc, "media") == "alta")
confere("decreto federal não conta como local", an.regulamento_local({"constatacao": "conforme o Decreto Federal nº 10.024/2019"}) is None)
r, av = an.validar({"resultados": [dict(loc, item="ed-19", resultado="parcial")]}, [{"id": "ed-19", "gravidade": "alta", "temas": []}], DOC_LOC)
confere("validar: item com regulamento local mantém gravidade", r[0]["gravidade"] == "media" and any("mantida" in a for a in av), (r, av))
# documento ausente (regra 24)
confere("documento não enviado → não verificável", an.documento_ausente({"titulo": "Pesquisa de preços", "constatacao": "A pesquisa não foi enviada para análise."}))
confere("anexo não divulgado continua apontamento", not an.documento_ausente({"titulo": "Anexo não divulgado", "constatacao": "O edital não divulga a planilha."}))
saida, avisos = an.validar_outros([{"titulo": "ETP", "constatacao": "O ETP não foi enviado para análise.", "gravidade": "media"}], DOC)
confere("validar_outros marca não verificável", saida[0].get("nao_verificavel") and saida[0]["gravidade"] == "baixa", saida)

# anexos embutidos no edital
roteiro = an.carregar_roteiro("lei-14133")
base = [i["id"] for i in an.montar_itens(roteiro, "edital", "lei-14133", [])[0]]
confere("edital sem texto: sem tr-*", not any(x.startswith("tr-") for x in base))
confere("novo item de habilitação ed-19 no edital", "ed-19" in base)
confere("itens ed-20 e ed-21 no edital", "ed-20" in base and "ed-21" in base)
arq = sys.argv[1] if len(sys.argv) > 1 else None
if arq:
    txt = pathlib.Path(arq).read_text(encoding="utf-8", errors="replace")
    ids = [i["id"] for i in an.montar_itens(roteiro, "edital", "lei-14133", [], texto=txt)[0]]
    print(f"     {arq}: anexos embutidos {an.anexos_embutidos(txt)}; {len(base)} itens sem anexos → {len(ids)} itens")
    confere("TR anexado → itens tr-*", sum(x.startswith("tr-") for x in ids) >= 10)
    confere("TR anexado → itens cx-01 a cx-04", all(f"cx-0{k}" in ids for k in range(1, 5)))
    confere("sem duplicidade", len(ids) == len(set(ids)))
    confere("itens novos (tr-14, tr-15, ed-20, ed-21, cx-07)", all(x in ids for x in ("tr-14", "tr-15", "ed-20", "ed-21", "cx-07")))
    achadas = {t["id"] for t in an.rodar_trilhas(txt)}
    print(f"     trilhas: {sorted(achadas)}")
mencao = "EDITAL\nO objeto está descrito no Termo de Referência.\ntermo de referência.\n"
confere("simples menção ao TR não conta", an.anexos_embutidos(mencao) == {})
print("falhas:", falhas)
sys.exit(1 if falhas else 0)

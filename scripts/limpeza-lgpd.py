#!/usr/bin/env python3
"""LGPD e armazenamento — retenção mínima:
- documentos enviados ao Parecerista: apagados 30 dias depois que a análise termina (concluída, com erro ou cancelada),
  com o detalhe técnico de falha (erro_tecnico); arquivos enviados sem análise vinculada (órfãos), 30 dias depois do envio;
- pareceres e minutas gerados pelos agentes (PDF e Word): apagados 7 dias depois de prontos. O assinante baixa ou salva
  no Google Drive dele na caixa "Documento pronto"; o resumo em texto continua na conta. Não imprime dados pessoais."""
import datetime, json, os, re, sys, urllib.parse, urllib.request

REF = os.environ.get("PROJECT_REF", "umnhhztdqersjfrzqcea")
SUPA = f"https://{REF}.supabase.co"
DIAS = int(os.environ.get("RETENCAO_DIAS", "30"))
PARECER_DIAS = int(os.environ.get("PARECER_DIAS", "7"))


def http(metodo, url, dados=None, cab=None):
    req = urllib.request.Request(url, method=metodo, data=json.dumps(dados).encode() if dados is not None else None, headers=cab or {})
    with urllib.request.urlopen(req, timeout=120) as r:
        corpo = r.read()
        return json.loads(corpo) if corpo else None


def chave():
    direta = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    if direta:
        print(f"::add-mask::{direta}")
        return direta
    lista = http("GET", f"https://api.supabase.com/v1/projects/{REF}/api-keys?reveal=true",
                 cab={"Authorization": "Bearer " + os.environ["SUPABASE_ACCESS_TOKEN"]})
    for k in lista:
        if k.get("name") in ("service_role",) or k.get("type") == "secret":
            v = k.get("api_key") or ""
            if v:
                print(f"::add-mask::{v}")
                return v
    sys.exit("chave de serviço não encontrada")


def main():
    k = chave()
    cab = {"apikey": k, "Authorization": "Bearer " + k, "Content-Type": "application/json"}
    limite = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=DIAS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    filtro = ("analises?select=id,arquivo,documentos,anexos,concluido_em,criado_em&documentos_excluidos_em=is.null"
              "&status=in.(concluida,erro,cancelada)&or=(concluido_em.lt." + limite + ",and(concluido_em.is.null,criado_em.lt." + limite + "))&limit=500")
    lista = http("GET", f"{SUPA}/rest/v1/{filtro}", cab=cab) or []
    apagadas = 0
    for a in lista:
        caminhos = [a["arquivo"]] if a.get("arquivo") else []
        for campo in ("documentos", "anexos"):
            caminhos += [d["arquivo"] for d in (a.get(campo) or []) if isinstance(d, dict) and d.get("arquivo")]
        caminhos = [c for c in caminhos if "/pareceres/" not in c]
        if caminhos:
            http("DELETE", f"{SUPA}/storage/v1/object/analises", {"prefixes": caminhos}, cab)
        # erro_tecnico: detalhe de falha que pode ter guardado trecho do documento; sai junto com os documentos
        http("PATCH", f"{SUPA}/rest/v1/analises?id=eq.{a['id']}",
             {"documentos_excluidos_em": datetime.datetime.now(datetime.timezone.utc).isoformat(), "erro_tecnico": None},
             {**cab, "Prefer": "return=minimal"})
        apagadas += 1
    print(f"::notice::LGPD: documentos apagados de {apagadas} análise(s) encerrada(s) há mais de {DIAS} dias")
    apagar_orfaos(cab)
    apagar_pareceres(cab)
    avisar_pedidos(cab)


def listar(cab, prefixo):
    """Objetos e pastas do armazenamento "analises" sob o prefixo (todas as páginas)."""
    itens, offset = [], 0
    while True:
        pagina = http("POST", f"{SUPA}/storage/v1/object/list/analises",
                      {"prefix": prefixo, "limit": 1000, "offset": offset, "sortBy": {"column": "name", "order": "asc"}}, cab) or []
        itens += pagina
        if len(pagina) < 1000:
            return itens
        offset += 1000


def apagar_orfaos(cab):
    """Arquivos enviados ao Parecerista (pasta <usuário>/analises-docs/) que nenhuma análise referencia — por exemplo, envio recusado
    no checkout ou interrompido — com mais de DIAS dias: apagados."""
    limite = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=DIAS)
    total = 0
    for pasta in listar(cab, ""):
        uid = pasta.get("name") or ""
        if pasta.get("id") is not None or not re.fullmatch(r"[0-9a-f-]{36}", uid):  # só pastas de usuário
            continue
        arquivos = [x for x in listar(cab, f"{uid}/analises-docs/") if x.get("id")]
        velhos = []
        for x in arquivos:
            criado = x.get("created_at") or x.get("updated_at") or ""
            try:
                quando = datetime.datetime.fromisoformat(criado.replace("Z", "+00:00"))
            except ValueError:
                continue
            if quando < limite:
                velhos.append(f"{uid}/analises-docs/{x['name']}")
        if not velhos:
            continue
        usados = set()
        for a in http("GET", f"{SUPA}/rest/v1/analises?select=arquivo,documentos,anexos&usuario_id=eq.{uid}", cab=cab) or []:
            if a.get("arquivo"):
                usados.add(a["arquivo"])
            for campo in ("documentos", "anexos"):
                usados |= {d["arquivo"] for d in (a.get(campo) or []) if isinstance(d, dict) and d.get("arquivo")}
        orfaos = [c for c in velhos if c not in usados]
        for k in range(0, len(orfaos), 100):
            http("DELETE", f"{SUPA}/storage/v1/object/analises", {"prefixes": orfaos[k:k + 100]}, cab)
        total += len(orfaos)
    print(f"::notice::LGPD: {total} arquivo(s) enviado(s) ao Parecerista sem análise vinculada, com mais de {DIAS} dias, apagado(s)")


# a regra começou em 12/11/2026: os pareceres que já estavam prontos ganham os mesmos 7 dias, contados dessa data
PARECER_INICIO = datetime.datetime(2026, 11, 19, tzinfo=datetime.timezone.utc)


def apagar_pareceres(cab):
    if datetime.datetime.now(datetime.timezone.utc) < PARECER_INICIO:
        print("::notice::Armazenamento: limpeza dos pareceres começa em 19/11/2026")
        return
    limite = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=PARECER_DIAS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    filtro = ("analises?select=id,parecer_pdf,parecer_docx&status=eq.concluida&concluido_em=lt." + limite +
              "&or=(parecer_pdf.not.is.null,parecer_docx.not.is.null)&limit=500")
    lista = http("GET", f"{SUPA}/rest/v1/{filtro}", cab=cab) or []
    for a in lista:
        caminhos = [c for c in (a.get("parecer_pdf"), a.get("parecer_docx")) if c]
        if caminhos:
            http("DELETE", f"{SUPA}/storage/v1/object/analises", {"prefixes": caminhos}, cab)
        http("PATCH", f"{SUPA}/rest/v1/analises?id=eq.{a['id']}", {"parecer_pdf": None, "parecer_docx": None}, {**cab, "Prefer": "return=minimal"})
    print(f"::notice::Armazenamento: pareceres e minutas apagados de {len(lista)} análise(s) prontas há mais de {PARECER_DIAS} dias")


def avisar_pedidos(cab):
    """Pedidos de titulares em aberto (exclusão, acesso, portabilidade): avisa o administrador por e-mail, para cumprir o prazo de 15 dias."""
    abertos = http("GET", f"{SUPA}/rest/v1/solicitacoes_lgpd?select=tipo,criado_em&status=eq.aberta&tipo=eq.exclusao&order=criado_em", cab=cab) or []
    print(f"::notice::LGPD: {len(abertos)} pedido(s) de exclusão em aberto")
    chave_brevo, remetente = os.environ.get("BREVO_API_KEY", ""), os.environ.get("EMAIL_REMETENTE", "")
    if not abertos or not chave_brevo or not remetente:
        return
    admins = http("GET", f"{SUPA}/rest/v1/perfis?select=email&admin=eq.true", cab=cab) or []
    destinos = [{"email": a["email"]} for a in admins if a.get("email")]
    if not destinos:
        return
    hoje = datetime.datetime.now(datetime.timezone.utc)
    linhas = []
    for p in abertos:
        d = datetime.datetime.fromisoformat(p["criado_em"].replace("Z", "+00:00"))
        prazo = d + datetime.timedelta(days=15)
        linhas.append(f"<li>Pedido de exclusão de {d:%d/%m/%Y} — prazo até {prazo:%d/%m/%Y} ({max(0, (prazo - hoje).days)} dia(s))</li>")
    corpo = {"sender": {"email": remetente, "name": "Licitacon"}, "to": destinos,
             "subject": f"LGPD: {len(abertos)} pedido(s) de exclusão de conta em aberto",
             "htmlContent": "<p>Há pedidos de exclusão de conta aguardando atendimento (prazo de 15 dias da LGPD):</p><ul>" + "".join(linhas)
                            + "</ul><p>Atenda pelo painel administrativo do Licitacon e marque o pedido como concluído.</p>"}
    try:
        http("POST", "https://api.brevo.com/v3/smtp/email", corpo, {"api-key": chave_brevo, "Content-Type": "application/json", "accept": "application/json"})
        print("::notice::LGPD: aviso enviado ao administrador")
    except Exception as e:
        print(f"::warning::LGPD: aviso por e-mail não enviado ({type(e).__name__})")


if __name__ == "__main__":
    main()

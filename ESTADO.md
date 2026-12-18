# Licitacon — estado atual do projeto

> Documento vivo. **Leia no início de cada conversa nova** (junto com `CLAUDE.md`) e **atualize no fim** de toda conversa
> que mudar algo: seção "Últimas mudanças", "Pendências" e o que mais tiver mudado. Última atualização: **15/12/2026**.

## 1. Como começar uma conversa nova
- Anexe só o repositório **renatogarciagestorp-cpu/licitaverso** (ele já traz `CLAUDE.md`, este arquivo e todo o código).
- Ramo de trabalho: o que a sessão indicar (até agora `claude/zealous-meitner-fez4hb`). Publicar no `main` só com "Publique".
- Peça: "Leia ESTADO.md e continue a partir das pendências" — não é preciso reler conversas antigas.
- A pasta `modelos-elaborador/` (PDFs dos modelos da AGU usados para montar os modelos) **não vai ao GitHub**; os modelos
  já estão convertidos em `agente/modelos/*.docx` e `scripts/agente/modelo_*.py`. Só reenvie os PDFs se for refazer um modelo.

## 2. Produto (o que está no ar)
- **Site**: `src/site.html` → `index.html` (`scripts/empacotar-site.py`), GitHub Pages. Biblioteca em `biblioteca.html`;
  painel em `painel.html`; Gestão Contratual (planilhas e painéis, Excel/PDF, reforma tributária EC 132/LC 214 já considerada).
- **Planos**: Pro com 8 ações/mês (elaborações + análises); equipes 6 por acesso, somadas. Teste de 7 dias com franquia do Pro.
  Preços e limites em `supabase/functions/_shared/precos.ts`; validação no `mp-checkout`.
- **O Parecerista** (`scripts/agente/analisar.py`, fila `fila.py`): até 5 documentos e 300 páginas somadas por análise (decisão do especialista em 01/12: mais documentos = nova análise, que consome outra ação do mês) (planilhas incluídas),
  tipos repetidos permitidos. Pareceres e minutas apagados 7 dias após a conclusão (`limpeza-lgpd.yml`; resumo fica).
- **O Elaborador** (`scripts/agente/elaborar.py`): TR, ETP, Projeto Básico, matriz de riscos, edital, plano de trabalho,
  justificativas. Documentos de apoio (ETP, matriz, planilhas, orçamento, "outros", vários arquivos) somam até 300 páginas
  por ação e são lidos inteiros. Cadeia ETP → TR/PB → Edital: o assinante escolhe quais documentos usar.
  - Modelos: compras `modelo_tr.py`; serviços/locação/DEMO/obras e Projeto Básico pelo modelo AGU `modelo_tr_servicos_agu.py`
    (perfis comum, loc, demo, eng); estatais `modelo_tr_geral.py`; ETP `modelo_etp.py`; chamamento `modelo_chamamento.py`.
  - Os modelos são padrão; o conteúdo se ajusta aos documentos do processo e divergências viram pendências, perguntadas ao
    assinante antes do download.

## 3. Acervo de jurisprudência (Biblioteca)
- Base: artifact https://claude.ai/artifact/Lxz5Pk53S7V4hdAtKBw4wW (coleções `decisoes` e `meta`). Site: `acervo-completo.json`
  (**2.376 itens** em 23/11/2026). Novos itens: `acervo-novos/*.json` → workflow `acervo-mesclar` → `acervo-completo.json`.
  Reconciliação nos dias úteis às 9h03 (tarefa "Atualizar site") publica o que estiver na base.
- Foco: licitações e contratos (adm. direta e indireta) + **tudo da Lei 13.019** (tema "Parcerias com OSC (Lei 13.019)").
  Fora: pessoal, concursos, contas de governo, LRF, orçamento, tributos, teses só processuais.
- Leitura de sites: leitor de fontes do GitHub (`acervo-fontes.yml` + `scripts/agente/ler-fontes.py`, ramo `coleta-fontes`,
  pastas `lidas/`). Detalhes em `coletas/acesso-aos-sites.md`.
- **Leitura antecipada** (`acervo-pre-leitura.yml` + `scripts/agente/pre-leitura.py`): **domingo ao meio-dia** (Brasília),
  véspera das coletas, porque o agendamento do GitHub atrasa horas; deixa em `lidas/rj-<data da segunda>*` e
  `lidas/nacional-<data da segunda>*` as fontes das coletas do RJ. Pode ser rodada à mão (workflow_dispatch) numa segunda. TCU pela API pública da Jurisprudência
  Selecionada. **TCE-RJ e TJ-RJ bloqueiam o GitHub** → lidos pelo Firecrawl (segredo `FIRECRAWL_API_KEY` no GitHub;
  plano gratuito de 500 créditos/mês, renova dia 9). TJ-RJ: confere a data de atualização (1 crédito) e só baixa a lista
  inteira (~27 créditos) quando muda; marca em `lidas/tjrj-inconstitucionalidades-atualizacao.txt`.

### Tarefas agendadas (claude.ai)
| Tarefa | ID | Quando |
|---|---|---|
| Coleta Nacional e RJ (TCU, STF, STJ, CGU, PGE-RJ, TJ-RJ, normas) | trig_01FJxXEtj3iCS3TkSopibJCJ | seg 8h07 |
| Coleta TCE-RJ e TCM-RJ | trig_0153MHPJ7N8wuTUwwWE4DLSt | seg 8h37 |
| Coleta Norte | trig_01Gaa86Vot99tJSVSjuU5rUe | semanal |
| Coleta Nordeste I | trig_0184fzPN6iUGcUq4qk4Z6C2i | semanal |
| Coleta Nordeste II | trig_01JFeHV3MFtcJAhYh7bd3XCL | semanal |
| Coleta Sudeste | trig_01Uytz1uLqtHor4c8HEZC8tT | semanal |
| Coleta Sul e Centro-Oeste | trig_01JDWVhzkgzayDYgQ2yoKyMy | sex 7h37 |
| Atualizar site (reconciliação) | trig_014M6zqCFtnWP2ggrL2DBEnL | dias úteis 9h03 |
| Resumo semanal | trig_01DoLvqv74fESijknkGD5mY9 | semanal |
| Conferir alíquotas CBS/IBS e (em janeiro) valores da Lei 14.133 e limite ME/EPP | trig_01Te2foaGTD3yzx98P9Ysrfp | dia 6 de cada mês, 10h23 (só relata) |
| Lembrete: trocar a chave SUPABASE_ACCESS_TOKEN (vence 30/11/2027) | trig_01URV3wDTGKtDWxakHP9LKLe | 01/11/2027, 9h37 (uma vez) |

- As coletas do RJ não têm conector de envio ao GitHub (só leem o repositório); as regionais têm o conector Claude Code Remote.
- `create_trigger` não consegue definir conectores nesta organização; `update_trigger` preserva conectores, modelo e permissões.
- Ambiente de nuvem `licitaverso`: rede limitada; tribunais não estão liberados (por isso o leitor do GitHub).

## 4. Últimas mudanças (mais recentes primeiro)
- 18/12: manual do TCU em contratação de estatal (13.303) ou parceria (13.019) entra só como boa prática (alcance `boa-pratica-14133` no prompt e no relatório); irregularidade se fundamenta na lei do regime. No ramo; falta publicar.
- 17/12: Manual do TCU "Licitações & Contratos" 5ª ed., versão 4.0 (dez. 2026, 1.046 p.) substitui a versão anterior na base do Parecerista (`agente/referencias/manuais/tcu-licitacoes-contratos.txt`; trechos com página impressa e seção numerada) e foi cadastrado na Biblioteca (base do Acervo, id `tcu-manual-licitacoes-contratos-5ed`, tipo Parecer/orientação; também em `acervo-novos/`). Fonte marcada como prioritária: até 14 trechos do manual por análise e regra 16 manda citar a orientação do TCU em todo achado com trecho pertinente. Reteste Maricá: 11 trechos do manual citados, 7 de 26 achados com o manual (antes 1), 21 com redação pronta, 11 com precedente; US$ 1,47 (antes 1,24). No ramo; falta publicar.
- 15/12 (padrão de auditoria + teste com gabarito do TCU): achados classificados em irregularidade (correção necessária) × impropriedade (recomendação); alta é sempre irregularidade; achado crítico exige dispositivo, providência e redação pronta; 8 precedentes candidatos por item, também nos outros apontamentos; busca no TCU pelo Firecrawl quando bloqueado (até 3 por análise; segredo passado aos workflows agente-analisar e agente-fila); relatório com selo e irregularidades primeiro. Roteiro: conta do % dos atestados (ed-06/tr-08), item tr-16 (postos e supervisão em mão de obra exclusiva), trilha t-atestado-qtd. Workflow de teste abre zip/rar aninhados e converte Word. Gabarito: INCA PE 91.172/2026 (Ac. TCU 4636/2026-1ªC): achou normas revogadas/de outro ente e divergência de valor ETP×TR; não acha links quebrados (exige acessar os sites). INSS PE 90011/2025, TR (Ac. TCU 4015/2026-2ªC): 1ª rodada errou o atestado e não viu supervisores; após ajuste achou os dois (atestado 51–66%, 23 supervisores); pesquisa de preços não enviada = não verificável. Custos: INCA US$ 1,38; INSS TR US$ 1,05. No ramo; falta publicar. Pendente: equivalentes na 13.303; produção (fila.py) só abre zip de 1 nível.
- 15/12 (reteste 2, após a calibração 2): edital de Maricá, 51 itens, US$ 1,24, 458 s. Dos 13 falsos negativos da avaliação, aponta 12 (falta só o e-mail gmail como canal oficial, risco baixo). Vínculo funcional (Decreto 921/2022) voltou a média, com nota para o especialista. Pesquisa de preços não é mais tratada como falha; sem códigos internos. No ramo; falta publicar.
- 15/12 (calibração 2): roteiro 14.133 cobre os 7 falsos negativos restantes de Maricá — ed-19 (data dos documentos até a sessão), ed-13 (redação da lei antiga, art. 156 §§ 4º/5º, art. 14 III), novos tr-14 (material/tecnologia restritos), tr-15 (vasilhames retornáveis/comodato), ed-20 (nota de empenho × contrato, art. 95), ed-21 (publicação às custas do contratado, art. 94), cx-07 (amostra/prazos/garantia/multas/adesão entre edital, TR, ata e minuta); equivalentes na 13.303 (e-tr-15, e-ed-32, e-ed-33, e-cx-05); 4 trilhas novas; regra 14 não eleva para alta exigência baseada em regulamento local (mantém e anota para o especialista). Edital de Maricá: 51 itens (antes 46), bloco do roteiro +16%. No ramo; falta publicar.
- 15/12: Parecerista ajustado pela avaliação de Maricá (TR anexado ao edital ativa itens tr-*/cx-*; ed-19 habilitação; ed-13 sanções; documento ausente = não verificável; trechos e gravidade validados; sem ids internos). Reteste real no mesmo edital: 46 itens (antes 28), US$ 1,18 (antes 0,94); dos 13 falsos negativos, passou a apontar 6 (SICAF indisponível, inciso V do art. 155, multas cumulativas, consórcio ME/EPP, distribuidores, gmail); pesquisa de preços virou "não verificável". Ainda faltam: data dos documentos até a sessão (8.19), PET/PP x policarbonato, nota de empenho, "suspensas do direito de licitar", extrato às custas da contratada, amostra ata x TR, comodato dos vasilhames. Regressão: vínculo funcional (Decreto de Maricá 921/2022) subiu para alta pela regra 14. No ramo; falta publicar.
- 15/12: **Parecerista ajustado pela avaliação do parecer de Maricá (PE 55/2026)**: edital com TR/Projeto Básico (ou ETP/matriz) anexado ao próprio texto passa a receber os itens tr-* e de coerência cx-* (`anexos_embutidos`; no edital de Maricá, 28 → 46 itens); novo item ed-19 (habilitação nos arts. 62–70, sem formalismo: SICAF indisponível, diligência do art. 64, I, documentos fora do rol, autenticação/firma) e ampliação de ed-13 (incisos do art. 155 nos §§ 4º/5º do art. 156, multa de mora igual em edital/TR/minuta, sem dupla punição), ed-09 (consórcio admitido, art. 15 §§ 1º/2º), ed-03 (não se aplica a bens), srp-03 (custo inicial só com indício); 13.303: e-ed-08 e e-ed-18. Regras 24–26 do prompt (documento não enviado = não verificável; dados do PNCP identificados; sem códigos internos no texto) e dispositivo completo. Validação: trecho cortado é completado com o período do documento ou removido; trecho sem a expressão decisiva é trocado; gravidade "fora do rol"/restrição → alta; apontamento de documento ausente vira "não verificável". Relatório: nomes das trilhas no lugar de "t-…"; frase de preços sem amostra suficiente corrigida. Testes: `scripts/agente/testar-validacao.py [edital.txt]`.
- 15/12: Termos de Uso atualizados (cursos retirados dos itens 2 e 6) mantendo "Versão 1.0". Decisão do dono: até o site abrir ao público geral, os Termos continuam como versão 1.0, sem aviso por e-mail; versões novas (1.1 etc.) só depois do lançamento.
- 15/12: publicado (Resolução SF 61/2026 na calculadora; TCE-RJ com espera e 50 registros por página, conferido: 50 linhas de 27/07 a 26/10). Coleta do TCE-RJ/TCM-RJ refeita à mão: 6 itens (TCE-RJ 38935, 37555, 37545/2026; TCM-RJ enunciados 572 – Lei 13.019 –, 573 e 574); disparada a recuperação da lacuna do TCE-RJ de 30/09 a 19/10. Obs.: leitura antecipada rodada fora da segunda grava a pasta com a data da próxima segunda.
- 15/12: **cursos retirados do site** (decisão do dono: nesta fase só consultoria). Saíram a página Cursos (`?p=cursos` agora leva à Consultoria), o menu, os cartões e a cena da página inicial, o desconto em cursos nos planos (cartões, tabela, equipes, assistente), a aba Cursos do painel, o cupom de curso, os textos de termos/missão/SEO/manifest/sitemap e dos e-mails (`avisos`). O `mp-checkout` recusa `tipo: "curso"` ("Cursos não estão disponíveis no momento"). Tabelas `cursos`, `curso_acessos`, `cupons_cursos` e a função `meu_cupom_curso` ficam no banco, sem uso (a exportação LGPD ainda lê `curso_acessos`). Pendência: decidir se os Termos de Uso mudam de versão (o item 6 virou só Consultoria).
- 14/12: conferência da leitura de segunda: Firecrawl voltou (TJ-RJ lido, atualização 16/11; 1 item gravado). TCE-RJ veio com a tabela vazia (página lida antes de carregar os dados): leitura passa a esperar o carregamento e pedir 50 registros por página (há 19 novos desde 30/09, até 26/10). No ramo; falta publicar e rodar a leitura à mão. Também falharam nesta semana: TCU (portal e API, sem resposta) e STF (403) a partir do GitHub.
- 11/12: Resolução do Senado Federal nº 61/2026 (DOU 11/12): CBS de referência 10,5% em 2027 e redutor das compras governamentais de 39,7% **só sobre a CBS** (adm. direta, autarquias e fundações; exceções do art. 472, parágrafo único). Calculadora: padrão CBS 10,5% e redutor 39,7% já preenchido; redutor deixou de incidir sobre o IBS (ainda não fixado); textos e regra do Parecerista atualizados. Conta: 10,4% × (1 − 39,7%) = 6,2712% de CBS nas compras de órgãos em 2027. No ramo; falta publicar.
- 03/12: administrador (só o dono; hoje 2 contas dele em `perfis.admin`) com limites de teste: 60 documentos e 600 páginas no Parecerista e 600 páginas de apoio no Elaborador (site, mp-checkout com verificação em duas etapas, fila). Assinantes continuam com 5 documentos e 300 páginas. Publicado em 03/12.
- 03/12: testes reais com a API depois das correções de 01/12 (ramo de trabalho). Elaborador: TR de limpeza com ETP divergente (`agente/testes/elaboracao/etp-limpeza-divergente.txt`) gerou 7 perguntas antes do download, entre elas as 4 divergências com as duas versões (área, vigência, horário, valor); pregão e IN 05 como referência técnica corretos; US$ 1,08. Parecerista: edital real do PNCP (Campo Maior/PI) com 28 itens, valores da Lei 14.133 de 2026 e 9 outros apontamentos; US$ 0,89, 5 min. Teste local (03/12): planilhas .xls e .ods lidas pelo LibreOffice Calc (com fórmula calculada); fila com 12 documentos lê 5 para assinante e 12 para administrador (300 × 600 páginas). Publicado em 03/12; falta só o teste de ponta a ponta pelo site, com a conta do administrador.
- 03/12: Elaborador com a mesma proteção das análises contra refazer e pagar de novo depois de queda do job (fila grava `etapa_paga_em` antes de chamar o elaborar.py; `supabase/sql/zz-zl-geracao-etapa-paga.sql` redefine `geracao_proxima`). Publicado e aplicado em 03/12.
- 02/12: publicado no site; funções do Supabase republicadas com a chave nova (a publicação estava falhando desde 16/11: erro interno em 16/11 e chave vencida em 02/12). SQL zz-zj (etapa paga) e zz-zk (apagar arquivos recusados) aplicados.
- 02/12: Pesquisa de preços: retirados os avisos de ME/EPP (exclusividade até R$ 80 mil, cota de 25%, sem benefícios acima da receita de EPP), por serem regras de participação, que ficam no edital (decisão do especialista). Também saiu o aviso de grande vulto; fica só o enquadramento de dispensa por valor.
- 02/12: Biblioteca: a busca acha as formas relacionadas (edital/editais, licitação/licitações) a partir do início das palavras e marca em amarelo os termos encontrados no número, título, resumo, tema, leis, relator e palavras-chave (no ramo; falta publicar). A página do Acervo (artifact) ainda não tem o destaque.
- 01/12: busca rápida publicada no site e na página do Acervo; revisão com agentes do Parecerista, Elaborador e Calculadora (`reviews/revisao-2026-12-01.md`).
- 01/12: Calculadora/Gestão Contratual corrigida pela revisão de 01/12 (C1–C3 e baixas): tributos "por dentro" fecham exatamente no preço (Simples e Lucro Real); preclusão com fundamento por tipo (repactuação: IN 05/2017, art. 57, § 7º, e TCU 1.827/2008; reajuste: cláusula e mesmo acórdão; reequilíbrio: art. 131, p. ú.); contagem "inclui o mês"/"número-índice" no reajuste dos insumos da repactuação; reequilíbrio na 6ª faixa do Simples exige o ISS; nota da limitação dos créditos de PIS/COFINS no Lucro Real; base do afastamento-maternidade pelos cadernos da SEGES (13º + 1/3 de férias + benefícios); fontes das alíquotas CBS 11,3% (TCU) e IBS 18,7% (Resolução CGIBS 14/2026).
- 01/12: correções do Elaborador (revisão de 01/12, E1–E10, E12 e baixas): divergência documento × questionário vira lacuna
  "[PREENCHER: confirmar …]" perguntada antes do download, e pendências do modelo sem lacuna também viram perguntas (P#n);
  respostas às lacunas guardadas pela chave curta (#n) sem corte de 7.900 caracteres (o mp-checkout recusa acima de 200 mil;
  JSON ilegível é erro explícito no elaborar.py; chave antiga = texto da lacuna continua aceita); mais de 60 lacunas → nova
  rodada na fase "completar" (`--sem-perguntas` na entrega de emergência da fila); modelo AGU: forma de seleção conforme a
  escolha (dispensa/inexigibilidade/adesão sem "LICITAÇÃO"), parcelas de maior relevância ≥ 4% (art. 67, § 1º), valor estimado
  perguntado quando falta, obra/reforma sem pregão (site e modelo), preço unitário medido por quantidades executadas, INs
  federais só para órgão federal ou que as adota, prazo de pagamento/ME-EPP/consórcio/nota de empenho no texto, locação sem
  textos de serviço; limite de ME/EPP pela LC 238/2026 (conferida no planalto.gov.br) no site e no modelo_tr_geral; Lei 13.019:
  art. 24, § 1º, IV e custos indiretos em qualquer proporção (art. 46, III). Fixtures de teste atualizadas para o modelo AGU.
- 01/12: Parecerista corrigido pela revisão de 01/12 (P1–P9, P11–P13 e baixas; P10 mantido por decisão do especialista):
  a fila lê todos os documentos (até 60; antes só 5); conferência gratuita antes de qualquer chamada paga (roteiro para a
  combinação e tamanho, agora dimensionado pela janela de 1 milhão de tokens); tipos sem roteiro no regime bloqueados no site,
  no checkout e na fila (Lei 13.019: edital/chamamento, direta, plano de trabalho, planilha da parceria; memória de cálculo só
  acompanhando outro documento); planilha de obras/mão de obra indica o objeto; Excel entra no limite de 300 páginas
  (3.000 caracteres/página); LibreOffice Calc na fila e no vigia (.xls/.ods); mdo-04 (Simples na cessão de mão de obra,
  Anexo IV com CPP de 20%), mdo-07/obr-04/obr-05 e regra 23 (reforma tributária 2026–2033 e reoneração da Lei 14.973/2024,
  sem falso positivo de cobrança dupla); tabela de valores da Lei 14.133 por ano (Decretos 11.871/2023, 12.343/2024 e
  12.807/2025) nos fatos do sistema; salário: parâmetro é o piso da CCT, salario.com.br só compara salário-base com
  salário-base quando o salário adotado supera o piso (gravidade no máximo média); preços também na planilha anexa, obras pela
  tabela declarada (sem PNCP), fundamento por regime; etapa paga gravada no banco (`etapa_paga_em`, `supabase/sql/zz-zj-etapa-paga.sql`)
  e respeitada no reinício; arquivos apagados quando o checkout recusa (`zz-zk-analises-docs-apagar.sql`) e órfãos de
  `analises-docs/` com mais de 30 dias na limpeza LGPD; UF da referência salarial = UF do órgão; carta de solidariedade
  (art. 41, IV), ed-10 (art. 48 da LC 123), ed-14 (art. 24, p. único); `erro_tecnico` sem trecho de documento e apagado com
  os documentos; orientação de Maricá só para órgãos de Maricá; contagem de páginas de PDF com object streams no navegador.
  Termo da análise passou à versão 2026-12-01.
- 01/12: busca da Biblioteca ~10× mais rápida (texto normalizado uma vez por documento, espera 180 ms após a digitação, lista em páginas de 60 com "Mostrar mais"); a busca passa a exigir todas as palavras digitadas, em qualquer ordem. A página-fonte (artifact do Acervo) ainda tem a busca antiga.
- 01/12: analisados o PDF "O TCU e a Reforma Tributária" e a planilha de reequilíbrio tributário; propostas para a calculadora (conferir o pedido da empresa, créditos por nota fiscal, conferência da composição) aguardando decisão.
- 23/11: a leitura antecipada (segunda 7h50) não rodou antes das coletas do RJ (atraso do agendamento do GitHub); as
  coletas de 8h07/8h37 terminaram sem leituras. Leitura passou para o domingo (data da segunda, publicado) e foi recuperada à mão; as duas coletas do RJ foram
  disparadas de novo às 8h40/8h47.
- 19/11: `CLAUDE.md` e `ESTADO.md` publicados no `main`.
- 19/11: TCE-RJ e TJ-RJ pelo Firecrawl na leitura antecipada; instruções das coletas do RJ ajustadas (leituras
  identificadas pela url). Teste deu 402 (conta Firecrawl sem créditos até 09/12) — esperado.
- 19/11: 1ª limpeza de armazenamento conferida: pareceres e minutas apagados de 7 análises prontas há mais de 7 dias, sem erro.
- 19/11: recuperação do atraso do acervo (TCU, PGE-RJ, TCM-RJ); `CLAUDE.md` e este `ESTADO.md` criados.
- 17–18/11: leitura antecipada das coletas do RJ; TCU pela API; Lei 13.019 incluída em todas as coletas e na Biblioteca.
- 16–17/11: Elaborador com modelos AGU (DEMO, locação, obras/Projeto Básico), documentos de apoio até 300 páginas por ação,
  edital sem exigência de 3 documentos; Parecerista com 300 páginas somadas.

## 5. Pendências
- Reforma tributária: a Resolução SF 61/2026 vale só para 2027. Atualizar CBS e redutor de 2028 em diante quando o Senado fixar; IBS (referência e redutor) ainda sem valor oficial (padrão 18,7%, estimativa). A conferência mensal (dia 6) avisa.
- **Chave `SUPABASE_ACCESS_TOKEN`** (GitHub → Supabase, projeto Sitelicitateca), criada em 02/12/2026, **vence em 30/11/2027** (confirmado): trocar antes de vencer; lembrete agendado para 01/11/2027 (senão a publicação das funções de pagamento falha).
- **Revisão de 01/12** (`reviews/revisao-2026-12-01.md`): achados ALTA e MÉDIA corrigidos no ramo de trabalho (decisões do especialista: salario.com.br só quando o salário adotado passa do piso da CCT; IN 05/2017 continua obrigatória na equipe da parceria). Publicado em 02/12 (site, funções e SQL).
- Elaborador: atualizar `LIMITE_ART75_I` (modelo_etp.py) e `ELAB_LIMITE_ART75_I` (site) com o decreto de 2027 (art. 182).
- Parecerista: acrescentar a `VALORES_14133` (scripts/agente/analisar.py) o decreto de cada novo ano (art. 182), todo janeiro.
- **14/12/2026 10h**: conferir se o TCE-RJ e o TJ-RJ voltaram a ser lidos pelo Firecrawl (lembrete agendado
  trig_01K2qKM6tZVmba9G16xcNR3y). Até 09/12 essas duas fontes falham com 402 (sem custo).
- **30/11/2026**: primeira leitura antecipada de domingo (29/11) e coletas do RJ de segunda — conferir `lidas/rj-20261130` e
  `lidas/nacional-20261130` e o resumo das coletas.
- TCE-RJ: a página do Firecrawl mostra só os 10 registros mais recentes; se uma semana tiver mais, a coleta avisa "possível lacuna".

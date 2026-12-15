# Avaliação do Parecerista — PE 55/2026 SRP, Maricá (água mineral) — 15/12/2026

Triagem automática (agente revisor) do parecer 32b735ab contra o edital (137 p.). Falta a validação do especialista.

## Resultado
- 18 apontamentos: 11 corretos, 6 parcialmente corretos, 0 incorretos, 1 não verificável. Acerto estrito 61%; ponderado 82%.
- Fatos: 17/17 verificáveis existem no edital; páginas citadas corretas; nenhum fato inventado.
- Excessos: 3.9 (falta de pesquisa de preços tratada como falha), 3.6(iii) (custo de vasilhame especulado), 3.7(i) (número do PNCP), 3.11 (tese contra decreto local dada como certa).
- Defeitos de forma: trechos citados cortados; jargão interno ("t-autenticacao", "t-sede"); frase de sobrepreço sem amostra; gravidade do 3.18 contra a regra 14.

## Falsos negativos (13)
1. Inabilitação por indisponibilidade do SICAF (12.10 "f", p. 22; arts. 12, III, e 64) — média.
2. Documentos com data até a sessão, impedindo diligência (8.19, p. 12; art. 64, I; TCU Ac. 1211/2021-P) — média.
3. "Transparente (PET ou PP)" exclui policarbonato sem motivação (Anexo I p. 53; TR 1.1) — média/alta.
4. Impedimento sem o inciso V do art. 155 (24.5 p. 49; minuta Cl. 15ª §4º) — baixa.
5. Multa de mora da minuta sem limite e base diferente do edital; possível dupla punição (Cl. 15ª §1º "b", p. 128) — média.
6. Nota de empenho no lugar de contrato em fornecimento parcelado de 12 meses (16.2, p. 33; art. 95, II) — baixa.
7. Acréscimo de 10% para consórcio sem ressalva de consórcio só de ME/EPP (8.9, B.2.1; art. 15, §2º) — baixa.
8. "Suspensas do direito de licitar… Administração Direta ou Indireta" (8.7, p. 9; art. 156, §4º) — baixa.
9. Declaração da autoridade judiciária listando distribuidores (B.3, p. 27–28; art. 69, II) — baixa/média.
10. Extrato do contrato às custas da contratada (Cl. 20ª, p. 136; art. 94) — baixa.
11. Impugnações por e-mail gmail, fora do sistema (1.6–1.8, p. 3; art. 164, par. único) — baixa.
12. Ata prevê amostra; TR diz que não haverá (Ata Cl. 5ª §7º × TR 5.3) — baixa.
13. Fornecimento/comodato/devolução dos vasilhames não definidos (TR 2.3, 4.5) — baixa/média.

## Recomendações
1. `analisar.py` `montar_itens`: aplicar itens tr-* e cx-* quando o TR vier anexado ao edital.
2. Novo item ed-19 (habilitação dentro dos arts. 62–69, sem formalismo; arts. 12 III, 64, 66, 68, 69 II).
3. Ampliar ed-13 (incisos do art. 155 nos §§ 4º e 5º do art. 156; base e limite da multa iguais em edital, TR e minuta).
4. Documento ausente (ETP, pesquisa de preços) = não verificável/pendência, nunca apontamento; marcar dados vindos do PNCP.
5. Validar trecho literal (regra 3), exigir alínea/parágrafo; tirar ids "t-…" do relatório; corrigir frase de sobrepreço sem amostra.
6. ed-09 cobrir consórcio admitido (art. 15 §§1º e 2º); ed-03 "não se aplica" para bens; srp-03 só com indício no orçamento.

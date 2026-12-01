-- Parecerista: não reprocessar (nem pagar de novo) a análise cujo job caiu depois de começar a etapa com custo de API.
-- A fila (scripts/agente/fila.py) grava etapa_paga_em logo antes da primeira chamada paga. O reinício automático das análises
-- presas em "processando" só devolve à fila as que ainda não chegaram a essa etapa; as que chegaram viram erro (a equipe é avisada
-- e decide o reprocessamento à mão). Idempotente; nome "zz-zj..." para ser aplicado depois de zz-r-geracao.sql e zz-promocoes.sql,
-- que também definem analise_proxima.

alter table public.analises add column if not exists etapa_paga_em timestamptz;

create or replace function public.analise_proxima()
returns setof public.analises language plpgsql security definer set search_path = public as $$
begin
  -- presa antes da etapa paga: volta à fila (até 3 tentativas)
  update public.analises set status = case when tentativas >= 3 then 'erro' else 'na_fila' end,
         erro_msg = case when tentativas >= 3 then 'Falha repetida no processamento.' else erro_msg end
   where status = 'processando' and iniciado_em < now() - interval '40 minutes' and tipo = 'analise' and etapa_paga_em is null;
  -- presa depois da etapa paga: erro, sem reprocessar (o job tem até 150 minutos; depois disso caiu)
  update public.analises set status = 'erro',
         erro_msg = 'Falha técnica no processamento automático. A equipe foi avisada.',
         erro_tecnico = coalesce(erro_tecnico, 'job interrompido depois da etapa paga (sem reprocessamento automático)')
   where status = 'processando' and tipo = 'analise' and etapa_paga_em is not null
     and greatest(etapa_paga_em, iniciado_em) < now() - interval '150 minutes';
  return query
  update public.analises set status = 'processando', iniciado_em = now(), tentativas = tentativas + 1, etapa_paga_em = null
   where id = (select id from public.analises where status = 'na_fila' and tipo = 'analise' and (liberar_em is null or liberar_em <= now())
               order by coalesce(liberar_em, pago_em, criado_em) limit 1 for update skip locked)
  returning *;
end $$;
revoke execute on function public.analise_proxima() from public, anon, authenticated;
grant execute on function public.analise_proxima() to service_role;

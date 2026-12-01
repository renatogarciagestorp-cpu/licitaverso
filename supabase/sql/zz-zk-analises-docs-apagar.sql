-- Parecerista (LGPD): quando o checkout recusa o envio, o site apaga na hora os arquivos que já tinham subido para a pasta
-- <usuário>/analises-docs/. O assinante só apaga arquivos da própria pasta. Os que sobrarem (envio interrompido) são removidos
-- pela limpeza diária (scripts/limpeza-lgpd.py) 30 dias depois do envio. Idempotente.
drop policy if exists analises_arquivos_apagar_docs on storage.objects;
create policy analises_arquivos_apagar_docs on storage.objects for delete to authenticated
  using (bucket_id = 'analises' and (storage.foldername(name))[1] = auth.uid()::text and (storage.foldername(name))[2] = 'analises-docs');

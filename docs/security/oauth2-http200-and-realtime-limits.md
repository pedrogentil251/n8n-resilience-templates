# Nota Técnica: Hardening OAuth2 (HTTP 200) e Limites de Realtime Replay

**Data:** 2026-12-17 | **Escopo:** n8n `>=2.50.12` e Supabase

## 1. OAuth2 em Respostas HTTP 200 Inválidas
- **Problema:** Provedores externos podem encapsular erros (`invalid_grant`, `token_expired`) dentro de respostas HTTP 200.
- **Diretriz:** Atualizar instâncias n8n self-hosted para `>=2.50.12` para rejeição estrita na camada de autenticação.
- **Complemento obrigatório:** Em nós HTTP Request subsequentes, validar presença de campos esperados no body JSON antes de seguir no fluxo (nunca confiar apenas no status HTTP 200).

## 2. Supabase Edge Functions (Deploy por Hash)
- **Diretriz:** O endpoint `/deploy` ignora reempacotamento quando o hash do código não muda. Fixar versões de dependências e forçar redeploy controlado quando houver rotação de secrets.

## 3. Supabase Realtime Replay vs. Fila Durável (DLQ)
- **Limite arquitetural:** O TTL máximo de 72h em `realtime.messages` atende reconexões curtas de baixo/médio volume, mas **não substitui** tabela transacional `inbound_events` + Dead-Letter Queue (DLQ) para eventos financeiros ou leads críticos.

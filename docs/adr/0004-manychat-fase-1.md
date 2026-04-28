# 0004 — ManyChat na Fase 1 da Luana

- **Status**: aceita
- **Data**: 2026-04-23

## Contexto

Precisamos colocar a Luana no ar rapidamente respondendo FAQ, sem esperar a aprovação completa da Meta Cloud API e sem desenvolver backend já na primeira semana.

## Decisão

Usar **ManyChat** na Fase 1 para fluxos de FAQ no WhatsApp e Instagram. Em paralelo, montar a Meta Business Account, vincular o número 61 98104-3219 e iniciar o backend FastAPI. Quando o backend estiver estável, migrar gradualmente os fluxos para a nossa API (Fase 2).

## Consequências

- **Positivas**: time-to-market mínimo; equipe de marketing edita fluxos sem código.
- **Negativas**: custo mensal extra durante o overlap; lógica fica em duas plataformas temporariamente.
- **Revisão**: encerrar ManyChat ao concluir migração da Fase 2.

## Alternativas consideradas

- Esperar o backend pronto — atrasaria o evento próximo.
- Construir tudo em FastAPI já na Fase 1 — risco e esforço maiores.

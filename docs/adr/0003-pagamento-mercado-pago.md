# 0003 — Mercado Pago como provedor de pagamento inicial

- **Status**: aceita
- **Data**: 2026-04-23

## Contexto

A loja precisa aceitar Pix, cartão e boleto, com onboarding rápido e suporte nativo a links de pagamento (necessário para vendas via Luana na Fase 3).

## Decisão

Usar **Mercado Pago** (Checkout Pro + Webhooks). PCI-DSS é responsabilidade do MP; nunca tocamos no cartão.

## Consequências

- **Positivas**: tudo-em-um (Pix + cartão + boleto), SDK e webhooks bem documentados, links de pagamento prontos para chat.
- **Negativas**: taxa por transação; lock-in moderado.
- **Revisão**: avaliar PagSeguro / Stripe quando volume justificar negociação.

## Alternativas consideradas

- Stripe: ótimo DX, mas cobertura Pix limitada no Brasil.
- PagSeguro: equivalente; escolha por familiaridade do produtor.

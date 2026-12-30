# Simulador de Orçamento MapMix

Página única que calcula o preço de venda e a previsão de entrega de consertos de celular. É usada no atendimento, então preço errado na tela vira preço errado para o cliente.

## Como funciona

- HTML, CSS e JavaScript puros: `index.html`, `style.css` e `script.js`. Sem dependências, sem compilação e sem testes automatizados.
- Para rodar, abra o `index.html` no navegador.
- Nada é salvo nem enviado: nome do cliente, data e modelo existem apenas na tela.
- `calcular()` atualiza os preços e `calcularEntrega()` atualiza a previsão. As duas rodam a cada alteração dos campos correspondentes.

## Regras de preço

Preço de venda = custo da peça x multiplicador (em `calcular()`):

| Serviço | Multiplicador |
|---|---|
| Tela, à vista | 2,68 |
| Tela, a prazo | 2,80 |
| Bateria | 2,90 |
| Conector Tipo C | 3,714 |
| Conector V8 | 3,145 |
| Conector iPhone | 5,50 |

- O total soma a tela pelo preço **à vista**.
- Conectores Tipo C e V8 com peça abaixo de R$ 35,00 têm preço de tabela: R$ 130,00 e R$ 110,00.

Não altere multiplicadores, preços de tabela ou horários sem pedido expresso. Ao alterar, atualize este arquivo e os avisos do `index.html`.

## Regras de entrega

| Entrada do aparelho | Previsão |
|---|---|
| 08:00 a 09:30 | mesmo dia, 15:20 |
| 09:31 a 14:00 | mesmo dia, 19:00 |
| Depois das 14:00 | dia seguinte, 15:20 |
| Antes das 08:00 | nenhuma previsão é exibida |

## Pendências conhecidas

Comportamento atual do código. Confirme a regra com o responsável antes de corrigir.

1. O preço de tabela dos conectores aparece só como aviso: o cálculo não o aplica. Peça Tipo C de R$ 20,00 resulta em R$ 74,28, e não em R$ 130,00.
2. O total a prazo não é exibido.
3. "Dia seguinte" não pula domingos nem feriados.
4. Horários inválidos, como 99:99, são aceitos e tratados como entrada depois das 14:00.

## Convenções

- Textos da interface em português do Brasil, valores no formato `R$ 0,00` (função `fmt`).
- Identificadores em português, em camelCase, e o mesmo nome entre o `id` do HTML e a constante do JavaScript.
- Um serviço novo exige: cartão no `index.html`, constantes, cálculo, soma no total e `addEventListener` no `script.js`, além da cor da borda no `style.css`.
- Depois de qualquer mudança, confira no navegador, inclusive em tela de celular: cada preço, o total e os limites de horário (08:00, 09:30, 14:00).

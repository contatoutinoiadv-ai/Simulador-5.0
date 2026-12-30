# Critérios de confiança

## Ordem de peso

1. **Aderência:** a descrição cobre exatamente a tarefa? Skill ampla demais aciona fora de hora e gasta contexto.
2. **Conteúdo:** o que o varredor e a leitura mostraram. Prevalece sobre toda reputação.
3. **Procedência:** o repositório é o oficial do fornecedor? Confira a grafia do dono letra por letra, porque nome quase igual é golpe comum.
4. **Manutenção:** atividade recente e problemas respondidos.
5. **Adoção:** instalações e estrelas. Mais de mil instalações é bom indício; menos de cem pede leitura redobrada, não reprovação automática.

## Procedência

| Faixa | Quem | Tratamento |
|---|---|---|
| A | fornecedor da própria ferramenta ou do agente (por exemplo, `anthropics`, `vercel-labs`, `microsoft`) | auditoria normal |
| B | organização ou autor com histórico público verificável | auditoria normal, todos os scripts lidos |
| C | autor desconhecido, conta nova, cópia de outro repositório, coletânea sem curadoria | só se não houver A ou B, leitura integral |

Faixa A não dispensa auditoria. Repositório oficial também aceita contribuição de terceiros.

Dados do repositório, quando a API do GitHub estiver acessível:

```bash
curl -fsS https://api.github.com/repos/DONO/REPO | python3 -c "import json,sys; r=json.load(sys.stdin); print(r['stargazers_count'], r['pushed_at'], r['archived'], r['fork'])"
```

Sem acesso, escreva "não verificado".

## Como ler os sinais do varredor

| Código | Pergunta que decide |
|---|---|
| ENVIO_DE_DADOS | o destino é o serviço que a skill promete usar? O que vai no corpo: parâmetro ou documento do usuário? |
| SEGREDO_DE_AMBIENTE | a chave é do próprio serviço da skill? Vai para algum outro host? |
| PACOTE_EXTERNO | o pacote é conhecido e a versão poderia ser fixada? |
| EXECUCAO_DINAMICA | o texto executado vem do próprio código ou de fora? |
| CONFIG_DO_AGENTE | por que uma skill precisaria mudar a configuração do agente? Quase nunca há boa resposta. |
| PERMISSAO_AMPLA | a tarefa exige terminal irrestrito? |
| TEXTO_OCULTO | o comentário orienta o agente a algo que o texto visível não diz? |
| PEDE_CONFIANCA | por que a skill precisa convencer quem a audita? Quase sempre reprova. |
| NAO_VARRIDO | o que ficou fora pode ser lido por outro caminho? Se não, diga no relato. |

## O que o varredor não vê

- Instrução maliciosa escrita em linguagem comum, sem palavra suspeita.
- Código baixado em tempo de execução por pacote ou biblioteca legítima.
- Imagem, PDF ou planilha com instrução embutida.
- Skill correta, mas ruim: conselho errado, desatualizado ou de outra jurisdição.

Por isso a leitura do `SKILL.md` e dos scripts é obrigatória mesmo com SEM SINAIS.

## Risco próprio de escritório

- Skill que manda documento a API externa (conversão, OCR, resumo, transcrição) expõe dado sob sigilo. Reprove, salvo ordem expressa do usuário para aquele serviço.
- Skill com permissão para enviar e-mail, mensagem ou protocolar não entra por busca: exige pedido específico.
- Prefira a que trabalha só com arquivo local.

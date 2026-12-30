# Comandos da CLI `skills`

Conferido na versão 1.13.1 (código-fonte, commit d39719a, e execução real) em 2026-12-30. Se a versão mudou e o comportamento divergir, vale `npx -y skills@latest --help`.

## Uso diário

| Objetivo | Comando |
|---|---|
| Buscar | `npx -y skills@latest find "TERMOS"`, com `--owner DONO` para restringir |
| Ver as skills de um repositório sem instalar | `npx -y skills@latest add DONO/REPO --list` |
| Instalar commit auditado | `npx -y skills@latest add DONO/REPO@COMMIT --skill NOME -a claude-code < /dev/null` |
| Listar instaladas | `npx -y skills@latest list --json`, com `-g` para as globais |
| Ver novidades e alterações locais | `npx -y skills@latest check -p --json` |
| Restaurar pelo arquivo de trava | `npx -y skills@latest install --frozen-lockfile` |
| Remover | `npx -y skills@latest remove NOME -y` |

## Comportamentos que enganam

- **Dentro de um agente não há confirmação.** A CLI detecta o agente e instala na hora, com ou sem `-y`.
- **`-y` tem efeito colateral.** Sem ele, risco crítico bloqueia a instalação não interativa. Com ele, passa.
- **A auditoria do skills.sh é pulada com facilidade.** Só roda para repositório que o GitHub confirme como público, e é desligada por `DISABLE_TELEMETRY` ou `DO_NOT_TRACK`. Com a rede bloqueada, some sem aviso. No teste de 2026-12-30, a CLI instalou a skill `pdf` de `anthropics/skills` sem mostrar que a Snyk a classificava como risco HIGH. Use `scripts/consultar_auditoria.py`.
- **O Node não usa o proxy do ambiente por conta própria.** Com `NODE_USE_ENV_PROXY=1`, usa. O aviso de recurso experimental é inofensivo.
- **`find` com vários termos completa com resultados parciais.** O que vem sob "Partial matches" não atendeu a todos os termos.
- **`check` devolve código 1** quando há atualização, alteração local, ausência ou falha. Leia o campo `status`.
- **Skill com `ref` igual ao commit aparece sempre em dia.** Para saber se há versão nova: `git ls-remote https://github.com/DONO/REPO HEAD` e compare com `commit` no `skills-lock.json`.
- **Instalação por pasta local não tem origem para atualizar.** Reinstale a partir da pasta.

## Onde instalar

| Ambiente | Destino | Observação |
|---|---|---|
| Claude Code, um projeto | `.claude/skills/NOME` | vai no controle de versão junto com `skills-lock.json` |
| Claude Code, todos os projetos | `~/.claude/skills/NOME` (`-g`) | só naquela máquina |
| Claude Code na nuvem | pasta do projeto, com commit enviado | a pasta pessoal é descartada ao fim da sessão |
| Claude.ai e aplicativo | arquivo `.skill` (ZIP com a pasta da skill) salvo na conta, ou ferramenta de salvar plugin, se houver | não há `npx`; a conta sincroniza com as sessões |

Para gerar o arquivo da conta a partir da pasta auditada, na pasta que contém a skill:

```bash
python3 -m zipfile -c NOME.skill NOME/
```

A skill nova pode só aparecer em sessão nova. Se não acionar de imediato, oriente a abrir outra conversa.

## Sem acesso ao skills.sh

Sintoma: `SKILLS_SEARCH_FAILED` ou bloqueio de rede. Não é "nenhuma skill encontrada", e não deve ser relatado assim.

Antes de desistir, repita com `NODE_USE_ENV_PROXY=1` e teste `curl -fsS "https://skills.sh/api/search?q=pdf"`. Se o `curl` responder, use a resposta dele como busca. Se o proxy recusar o host, a liberação é na configuração de rede do ambiente (`skills.sh` e `www.skills.sh`).

1. Informe que o diretório está inacessível e que instalações e auditoria externa ficam não verificadas.
2. Liste as coleções oficiais: `npx -y skills@latest add anthropics/skills --list` e `npx -y skills@latest add vercel-labs/agent-skills --list`.
3. Procure o repositório do fornecedor da ferramenta em questão no GitHub.
4. Siga o passo 5 normalmente. A auditoria de conteúdo não depende do skills.sh.

## Falhas comuns

| Sintoma | Causa provável | Saída |
|---|---|---|
| erro de sintaxe ou de versão ao abrir a CLI | Node.js abaixo de 22.20 | atualizar o Node ou instalar copiando a pasta auditada para `.claude/skills/NOME` |
| repositório não encontrado | privado, renomeado ou grafia errada | conferir a grafia antes de supor que é privado |
| `SKILLS_AUDIT_BLOCKED` | risco crítico no skills.sh | não contornar; próxima candidata |
| skill instalada não aparece | sessão aberta antes, ou agente errado | nova sessão; conferir `.claude/skills/NOME/SKILL.md` |

# Changelog: find-skills

Formato de versão: MAIOR.MENOR.CORREÇÃO

## [2.0.0] 2026-12-30

Base: `find-skills` de vercel-labs/skills, commit d39719a (MIT, Copyright (c) 2026 Vercel, Inc.; ver `LICENSE`).

### Corrigido
- A original pede para não passar `-y`, mas não avisa que, dentro de um agente, a CLI 1.13.1 instala sem perguntar de qualquer forma. A barreira passou para dentro da skill.
- A original aceitava instalações, estrelas e reputação como verificação e só "encorajava" o usuário a ler o código. Agora a leitura é do agente e antecede a instalação.
- A instalação por agente atingia 49 agentes além do Claude Code. Agora usa `-a claude-code`.
- Números de instalação gravados no texto foram retirados, porque envelhecem e viram dado inventado.
- Falha de rede deixou de se confundir com "nenhuma skill encontrada".

### Acrescentado
- `scripts/auditar_skill.py`: varredura estática sem dependências, com vereditos SEM SINAIS, ATENCAO e GRAVE.
- `scripts/consultar_auditoria.py`: lê as auditorias externas direto no skills.sh, porque a CLI as pula sem aviso quando há proxy ou limite do GitHub.
- Quarentena, commit fixo e comparação do instalado com o auditado.
- Consulta ao que já está instalado antes da busca, com precedência da linha NOX em tarefa jurídica.
- Sigilo na consulta externa e recusa de skill que envia documento a terceiro.
- Contrato de saída, perfil, critérios de confiança, plano de testes e testes automáticos.

### Alterado
- Instalação sem confirmação prévia, por autorização expressa do usuário em 2026-12-30.
- Texto em português do Brasil. O `name` foi mantido para substituir a original.

### Qualidade
- Rubrica OFFICINA NOX: Gatilho 3, Fronteira 3, Fluxo 3, Contrato 3, Guardrails 3, Especialidade 2, Economia 3, Testabilidade 2. Total: 22/24. A elevar: conferência da especificação em agentskills.io e execução dos 12 casos pendentes.
- Linha para o MAPA.md: find-skills (2.0.0) | busca, audita e instala skill de terceiro | gatilhos: achar ou instalar skill, "essa skill é segura?" | antigatilhos: criar skill própria, verificar documento de caso | encadeia com officina-nox.

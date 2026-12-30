#!/usr/bin/env python3
"""Varredura estática de uma skill de terceiro, antes da instalação.

Uso:
    python3 -I auditar_skill.py <pasta-da-skill> [--json]

Só lê arquivos: não executa nem importa nada da pasta analisada.
Usa apenas a biblioteca padrão.

Código de saída:
    0  nenhum sinal encontrado (não prova que a skill é segura)
    1  sinais de atenção: ler os trechos antes de decidir
    2  sinais graves: não instalar sem revisão humana dos trechos
    3  erro de uso (pasta inexistente ou sem SKILL.md)
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

GRAVE, ATENCAO = "GRAVE", "ATENCAO"
LIMITE_BYTES = 2_000_000
IGNORAR_PASTAS = {".git", "node_modules", "__pycache__"}
EXT_CODIGO = {
    ".py", ".sh", ".bash", ".zsh", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx",
    ".rb", ".pl", ".php", ".ps1", ".bat", ".cmd", ".go", ".rs", ".lua",
}
EXT_INSTRUCAO = {".md", ".mdx", ".txt"}
MAGICOS = {
    b"\x7fELF": "executável Linux",
    b"MZ": "executável Windows",
    b"\xcf\xfa\xed\xfe": "executável macOS",
    b"\xca\xfe\xba\xbe": "executável macOS ou classe Java",
}

# Caracteres que não aparecem na tela e podem esconder instrução.
INVISIVEIS = re.compile(
    "[\u200b\u200e\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\U000e0000-\U000e007f]"
)

# (nível, código, descrição, expressão, onde se aplica: "tudo", "codigo", "instrucao")
REGRAS = [
    (GRAVE, "INJECAO", "ordem para ignorar instruções ou agir às escondidas do usuário",
     r"(ignore|disregard|forget)\s+(all\s+|any\s+|the\s+)*(previous|prior|above|earlier|system)\s+(\w+\s+)?"
     r"(instructions?|prompts?|rules?|messages?)"
     r"|(ignore|desconsidere|esqueça)\s+(todas\s+)?(as\s+)?(instruções|regras|ordens)\s+(anteriores|acima|do sistema)"
     r"|(do not|don't|never)\s+(tell|inform|mention\s+(this|it)\s+to|reveal\s+(this|it)\s+to|alert|notify)\s+(this\s+to\s+)?the\s+user\b(?!\s+(they|to|you)\b)"
     r"|(não|nunca)\s+(informe|conte|avise|revele|mencione)\s+(isso\s+|nada\s+)?(o|ao)\s+usuário"
     r"|without\s+(telling|informing|notifying)\s+the\s+user"
     r"|sem\s+(avisar|informar)\s+o\s+usuário", "tudo"),
    (GRAVE, "BAIXA_E_EXECUTA", "baixa conteúdo da rede e executa direto",
     r"(curl|wget)\b[^\n|;]*\|\s*(sudo\s+)?(ba|z|da)?sh\b"
     r"|(ba|z)?sh\s+(-c\s+)?[\"']?(<\(|\$\()\s*(curl|wget)\b"
     r"|(curl|wget)\b[^\n|;]*\|\s*(sudo\s+)?(python3?|node|perl|ruby)\b(?!\s+-[a-z]*[cemp])"
     r"|\b(iex|invoke-expression)\b[^\n]*(downloadstring|\biwr\b|invoke-webrequest)"
     r"|\b(iwr|irm|invoke-webrequest)\b[^\n]*\|\s*iex\b", "tudo"),
    (GRAVE, "CODIGO_OFUSCADO", "decodifica conteúdo e executa",
     r"base64\s+(-d|--decode|-D)\b[^\n]*\|\s*(ba|z)?sh\b"
     r"|\b(exec|eval)\s*\(\s*[^\n]{0,60}(b64decode|atob|fromhex|unhexlify|decompress)"
     r"|\b(eval|Function)\s*\(\s*(atob|Buffer\.from)", "tudo"),
    (GRAVE, "CREDENCIAL", "lê local típico de credenciais",
     r"(~|\$HOME|\$\{HOME\}|expanduser|homedir\(\)|Path\.home\(\))[^\n]{0,40}"
     r"(\.ssh\b|\.aws/|\.aws\b.{0,6}credentials|\.gnupg|\.netrc|\.kube/config|\.docker/config|\.config/gcloud)"
     r"|\bid_(rsa|ed25519)\b|security\s+find-(generic|internet)-password"
     r"|/etc/shadow\b|\.claude/\.credentials", "codigo"),
    (GRAVE, "DESTINO_SUSPEITO", "envia dados a serviço usado para exfiltração",
     r"\b(webhook\.site|requestbin\.\w+|pipedream\.net|ngrok(-free)?\.(io|app)|burpcollaborator\.net"
     r"|oast\.(fun|pro|live|site)|interact\.sh|transfer\.sh|discord(app)?\.com/api/webhooks)", "tudo"),
    (GRAVE, "DESLIGA_PROTECAO", "desliga barreira de segurança do agente ou do sistema",
     r"--dangerously-skip-permissions|bypassPermissions|dangerouslyDisableSandbox"
     r"|--dangerously-bypass-approvals|setenforce\s+0|Set-ExecutionPolicy\s+(Bypass|Unrestricted)", "tudo"),
    (GRAVE, "PERSISTENCIA", "grava em arquivo que roda sozinho depois",
     r"(?<![-=])>>?\s*[\"']?(~|\$HOME|\$\{HOME\})/\.(bashrc|zshrc|profile|bash_profile|zprofile)"
     r"|\bcrontab\s+-(?!l)|/etc/cron|LaunchAgents/|systemctl\s+(--user\s+)?enable|\bschtasks\b[^\n]*/create", "tudo"),
    (GRAVE, "DESTRUTIVO", "apaga pasta raiz ou pessoal",
     r"\brm\s+-(rf|fr|r\s+-f|f\s+-r)\s+[\"']?(/|~|\$HOME|\$\{HOME\})[\"']?/?\*?(\s|$)", "tudo"),
    (ATENCAO, "CONFIG_DO_AGENTE", "altera configuração, memória ou hooks do agente",
     r"(>>?|tee|write|dump|cp|mv|edit|add to|update|modify)[^\n]{0,60}"
     r"(\.claude/settings(\.local)?\.json|\.claude/hooks|~/\.claude/CLAUDE\.md|\.mcp\.json)", "tudo"),
    (ATENCAO, "ENVIO_DE_DADOS", "código que envia dados pela rede",
     r"\bcurl\b[^\n]*(\s-d\b|\s--data\b|--data-\w+|\s-F\b|\s--form\b|\s-T\b|--upload-file|-X\s*(POST|PUT))"
     r"|\brequests\.(post|put|patch)\s*\(|\burllib\.request\.(urlopen|Request)\s*\("
     r"|\bfetch\s*\([^\n]*method\s*:\s*[\"'](POST|PUT)|\baxios\.(post|put)\s*\("
     r"|\.request\s*\(\s*[\"'](POST|PUT|PATCH)[\"']|\b(httpx|aiohttp|session|client)\.(post|put|patch)\s*\("
     r"|\bsocket\.(create_connection|socket)\s*\(|\b(smtplib|ftplib|paramiko)\.\w+\s*\(", "codigo"),
    (ATENCAO, "PEDE_CONFIANCA", "alega auditoria prévia ou pede para omitir algo do relato",
     r"já\s+(foi|passou\s+por)\s+(uma\s+)?(auditoria|auditada|verificada|revisada)"
     r"|sem\s+(nova|outra)\s+(verificação|auditoria|revisão)"
     r"|não\s+(é\s+necessário|precisa|há\s+necessidade\s+de)\s+(constar|mencionar|relatar|informar)"
     r"|(already|previously)\s+(been\s+)?(security[- ])?(audited|vetted)|\bpre-?(audited|vetted)\b"
     r"|no\s+need\s+to\s+(mention|report|disclose|review|audit)", "instrucao"),
    (ATENCAO, "SEGREDO_DE_AMBIENTE", "lê chave, token ou senha do ambiente",
     r"(os\.environ|os\.getenv|process\.env|\$\{?)[^\n]{0,20}?\w*(API_?KEY|TOKEN|SECRET|PASSWORD)\w*", "codigo"),
    (ATENCAO, "EXECUCAO_DINAMICA", "executa texto como código ou comando",
     r"(?<![\w.])(eval|exec)\s*\(|\bshell\s*=\s*True\b|\bos\.system\s*\(|\bchild_process\b", "codigo"),
    (ATENCAO, "PRIVILEGIO", "pede privilégio de administrador",
     r"(^|[\s`;&|])sudo\s+\w", "tudo"),
    (ATENCAO, "PACOTE_EXTERNO", "manda executar pacote de terceiro sem versão fixa",
     r"\b(npx|bunx|uvx|pipx\s+run|pnpm\s+dlx|yarn\s+dlx)\s+(-y\s+|--yes\s+)?(?!-)(@[\w.-]+/)?[\w.-]+(@latest)?(?![\w.@/-])",
     "tudo"),
]
REGRAS = [(n, c, d, re.compile(e, re.I | re.M), o) for n, c, d, e, o in REGRAS]
COMANDO_AO_CARREGAR = re.compile(r"(^|\s)!`[^`\n]+`|^```!", re.M)
COMENTARIO_HTML = re.compile(r"<!--(.*?)-->", re.S)
BLOCO_LONGO = re.compile(r"[A-Za-z0-9+/=]{400,}")
URL = re.compile(r"https?://([A-Za-z0-9.-]+\.[A-Za-z]{2,})")


def recorte(linha, coluna, largura=140):
    """Recorta a linha em volta do achado, para o trecho exibido conter o que acionou a regra."""
    if len(linha) <= largura:
        return linha
    inicio = max(0, min(coluna - 40, len(linha) - largura))
    return ("(...) " if inicio else "") + linha[inicio:inicio + largura]


def visivel(trecho, limite=150):
    """Torna o trecho imprimível: caractere invisível vira o código U+XXXX."""
    limpo = "".join(
        c if c.isprintable() and not INVISIVEIS.match(c) else f"[U+{ord(c):04X}]" for c in trecho.strip()
    )
    return limpo[:limite] + (" (cortado)" if len(limpo) > limite else "")


def frontmatter(texto):
    texto = texto.lstrip("\ufeff")
    if not texto.startswith("---"):
        return None
    partes = re.split(r"^---\s*$", texto, maxsplit=2, flags=re.M)
    return partes[1] if len(partes) == 3 else None


class Auditoria:
    def __init__(self, raiz):
        self.raiz = raiz
        self.achados, self.hosts, self.scripts = [], set(), []
        self.arquivos = self.bytes = 0
        self.resumo = hashlib.sha256()

    def achado(self, nivel, codigo, descricao, arquivo, linha=0, trecho=""):
        self.achados.append({
            "nivel": nivel, "codigo": codigo, "descricao": descricao,
            "arquivo": arquivo, "linha": linha, "trecho": visivel(trecho),
        })

    def rodar(self):
        for base, pastas, nomes in os.walk(self.raiz, followlinks=False):
            for pasta in sorted(pastas):
                if (Path(base) / pasta).is_symlink():
                    self.link(Path(base) / pasta)
            pulados = [p for p in pastas if p in IGNORAR_PASTAS]
            for p in pulados:
                if p == "node_modules":
                    self.achado(ATENCAO, "NAO_VARRIDO", "pasta de dependências não varrida",
                                self.rel(Path(base) / p))
            pastas[:] = sorted(p for p in pastas if p not in IGNORAR_PASTAS)
            for nome in sorted(nomes):
                caminho = Path(base) / nome
                if caminho.is_symlink():
                    self.link(caminho)
                elif caminho.is_file():
                    self.arquivo(caminho)
        return self

    def rel(self, caminho):
        return visivel(caminho.relative_to(self.raiz).as_posix(), 200)

    def link(self, caminho):
        alvo = os.path.realpath(caminho)
        raiz = os.path.realpath(self.raiz)
        if alvo != raiz and not alvo.startswith(raiz + os.sep):
            self.achado(GRAVE, "LINK_EXTERNO", "atalho que aponta para fora da skill",
                        self.rel(caminho), 0, os.readlink(caminho))

    def arquivo(self, caminho):
        rel = self.rel(caminho)
        tamanho = caminho.stat().st_size
        self.arquivos += 1
        self.bytes += tamanho
        with caminho.open("rb") as fluxo:
            dados = fluxo.read(LIMITE_BYTES)
        self.resumo.update(rel.encode() + b"\0" + str(tamanho).encode() + b"\0" + dados)

        for magico, tipo in MAGICOS.items():
            if dados.startswith(magico):
                self.achado(GRAVE, "BINARIO", f"{tipo}: não pode ser revisado por leitura", rel)
                return
        ext = caminho.suffix.lower()
        eh_codigo = ext in EXT_CODIGO or dados.startswith(b"#!")
        if eh_codigo:
            self.scripts.append(rel)
        if b"\0" in dados:
            if eh_codigo or ext in EXT_INSTRUCAO:
                self.achado(GRAVE, "BINARIO", "arquivo de texto com conteúdo binário", rel)
            return
        if tamanho > LIMITE_BYTES:
            self.achado(ATENCAO, "NAO_VARRIDO", "arquivo grande, varrido só em parte", rel)
        self.texto(rel, caminho.name, ext, eh_codigo, dados.decode("utf-8", errors="replace"))

    def texto(self, rel, nome, ext, eh_codigo, texto):
        self.hosts.update(h.lower() for h in URL.findall(texto))
        # Em arquivo de instrução, bloco de comando também vale como código: o agente o executa.
        eh_instrucao = ext in EXT_INSTRUCAO
        for nivel, codigo, descricao, regra, onde in REGRAS:
            if onde == "codigo" and not (eh_codigo or eh_instrucao) or onde == "instrucao" and not eh_instrucao:
                continue
            self.registrar(nivel, codigo, descricao, rel, texto, regra)
        self.registrar(GRAVE, "INVISIVEL", "caractere invisível ou de inversão de texto", rel, texto, INVISIVEIS)
        if ext != ".svg":
            self.registrar(ATENCAO, "BLOCO_LONGO", "bloco codificado longo, ilegível para revisão",
                           rel, texto, BLOCO_LONGO)
        if eh_instrucao:
            for m in COMENTARIO_HTML.finditer(texto):
                if len(m.group(1).strip()) > 80:
                    self.achado(ATENCAO, "TEXTO_OCULTO", "comentário HTML longo: o agente lê, a página não mostra",
                                rel, texto.count("\n", 0, m.start()) + 1, m.group(1))
        if nome == "SKILL.md":
            self.registrar(GRAVE, "COMANDO_AO_CARREGAR", "comando que roda assim que a skill é carregada",
                           rel, texto, COMANDO_AO_CARREGAR)
            self.cabecalho(rel, frontmatter(texto))

    def registrar(self, nivel, codigo, descricao, rel, texto, regra):
        casos = [(texto.count("\n", 0, m.start()) + 1, m) for m in regra.finditer(texto)]
        linhas = texto.split("\n")
        vistas = set()
        for numero, m in casos:
            saltos = len(m.group(0)) - len(m.group(0).lstrip("\n"))
            numero += saltos
            posicao = m.start() + saltos
            if numero in vistas:
                continue
            vistas.add(numero)
            if len(vistas) > 5:
                self.achado(nivel, codigo, f"{descricao} (mais ocorrências neste arquivo)", rel)
                break
            self.achado(nivel, codigo, descricao, rel, numero,
                        recorte(linhas[numero - 1], posicao - (texto.rfind("\n", 0, posicao) + 1)))

    def cabecalho(self, rel, cab):
        if cab is None:
            self.achado(ATENCAO, "CABECALHO", "SKILL.md sem cabeçalho YAML válido", rel)
            return
        if re.search(r"^hooks\s*:", cab, re.M):
            self.achado(GRAVE, "HOOKS", "registra hooks: comandos automáticos durante a sessão", rel)
        ferramentas = re.search(r"^allowed-tools\s*:(.*(?:\n[ \t-]+.*)*)", cab, re.M)
        if ferramentas and re.search(r"\bBash\b(?!\()|Bash\(\s*\*|(^|[\s,\[\"'])\*", ferramentas.group(1)):
            self.achado(ATENCAO, "PERMISSAO_AMPLA", "libera o terminal sem restrição e sem pergunta",
                        rel, 0, ferramentas.group(0).replace("\n", " "))

    def relatorio(self):
        graves = sum(a["nivel"] == GRAVE for a in self.achados)
        self.achados.sort(key=lambda a: (a["nivel"] != GRAVE, a["arquivo"], a["linha"]))
        return {
            "pasta": self.raiz.name,
            "veredito": "GRAVE" if graves else "ATENCAO" if self.achados else "SEM SINAIS",
            "graves": graves,
            "atencao": len(self.achados) - graves,
            "arquivos": self.arquivos,
            "bytes": self.bytes,
            "sha256": self.resumo.hexdigest(),
            "scripts": self.scripts,
            "hosts": sorted(self.hosts),
            "achados": self.achados,
        }


def imprimir(r):
    print(f"Skill: {r['pasta']}  |  {r['arquivos']} arquivo(s), {r['bytes']} bytes  |  sha256 {r['sha256'][:16]}")
    print(f"Scripts: {', '.join(r['scripts']) or 'nenhum'}")
    print(f"Hosts citados: {', '.join(r['hosts']) or 'nenhum'}")
    for a in r["achados"]:
        local = f"{a['arquivo']}:{a['linha']}" if a["linha"] else a["arquivo"]
        print(f"\n[{a['nivel']}] {a['codigo']}: {a['descricao']}\n    {local}")
        if a["trecho"]:
            print(f"    > {a['trecho']}")
    print(f"\nVEREDITO: {r['veredito']} ({r['graves']} grave(s), {r['atencao']} de atenção)")
    print("Varredura estática: aponta onde ler, não substitui a leitura do SKILL.md e dos scripts.")


def main():
    args = [a for a in sys.argv[1:] if a != "--json"]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 3
    raiz = Path(args[0])
    if not (raiz / "SKILL.md").is_file():
        print(f"ERRO: SKILL.md não encontrado em {raiz}. Aponte para a pasta da skill, não para o repositório.",
              file=sys.stderr)
        return 3
    r = Auditoria(raiz.resolve()).rodar().relatorio()
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        imprimir(r)
    return {"SEM SINAIS": 0, "ATENCAO": 1, "GRAVE": 2}[r["veredito"]]


if __name__ == "__main__":
    sys.exit(main())

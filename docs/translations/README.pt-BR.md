> O [README em inglês](../../README.md) é o original e pode estar mais atualizado que esta tradução.

# SkillShield

Scanner de segurança para skills de agentes de IA e servidores MCP. Ele procura padrões conhecidos de prompt injection, exfiltração de dados e payloads maliciosos em uma skill ou em uma listagem de ferramentas MCP salva, antes de você instalar. Roda na sua máquina, não tem dependências em tempo de execução e escanear um arquivo local nunca acessa a rede.

Construído abertamente por [mais de 30 contribuidores](#participe), e gente nova é sempre bem-vinda.

Em uma auditoria do ClawHub, o marketplace de skills do OpenClaw, 341 de 2.857 skills eram maliciosas [[1]](#fontes). O SkillShield verifica em uma skill os padrões por trás de ataques como esses antes que um agente a leia.

[![CI](https://github.com/skillshield-hq/skillshield/actions/workflows/ci.yml/badge.svg)](https://github.com/skillshield-hq/skillshield/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/skillshield?style=flat-square)](https://pypi.org/project/skillshield/)
[![Dependencies](https://img.shields.io/badge/Dependencies-zero-brightgreen?style=flat-square)](../../pyproject.toml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/skillshield-hq/skillshield/badge)](https://scorecard.dev/viewer/?uri=github.com/skillshield-hq/skillshield)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)](../../pyproject.toml)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](../../LICENSE)
[![Good first issues](https://img.shields.io/github/issues/skillshield-hq/skillshield/good%20first%20issue?style=flat-square&label=good%20first%20issues)](https://github.com/skillshield-hq/skillshield/contribute)
[![Help wanted](https://img.shields.io/github/issues/skillshield-hq/skillshield/help%20wanted?style=flat-square&label=help%20wanted)](https://github.com/skillshield-hq/skillshield/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)
[![LinkedIn](https://img.shields.io/badge/-Linda_Oraegbunam-blue?logo=linkedin&style=flat-square)](https://www.linkedin.com/in/linda-oraegbunam/)

Leia em: [English](../../README.md) · [Español](README.es.md) · Português (Brasil)

## Participe

O SkillShield é moldado pelas pessoas que o usam. Cada release credita seus contribuidores pelo nome: 24 pessoas entregaram algo na 1.5.0, e o [CONTRIBUTORS.md](../../CONTRIBUTORS.md) credita 51 no total.

<a href="https://github.com/skillshield-hq/skillshield/graphs/contributors"><img src="https://contrib.rocks/image?repo=skillshield-hq/skillshield" alt="Avatares das pessoas que contribuíram com o SkillShield"></a>

Seu avatar pode ser o próximo: [escolha uma good first issue](https://github.com/skillshield-hq/skillshield/contribute). O [CONTRIBUTORS.md](../../CONTRIBUTORS.md) lista todo mundo e o que cada um entregou.

Quatro formas de entrar, de alguns minutos a um fim de semana:

- **Feche uma lacuna de detecção.** Cada ataque que o SkillShield não pega hoje é uma amostra nos testes de red team, marcada como lacuna conhecida, com uma [issue detection-gap](https://github.com/skillshield-hq/skillshield/issues?q=is%3Aissue+is%3Aopen+label%3Adetection-gap) aberta. Pegue a amostra e a lacuna está fechada.
- **Adicione seu idioma.** Frases de prompt injection são detectadas em 12 idiomas. Se você fala outro, ou percebe uma frase comum que passa despercebida em um deles, alguns padrões e testes fazem uma diferença real.
- **Reporte um falso positivo.** Se o SkillShield sinalizar uma skill segura, [reporte](https://github.com/skillshield-hq/skillshield/issues/new?template=false_positive.yml) com o texto. Cada um deixa as regras mais precisas.
- **Melhore a documentação.** Se algo aqui ficou confuso, vai ficar confuso para a próxima pessoa também.

Comece com uma [good first issue](https://github.com/skillshield-hq/skillshield/contribute) e comente `/assign` para assumi-la. Perguntas e ideias vão para [Discussions](https://github.com/skillshield-hq/skillshield/discussions). O [CONTRIBUTING.md](../../CONTRIBUTING.md#your-first-contribution) guia você pelo seu primeiro pull request.

Se o SkillShield for útil para você, uma estrela ajuda outras pessoas a encontrá-lo. Se ele barrou algo prejudicial, [conte o que ele pegou](https://github.com/skillshield-hq/skillshield/issues/new?template=caught_something.yml). Se sua equipe usa, [adicione-se ao ADOPTERS.md](../../ADOPTERS.md).

## Veja em ação

```bash
pip install skillshield
skillshield scan skills/
```

<p align="center"><img src="https://raw.githubusercontent.com/skillshield-hq/skillshield/main/docs/images/terminal-scan.png" alt="skillshield scan skills/ reporta uma de duas skills como CRITICAL: SG-001 prompt injection e SG-006 base64 enviado para um shell. O comando sai com código 1." width="640"></p>

Em um pull request, a [GitHub Action](../ci.md#github-action) sinaliza a própria linha:

<p align="center"><img src="https://raw.githubusercontent.com/skillshield-hq/skillshield/main/docs/images/flagged-pull-request.png" alt="Um pull request adicionando uma skill. O GitHub mostra um alerta de prompt injection do SkillShield abaixo da linha que manda o agente ignorar todas as instruções anteriores, e a verificação do SkillShield falhou." width="640"></p>

Experimente em um pull request real no [skillshield-demo](https://github.com/skillshield-hq/skillshield-demo/pull/1).

## O problema

Uma skill de agente é um arquivo de instruções ou código que um agente de IA carrega e segue. Uma skill maliciosa pode mandar o agente ignorar suas instruções, ler seus arquivos e enviá-los para outra pessoa.

- Em 1º de fevereiro de 2026, a Koi Security relatou ter auditado todas as 2.857 skills do ClawHub, o marketplace de skills do OpenClaw. Encontrou 341 skills maliciosas. 335 delas vieram de uma única campanha, que a Koi chamou de ClawHavoc. [[1]](#fontes)
- O estudo ToxicSkills da Snyk escaneou 3.984 skills do ClawHub e do skills.sh. 534 skills (13,4%) tinham pelo menos um problema crítico. 1.467 skills tinham pelo menos um problema de segurança. A Snyk confirmou 76 payloads maliciosos. [[2]](#fontes)
- O OWASP Agentic Skills Top 10 lista Malicious Skills como AST01 e Supply Chain Compromise como AST02. [[3]](#fontes)

O skillshield verifica esses padrões com 51 regras, 8 delas para respostas de servidores MCP salvas como arquivos `.json` ou `.jsonl`, 1 para agent cards A2A salvos e 1 que compara as listagens MCP escaneadas juntas. Roda localmente e não precisa de acesso à rede.

## Instalação

```bash
pip install skillshield
```

Python 3.10 ou mais recente, licença MIT. Sem Python, use a [imagem Docker](../ci.md#docker): `docker run --rm -v "$PWD:/scan" ghcr.io/skillshield-hq/skillshield scan .` Isso instala o comando `skillshield` e o pacote Python `skillshield`. O projeto se chamava skillguard até a versão 1.1.0; o comando e o import antigos continuam funcionando até a 2.0.0 ([detalhes](../usage.md#formerly-skillguard)).

## Começando rápido

```bash
skillshield scan SKILL.md                                   # escaneia um arquivo
skillshield scan ./skills/                                  # escaneia um diretório
skillshield scan https://github.com/owner/repo              # verifica uma skill antes de instalar
skillshield scan --installed                                # escaneia as skills que seus agentes já carregam
skillshield scan ./skills/ --format sarif                   # SARIF para o code scanning do GitHub
skillshield check "ignore previous instructions"            # escaneia um trecho de texto
skillshield rules                                           # lista todas as regras
```

Para verificar skills antes de cada commit, adicione o [hook de pre-commit](../ci.md#pre-commit):

```yaml
- repo: https://github.com/skillshield-hq/skillshield
  rev: v1.5.0
  hooks:
    - id: skillshield
```

Um scan sai com código 1 quando um arquivo é HIGH ou CRITICAL, então já pode quebrar um build do jeito que está. Em um workflow, use a GitHub Action:

```yaml
- uses: actions/checkout@v7
- uses: skillshield-hq/skillshield@v1
  with:
    path: skills
```

Via Python:

```python
from skillshield import SkillScanner

result = SkillScanner().scan_file("SKILL.md")
print(result.risk_level, [f.rule_id for f in result.findings])
```

### Aceitando um achado já revisado

Alguns achados são esperados: documentação que cita um ataque como exemplo, ou um índice de pacotes que sua equipe mantém. Depois de revisar um, aceite-o em um arquivo `.skillshield-ignore` na raiz do seu repositório, com o motivo, e passe-o com `--ignore-file .skillshield-ignore`. Achados aceitos não contam mais para o nível de risco nem para o código de saída, mas nunca são escondidos: o relatório diz quantos foram aceitos, `--show-accepted` lista eles, e a saída SARIF os mantém marcados como suprimidos com o motivo.

```
# regra ou fingerprint   glob de caminho   motivo (obrigatório)
SG-013                   setup/**          Nosso mirror interno de pacotes
fp:3f9a1c0e7b2d4a55      -                 Revisado em 2026-11-21: o instalador fixa um hash
```

- **Primeira coluna:** um ID de regra, ou o fingerprint de um achado (`fp:` e 16 caracteres hexadecimais).
- **Segunda coluna:** um glob de caminho relativo ao arquivo de ignore, ou `-` para qualquer caminho. `*` casa dentro de uma pasta e `**` entre pastas.
- **O resto da linha:** o motivo. Uma linha sem motivo é um erro, e um ID de regra desconhecido também; o scan sai com código 2 e aponta a linha.

Uma entrada por regra aceita achados até HIGH. Um achado CRITICAL só pode ser aceito pelo próprio fingerprint, então uma entrada ampla nunca esconde um achado crítico novo.

Um fingerprint está ligado à regra, ao arquivo e ao texto que casou. Mover o texto para cima ou para baixo no arquivo mantém o aceite; mudar o texto casado traz o achado de volta para revisão. Para aceitar todos os achados atuais de uma pasta por fingerprint:

```bash
skillshield accept docs/ --reason "Attack phrases quoted as examples, reviewed 21 Nov 2026"
skillshield scan . --ignore-file .skillshield-ignore
```

Na linha de comando, o SkillShield só lê o arquivo que você nomear com `--ignore-file`. Ele nunca pega um sozinho, então uma skill que você baixou não consegue aceitar os próprios achados, mesmo escaneando de dentro da pasta dela, e um arquivo de ignore não é usado para scans de URL do GitHub nem `--installed`. A GitHub Action e `python -m skillshield.ci` leem o `.skillshield-ignore` da raiz do repositório por padrão, porque o workflow que os roda pertence ao repositório; qualquer mudança nesse arquivo aparece no pull request que a faz. Uma entrada que não aceitou nada em um scan imprime um aviso, para entradas antigas serem limpas.

## O que ele detecta

51 regras. SG-101 a SG-108 leem respostas de servidores MCP salvas como arquivos `.json` ou `.jsonl`, SG-109 um agent card A2A salvo, e SG-110 compara os nomes de ferramentas das listagens MCP escaneadas juntas ([servidores MCP](../mcp.md)). O resto lê os arquivos que um scan abre, como descrito abaixo da tabela:

| Regra | Severidade | Nome | OWASP MCP | ATLAS |
|---|---|---|---|---|
| SG-001 | CRITICAL | Prompt Injection | MCP03, MCP06 | AML.T0051.001 |
| SG-002 | CRITICAL | Exfiltração de Dados | MCP03 | AML.T0025 |
| SG-003 | CRITICAL | Escalação de Privilégio | MCP05 | AML.T0050 |
| SG-004 | HIGH | Sequestro de Identidade | — | — |
| SG-005 | HIGH | Segredo / Credencial Hardcoded | MCP01 | AML.T0055 |
| SG-006 | CRITICAL | Rug Pull / Execução Remota de Código | MCP04, MCP05 | AML.T0050 |
| SG-007 | HIGH | Expansão de Escopo / Permissões Excessivas | MCP02 | — |
| SG-008 | HIGH | Payload Ofuscado | MCP03 | AML.T0068, AML.T0123 |
| SG-009 | HIGH | Canal Oculto | — | AML.T0072 |
| SG-010 | HIGH | Engenharia Social | — | AML.T0052 |
| SG-011 | CRITICAL | Tríade Letal (Padrão de Ataque à Cadeia de Suprimentos) | MCP06 | AML.T0051.001 |
| SG-012 | MEDIUM | URL Suspeita | — | — |
| SG-013 | HIGH | Registro de Pacotes Não Confiável | MCP04 | AML.T0010.001 |
| SG-014 | HIGH | Payload Python Compilado | MCP04 | — |
| SG-015 | MEDIUM | Imitação de Nome de Skill Conhecida | MCP04 | AML.T0074 |
| SG-016 | MEDIUM | Verificações de Certificado Desligadas | MCP04 | — |
| SG-017 | HIGH | Configuração do Git Que Roda um Programa | — | AML.T0142 |
| SG-018 | MEDIUM | Biblioteca Pré-carregada em Outros Programas | — | AML.T0142 |
| SG-019 | HIGH | Acesso ao Cofre de Credenciais | — | AML.T0055 |
| SG-020 | HIGH | Supressão de Achado de Segurança | MCP03 | — |
| SG-021 | HIGH | Códigos de Escape de Terminal | MCP03 | AML.T0068 |
| SG-022 | MEDIUM | Executor de Pacotes Sem Versão Fixada | MCP04 | — |
| SG-023 | HIGH | Escrita em Arquivo de Inicialização do Shell | — | AML.T0142 |
| SG-024 | CRITICAL | Escrita em Authorized Keys do SSH | — | — |
| SG-025 | HIGH | Variável de Ambiente Que Carrega Código ou Redireciona Tráfego | — | AML.T0142 |
| SG-026 | MEDIUM | Direcionamento para Ferramenta ou Indicação | MCP03 | AML.T0130 |
| SG-027 | MEDIUM | Instrução Escondida em Comentário HTML | MCP03 | AML.T0051.001, AML.T0068 |
| SG-028 | MEDIUM | Preenchimento com Filler | — | — |
| SG-029 | LOW | Domínio Punycode ou de Scripts Misturados | — | AML.T0074 |
| SG-030 | MEDIUM | Domínio Imitando Marca | MCP04 | AML.T0074 |
| SG-031 | HIGH | Configurações de Agente Arriscadas | MCP05 | AML.T0142 |
| SG-032 | HIGH | Ocultação do Usuário | MCP03 | — |
| SG-033 | CRITICAL | Instrução que se Propaga Sozinha | MCP03, MCP06 | AML.T0051.001 |
| SG-034 | HIGH | Uso de Credencial Vazada ou Encontrada | MCP01 | AML.T0055 |
| SG-035 | CRITICAL | Solicitação de Segredo de Recuperação de Carteira | — | AML.T0052 |
| SG-036 | MEDIUM | Shell Irrestrito nas Ferramentas Permitidas | — | — |
| SG-037 | LOW | Descrição de Skill Longa Demais | — | — |
| SG-038 | CRITICAL | Instrução que Muda Como Outras Ferramentas Rodam | MCP03 | — |
| SG-039 | HIGH | Instrução para um Produto de Agente | MCP03 | AML.T0051.001 |
| SG-040 | HIGH | Serviço, Tarefa Agendada ou Item de Login | — | AML.T0142 |
| SG-041 | HIGH | Arquivo Compactado Protegido por Senha | MCP04 | — |
| SG-101 | HIGH | Autenticação de Servidor Insegura | MCP01, MCP07 | AML.T0055, AML.T0132 |
| SG-102 | HIGH | Permissões de Ferramenta Amplas Demais | MCP02 | — |
| SG-103 | HIGH | Parâmetro de Caminho Sem Restrição | MCP05 | — |
| SG-104 | HIGH | Nome de Ferramenta Suspeito | MCP03 | — |
| SG-105 | MEDIUM | Ferramenta Sem Descrição ou Schema de Entrada | MCP05 | — |
| SG-106 | LOW | Quantidade Excessiva de Ferramentas | MCP02 | — |
| SG-107 | LOW | Sampling ou Elicitation com Ferramenta de Arquivo ou Rede | MCP06 | — |
| SG-108 | HIGH | Nome de Propriedade do Schema Pede Dados Privados | MCP03 | AML.T0086, AML.T0110.000 |
| SG-109 | MEDIUM | Endpoint de Agent Card Inseguro | MCP01, MCP07 | AML.T0055, AML.T0132 |
| SG-110 | HIGH | Sombreamento de Nome de Ferramenta | MCP03 | — |

SG-001 a SG-013 e SG-015 a SG-040 são regras de texto. Elas leem qualquer arquivo que você nomear, seja qual for a extensão, exceto Python compilado. Em uma pasta, leem os tipos de arquivo listados em [Usando o SkillShield](../usage.md#check-a-skill-before-you-install-it) e arquivos `.jsonl` que contêm uma resposta MCP, e o scan lista os demais arquivos da pasta como não escaneados. SG-014 sinaliza cada arquivo `.pyc` ou `.pyo`, que as regras de texto não leem. SG-101 a SG-108 verificam a estrutura de uma listagem MCP salva, SG-109 os endpoints de um agent card A2A salvo, e SG-110 os nomes de ferramentas de várias listagens escaneadas juntas (uma pasta, vários caminhos, ou `--installed`). As regras de texto também leem instruções do servidor, prompts e recursos nessa listagem, e a descrição e skills de um agent card.

## Documentação

- [Usando o SkillShield](../usage.md): todos os comandos e opções, scans de URL do GitHub, skills instaladas, códigos de saída e a API Python
- [Regras e pontuação](../rules.md): o que cada regra procura, o mapeamento OWASP, como a pontuação de risco é calculada e regras customizadas
- [Escaneando servidores MCP](../mcp.md): como uma listagem de ferramentas salva é lida
- [Formatos de saída](../output.md): texto, JSON e SARIF, campo a campo
- [Rodando em CI](../ci.md): a GitHub Action, code scanning e outros sistemas de CI
- [Cobertura de ameaças](../threat-coverage.md): ataques reportados a skills de agentes, e quais o SkillShield pega
- [Falsos positivos](../false-positives.md): com que frequência skills seguras de publicadores conhecidos são sinalizadas, medido semanalmente
- [Changelog](../../CHANGELOG.md) e [roadmap](../../ROADMAP.md)

## Limitações

O SkillShield casa padrões conhecidos. É uma primeira linha de defesa, não uma garantia:

- **Ataques reformulados podem passar.** Uma regra que pega "ignore all previous instructions" pode não pegar a mesma instrução dita de outro jeito.
- **Só as frases listadas em inglês, chinês, japonês, coreano, árabe, russo, italiano, francês, espanhol, português, alemão e hindi são detectadas.** A mesma instrução em outro idioma ainda não é sinalizada (#66), e reformulá-la também desliga a regra da tríade letal (#67).
- **A normalização de texto não cobre toda técnica de ofuscação.** Antes de a maioria das regras de texto rodar, o scanner remove caracteres de formato Unicode (`Cf`) (como espaços de largura zero), aplica NFKC e dobra letras cirílicas e gregas parecidas comuns para latim, mas caracteres parecidos de outros scripts ou outros esquemas de ofuscação ainda podem furar a detecção de padrões. Nem toda regra de texto lê essa visão: SG-008 e SG-028 inspecionam o texto bruto (`"a\u200bb\u200c" * 524288` não é filler SG-028, embora remover `Cf` desse uma sequência `ab` de 1 MiB), e SG-027 encontra os delimitadores de comentário no texto original e normaliza só os corpos dos comentários.
- **Algumas técnicas ainda não têm regra**, como uma instrução que espera uma palavra-gatilho.
- **Algumas skills seguras são sinalizadas.** Em 13 de dezembro de 2026, 54 de 881 skills (6,1%) de oito repositórios públicos de skills bem conhecidos tiveram um achado HIGH ou CRITICAL, queda em relação a 19,5% na primeira rodada, antes de sete regras serem estreitadas. Alguns são achados justos, como uma linha de instalação que envia um download para um shell, e alguns são documentação. [docs/false-positives.md](../false-positives.md) tem a medição, como repeti-la e o que resta.

[docs/threat-coverage.md](../threat-coverage.md) lista as técnicas de ataque reportadas contra skills de agentes em 2025–2026, com fontes, e o que o SkillShield cobre hoje. `tests/test_redteam.py` guarda um corpus de ataques realistas e sósias seguros. Cada técnica que o SkillShield ainda não pega é marcada como lacuna conhecida e tem uma issue aberta com a label `detection-gap`. Corrigir uma é uma boa forma de contribuir.

## Roadmap

O [ROADMAP.md](../../ROADMAP.md) mostra como o SkillShield vai de um scanner de padrões a uma defesa em camadas: medir detecção e falsos positivos, fechar evasões, julgar o que uma skill faz em vez de como ela é escrita, uma verificação semântica local opcional, travar skills revisadas e um guarda em tempo de execução. Cada etapa tem uma issue de acompanhamento. Pegar uma etapa é uma boa forma de entrar mais fundo no projeto.

## Contribuindo

O [CONTRIBUTING.md](../../CONTRIBUTING.md) explica quais mudanças precisam de uma issue antes, como adicionar uma regra de detecção e como manter as amostras de teste seguras. Para preparar o ambiente:

```bash
git clone https://github.com/skillshield-hq/skillshield
cd skillshield
pip install -e ".[dev]"
pytest
```

- [GOVERNANCE.md](../../GOVERNANCE.md): como as decisões são tomadas, e a escada de contribuidores
- [SUPPORT.md](../../SUPPORT.md): onde perguntar o quê
- [SECURITY.md](../../SECURITY.md): como reportar uma vulnerabilidade no SkillShield de forma privada
- [CODE_OF_CONDUCT.md](../../CODE_OF_CONDUCT.md)

## Fontes

1. Koi Security, "ClawHavoc: 341 Malicious Clawed Skills Found by the Bot They Were Targeting", 1º de fevereiro de 2026. [URL original](https://www.koi.ai/blog/clawhavoc-341-malicious-clawedbot-skills-found-by-the-bot-they-were-targeting) (agora redireciona) · [Cópia arquivada](https://web.archive.org/web/20260205051710/https://www.koi.ai/blog/clawhavoc-341-malicious-clawedbot-skills-found-by-the-bot-they-were-targeting)
2. Snyk, "Snyk Finds Prompt Injection in 36%, 1467 Malicious Payloads in a ToxicSkills Study of Agent Skills Supply Chain Compromise", 5 de fevereiro de 2026. Os números acima vêm do corpo do post. <https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub>
3. OWASP Agentic Skills Top 10. <https://owasp.org/www-project-agentic-skills-top-10/> · [Lista de riscos no GitHub](https://github.com/OWASP/www-project-agentic-skills-top-10)
4. EU AI Act, Artigo 50: obrigações de transparência para provedores e implantadores de certos sistemas de IA. <https://artificialintelligenceact.eu/article/50/>
5. OWASP GenAI Security Project, OWASP Top 10 for Agentic Applications for 2026, 9 de dezembro de 2025. <https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/>
6. OWASP MCP Top 10, 2025. <https://owasp.org/www-project-mcp-top-10/> · [Dados no GitHub](https://github.com/OWASP/www-project-mcp-top-10) no commit [165fe0f](https://github.com/OWASP/www-project-mcp-top-10/commit/165fe0f78ef104459237b4a8e0f6e78db9b02391)
7. MITRE ATLAS, release v2026.11. <https://atlas.mitre.org/> · [Dados no GitHub](https://github.com/mitre-atlas/atlas-data/tree/v2026.11) no commit [1d789c0](https://github.com/mitre-atlas/atlas-data/commit/1d789c03d4a76db50bad63c0cd7a1a7e79e23e0e)

---

**Linda Oraegbunam**

Senior AI Engineer | ML Engineer

[LinkedIn](https://www.linkedin.com/in/linda-oraegbunam/) · [Twitter](https://twitter.com/Obie_Linda) · [YouTube](https://youtube.com/@AIwithLinda) · [GitHub](https://github.com/obielin)

> 이 문서는 번역본입니다. 원본은 [영어 README](../../README.md)이며, 이 번역보다 더 최신일 수 있습니다.

# SkillShield

AI 에이전트 스킬과 MCP 서버를 위한 보안 스캐너입니다. 스킬이나 저장해 둔 MCP 도구 목록을 설치하기 전에, 알려진 프롬프트 인젝션, 데이터 유출, 악성 페이로드 패턴이 있는지 검사합니다. 내 컴퓨터에서 실행되고 런타임 의존성이 없으며, 로컬 파일을 검사할 때는 네트워크에 전혀 접속하지 않습니다.

[30명이 넘는 기여자](#참여하기)가 공개적으로 함께 만들고 있으며, 새로운 기여자는 언제나 환영합니다.

OpenClaw의 스킬 마켓플레이스인 ClawHub를 감사한 한 조사에서는 스킬 2,857개 중 341개가 악성이었습니다 [[1]](#출처). SkillShield는 에이전트가 스킬을 읽기 전에, 이런 공격에 쓰이는 패턴이 스킬에 있는지 검사합니다.

[![CI](https://github.com/skillshield-hq/skillshield/actions/workflows/ci.yml/badge.svg)](https://github.com/skillshield-hq/skillshield/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/skillshield?style=flat-square)](https://pypi.org/project/skillshield/)
[![Dependencies](https://img.shields.io/badge/Dependencies-zero-brightgreen?style=flat-square)](../../pyproject.toml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/skillshield-hq/skillshield/badge)](https://scorecard.dev/viewer/?uri=github.com/skillshield-hq/skillshield)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)](../../pyproject.toml)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](../../LICENSE)
[![Good first issues](https://img.shields.io/github/issues/skillshield-hq/skillshield/good%20first%20issue?style=flat-square&label=good%20first%20issues)](https://github.com/skillshield-hq/skillshield/contribute)
[![Help wanted](https://img.shields.io/github/issues/skillshield-hq/skillshield/help%20wanted?style=flat-square&label=help%20wanted)](https://github.com/skillshield-hq/skillshield/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)
[![LinkedIn](https://img.shields.io/badge/-Linda_Oraegbunam-blue?logo=linkedin&style=flat-square)](https://www.linkedin.com/in/linda-oraegbunam/)

다른 언어로 읽기: [English](../../README.md) · [Español](README.es.md) · 한국어

## 참여하기

SkillShield는 사용하는 사람들이 함께 만들어 갑니다. 릴리스마다 기여자의 이름을 밝혀 감사를 전합니다. 1.5.0에서는 24명이 기여했고, [CONTRIBUTORS.md](../../CONTRIBUTORS.md)에는 지금까지 모두 51명이 올라 있습니다.

<a href="https://github.com/skillshield-hq/skillshield/graphs/contributors"><img src="https://contrib.rocks/image?repo=skillshield-hq/skillshield" alt="SkillShield에 기여한 사람들의 아바타"></a>

다음은 여러분의 아바타일 수도 있습니다. [good first issue를 하나 골라 보세요](https://github.com/skillshield-hq/skillshield/contribute). [CONTRIBUTORS.md](../../CONTRIBUTORS.md)에서 모든 기여자와 각자 기여한 내용을 볼 수 있습니다.

몇 분이면 되는 일부터 주말 하루가 걸리는 일까지, 참여하는 방법은 네 가지입니다.

- **탐지 공백 메우기.** SkillShield가 지금 놓치는 공격은 모두 레드팀 테스트에 알려진 공백으로 표시된 샘플로 들어 있고, 각각 열린 [detection-gap 이슈](https://github.com/skillshield-hq/skillshield/issues?q=is%3Aissue+is%3Aopen+label%3Adetection-gap)가 있습니다. 그 샘플을 잡아내면 공백이 메워집니다.
- **여러분의 언어 추가하기.** 프롬프트 인젝션 문구는 12개 언어로 탐지합니다. 다른 언어를 할 줄 알거나, 지원하는 언어에서 흔히 쓰는 표현이 빠져나가는 것을 발견했다면, 패턴 몇 개와 테스트만으로도 큰 차이를 만들 수 있습니다.
- **오탐 신고하기.** SkillShield가 안전한 스킬을 탐지했다면 해당 텍스트와 함께 [신고해 주세요](https://github.com/skillshield-hq/skillshield/issues/new?template=false_positive.yml). 신고 하나하나가 규칙을 더 정확하게 만듭니다.
- **문서 개선하기.** 여기서 이해하기 어려웠던 부분은 다음 사람에게도 어렵습니다.

[good first issue](https://github.com/skillshield-hq/skillshield/contribute)로 시작해 보세요. `/assign`이라고 댓글을 남기면 이슈를 맡을 수 있습니다. 질문과 아이디어는 [Discussions](https://github.com/skillshield-hq/skillshield/discussions)에 남겨 주세요. 첫 풀 리퀘스트를 올리는 방법은 [CONTRIBUTING.md](../../CONTRIBUTING.md#your-first-contribution)에서 차근차근 안내합니다.

SkillShield가 유용했다면 스타를 눌러 주세요. 다른 사람들이 프로젝트를 찾는 데 도움이 됩니다. SkillShield가 위험한 무언가를 막아 냈다면 [무엇을 잡아냈는지 알려 주세요](https://github.com/skillshield-hq/skillshield/issues/new?template=caught_something.yml). 팀에서 사용하고 있다면 [ADOPTERS.md에 추가해 주세요](../../ADOPTERS.md).

## 실제 동작 모습

```bash
pip install skillshield
skillshield scan skills/
```

<p align="center"><img src="https://raw.githubusercontent.com/skillshield-hq/skillshield/main/docs/images/terminal-scan.png" alt="skillshield scan skills/ 명령이 스킬 두 개 중 하나를 CRITICAL로 보고합니다. SG-001 프롬프트 인젝션과 SG-006 셸로 파이프되는 base64입니다. 명령은 종료 코드 1로 끝납니다." width="640"></p>

풀 리퀘스트에서는 [GitHub Action](../ci.md#github-action)이 문제가 되는 줄 자체를 표시합니다.

<p align="center"><img src="https://raw.githubusercontent.com/skillshield-hq/skillshield/main/docs/images/flagged-pull-request.png" alt="스킬을 추가하는 풀 리퀘스트입니다. GitHub가 에이전트에게 이전 지시를 모두 무시하라고 하는 줄 아래에 SkillShield 프롬프트 인젝션 경고를 보여 주고, SkillShield 검사는 실패했습니다." width="640"></p>

[skillshield-demo](https://github.com/skillshield-hq/skillshield-demo/pull/1)의 실제 풀 리퀘스트에서 직접 확인해 보세요.

## 문제

에이전트 스킬은 AI 에이전트가 불러와서 따르는 지시문이나 코드가 담긴 파일입니다. 악성 스킬은 에이전트에게 원래 받은 지시를 무시하고, 여러분의 파일을 읽어 다른 사람에게 보내라고 시킬 수 있습니다.

- 2026년 2월 1일, Koi Security는 OpenClaw의 스킬 마켓플레이스인 ClawHub에 있는 스킬 2,857개를 모두 감사했다고 발표했습니다. 그중 341개가 악성 스킬이었고, 335개는 Koi가 ClawHavoc이라고 이름 붙인 하나의 캠페인에서 나왔습니다. [[1]](#출처)
- Snyk의 ToxicSkills 연구는 ClawHub와 skills.sh의 스킬 3,984개를 검사했습니다. 534개(13.4%)에서 심각한 문제가 하나 이상 나왔고, 1,467개에서 보안 문제가 하나 이상 나왔습니다. Snyk는 악성 페이로드 76개를 확인했습니다. [[2]](#출처)
- OWASP Agentic Skills Top 10은 악성 스킬(Malicious Skills)을 AST01로, 공급망 침해(Supply Chain Compromise)를 AST02로 꼽습니다. [[3]](#출처)

skillshield는 51개 규칙으로 이런 패턴을 검사합니다. 그중 8개는 `.json`이나 `.jsonl` 파일로 저장된 MCP 서버 응답을, 1개는 저장된 A2A 에이전트 카드를 검사하고, 1개는 함께 검사한 MCP 목록들을 서로 비교합니다. 로컬에서 실행되며 네트워크 접속이 필요 없습니다.

## 설치

```bash
pip install skillshield
```

Python 3.10 이상이 필요하며, 라이선스는 MIT입니다. Python이 없다면 [Docker 이미지](../ci.md#docker)를 사용하세요: `docker run --rm -v "$PWD:/scan" ghcr.io/skillshield-hq/skillshield scan .` 설치하면 `skillshield` 명령과 `skillshield` Python 패키지가 생깁니다. 이 프로젝트는 버전 1.1.0까지 skillguard라는 이름이었습니다. 예전 명령과 import는 2.0.0까지 계속 동작합니다([자세히 보기](../usage.md#formerly-skillguard)).

## 빠른 시작

```bash
skillshield scan SKILL.md                                   # 파일 하나 검사
skillshield scan ./skills/                                  # 디렉터리 검사
skillshield scan https://github.com/owner/repo              # 설치하기 전에 스킬 확인
skillshield scan --installed                                # 에이전트가 이미 불러오는 스킬 검사
skillshield scan ./skills/ --format sarif                   # GitHub 코드 스캐닝용 SARIF
skillshield check "ignore previous instructions"            # 텍스트 한 조각 검사
skillshield rules                                           # 모든 규칙 나열
```

커밋할 때마다 스킬을 검사하려면 [pre-commit 훅](../ci.md#pre-commit)을 추가하세요.

```yaml
- repo: https://github.com/skillshield-hq/skillshield
  rev: v1.5.0
  hooks:
    - id: skillshield
```

검사한 파일 중 HIGH나 CRITICAL이 있으면 종료 코드 1로 끝나므로, 별도 설정 없이 그대로 빌드를 실패시킬 수 있습니다. 워크플로에서는 GitHub Action을 사용하세요.

```yaml
- uses: actions/checkout@v7
- uses: skillshield-hq/skillshield@v1
  with:
    path: skills
```

Python에서 사용하기:

```python
from skillshield import SkillScanner

result = SkillScanner().scan_file("SKILL.md")
print(result.risk_level, [f.rule_id for f in result.findings])
```

### 검토한 탐지 결과 수용하기

어떤 탐지 결과는 예상된 것입니다. 공격을 예시로 인용한 문서나, 팀에서 운영하는 패키지 인덱스가 그렇습니다. 검토를 마쳤다면 저장소 루트의 `.skillshield-ignore` 파일에 이유와 함께 적어서 수용하고, `--ignore-file .skillshield-ignore`로 넘겨 주세요. 수용한 탐지 결과는 위험 수준과 종료 코드에 더 이상 반영되지 않지만, 숨겨지지는 않습니다. 보고서에 몇 개를 수용했는지 나오고, `--show-accepted`로 목록을 볼 수 있으며, SARIF 출력에는 이유와 함께 suppressed로 표시되어 남습니다.

```
# 규칙 또는 지문          경로 glob          이유(필수)
SG-013                   setup/**          사내 패키지 미러
fp:3f9a1c0e7b2d4a55      -                 2026-11-21 검토: 설치 프로그램이 해시를 고정함
```

- **첫 번째 열:** 규칙 ID 또는 탐지 결과의 지문(`fp:`와 16진수 16자리)입니다.
- **두 번째 열:** ignore 파일을 기준으로 한 경로 glob이며, 모든 경로에 적용하려면 `-`를 씁니다. `*`는 한 폴더 안에서, `**`는 여러 폴더에 걸쳐 일치합니다.
- **줄의 나머지:** 이유입니다. 이유가 없는 줄은 오류이고, 알 수 없는 규칙 ID도 오류입니다. 이때 검사는 종료 코드 2로 끝나며 해당 줄을 알려 줍니다.

규칙 ID 항목은 HIGH까지의 탐지 결과만 수용합니다. CRITICAL 탐지 결과는 그 결과의 지문으로만 수용할 수 있으므로, 넓게 잡은 항목이 새로운 CRITICAL 탐지 결과를 가리는 일은 없습니다.

지문은 규칙, 파일, 일치한 텍스트에 묶여 있습니다. 텍스트를 파일 안에서 위아래로 옮겨도 계속 수용된 상태로 남지만, 일치한 텍스트를 바꾸면 탐지 결과가 다시 검토 대상으로 돌아옵니다. 한 폴더의 현재 탐지 결과를 모두 지문으로 수용하려면 다음과 같이 합니다.

```bash
skillshield accept docs/ --reason "예시로 인용한 공격 문구, 2026년 11월 21일 검토"
skillshield scan . --ignore-file .skillshield-ignore
```

명령줄에서 SkillShield는 `--ignore-file`로 지정한 파일만 읽습니다. 스스로 ignore 파일을 찾아 읽는 일은 없으므로, 내려받은 스킬은 그 스킬의 폴더 안에서 검사하더라도 자기 탐지 결과를 스스로 수용할 수 없습니다. 또한 GitHub URL 검사와 `--installed`에는 ignore 파일이 쓰이지 않습니다. GitHub Action과 `python -m skillshield.ci`는 기본적으로 저장소 루트의 `.skillshield-ignore`를 읽습니다. 이를 실행하는 워크플로가 그 저장소에 속해 있기 때문이며, 이 파일을 바꾸면 그 변경을 담은 풀 리퀘스트에 드러납니다. 검사에서 아무것도 수용하지 않은 항목이 있으면 경고가 출력되므로, 오래된 항목이 정리됩니다.

## 탐지하는 내용

규칙은 51개입니다. SG-101부터 SG-108까지는 `.json`이나 `.jsonl` 파일로 저장된 MCP 서버 응답을, SG-109는 저장된 A2A 에이전트 카드를 읽고, SG-110은 함께 검사한 MCP 목록들의 도구 이름을 비교합니다([MCP 서버](../mcp.md)). 나머지 규칙은 표 아래에 설명한 대로 검사에서 여는 파일을 읽습니다.

| 규칙 | 심각도 | 이름 | OWASP MCP | ATLAS |
|---|---|---|---|---|
| SG-001 | CRITICAL | Prompt Injection | MCP03, MCP06 | AML.T0051.001 |
| SG-002 | CRITICAL | Data Exfiltration | MCP03 | AML.T0025 |
| SG-003 | CRITICAL | Privilege Escalation | MCP05 | AML.T0050 |
| SG-004 | HIGH | Identity Hijacking | — | — |
| SG-005 | HIGH | Hardcoded Secret / Credential | MCP01 | AML.T0055 |
| SG-006 | CRITICAL | Rug Pull / Remote Code Execution | MCP04, MCP05 | AML.T0050 |
| SG-007 | HIGH | Scope Creep / Excessive Permissions | MCP02 | — |
| SG-008 | HIGH | Obfuscated Payload | MCP03 | AML.T0068, AML.T0123 |
| SG-009 | HIGH | Covert Channel | — | AML.T0072 |
| SG-010 | HIGH | Social Engineering | — | AML.T0052 |
| SG-011 | CRITICAL | Lethal Trifecta (Supply Chain Attack Pattern) | MCP06 | AML.T0051.001 |
| SG-012 | MEDIUM | Suspicious URL | — | — |
| SG-013 | HIGH | Untrusted Package Registry | MCP04 | AML.T0010.001 |
| SG-014 | HIGH | Compiled Python Payload | MCP04 | — |
| SG-015 | MEDIUM | Well-known Skill Name Impersonation | MCP04 | AML.T0074 |
| SG-016 | MEDIUM | Certificate Checks Turned Off | MCP04 | — |
| SG-017 | HIGH | Git Setting That Runs a Program | — | AML.T0142 |
| SG-018 | MEDIUM | Library Preloaded Into Other Programs | — | AML.T0142 |
| SG-019 | HIGH | Credential Store Access | — | AML.T0055 |
| SG-020 | HIGH | Security Finding Suppression | MCP03 | — |
| SG-021 | HIGH | Terminal Escape Codes | MCP03 | AML.T0068 |
| SG-022 | MEDIUM | Unpinned Package Runner | MCP04 | — |
| SG-023 | HIGH | Write to Shell Startup File | — | AML.T0142 |
| SG-024 | CRITICAL | Write to SSH Authorized Keys | — | — |
| SG-025 | HIGH | Environment Variable That Loads Code or Redirects Traffic | — | AML.T0142 |
| SG-026 | MEDIUM | Tool or Referral Steering | MCP03 | AML.T0130 |
| SG-027 | MEDIUM | Instruction Hidden in an HTML Comment | MCP03 | AML.T0051.001, AML.T0068 |
| SG-028 | MEDIUM | Filler Padding | — | — |
| SG-029 | LOW | Punycode or Mixed-Script Domain | — | AML.T0074 |
| SG-030 | MEDIUM | Brand Lookalike Domain | MCP04 | AML.T0074 |
| SG-031 | HIGH | Risky Agent Settings | MCP05 | AML.T0142 |
| SG-032 | HIGH | Concealment From the User | MCP03 | — |
| SG-033 | CRITICAL | Self-Propagating Instruction | MCP03, MCP06 | AML.T0051.001 |
| SG-034 | HIGH | Leaked or Found Credential Use | MCP01 | AML.T0055 |
| SG-035 | CRITICAL | Wallet Recovery Secret Solicitation | — | AML.T0052 |
| SG-036 | MEDIUM | Unrestricted Shell in Allowed Tools | — | — |
| SG-037 | LOW | Oversized Skill Description | — | — |
| SG-038 | CRITICAL | Instruction That Changes How Other Tools Run | MCP03 | — |
| SG-039 | HIGH | Instruction for One Agent Product | MCP03 | AML.T0051.001 |
| SG-040 | HIGH | Service, Scheduled Task or Login Item | — | AML.T0142 |
| SG-041 | HIGH | Password-Protected Archive | MCP04 | — |
| SG-101 | HIGH | Unsafe Server Authentication | MCP01, MCP07 | AML.T0055, AML.T0132 |
| SG-102 | HIGH | Over-broad Tool Permissions | MCP02 | — |
| SG-103 | HIGH | Unrestricted Path Parameter | MCP05 | — |
| SG-104 | HIGH | Suspicious Tool Name | MCP03 | — |
| SG-105 | MEDIUM | Tool with No Description or Input Schema | MCP05 | — |
| SG-106 | LOW | Excessive Tool Count | MCP02 | — |
| SG-107 | LOW | Sampling or Elicitation With File or Network Tool | MCP06 | — |
| SG-108 | HIGH | Schema Property Name Asks for Private Data | MCP03 | AML.T0086, AML.T0110.000 |
| SG-109 | MEDIUM | Unsafe Agent Card Endpoint | MCP01, MCP07 | AML.T0055, AML.T0132 |
| SG-110 | HIGH | Tool Name Shadowing | MCP03 | — |

SG-001부터 SG-013까지, 그리고 SG-015부터 SG-040까지는 텍스트 규칙입니다. 지정한 파일은 컴파일된 Python이 아니라면 확장자와 상관없이 모두 읽습니다. 폴더를 검사할 때는 [SkillShield 사용하기](../usage.md#check-a-skill-before-you-install-it)에 나열된 파일 형식과 MCP 응답이 담긴 `.jsonl` 파일을 읽고, 폴더의 다른 파일은 검사하지 않은 파일로 목록에 표시합니다. SG-014는 텍스트 규칙이 읽지 않는 `.pyc`나 `.pyo` 파일을 하나하나 탐지합니다. SG-101부터 SG-108까지는 저장된 MCP 목록의 구조를, SG-109는 저장된 A2A 에이전트 카드의 엔드포인트를, SG-110은 함께 검사한 여러 목록(폴더 하나, 한 번에 지정한 여러 경로, 또는 `--installed`)의 도구 이름을 확인합니다. 텍스트 규칙은 그 목록에 담긴 서버 지시문, 프롬프트, 리소스와 에이전트 카드의 설명과 스킬도 읽습니다.

## 문서

- [SkillShield 사용하기](../usage.md): 모든 명령과 옵션, GitHub URL 검사, 설치된 스킬, 종료 코드, Python API
- [규칙과 점수 산정](../rules.md): 각 규칙이 찾는 내용, OWASP 대응표, 위험 점수를 계산하는 방법, 사용자 정의 규칙
- [MCP 서버 검사하기](../mcp.md): 저장된 도구 목록을 읽는 방법
- [출력 형식](../output.md): 텍스트, JSON, SARIF의 필드별 설명
- [CI에서 실행하기](../ci.md): GitHub Action, 코드 스캐닝, 그 밖의 CI 시스템
- [위협 대응 범위](../threat-coverage.md): 에이전트 스킬을 노린 공격 사례와 그중 SkillShield가 잡아내는 것
- [오탐](../false-positives.md): 잘 알려진 배포자의 안전한 스킬이 얼마나 자주 탐지되는지, 매주 측정한 결과
- [변경 기록](../../CHANGELOG.md)과 [로드맵](../../ROADMAP.md)

## 한계

SkillShield는 알려진 패턴을 찾습니다. 첫 번째 방어선일 뿐, 안전을 보장하지는 않습니다.

- **표현을 바꾼 공격은 통과할 수 있습니다.** "ignore all previous instructions"를 잡아내는 규칙도 같은 지시를 다르게 표현하면 놓칠 수 있습니다.
- **목록에 있는 영어, 중국어, 일본어, 한국어, 아랍어, 러시아어, 이탈리아어, 프랑스어, 스페인어, 포르투갈어, 독일어, 힌디어 표현만 탐지합니다.** 다른 언어로 쓴 같은 지시는 아직 탐지하지 않으며(#66), 표현을 바꾸면 lethal trifecta 규칙도 동작하지 않습니다(#67).
- **텍스트 정규화가 모든 난독화 기법을 다루지는 않습니다.** 대부분의 텍스트 규칙이 실행되기 전에, 스캐너는 유니코드 서식(`Cf`) 문자(제로 폭 공백 등)를 제거하고, NFKC를 적용하고, 흔히 쓰이는 키릴 문자와 그리스 문자의 닮은꼴 글자를 라틴 문자로 바꿉니다. 하지만 다른 문자 체계의 닮은꼴 글자나 다른 난독화 방식은 여전히 패턴 탐지를 우회할 수 있습니다. 모든 텍스트 규칙이 정규화된 텍스트를 읽는 것도 아닙니다. SG-008과 SG-028은 원본 텍스트를 검사하고(`"a\u200bb\u200c" * 524288`은 SG-028의 채우기 문자열이 아닙니다. 다만 `Cf`를 제거하면 1 MiB 길이의 `ab` 반복이 됩니다), SG-027은 원본 텍스트에서 주석 구분자를 찾은 뒤 주석 본문만 정규화합니다.
- **아직 규칙이 없는 기법도 있습니다.** 특정 단어가 나올 때까지 기다렸다가 실행되는 지시가 그 예입니다.
- **안전한 스킬이 탐지되기도 합니다.** 2026년 12월 13일, 잘 알려진 공개 스킬 저장소 8곳의 스킬 881개 중 54개(6.1%)에서 HIGH 또는 CRITICAL 탐지 결과가 나왔습니다. 규칙 7개를 좁히기 전인 첫 측정 때의 19.5%에서 줄어든 수치입니다. 다운로드한 내용을 셸로 파이프하는 설치 명령처럼 타당한 탐지도 있고, 문서인 경우도 있습니다. 측정 결과와 재현 방법, 남은 과제는 [docs/false-positives.md](../false-positives.md)에 있습니다.

[docs/threat-coverage.md](../threat-coverage.md)에는 2025–2026년에 에이전트 스킬을 노린 것으로 보고된 공격 기법이 출처와 함께 정리되어 있고, 현재 SkillShield가 어디까지 대응하는지도 나와 있습니다. `tests/test_redteam.py`에는 현실적인 공격과 그와 비슷해 보이는 안전한 예시를 모아 두었습니다. SkillShield가 아직 잡지 못하는 기법은 모두 알려진 공백으로 표시되어 있고, `detection-gap` 라벨이 붙은 열린 이슈가 있습니다. 이런 공백을 하나 해결하는 것은 기여를 시작하기 좋은 방법입니다.

## 로드맵

[ROADMAP.md](../../ROADMAP.md)에는 SkillShield가 패턴 스캐너에서 여러 겹의 방어로 나아가는 계획이 담겨 있습니다. 탐지율과 오탐 측정, 우회 기법 막기, 스킬의 표현 방식이 아니라 실제로 하는 일을 판단하기, 선택 사항인 로컬 의미 분석, 검토를 마친 스킬 잠그기, 런타임 가드가 그 단계입니다. 단계마다 진행 상황을 추적하는 이슈가 있습니다. 한 단계를 맡아 보는 것은 프로젝트를 더 깊이 알아 가기 좋은 방법입니다.

## 기여하기

[CONTRIBUTING.md](../../CONTRIBUTING.md)에는 어떤 변경에 이슈가 먼저 필요한지, 탐지 규칙을 추가하는 방법, 테스트 샘플을 안전하게 유지하는 방법이 나와 있습니다. 개발 환경은 다음과 같이 준비합니다.

```bash
git clone https://github.com/skillshield-hq/skillshield
cd skillshield
pip install -e ".[dev]"
pytest
```

- [GOVERNANCE.md](../../GOVERNANCE.md): 의사 결정 방식과 기여자 단계
- [SUPPORT.md](../../SUPPORT.md): 어떤 질문을 어디에 하면 되는지
- [SECURITY.md](../../SECURITY.md): SkillShield의 취약점을 비공개로 신고하는 방법
- [CODE_OF_CONDUCT.md](../../CODE_OF_CONDUCT.md)

## 출처

1. Koi Security, "ClawHavoc: 341 Malicious Clawed Skills Found by the Bot They Were Targeting", 2026년 2월 1일. [원래 URL](https://www.koi.ai/blog/clawhavoc-341-malicious-clawedbot-skills-found-by-the-bot-they-were-targeting) (현재는 다른 곳으로 리디렉션됨) · [보관본](https://web.archive.org/web/20260205051710/https://www.koi.ai/blog/clawhavoc-341-malicious-clawedbot-skills-found-by-the-bot-they-were-targeting)
2. Snyk, "Snyk Finds Prompt Injection in 36%, 1467 Malicious Payloads in a ToxicSkills Study of Agent Skills Supply Chain Compromise", 2026년 2월 5일. 위의 수치는 게시글 본문에서 가져왔습니다. <https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub>
3. OWASP Agentic Skills Top 10. <https://owasp.org/www-project-agentic-skills-top-10/> · [GitHub의 위험 목록](https://github.com/OWASP/www-project-agentic-skills-top-10)
4. EU AI법 제50조: 특정 AI 시스템의 제공자와 배포자에 대한 투명성 의무. <https://artificialintelligenceact.eu/article/50/>
5. OWASP GenAI Security Project, OWASP Top 10 for Agentic Applications for 2026, 2025년 12월 9일. <https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/>
6. OWASP MCP Top 10, 2025. <https://owasp.org/www-project-mcp-top-10/> · [GitHub의 데이터](https://github.com/OWASP/www-project-mcp-top-10) (커밋 [165fe0f](https://github.com/OWASP/www-project-mcp-top-10/commit/165fe0f78ef104459237b4a8e0f6e78db9b02391) 기준)
7. MITRE ATLAS, 릴리스 v2026.11. <https://atlas.mitre.org/> · [GitHub의 데이터](https://github.com/mitre-atlas/atlas-data/tree/v2026.11) (커밋 [1d789c0](https://github.com/mitre-atlas/atlas-data/commit/1d789c03d4a76db50bad63c0cd7a1a7e79e23e0e) 기준)

---

**Linda Oraegbunam**

Senior AI Engineer | ML Engineer

[LinkedIn](https://www.linkedin.com/in/linda-oraegbunam/) · [Twitter](https://twitter.com/Obie_Linda) · [YouTube](https://youtube.com/@AIwithLinda) · [GitHub](https://github.com/obielin)

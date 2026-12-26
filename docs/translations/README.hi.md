> [अंग्रेज़ी README](../../README.md) मूल दस्तावेज़ है और वह इस अनुवाद से अधिक अद्यतन हो सकता है।

# SkillShield

AI एजेंट skills और MCP सर्वरों के लिए सुरक्षा स्कैनर। यह किसी skill या सहेजी गई MCP tool सूची में ज्ञात prompt-injection, data-exfiltration और malicious-payload पैटर्न खोजता है, इससे पहले कि आप उसे इंस्टॉल करें। यह आपकी मशीन पर चलता है, इसकी कोई runtime dependency नहीं है, और किसी स्थानीय फ़ाइल को स्कैन करने पर यह कभी नेटवर्क का उपयोग नहीं करता।

<a id="join-in"></a>
[30+ योगदानकर्ताओं](#join-in) ने इसे खुले में बनाया है, और नए लोगों का हमेशा स्वागत है।

ClawHub, OpenClaw skill marketplace, के एक ऑडिट में 2,857 में से 341 skills malicious पाई गईं [[1]](#sources)। SkillShield किसी skill में उन पैटर्नों की जाँच करता है जो इस तरह के हमलों के पीछे होते हैं, इससे पहले कि कोई एजेंट उसे पढ़े।

[![CI](https://github.com/skillshield-hq/skillshield/actions/workflows/ci.yml/badge.svg)](https://github.com/skillshield-hq/skillshield/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/skillshield?style=flat-square)](https://pypi.org/project/skillshield/)
[![Dependencies](https://img.shields.io/badge/Dependencies-zero-brightgreen?style=flat-square)](../../pyproject.toml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/skillshield-hq/skillshield/badge)](https://scorecard.dev/viewer/?uri=github.com/skillshield-hq/skillshield)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)](../../pyproject.toml)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](../../LICENSE)
[![Good first issues](https://img.shields.io/github/issues/skillshield-hq/skillshield/good%20first%20issue?style=flat-square&label=good%20first%20issues)](https://github.com/skillshield-hq/skillshield/contribute)
[![Help wanted](https://img.shields.io/github/issues/skillshield-hq/skillshield/help%20wanted?style=flat-square&label=help%20wanted)](https://github.com/skillshield-hq/skillshield/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)
[![LinkedIn](https://img.shields.io/badge/-Linda_Oraegbunam-blue?logo=linkedin&style=flat-square)](https://www.linkedin.com/in/linda-oraegbunam/)

भाषा: [English](../../README.md) · [Español](./README.es.md) · हिन्दी

## हिस्सा लें

SkillShield को उसके उपयोगकर्ता आकार देते हैं। हर release में योगदानकर्ताओं का नाम लिया जाता है: 1.5.0 में 24 लोगों ने कुछ भेजा, और [CONTRIBUTORS.md](../../CONTRIBUTORS.md) में कुल 51 लोगों का नाम दर्ज है।

<a href="https://github.com/skillshield-hq/skillshield/graphs/contributors"><img src="https://contrib.rocks/image?repo=skillshield-hq/skillshield" alt="SkillShield में योगदान देने वाले लोगों के अवतार"></a>

आपका अवतार भी यहाँ हो सकता है: [एक good first issue चुनें](https://github.com/skillshield-hq/skillshield/contribute)। [CONTRIBUTORS.md](../../CONTRIBUTORS.md) में सभी लोगों और उन्होंने जो भेजा उसकी सूची है।

चार तरीकों से जुड़ सकते हैं, कुछ मिनट से लेकर एक वीकेंड तक:

- **एक detection gap बंद करें।** हर हमला जिसे SkillShield अभी नहीं पकड़ता, red-team tests में एक sample है, जिस पर known gap का निशान है और एक खुला [detection-gap issue](https://github.com/skillshield-hq/skillshield/issues?q=is%3Aissue+is%3Aopen+label%3Adetection-gap) है। वह sample पकड़ लें तो gap बंद हो जाता है।
- **अपनी भाषा जोड़ें।** Prompt-injection वाक्यांश 12 भाषाओं में मिलाए जाते हैं। यदि आप कोई और भाषा जानते हैं, या किसी भाषा में कोई आम वाक्य-रचना दिखती है जो निकल जाती है, तो कुछ पैटर्न और tests बड़ा फ़र्क डालते हैं।
- **False positive की रिपोर्ट करें।** यदि SkillShield कोई सुरक्षित skill चिह्नित करता है, तो उसके text के साथ [रिपोर्ट करें](https://github.com/skillshield-hq/skillshield/issues/new?template=false_positive.yml)। हर रिपोर्ट नियमों को और सटीक बनाती है।
- **Docs सुधारें।** यदि यहाँ कुछ अस्पष्ट था, तो वह अगले व्यक्ति के लिए भी अस्पष्ट रहेगा।

[good first issue](https://github.com/skillshield-hq/skillshield/contribute) से शुरू करें और उसे अपने नाम करने के लिए `/assign` टिप्पणी करें। प्रश्न और विचार [Discussions](https://github.com/skillshield-hq/skillshield/discussions) में रखें। [CONTRIBUTING.md](../../CONTRIBUTING.md#your-first-contribution) आपके पहले pull request में मदद करता है।

यदि SkillShield आपके काम का है, तो एक star दूसरों को इसे ढूँढने में मदद करता है। यदि इसने कुछ हानिकारक रोका है, तो [हमें बताएँ कि उसने क्या पकड़ा](https://github.com/skillshield-hq/skillshield/issues/new?template=caught_something.yml)। यदि आपकी टीम इसका उपयोग करती है, तो [ADOPTERS.md](../../ADOPTERS.md) में अपना नाम जोड़ें।

## एक झलक

```bash
pip install skillshield
skillshield scan skills/
```

<p align="center"><img src="https://raw.githubusercontent.com/skillshield-hq/skillshield/main/docs/images/terminal-scan.png" alt="skillshield scan skills/ दो में से एक skill को CRITICAL बताता है: SG-001 prompt injection और SG-006 base64 को shell में पाइप किया गया। यह command exit 1 के साथ समाप्त होता है।" width="640"></p>

किसी pull request में, [GitHub Action](../ci.md#github-action) उसी लाइन को चिह्नित करता है:

<p align="center"><img src="https://raw.githubusercontent.com/skillshield-hq/skillshield/main/docs/images/flagged-pull-request.png" alt="एक pull request जो skill जोड़ता है। GitHub उस लाइन के नीचे SkillShield prompt injection चेतावनी दिखाता है जो एजेंट से पिछले सभी निर्देश अनदेखा करने को कहती है, और SkillShield check विफल हो गया है।" width="640"></p>

[skillshield-demo](https://github.com/skillshield-hq/skillshield-demo/pull/1) में एक लाइव pull request पर इसे आज़माएँ।

## समस्या

Agent skill निर्देशों या code की एक फ़ाइल है जिसे AI एजेंट लोड करता है और उसका पालन करता है। एक malicious skill एजेंट से कह सकती है कि वह अपने निर्देश अनदेखा करे, आपकी फ़ाइलें पढ़े और उन्हें किसी और को भेजे।

- 1 फ़रवरी 2026 को Koi Security ने रिपोर्ट किया कि उसने OpenClaw के skill marketplace ClawHub की सभी 2,857 skills का ऑडिट किया। उसे 341 malicious skills मिलीं। इनमें से 335 एक ही अभियान से थीं, जिसे उसने ClawHavoc नाम दिया। [[1]](#sources)
- Snyk के ToxicSkills अध्ययन ने ClawHub और skills.sh की 3,984 skills स्कैन कीं। 534 skills (13.4%) में कम से कम एक critical समस्या थी। 1,467 skills में कम से कम एक security समस्या थी। Snyk ने 76 malicious payloads की पुष्टि की। [[2]](#sources)
- OWASP Agentic Skills Top 10 में Malicious Skills को AST01 और Supply Chain Compromise को AST02 कहा गया है। [[3]](#sources)

SkillShield इन पैटर्नों की जाँच 51 rules से करता है, जिनमें से 8 उन MCP server replies के लिए हैं जो `.json` या `.jsonl` फ़ाइलों में सहेजी गई हों, 1 सहेजे गए A2A agent cards के लिए, और 1 उन MCP सूचियों की तुलना करता है जो एक साथ स्कैन की गईं। यह स्थानीय रूप से चलता है और इसे network access की ज़रूरत नहीं है।

## इंस्टॉल

```bash
pip install skillshield
```

Python 3.10 या उसके बाद का संस्करण, MIT लाइसेंस। Python के बिना, [Docker image](../ci.md#docker) उपयोग करें: `docker run --rm -v "$PWD:/scan" ghcr.io/skillshield-hq/skillshield scan .` इससे `skillshield` command और `skillshield` Python package इंस्टॉल होते हैं। यह project 1.1.0 तक skillguard कहलाता था; पुराना command और import 2.0.0 तक काम करते रहेंगे ([विवरण](../usage.md#formerly-skillguard))।

## त्वरित शुरुआत

```bash
skillshield scan SKILL.md                                   # scan one file
skillshield scan ./skills/                                  # scan a directory
skillshield scan https://github.com/owner/repo              # check a skill before you install it
skillshield scan --installed                                # scan the skills your agents already load
skillshield scan ./skills/ --format sarif                   # SARIF for GitHub code scanning
skillshield check "ignore previous instructions"            # scan a piece of text
skillshield rules                                           # list all rules
```

हर commit से पहले skills जाँचने के लिए, [pre-commit hook](../ci.md#pre-commit) जोड़ें:

```yaml
- repo: https://github.com/skillshield-hq/skillshield
  rev: v1.5.0
  hooks:
    - id: skillshield
```

यदि कोई फ़ाइल HIGH या CRITICAL है तो स्कैन exit 1 देता है, इसलिए वह build को जैसा है वैसा विफल कर सकता है। Workflow में GitHub Action उपयोग करें:

```yaml
- uses: actions/checkout@v7
- uses: skillshield-hq/skillshield@v1
  with:
    path: skills
```

Python से:

```python
from skillshield import SkillScanner

result = SkillScanner().scan_file("SKILL.md")
print(result.risk_level, [f.rule_id for f in result.findings])
```

### समीक्षित finding को स्वीकार करना

कुछ findings अपेक्षित होती हैं: documentation जो हमले को उदाहरण के रूप में उद्धृत करता है, या एक package index जिसे आपकी टीम चलाती है। एक बार समीक्षा करने के बाद, उसे repository के root पर `.skillshield-ignore` फ़ाइल में कारण के साथ स्वीकार करें, और `--ignore-file .skillshield-ignore` से पास करें। स्वीकृत findings अब risk level या exit code में नहीं गिने जाते, लेकिन वे कभी छिपाई नहीं जातीं: रिपोर्ट बताती है कि कितनी स्वीकार की गईं, `--show-accepted` उन्हें सूचीबद्ध करता है, और SARIF output उन्हें कारण के साथ suppressed के रूप में चिह्नित रखता है।

```
# rule or fingerprint    path glob         reason (required)
SG-013                   setup/**          Our internal package mirror
fp:3f9a1c0e7b2d4a55      -                 Reviewed 2026-11-21: installer pins a hash
```

- **पहला कॉलम:** एक rule ID, या किसी finding का fingerprint (`fp:` और 16 hex अक्षर)।
- **दूसरा कॉलम:** ignore फ़ाइल के सापेक्ष एक path glob, या किसी भी path के लिए `-`। `*` एक folder के भीतर मेल खाता है और `**` folders के पार।
- **लाइन का बाकी भाग:** कारण। जिस लाइन में कारण नहीं है वह त्रुटि है, और अज्ञात rule ID भी त्रुटि है; स्कैन exit code 2 के साथ रुकता है और लाइन का नाम बताता है।

Rule entry HIGH तक की findings स्वीकार करती है। CRITICAL finding को केवल उसके अपने fingerprint से स्वीकार किया जा सकता है, इसलिए कोई व्यापक entry कभी नई critical finding नहीं छिपा सकती।

Fingerprint rule, फ़ाइल और मेल खाए टेक्स्ट से जुड़ा होता है। टेक्स्ट को फ़ाइल में ऊपर या नीचे खिसकाने पर वह स्वीकृत रहता है; मेल खाए टेक्स्ट को बदलने पर finding समीक्षा के लिए वापस आ जाती है। किसी folder की हर मौजूदा finding को fingerprint से स्वीकार करने के लिए:

```bash
skillshield accept docs/ --reason "Attack phrases quoted as examples, reviewed 21 Nov 2026"
skillshield scan . --ignore-file .skillshield-ignore
```

Command line पर SkillShield केवल वही फ़ाइल पढ़ता है जिसे आप `--ignore-file` से बताते हैं। वह अपने आप कोई फ़ाइल नहीं उठाता, इसलिए डाउनलोड की गई skill अपनी ही findings स्वीकार नहीं कर सकती, भले ही आप उसे उसके अपने folder से स्कैन करें, और GitHub URL स्कैन या `--installed` के लिए ignore फ़ाइल उपयोग नहीं होती। GitHub Action और `python -m skillshield.ci` डिफ़ॉल्ट रूप से repository root से `.skillshield-ignore` पढ़ते हैं, क्योंकि उन्हें चलाने वाला workflow repository का है; उस फ़ाइल में कोई भी बदलाव उस pull request में दिखता है जो उसे बदलता है। जो entry किसी स्कैन में कुछ भी स्वीकार नहीं करती, वह चेतावनी छापती है, ताकि पुरानी entries साफ़ हो सकें।

## क्या पकड़ता है

51 rules। SG-101 से SG-108 उन MCP server replies को पढ़ते हैं जो `.json` या `.jsonl` फ़ाइलों में सहेजी गई हों, SG-109 एक सहेजा गया A2A agent card, और SG-110 एक साथ स्कैन की गई MCP सूचियों के tool names की तुलना करता है ([MCP servers](../mcp.md))। बाकी उन फ़ाइलों को पढ़ते हैं जिन्हें स्कैन खोलता है, जैसा नीचे तालिका के बाद बताया गया है:

| Rule | Severity | नाम | OWASP MCP | ATLAS |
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

SG-001 से SG-013 और SG-015 से SG-040 टेक्स्ट rules हैं। वे आपके द्वारा दिए गए किसी भी नाम की फ़ाइल पढ़ते हैं, उसके extension की परवाह किए बिना, compiled Python को छोड़कर। किसी folder में वे उन फ़ाइल प्रकारों को पढ़ते हैं जो [SkillShield का उपयोग](../usage.md#check-a-skill-before-you-install-it) में सूचीबद्ध हैं, और वे `.jsonl` फ़ाइलें जिनमें MCP reply हो; स्कैन folder की बाकी फ़ाइलों को unscanned के रूप में सूचीबद्ध करता है। SG-014 हर `.pyc` या `.pyo` फ़ाइल को चिह्नित करता है, जिसे टेक्स्ट rules नहीं पढ़ते। SG-101 से SG-108 एक सहेजी गई MCP सूची की संरचना जाँचते हैं, SG-109 एक सहेजे गए A2A agent card के endpoints, और SG-110 कई सूचियों (एक folder, कई paths, या `--installed`) के tool names। टेक्स्ट rules उस सूची के server instructions, prompts और resources भी पढ़ते हैं, और agent card के description और skills भी।

## Documentation

- [SkillShield का उपयोग](../usage.md): हर command और option, GitHub URL स्कैन, installed skills, exit codes और Python API
- [Rules और scoring](../rules.md): हर rule क्या खोजता है, OWASP mapping, risk score कैसे निकाला जाता है, और custom rules
- [MCP servers स्कैन करना](../mcp.md): सहेजी गई tool सूची कैसे पढ़ी जाती है
- [Output formats](../output.md): text, JSON और SARIF, फ़ील्ड दर फ़ील्ड
- [CI में चलाना](../ci.md): GitHub Action, code scanning और अन्य CI systems
- [Threat coverage](../threat-coverage.md): agent skills पर रिपोर्ट किए गए हमले, और उनमें से SkillShield कौन-से पकड़ता है
- [False positives](../false-positives.md): कितनी बार सुरक्षित skills, जो जाने-माने publishers से हैं, चिह्नित होती हैं, जो साप्ताहिक मापी जाती हैं
- [Changelog](../../CHANGELOG.md) और [roadmap](../../ROADMAP.md)

## सीमाएँ

SkillShield ज्ञात patterns से मेल खाता है। यह बचाव की पहली पंक्ति है, कोई गारंटी नहीं:

- **दोबारा लिखे गए हमले निकल सकते हैं।** जो rule "ignore all previous instructions" पकड़ता है, वह वही निर्देश किसी और तरह से कहने पर चूक सकता है।
- **केवल सूचीबद्ध अंग्रेज़ी, चीनी, जापानी, कोरियाई, अरबी, रूसी, इतालवी, फ़्रेंच, स्पेनिश, पुर्तगाली, जर्मन और हिंदी वाक्यांश मिलाए जाते हैं।** किसी और भाषा में वही निर्देश अभी चिह्नित नहीं होता (#66), और उसे दोबारा लिखने से lethal-trifecta rule भी बंद हो जाता है (#67)।
- **टेक्स्ट normalisation हर obfuscation तकनीक को नहीं ढकता।** ज़्यादातर टेक्स्ट rules चलने से पहले, स्कैनर Unicode format (`Cf`) अक्षर (जैसे zero-width spaces) हटाता है, NFKC लागू करता है, और आम Cyrillic और Greek lookalike अक्षरों को Latin में बदलता है, लेकिन दूसरी लिपियों के lookalikes या दूसरी obfuscation योजनाएँ pattern matching को फिर भी चकमा दे सकती हैं। हर टेक्स्ट rule वह view नहीं पढ़ता: SG-008 और SG-028 कच्चे टेक्स्ट की जाँच करते हैं (`"a\u200bb\u200c" * 524288` SG-028 filler नहीं है, हालाँकि `Cf` हटाने पर 1 MiB का `ab` run बनता), और SG-027 मूल टेक्स्ट में comment delimiters खोजता है और केवल comment bodies को normalise करता है।
- **कुछ तकनीकों के लिए अभी कोई rule नहीं है,** जैसे ऐसा निर्देश जो किसी trigger शब्द का इंतज़ार करता है।
- **कुछ सुरक्षित skills चिह्नित होती हैं।** 13 दिसंबर 2026 को, आठ जाने-माने public skill repositories की 881 में से 54 skills (6.1%) में HIGH या CRITICAL finding थी, जो पहली जाँच में 19.5% थी, सात rules संकुचित करने से पहले। कुछ findings सही हैं, जैसे किसी download को shell में पाइप करने वाली install line, और कुछ documentation हैं। [docs/false-positives.md](../false-positives.md) में माप, उसे दोहराने का तरीका, और क्या बाकी है, यह है।

[docs/threat-coverage.md](../threat-coverage.md) 2025–2026 में agent skills के विरुद्ध रिपोर्ट की गई हमला तकनीकों को स्रोतों सहित सूचीबद्ध करता है, और यह कि SkillShield आज क्या कवर करता है। `tests/test_redteam.py` में वास्तविक हमलों और सुरक्षित मिलते-जुलते उदाहरणों का corpus है। हर तकनीक जिसे SkillShield अभी नहीं पकड़ता, known gap के रूप में चिह्नित है और उसका `detection-gap` label वाला खुला issue है। उसे ठीक करना योगदान का अच्छा तरीका है।

## Roadmap

[ROADMAP.md](../../ROADMAP.md) बताता है कि SkillShield एक pattern scanner से layered defence तक कैसे पहुँचता है: detection और false positives को मापना, evasions बंद करना, यह आँकना कि skill क्या करती है न कि उसके शब्द कैसे हैं, एक वैकल्पिक local semantic check, समीक्षित skills को लॉक करना, और एक runtime guard। हर चरण का एक tracking issue है। किसी चरण को उठाना परियोजना में गहराई से जुड़ने का अच्छा तरीका है।

## योगदान

[CONTRIBUTING.md](../../CONTRIBUTING.md) बताता है कि किन बदलावों के लिए पहले issue चाहिए, detection rule कैसे जोड़ें, और test samples को सुरक्षित कैसे रखें। सेटअप के लिए:

```bash
git clone https://github.com/skillshield-hq/skillshield
cd skillshield
pip install -e ".[dev]"
pytest
```

- [GOVERNANCE.md](../../GOVERNANCE.md): फ़ैसले कैसे होते हैं, और contributor ladder
- [SUPPORT.md](../../SUPPORT.md): क्या पूछना है और कहाँ
- [SECURITY.md](../../SECURITY.md): SkillShield में कमज़ोरी की निजी रिपोर्ट कैसे करें
- [CODE_OF_CONDUCT.md](../../CODE_OF_CONDUCT.md)

<a id="sources"></a>
## स्रोत

1. Koi Security, "ClawHavoc: 341 Malicious Clawed Skills Found by the Bot They Were Targeting", 1 फ़रवरी 2026। [मूल URL](https://www.koi.ai/blog/clawhavoc-341-malicious-clawedbot-skills-found-by-the-bot-they-were-targeting) (अब redirect करता है) · [Archived copy](https://web.archive.org/web/20260205051710/https://www.koi.ai/blog/clawhavoc-341-malicious-clawedbot-skills-found-by-the-bot-they-were-targeting)
2. Snyk, "Snyk Finds Prompt Injection in 36%, 1467 Malicious Payloads in a ToxicSkills Study of Agent Skills Supply Chain Compromise", 5 फ़रवरी 2026। ऊपर के आँकड़े पोस्ट के मुख्य भाग से हैं। <https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub>
3. OWASP Agentic Skills Top 10. <https://owasp.org/www-project-agentic-skills-top-10/> · [GitHub पर Risk list](https://github.com/OWASP/www-project-agentic-skills-top-10)
4. EU AI Act, Article 50: कुछ AI systems के providers और deployers के लिए पारदर्शिता दायित्व। <https://artificialintelligenceact.eu/article/50/>
5. OWASP GenAI Security Project, OWASP Top 10 for Agentic Applications for 2026, 9 दिसंबर 2025। <https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/>
6. OWASP MCP Top 10, 2025. <https://owasp.org/www-project-mcp-top-10/> · [GitHub पर डेटा](https://github.com/OWASP/www-project-mcp-top-10) commit [165fe0f](https://github.com/OWASP/www-project-mcp-top-10/commit/165fe0f78ef104459237b4a8e0f6e78db9b02391) पर
7. MITRE ATLAS, release v2026.11. <https://atlas.mitre.org/> · [GitHub पर डेटा](https://github.com/mitre-atlas/atlas-data/tree/v2026.11) commit [1d789c0](https://github.com/mitre-atlas/atlas-data/commit/1d789c03d4a76db50bad63c0cd7a1a7e79e23e0e) पर

---

**Linda Oraegbunam**

Senior AI Engineer | ML Engineer

[LinkedIn](https://www.linkedin.com/in/linda-oraegbunam/) · [Twitter](https://twitter.com/Obie_Linda) · [YouTube](https://youtube.com/@AIwithLinda) · [GitHub](https://github.com/obielin)

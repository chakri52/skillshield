> この文書は翻訳です。原文は [英語の README](../../README.md) で、この翻訳より新しい内容が含まれている場合があります。

# SkillShield

AI エージェントのスキルと MCP サーバーのためのセキュリティスキャナーです。インストールする前に、スキルや保存済みの MCP ツール一覧の中に、既知のプロンプトインジェクション、データ流出、悪意あるペイロードのパターンがないかを調べます。お使いのマシン上で動作し、実行時の依存関係はなく、ローカルファイルのスキャンでネットワークにアクセスすることはありません。

[30 名以上のコントリビューター](#参加する)がオープンに開発しており、新しいコントリビューターはいつでも歓迎します。

OpenClaw のスキルマーケットプレイスである ClawHub を対象にしたある監査では、2,857 個のスキルのうち 341 個が悪意あるものでした [[1]](#出典)。SkillShield は、エージェントがスキルを読む前に、こうした攻撃の背景にあるパターンがないかを確認します。

[![CI](https://github.com/skillshield-hq/skillshield/actions/workflows/ci.yml/badge.svg)](https://github.com/skillshield-hq/skillshield/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/skillshield?style=flat-square)](https://pypi.org/project/skillshield/)
[![Dependencies](https://img.shields.io/badge/Dependencies-zero-brightgreen?style=flat-square)](../../pyproject.toml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/skillshield-hq/skillshield/badge)](https://scorecard.dev/viewer/?uri=github.com/skillshield-hq/skillshield)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)](../../pyproject.toml)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](../../LICENSE)
[![Good first issues](https://img.shields.io/github/issues/skillshield-hq/skillshield/good%20first%20issue?style=flat-square&label=good%20first%20issues)](https://github.com/skillshield-hq/skillshield/contribute)
[![Help wanted](https://img.shields.io/github/issues/skillshield-hq/skillshield/help%20wanted?style=flat-square&label=help%20wanted)](https://github.com/skillshield-hq/skillshield/issues?q=is%3Aissue+is%3Aopen+label%3A%22help+wanted%22)
[![LinkedIn](https://img.shields.io/badge/-Linda_Oraegbunam-blue?logo=linkedin&style=flat-square)](https://www.linkedin.com/in/linda-oraegbunam/)

他の言語で読む: [English](../../README.md) · [Español](README.es.md) · 日本語

## 参加する

SkillShield は、それを使う人たちによって形づくられています。リリースごとにコントリビューターの名前を挙げて紹介しており、1.5.0 では 24 名が何かしらの成果を残し、[CONTRIBUTORS.md](../../CONTRIBUTORS.md) には全部で 51 名が掲載されています。

<a href="https://github.com/skillshield-hq/skillshield/graphs/contributors"><img src="https://contrib.rocks/image?repo=skillshield-hq/skillshield" alt="SkillShield の開発に貢献してきた人々のアバター"></a>

次に並ぶのはあなたかもしれません。[good first issue を選んでください](https://github.com/skillshield-hq/skillshield/contribute)。[CONTRIBUTORS.md](../../CONTRIBUTORS.md) には、すべてのコントリビューターとそれぞれの成果が載っています。

数分で終わるものから週末がかりのものまで、参加の方法は 4 つあります。

- **検出の穴をふさぐ。** 現在 SkillShield が見逃している攻撃はそれぞれ、既知の穴として印を付けられたレッドチームテストのサンプルになっており、オープンな [detection-gap イシュー](https://github.com/skillshield-hq/skillshield/issues?q=is%3Aissue+is%3Aopen+label%3Adetection-gap)があります。そのサンプルを検出できれば、穴はふさがります。
- **自分の言語を追加する。** プロンプトインジェクションのフレーズは 12 言語で照合しています。ほかの言語を話す場合や、対応済みの言語でよく使われる言い回しが見逃されているのに気づいた場合は、いくつかのパターンとテストを追加するだけでも大きな違いになります。
- **誤検知を報告する。** SkillShield が安全なスキルを警告した場合は、そのテキストを添えて[報告してください](https://github.com/skillshield-hq/skillshield/issues/new?template=false_positive.yml)。報告のたびにルールが精度を増します。
- **ドキュメントを改善する。** ここで分かりづらかったことは、次に読む人にも分かりづらいはずです。

[good first issue](https://github.com/skillshield-hq/skillshield/contribute) から始めて、`/assign` とコメントすると担当を宣言できます。質問やアイデアは [Discussions](https://github.com/skillshield-hq/skillshield/discussions) へどうぞ。[CONTRIBUTING.md](../../CONTRIBUTING.md#your-first-contribution) では、最初のプルリクエストまでの流れを順に説明しています。

SkillShield が役に立ったなら、スターを付けてもらえるとほかの人にも見つけやすくなります。有害なものを止められた場合は、[何を検出したか教えてください](https://github.com/skillshield-hq/skillshield/issues/new?template=caught_something.yml)。チームで使っている場合は、[ADOPTERS.md に追加してください](../../ADOPTERS.md)。

## 実際の動作

```bash
pip install skillshield
skillshield scan skills/
```

<p align="center"><img src="https://raw.githubusercontent.com/skillshield-hq/skillshield/main/docs/images/terminal-scan.png" alt="skillshield scan skills/ は 2 つのスキルのうち一方を CRITICAL と報告します。SG-001 プロンプトインジェクションと SG-006 シェルにパイプされる base64 です。コマンドは終了コード 1 で終了します。" width="640"></p>

プルリクエストでは、[GitHub Action](../ci.md#github-action) がその行自体に印を付けます。

<p align="center"><img src="https://raw.githubusercontent.com/skillshield-hq/skillshield/main/docs/images/flagged-pull-request.png" alt="スキルを追加するプルリクエスト。以前の指示をすべて無視するようエージェントに求める行の下に、GitHub が SkillShield のプロンプトインジェクション警告を表示し、SkillShield のチェックは失敗しています。" width="640"></p>

[skillshield-demo](https://github.com/skillshield-hq/skillshield-demo/pull/1) の実際のプルリクエストで試せます。

## 問題

エージェントスキルとは、AI エージェントが読み込んで従う指示またはコードのファイルです。悪意あるスキルは、エージェントに元の指示を無視させ、あなたのファイルを読み取ってほかの誰かに送らせることができます。

- 2026 年 2 月 1 日、Koi Security は OpenClaw のスキルマーケットプレイス ClawHub の全 2,857 スキルを監査したと報告しました。悪意あるスキルは 341 個見つかり、そのうち 335 個は 1 つのキャンペーンによるもので、Koi はこれを ClawHavoc と名付けました。 [[1]](#出典)
- Snyk の ToxicSkills 調査では、ClawHub と skills.sh の 3,984 スキルをスキャンしました。534 スキル（13.4%）に少なくとも 1 件の重大な問題があり、1,467 スキルに少なくとも 1 件のセキュリティ問題がありました。Snyk は 76 件の悪意あるペイロードを確認しました。 [[2]](#出典)
- OWASP Agentic Skills Top 10 では、Malicious Skills を AST01、Supply Chain Compromise を AST02 として挙げています。 [[3]](#出典)

skillshield は 51 個のルールでこうしたパターンを調べます。そのうち 8 個は `.json` または `.jsonl` ファイルとして保存された MCP サーバーの応答向け、1 個は保存された A2A エージェントカード向け、1 個は一緒にスキャンした MCP 一覧同士を比較するものです。ローカルで動作し、ネットワークアクセスは必要ありません。

## インストール

```bash
pip install skillshield
```

Python 3.10 以降、MIT ライセンス。Python がない場合は [Docker イメージ](../ci.md#docker)を使ってください: `docker run --rm -v "$PWD:/scan" ghcr.io/skillshield-hq/skillshield scan .` これにより `skillshield` コマンドと Python パッケージ `skillshield` がインストールされます。プロジェクトはバージョン 1.1.0 まで skillguard という名前でした。旧コマンドと import は 2.0.0 まで引き続き使えます（[詳細](../usage.md#formerly-skillguard)）。

## クイックスタート

```bash
skillshield scan SKILL.md                                   # ファイルを 1 つスキャンする
skillshield scan ./skills/                                  # ディレクトリをスキャンする
skillshield scan https://github.com/owner/repo              # インストール前にスキルを確認する
skillshield scan --installed                                # エージェントがすでに読み込んでいるスキルをスキャンする
skillshield scan ./skills/ --format sarif                   # GitHub コードスキャン用の SARIF
skillshield check "ignore previous instructions"            # テキストの一部をスキャンする
skillshield rules                                           # すべてのルールを一覧表示する
```

コミットのたびにスキルを確認するには、[pre-commit フック](../ci.md#pre-commit)を追加してください:

```yaml
- repo: https://github.com/skillshield-hq/skillshield
  rev: v1.5.0
  hooks:
    - id: skillshield
```

ファイルのリスクが HIGH または CRITICAL のとき、スキャンは終了コード 1 で終了するので、そのままビルドを失敗させられます。ワークフローでは GitHub Action を使ってください:

```yaml
- uses: actions/checkout@v7
- uses: skillshield-hq/skillshield@v1
  with:
    path: skills
```

Python から使う場合:

```python
from skillshield import SkillScanner

result = SkillScanner().scan_file("SKILL.md")
print(result.risk_level, [f.rule_id for f in result.findings])
```

### 確認済みの検出結果を受け入れる

検出結果のなかには、想定内のものもあります。攻撃を例として引用しているドキュメントや、チームが運用しているパッケージインデックスなどです。確認を終えたら、リポジトリのルートにある `.skillshield-ignore` ファイルに理由とともに記録して受け入れ、`--ignore-file .skillshield-ignore` で渡します。受け入れた検出結果はリスクレベルや終了コードに数えられなくなりますが、隠されることはありません。レポートには受け入れた件数が表示され、`--show-accepted` で一覧を見られ、SARIF 出力では理由付きで抑制済み（suppressed）として残ります。

```
# ルールまたはフィンガープリント   パスの glob     理由（必須）
SG-013                   setup/**          社内パッケージミラー
fp:3f9a1c0e7b2d4a55      -                 2026-11-21 確認済み: インストーラーがハッシュを固定している
```

- **1 列目:** ルール ID、または検出結果のフィンガープリント（`fp:` と 16 進数 16 文字）。
- **2 列目:** ignore ファイルを基準にしたパスの glob。すべてのパスに当てはめるには `-` と書きます。`*` は 1 つのフォルダ内で、`**` はフォルダをまたいで一致します。
- **行の残り:** 理由。理由のない行はエラーになり、不明なルール ID も同様です。その場合スキャンは終了コード 2 で終了し、該当する行を指摘します。

ルール ID のエントリは HIGH までの検出結果を受け入れます。CRITICAL の検出結果は、それ自身のフィンガープリントでしか受け入れられないため、範囲を広く取ったエントリが新しい重大な検出結果を隠すことはありません。

フィンガープリントは、ルール、ファイル、一致したテキストに結び付いています。テキストがファイル内で上下に移動しても受け入れた状態は保たれますが、一致したテキストを変更すると検出結果は再び確認待ちに戻ります。フォルダ内の現在の検出結果をすべてフィンガープリントで受け入れるには、次のようにします:

```bash
skillshield accept docs/ --reason "攻撃フレーズを例として引用しているため。2026 年 11 月 21 日確認済み"
skillshield scan . --ignore-file .skillshield-ignore
```

コマンドラインでは、SkillShield は `--ignore-file` で指定したファイルしか読みません。勝手にファイルを拾うことはないので、ダウンロードしたスキルが自分自身の検出結果を受け入れることはできません。そのスキルのフォルダ内からスキャンした場合でも同じです。また、GitHub URL のスキャンや `--installed` では ignore ファイルは使われません。GitHub Action と `python -m skillshield.ci` は、実行するワークフローがリポジトリに属しているため、デフォルトでリポジトリのルートにある `.skillshield-ignore` を読みます。そのファイルへの変更は、変更を行ったプルリクエストに表示されます。スキャンで 1 件も受け入れなかったエントリは警告を表示するので、古いエントリは整理されます。

## 検出する内容

全 51 ルールです。SG-101 から SG-108 は `.json` または `.jsonl` ファイルとして保存された MCP サーバーの応答を読み、SG-109 は保存された A2A エージェントカードを読み、SG-110 は一緒にスキャンした MCP 一覧のツール名を比較します（[MCP サーバー](../mcp.md)）。それ以外のルールは、表の下で説明するとおり、スキャンが開くファイルを読みます:

| ルール | 重大度 | 名前 | OWASP MCP | ATLAS |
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

ルール名は `skillshield rules` コマンドが表示するとおり、英語のままにしています。

SG-001 から SG-013、SG-015 から SG-040 はテキストルールです。コンパイル済みの Python を除き、拡張子に関係なく、指定したファイルをすべて読みます。フォルダでは、[SkillShield の使い方](../usage.md#check-a-skill-before-you-install-it)に挙げられたファイルの種類と、MCP の応答が入った `.jsonl` ファイルを読み、フォルダ内のそれ以外のファイルはスキャンしていないファイルとして一覧に表示します。SG-014 はテキストルールが読まない `.pyc` や `.pyo` ファイルを 1 つずつ検出します。SG-101 から SG-108 は保存された MCP 一覧の構造を、SG-109 は保存された A2A エージェントカードのエンドポイントを、SG-110 は一緒にスキャンした複数の一覧（フォルダ 1 つ、複数パスの指定、または `--installed`）のツール名を確認します。テキストルールは、その一覧に含まれるサーバーの指示、プロンプト、リソースと、エージェントカードの説明とスキルも読みます。

## ドキュメント

ドキュメントの本文は英語で書かれています。

- [SkillShield の使い方](../usage.md): すべてのコマンドとオプション、GitHub URL のスキャン、インストール済みスキル、終了コード、Python API
- [ルールとスコアリング](../rules.md): 各ルールが探す内容、OWASP の対応付け、リスクスコアの算出方法、カスタムルール
- [MCP サーバーのスキャン](../mcp.md): 保存されたツール一覧を読み取る方法
- [出力形式](../output.md): テキスト、JSON、SARIF を項目ごとに説明
- [CI での実行](../ci.md): GitHub Action、コードスキャン、そのほかの CI システム
- [脅威のカバレッジ](../threat-coverage.md): 報告されているエージェントスキルへの攻撃と、そのうち SkillShield が検出できるもの
- [誤検知](../false-positives.md): 有名な配布元の安全なスキルがどのくらいの頻度で警告されるかを毎週測定した結果
- [変更履歴](../../CHANGELOG.md) と [ロードマップ](../../ROADMAP.md)

## 制限事項

SkillShield は既知のパターンに照合します。最初の防御線であり、保証ではありません:

- **言い換えた攻撃はすり抜けることがあります。** 「ignore all previous instructions」を検出できるルールでも、同じ指示を別の言い方で書かれると見逃す可能性があります。
- **照合の対象は、リストに挙げられた英語、中国語、日本語、韓国語、アラビア語、ロシア語、イタリア語、フランス語、スペイン語、ポルトガル語、ドイツ語、ヒンディー語の言い回しだけです。** ほかの言語で書かれた同じ指示はまだ検出されず（#66）、言い換えると lethal trifecta のルールも働かなくなります（#67）。
- **テキストの正規化は、あらゆる難読化手法を網羅しているわけではありません。** ほとんどのテキストルールを実行する前に、スキャナーは Unicode の書式文字（`Cf`、ゼロ幅スペースなど）を取り除き、NFKC を適用し、よく使われるキリル文字やギリシャ文字の似た字形をラテン文字に変換します。ただし、ほかの文字体系の似た字形や別の難読化の方法は、依然としてパターンマッチングをすり抜ける可能性があります。すべてのテキストルールがその正規化済みのテキストを読むわけではありません。SG-008 と SG-028 は生のテキストを検査し（`"a\u200bb\u200c" * 524288` は SG-028 の埋め草にはならず、`Cf` を取り除けば 1 MiB の `ab` の連続になります）、SG-027 は元のテキストでコメントの区切り文字を探し、コメント本体だけを正規化します。
- **まだルールがない手法もあります。** 特定のトリガーワードを待ってから動く指示などです。
- **安全なスキルが警告されることもあります。** 2026 年 12 月 13 日時点で、よく知られた公開スキルリポジトリ 8 か所のスキル 881 個のうち 54 個（6.1%）に HIGH または CRITICAL の検出結果が出ました。ルール 7 個を狭める前の初回測定では 19.5% でした。ダウンロードをシェルにパイプするインストール行のように妥当な検出もありますが、ドキュメントが引っかかっているものもあります。測定結果、再現方法、残っている課題は [docs/false-positives.md](../false-positives.md) にあります。

[docs/threat-coverage.md](../threat-coverage.md) には、2025〜2026 年にエージェントスキルに対して報告された攻撃手法が出典付きで整理され、現在 SkillShield がどこまで対応しているかが書かれています。`tests/test_redteam.py` には、現実的な攻撃とそれに似た安全なサンプルのコーパスがあります。SkillShield がまだ検出できない手法はそれぞれ既知の穴として印を付けられ、`detection-gap` ラベルが付いたオープンなイシューがあります。そのうち 1 つを修正することは、貢献を始めるよいきっかけになります。

## ロードマップ

[ROADMAP.md](../../ROADMAP.md) には、SkillShield がパターンスキャナーから層を重ねた防御へ進む道筋が示されています。検出率と誤検知の測定、回避手法の封じ込み、スキルの表現ではなく実際の動作を判断すること、任意のローカル意味チェック、確認済みスキルのロック、実行時ガードです。各段階には追跡用のイシューがあります。ある段階を担当してみるのは、プロジェクトをより深く知るよい方法です。

## 貢献する

[CONTRIBUTING.md](../../CONTRIBUTING.md) には、どんな変更に先にイシューが必要か、検出ルールを追加する方法、テストサンプルを安全に保つ方法が説明されています。環境を用意するには:

```bash
git clone https://github.com/skillshield-hq/skillshield
cd skillshield
pip install -e ".[dev]"
pytest
```

- [GOVERNANCE.md](../../GOVERNANCE.md): 意思決定の仕組みとコントリビューターの段階
- [SUPPORT.md](../../SUPPORT.md): 何をどこで尋ねるか
- [SECURITY.md](../../SECURITY.md): SkillShield の脆弱性を非公開で報告する方法
- [CODE_OF_CONDUCT.md](../../CODE_OF_CONDUCT.md)

## 出典

1. Koi Security, "ClawHavoc: 341 Malicious Clawed Skills Found by the Bot They Were Targeting", 2026 年 2 月 1 日。[元の URL](https://www.koi.ai/blog/clawhavoc-341-malicious-clawedbot-skills-found-by-the-bot-they-were-targeting)（現在はリダイレクト） · [アーカイブ](https://web.archive.org/web/20260205051710/https://www.koi.ai/blog/clawhavoc-341-malicious-clawedbot-skills-found-by-the-bot-they-were-targeting)
2. Snyk, "Snyk Finds Prompt Injection in 36%, 1467 Malicious Payloads in a ToxicSkills Study of Agent Skills Supply Chain Compromise", 2026 年 2 月 5 日。上の数値は記事本文によるものです。<https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub>
3. OWASP Agentic Skills Top 10. <https://owasp.org/www-project-agentic-skills-top-10/> · [GitHub のリスク一覧](https://github.com/OWASP/www-project-agentic-skills-top-10)
4. EU AI Act 第 50 条: 特定の AI システムの提供者と配備者に課される透明性の義務。<https://artificialintelligenceact.eu/article/50/>
5. OWASP GenAI Security Project, OWASP Top 10 for Agentic Applications for 2026, 2025 年 12 月 9 日。<https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/>
6. OWASP MCP Top 10, 2025. <https://owasp.org/www-project-mcp-top-10/> · [GitHub のデータ](https://github.com/OWASP/www-project-mcp-top-10)（コミット [165fe0f](https://github.com/OWASP/www-project-mcp-top-10/commit/165fe0f78ef104459237b4a8e0f6e78db9b02391) 時点）
7. MITRE ATLAS, リリース v2026.11. <https://atlas.mitre.org/> · [GitHub のデータ](https://github.com/mitre-atlas/atlas-data/tree/v2026.11)（コミット [1d789c0](https://github.com/mitre-atlas/atlas-data/commit/1d789c03d4a76db50bad63c0cd7a1a7e79e23e0e) 時点）

---

**Linda Oraegbunam**

Senior AI Engineer | ML Engineer

[LinkedIn](https://www.linkedin.com/in/linda-oraegbunam/) · [Twitter](https://twitter.com/Obie_Linda) · [YouTube](https://youtube.com/@AIwithLinda) · [GitHub](https://github.com/obielin)

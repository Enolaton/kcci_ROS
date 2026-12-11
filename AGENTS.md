# AI 에이전트용 안내 (GitHub 사용법)

이 저장소에서 작업하는 AI 에이전트(Claude Code, Codex 등)는 **작업 전에 이 파일을 읽는다.** 사람 팀원 3명이 각자 자기 에이전트를 쓰며, 모두 같은 규칙을 따른다. 자세한 팀 규칙은 [docs/team.md](docs/team.md)가 기준이고, 이 파일은 에이전트가 바로 쓰는 요약이다.

> 이 저장소는 **공개(public)** 이다. 이메일, 토큰, 웹훅 URL, 내부 IP, 개인 정보를 파일·커밋·PR·댓글 어디에도 쓰지 않는다.

## 1. 프로젝트와 사람

- 프로젝트: STELLA N2 로봇의 복도 자율 주행. 구성은 로봇 ↔ 서버(파이1: 웹·중계) ↔ 판단(파이2), PC(브라우저)는 서버에 접속. **판단은 로봇과 직접 연결하지 않고 모든 값과 명령이 서버를 거친다**(장치 4개, 규약 A·B·C). 기획서는 [docs/project-brief.md](docs/project-brief.md), 목표와 범위는 [docs/plan.md](docs/plan.md), 구성도는 [docs/architecture.md](docs/architecture.md), 규약은 [docs/interfaces.md](docs/interfaces.md), 일정은 [docs/schedule.md](docs/schedule.md), 작업 목록은 `openspec/changes/*/tasks.md`.
- 팀원과 GitHub ID: **CJW = `Enolaton`**, **HSJ = `GGomak1`**, **JSH = `ning00120-pixel`**.
- 에이전트는 **자기를 쓰는 사람의 일**을 한다. 다른 사람의 담당 작업은 그 사람이 시키지 않으면 하지 않는다. 담당은 각 `tasks.md`의 `담당:`과 [docs/team.md](docs/team.md)에 있다.
- 작업은 **영역**(로봇 / 서버 / 판단 / 공통) 단위로 나뉜다. `tasks.md`의 작업 제목 앞 `[로봇]`·`[서버]`·`[판단]`·`[공통]`이 영역이다. 자기 사람의 영역만 작업한다.
- **규약에 없는 메시지 종류나 필드를 만들지 않는다.** 다른 영역과 메시지가 맞지 않으면 코드를 고치기 전에 [docs/interfaces.md](docs/interfaces.md) 변경을 먼저 제안한다(양쪽 영역 담당이 승인).

## 2. 브랜치 구조

```
main      ← 완성본만 (dev에서 PR로만)
 └─ dev   ← 통합 브랜치 (개인 브랜치에서 PR로만)
     ├─ CJW   ├─ HSJ   ├─ JSH   ← 개인 작업 브랜치
```

- **`main`, `dev`에 직접 푸시하지 않는다.** 보호 규칙으로 막혀 있고, 푸시를 시도해도 거부된다.
- 작업은 **자기 이름 브랜치**(`CJW`/`HSJ`/`JSH`)에서 한다. **다른 사람의 브랜치에 푸시하지 않는다.**
- `AutoSave_<이름>` 브랜치는 개인 안전망이다. PR 대상이 아니고 병합하지 않는다. 직접 만지지 않는다.
- 시작 전과 PR 전에 **`dev`를 받아 최신으로 맞춘다**: `git fetch origin` → `git merge origin/dev` (또는 팀이 정한 방식). 오래 두면 충돌이 커진다.
- 강제 푸시(`--force`), 브랜치 삭제, 이력 고쳐 쓰기를 하지 않는다.

## 3. 작업 흐름

1. 내 브랜치에서 작업하고, 작은 단위(변경 파일 수 개 이내)로 커밋한다.
2. 푸시한다: `git push origin <내 브랜치>`
3. PR을 만든다: **개인 브랜치 → `dev`**. 템플릿([.github/pull_request_template.md](.github/pull_request_template.md))을 채운다.
   ```
   gh pr create --base dev --head <내 브랜치> --title "<제목>" --body-file <본문 파일>
   ```
4. **작성자가 아닌 팀원 1명 이상이 승인(Approve)** 해야 병합할 수 있다.
5. 승인되면 병합한다(아래 표). 병합 후 내 브랜치는 `dev`를 받아 다시 최신으로 맞춘다.
6. `dev` → `main` PR은 마일스톤 끝에만 만든다(12/11, 12/18, 12/23). 에이전트가 임의로 만들지 않는다.

| 방향 | 병합 방식 |
|---|---|
| 개인 → `dev` | **Squash** |
| `dev` → `main` | **Merge commit** (squash 금지) |

## 4. 보호 규칙 (`dev`, `main` 공통)

- 직접 푸시 금지, 반드시 PR
- 작성자를 제외한 **승인 1명 이상**. 본인 승인은 인정되지 않고, 마지막으로 푸시한 사람도 그 PR을 승인할 수 없다.
- **승인 후 새 커밋을 푸시하면 승인이 무효**가 된다. 승인받은 PR에는 꼭 필요한 경우만 추가 푸시한다.
- 리뷰 댓글을 모두 해결해야 병합할 수 있다.
- 관리자도 같은 규칙을 따른다. 강제 푸시·브랜치 삭제 금지.

## 5. 커밋과 PR 작성

- 커밋 메시지: `type(범위): 작업번호 설명` (예: `feat(safety): 2.3 watchdog 추가`). type은 `feat`, `fix`, `docs`, `chore`, `test` 등.
- 여러 줄 메시지와 PR 본문은 **파일로 쓰고** `git commit -F <파일>`, `gh pr create --body-file <파일>`로 넘긴다. 셸에서 직접 넣으면 인코딩·따옴표가 깨지기 쉽다(특히 Windows PowerShell, 한글).
- PR 본문에는 **무엇을 바꿨는지, 관련 작업 번호, 어떻게 확인했는지**를 쓴다. 실행하지 못했으면 **"미검증"** 으로 적는다. 확인하지 않은 것을 확인했다고 쓰지 않는다.
- PR 하나는 하나의 목적만 담는다. 크기가 커지면 나눈다.
- 리뷰 요청이나 승인을 대신 만들어 내지 않는다. 승인은 다른 사람이 GitHub에서 직접 한다.

## 6. 하지 말 것

- 올리면 안 되는 것: **사람이 찍힌 영상·이미지, `rosbag2_*`, 모델 파일(`*.onnx`, `*.tflite` 등), 토큰·비밀번호·키, `.env`**. 공개 저장소라 누구나 볼 수 있다. `.gitignore`를 확인한다.
- 이메일 주소, 내부 IP, 웹훅 URL, 개인 정보를 문서·커밋·PR에 쓰지 않는다.
- **커밋 작성자 이메일도 개인 주소를 쓰지 않는다.** 각자 GitHub의 noreply 주소(Settings → Emails에서 확인)로 커밋한다: `git config user.email "<GitHub noreply 주소>"`. GitHub에서 "Keep my email addresses private"와 "Block command line pushes that expose my email"을 켜 둔다. 이미 푸시된 커밋의 주소는 이력을 고쳐 쓰지 않고 그대로 둔다. noreply 주소 자체도 문서에 적지 않는다.
- 사람이 시키지 않았는데 푸시, PR 생성, 병합, 브랜치 삭제를 하지 않는다. 병합은 승인이 달린 것을 확인한 뒤에만 한다.
- 보호 규칙을 우회하지 않는다(다른 사람 명의로 승인, 규칙 해제, 관리자 권한으로 병합 등). 막히면 사람에게 알린다.
- 로봇이 움직이는 코드(`robot/` 등)는 **바퀴를 띄운 상태의 시험 결과**가 PR에 있어야 한다. 시험하지 못했으면 병합하지 않는다.

## 7. 작업 정의와 체크

- 작업은 `openspec/changes/*/tasks.md`에 `ID 제목 | 담당 | 기한 | 예상 | 선행 | 완료 기준`으로 적혀 있다. 기한·선행·완료 기준을 읽고 시작한다.
- 완료 표시(`[x]`)는 **증거가 있을 때만** 한다(병합된 PR, 실측 기록, 통과한 시험).
- **한 일은 각자 기록한다.** 코드가 아닌 작업(장비 연결, 설치, 실측 등)도 자기 담당 작업 줄에 `진행(날짜): …` 한 줄을 적고, 자기 브랜치에서 `dev`로 PR을 올린다. 일일보고는 `dev`에 병합된 내용만 읽으므로 기록이 없으면 보고에 나오지 않는다. 시작 전에 `git merge origin/dev`로 최신화하고, 다른 사람의 담당 줄은 고치지 않는다(충돌 방지). IP·MAC·이메일·사진 같은 공개하면 안 되는 값은 적지 않는다.
- OpenSpec 문서를 바꿨으면 `openspec validate --all --strict`를 실행하고 통과를 확인한다.
- 일정·담당·범위를 바꿀 때는 [docs/plan.md](docs/plan.md), [docs/schedule.md](docs/schedule.md), `tasks.md`가 서로 어긋나지 않게 함께 고친다.

## 8. 막혔을 때

- 규칙이 모호하거나 보호 규칙에 막히면 **추측하지 말고 사람에게 묻는다.**
- 막힌 일은 [.github/ISSUE_TEMPLATE/blocker.md](.github/ISSUE_TEMPLATE/blocker.md) 형식으로 이슈를 만들 수 있다(사람이 요청할 때).

## 9. 자주 쓰는 명령

```
git fetch origin                       # 원격 변경 받기
git status -sb                         # 현재 브랜치와 변경 확인
git checkout <내 브랜치>               # 내 브랜치로 이동
git merge origin/dev                   # dev 최신 반영
git push origin <내 브랜치>            # 내 브랜치 푸시
gh pr list --repo kcci-1208/kcci_ROS    # 열린 PR 목록
gh pr view <번호> --repo kcci-1208/kcci_ROS --json state,reviewDecision,mergeStateStatus,reviews
```

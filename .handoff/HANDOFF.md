# PR 2 인수인계 (HSJ 개인 백업, 병합 대상 아님)

이 브랜치(`AutoSave_HSJ`)는 HSJ의 개인 백업이다. **PR을 만들거나 병합하지 않는다.** 이 메모 커밋(`.handoff/`)은 HSJ 브랜치에 넣지 않는다.

## 상황 (2026-12-10 기준)
- PR 1 [#21](https://github.com/kcci-1208/kcci_ROS/pull/21) (기획서·부록 업로드, HSJ → dev)이 리뷰어 CJW·JSH의 승인을 기다리는 중이다.
- PR 2(문서 재정비, setup 4.1)는 커밋 2개로 준비되어 있다. 이 브랜치에서 이 메모 커밋 바로 아래 두 커밋이다.
  - `docs(setup): 4.1 기획서 기준으로 문서 재정비 (서버 경유 구조, 규약 A·B·C, 영역 단위)`
  - `docs(setup): 4.1 tasks.md 영역 기준 재작성, 서버 경유 구조로 spec 수정`
- PR 2는 같은 HSJ → dev로 올려야 하므로, **PR 1이 병합된 뒤에만** 올린다. 병합 전에 HSJ에 푸시하면 PR 1에 섞인다.
- PR 2 본문은 `.handoff/pr2-body.md`, 리뷰어는 CJW(`Enolaton`)·JSH(`ning00120-pixel`)다(HSJ가 지시함).

## 이어서 하는 순서
명령은 Git Bash와 PowerShell에서 모두 동작한다.

1. **PR 1이 병합됐는지 확인한다.** `MERGED`가 아니면 멈춘다.
   ```
   gh pr view 21 --repo kcci-1208/kcci_ROS --json state
   ```
2. **저장소를 준비한다.** 새 PC라면 clone하고, 이미 있으면 `git fetch origin`만 한다. 커밋 이메일은 GitHub noreply 주소를 쓴다(GitHub Settings → Emails, 주소는 문서에 적지 않음).
   ```
   git clone https://github.com/kcci-1208/kcci_ROS.git
   cd kcci_ROS
   git config user.name GGomak1
   git config user.email "<GitHub noreply 주소>"
   git fetch origin
   ```
3. **PR 2 커밋으로 HSJ를 맞추고, 본문을 저장소 밖으로 꺼낸 뒤 메모 커밋을 뺀다.**
   ```
   git checkout -B HSJ origin/AutoSave_HSJ
   cp .handoff/pr2-body.md ../pr2-body.md
   git reset --hard HEAD~1
   git branch -u origin/HSJ
   git log --oneline -3
   ```
   맨 위 두 줄이 위의 PR 2 커밋 2개여야 한다. `.handoff/` 폴더가 사라졌는지 확인한다. PowerShell에서는 `cp` 대신 `Copy-Item`도 된다.
4. **`dev`를 합친다.** `docs/project-brief.md`, `docs/contracts-draft.md` 두 파일에서 add/add 충돌이 나는 것이 정상이다. 두 파일 모두 **HSJ 쪽(ours)** 을 쓴다. 다른 파일에서 충돌이 나면 멈추고 사람에게 묻는다.
   ```
   git merge origin/dev
   git checkout --ours docs/project-brief.md docs/contracts-draft.md
   git add docs/project-brief.md docs/contracts-draft.md
   git commit --no-edit
   ```
   2026-12-10에 이 순서를 모의로 시험했다. 결과 파일은 합치기 전 HSJ와 같았고, dev 대비 31개 파일이 바뀌었다.
5. **검증한다.** OpenSpec CLI가 없으면 `npm install -g @fission-ai/openspec`.
   ```
   openspec validate --all --strict
   git diff origin/dev --stat
   ```
   6개 통과, 변경 파일 31개 안팎이면 정상이다.
6. **푸시하고 PR을 만든다.** `gh`가 로그인되어 있어야 한다(`gh auth login`, HSJ 본인이 직접).
   ```
   git push origin HSJ
   gh pr create --repo kcci-1208/kcci_ROS --base dev --head HSJ --title "docs(setup): 4.1 기획서 기준으로 문서 재정비 (서버 경유 구조, 규약 A·B·C, 영역 단위)" --body-file ../pr2-body.md
   gh pr edit <새 PR 번호> --repo kcci-1208/kcci_ROS --add-reviewer Enolaton,ning00120-pixel
   ```

## 하지 말 것
- PR 1이 병합되기 전에 HSJ에 푸시하지 않는다.
- 강제 푸시, 이력 고쳐 쓰기, `dev`·`main` 직접 푸시를 하지 않는다.
- PR 2를 직접 병합하거나 승인하지 않는다.
- PR 1에 수정 요청이 달렸다면 위 순서를 진행하지 말고, 먼저 HSJ에게 알린다.

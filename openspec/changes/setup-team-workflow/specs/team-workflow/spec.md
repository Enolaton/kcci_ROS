## ADDED Requirements

### Requirement: Branch Model
저장소는 `main` ← `dev` ← 개인 브랜치(`HSJ`, `JSH`, `CJW`) 구조를 사용 SHALL 하며, `main`과 `dev`에는 직접 푸시할 수 없다.

#### Scenario: 개인 작업 병합
- **WHEN** 팀원이 자기 브랜치의 변경을 `dev`에 합치려 하면
- **THEN** 반드시 PR을 만들고, 작성자를 제외한 팀원 1명 이상의 승인을 받은 뒤 병합한다

#### Scenario: 직접 푸시 시도
- **WHEN** 관리자를 포함한 누군가가 `dev` 또는 `main`에 직접 푸시하려 하면
- **THEN** 브랜치 보호 규칙이 이를 거부한다

#### Scenario: 승인 후 추가 푸시
- **WHEN** 승인된 PR에 새 커밋이 푸시되면
- **THEN** 기존 승인이 무효가 되고 다시 승인을 받아야 병합할 수 있다

### Requirement: Safety-Critical Review
로봇이 움직이는 코드(`robot/`)의 PR은 작성자가 아닌 팀원 1명 이상이 승인하고 거치대 시험 결과를 포함 SHALL 한다.

#### Scenario: 안전 코드 PR
- **WHEN** `robot/` 아래 파일을 바꾸는 PR이 올라오면
- **THEN** PR 본문에 거치대 시험 결과가 있어야 승인할 수 있다

### Requirement: Project Report on Shared Channel
프로젝트 보고는 봇 계정으로 `일일보고` 채널에 매일 08:00쯤 게시 SHALL 되며, GitHub(`origin`)에 있는 정보만 사용한다.

#### Scenario: 정상 게시
- **WHEN** 08:00 보고 작업이 실행되면
- **THEN** 봇이 어제 완료, 진행률, 지연 항목, 담당자별 오늘 할 일을 한 통의 메시지로 게시하고 팀원에게 알림이 간다

#### Scenario: 개인 정보 제외
- **WHEN** 프로젝트 보고를 만들 때
- **THEN** 개인 PC의 미커밋 변경, 웹훅 URL, 토큰, 내부 IP는 메시지·문서·저장소 어디에도 포함되지 않는다

### Requirement: Personal Report via Direct Message
개인 보고는 본인이 원할 때 봇이 각자의 DM으로 보내 SHALL 하며, 본인 담당 작업과 리뷰 대기 PR만 포함한다.

#### Scenario: 개인 보고 전송
- **WHEN** 역할이 확정되고 개인 보고를 켠 팀원이 있으면
- **THEN** 해당 팀원에게만 DM이 가고 `일일보고` 채널에는 올라가지 않는다

### Requirement: PR Notifications
`pr-알림` 채널은 PR이 열리거나 리뷰가 요청되거나 병합될 때 알림을 받아야 SHALL 한다.

#### Scenario: PR 열림
- **WHEN** 팀원이 PR을 열면
- **THEN** GitHub 앱이 `pr-알림` 채널에 알림을 게시한다

### Requirement: Evidence-Based Task Completion
작업 완료 표시는 증거(병합된 PR, 실측 기록, 통과한 검증)가 있을 때만 해야 SHALL 한다.

#### Scenario: 증거 없는 완료
- **WHEN** 완료 증거가 없는 작업이 체크되어 있으면
- **THEN** 보고에서 미검증으로 표시하고 확인을 요청한다

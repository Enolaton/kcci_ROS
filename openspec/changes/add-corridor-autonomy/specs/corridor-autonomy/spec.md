## ADDED Requirements

### Requirement: Lidar-Based Obstacle Stop
자동 모드에서 전방 라이다 거리가 정지 거리 안으로 들어오면 판단 노드는 정지 명령을 발행 SHALL 한다.

#### Scenario: 고정 장애물 앞 정지
- **WHEN** 자동 모드로 전진 중 전방에 상자가 정지 거리 안으로 들어오면
- **THEN** 판단의 `cmd`가 0이 되고 `state`가 `STOP`, 이유 `obstacle_front`를 알린다

### Requirement: Turn Away When Free Space
사람이 없는 통제 시험에서 회전을 켠 경우, 필요한 구역을 관측할 수 있고 양옆·뒤가 충분히 비었으면 제자리 회전 SHALL 한다. 회전 중 사람 감지, 구역 여유 부족 또는 제한 시간 초과 시 정지 SHALL 한다.

#### Scenario: 회전 후 재전진
- **WHEN** 회전이 허용된 통제 시험에서 정면을 관측할 수 있고 양옆·뒤가 비어 있으면
- **THEN** 여유가 큰 쪽으로 제자리 회전하고, 새 관측에서 전방 여유가 지속적으로 확인되면 전진을 다시 시작한다

#### Scenario: 여유 공간 부족
- **WHEN** 양옆이나 뒤를 관측할 수 없거나 여유가 부족하면
- **THEN** 회전하지 않고 정지를 유지하며 이유 `no_free_space`를 알린다

#### Scenario: 기본 모드의 재출발
- **WHEN** 장애물이나 센서 단절로 정지한 뒤 새 정상 입력에서 전방 여유가 지속적으로 확인되면
- **THEN** 운영자가 자동 모드를 껐다가 다시 켤 때까지 속도 0을 유지한다

### Requirement: Explicit Auto Start and Stop
자동 모드는 서버의 `enable on:true` 이후에만 0이 아닌 이동 명령을 보내 SHALL 하며, 정지 요청이나 연결 끊김 시 즉시 멈춘다.

#### Scenario: 시작 전
- **WHEN** 자동 모드가 시작되지 않은 상태에서 전방이 비어 있으면
- **THEN** `cmd`는 0이고 상태는 `IDLE`이다

#### Scenario: 정지 요청
- **WHEN** 자동 주행 중 서버가 `enable on:false`를 보내면
- **THEN** 즉시 `cmd` 0을 보내고 상태가 `IDLE`, 이유 `disabled`가 된다

#### Scenario: 센서 끊김
- **WHEN** 서버의 `sensor`가 0.5초 동안 오지 않으면
- **THEN** `cmd` 0을 보내고 상태가 `STOP`, 이유 `link_lost`가 된다

### Requirement: Person Recognition as Aid
사람 인식은 CPU 추론으로 사람과 사물을 구분하는 보조 정보를 제공 SHALL 하며, 정지 판단은 라이다에 의존한다.

#### Scenario: 사람 감지
- **WHEN** 라이다가 가까운 장애물을 감지하고 카메라 영상에서 사람이 검출되면
- **THEN** `state`의 `person`이 `true`가 되고 이유가 `person`으로 표시된다

#### Scenario: 검출 불가
- **WHEN** 카메라 영상이 끊기거나 검출 결과가 불확실하면
- **THEN** `person`은 `null`(모름)로 처리되고 라이다 기반 정지는 그대로 유지된다

#### Scenario: 성능 기준
- **WHEN** CPU 추론을 측정하면
- **THEN** 초당 5프레임 이상과 촬영→판단 지연 0.5초 이하를 만족하는지가 기록되고, 미달 시 AI HAT 활용 검토의 근거가 된다

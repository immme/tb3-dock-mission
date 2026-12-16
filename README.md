# AMR 작업대 정밀 도킹 (TurtleBot3)

Nav2로 작업대 사이를 주행하고, 작업대 앞 V자 표지(V판)를 LiDAR로 찾아 정확히 붙는 도킹을 만든다. 지도 위치로만 설 때와 같은 조건에서 도킹 오차를 비교하고, 링크가 끊겨도 임무를 이어 간다.

> **In short:** A TurtleBot3 mission that docks precisely at workstations by finding a V-shaped marker with a 2D LiDAR, compares docking error against stopping at a map pose under the same conditions, and resumes after a link loss.

## 문제

```mermaid
flowchart LR
  subgraph PC["노트북"]
    MIS["미션 노드<br/>복구 정책"]
    DOCK["Nav2<br/>docking_server"]
    MIS --> DOCK
  end
  subgraph ROBOT["로봇 (TurtleBot3 Burger)"]
    NODE["turtlebot3_node<br/>(명령 시간 초과 패치)"]
    LIDAR["LiDAR"]
  end
  V["V판<br/>(작업대 앞)"]
  DOCK -- "/cmd_vel (Wi-Fi)" --> NODE
  LIDAR -- "/scan (Wi-Fi)" --> DOCK
  NODE -- "/odom (Wi-Fi)" --> MIS
  LIDAR -. 본다 .-> V
```

작업대에 정확히 붙는 것이 핵심이고, 링크가 끊겨도 임무를 이어 갈 수 있어야 한다.

- **정확히 서기**: 지도 위 위치만 보고 서면 위치 추정 오차만큼 빗나간다. 작업대에 정확히 붙으려면 작업대 자체를 보고 서야 한다.
- **끊김을 알기**: 링크가 끊기면 노트북 쪽 노드에는 기본 설정으로는 오류가 오지 않고 메시지가 그냥 멈춘다. 임무는 "로봇에서 아무것도 안 온다"는 것을 스스로 알아채야 한다.
- **이어 가기**: 링크가 돌아왔을 때, 끊기기 전의 도킹 요청을 그대로 믿어도 되는지 알 수 없다.

## 접근 방법

1. **V판 검출**: LiDAR 점에서 두 직선을 맞추고 그 꼭짓점과 방향으로 작업대 자세를 낸다.
2. **도킹**: Nav2의 opennav_docking(`SimpleNonChargingDock`)에 검출한 자세를 넣는다. 바꾼 설정마다 이유를 남긴다.
3. **임무**: 작업대 목록을 돌며 도킹 → 대기 → 언독 → 다음. 실패하면 재시도 · 건너뛰고 보고 · 귀환.
4. **복구 정책**: 링크 침묵 · 도킹 결과 · 재시도 수로 다음 행동을 정하는 판단을 ROS와 분리해 단위 테스트한다.
5. **같은 조건 비교**: 아래 세 조건을 같은 출발 위치 · 같은 횟수로 재고, 실패도 모두 보고한다.

| 조건 | 무엇으로 서나 |
| --- | --- |
| (a) Nav2 목표만 | 지도 위 목표점 |
| (b) 도킹 + 지도 위치 | 도킹 컨트롤러, 작업대 자세는 지도에 적어 둔 값 |
| (c) 도킹 + V판 검출 | 도킹 컨트롤러, 작업대 자세는 LiDAR로 찾은 값 |

## 만드는 것

| 구성 | 역할 |
| --- | --- |
| V판 검출기 | `/scan` → 직선 맞추기 → V 판정 → 작업대 자세 |
| 도킹 설정 | opennav_docking 파라미터와 결정 기록 |
| 미션 노드 | 작업대 순회, 실패 처리, 보고 |
| 복구 정책 | 계속 · 일시정지 · 재시도 · 건너뜀 · 재개 · 귀환을 정하는 순수 함수와 테스트 |
| 측정 도구 | 바깥 기준(바닥 눈금) 오차, 성공률, 걸린 시간, 끊김 구간의 시간 |

## 범위와 한계

- **안전 등급 기능이 아니다.** 위험 분석과 인증을 거치지 않았다.
- 로봇 한 대, 실내(가구가 있는 집), 저속(0.15m/s), 공유기 하나에서만 시험한다.
- 링크 끊김은 노트북에서 로봇 주소를 막아 흉내 낸 것이다.
- 하지 않기로 한 것과 이유는 [not-doing](docs/not-doing.md)에 있다.

## 문서

| 문서 | 내용 |
| --- | --- |
| [fault-table](docs/fault-table.md) | 임무 쪽 고장 분석표 |
| [requirements](docs/requirements.md) | 요구사항과 합격 기준 |
| [test-procedure](docs/test-procedure.md) | 시험 절차와 숫자 쓰는 법 |
| [decisions](docs/decisions/) | 설계 결정 기록 |
| [diagnosis-notes](docs/diagnosis-notes.md) | 실제로 겪은 문제의 진단 기록 |

## 환경

Ubuntu 24.04 · ROS 2 Jazzy · Nav2 (opennav_docking) · Gazebo Harmonic · TurtleBot3 Burger

## 라이선스

[Apache-2.0](LICENSE)

# FirstEduKit Supabase 자동 복원 봇

대상 프로젝트: `azijugfwobxykipfvmok` (FirstEduKitSeries-Seoul, 2026-12-04 서울 이전)

매시간 17분(한국 시간도 매시간 17분)에 프로젝트 상태를 확인합니다. `INACTIVE`일 때만 공식 Management API로 복원을 한 번 요청합니다. 정상 프로젝트는 변경하지 않으며, 이미 복원 중이면 추가 요청 없이 기다립니다. 최대 10분 동안 `ACTIVE_HEALTHY` 여부를 확인하고 실패하면 Actions 실행을 실패 처리합니다. 학생 데이터나 DB 테이블을 읽지 않습니다.

## 처음 한 번 설정

1. Supabase 계정에서 Management API 액세스 토큰을 생성합니다: https://supabase.com/dashboard/account/tokens
2. 저장소 Settings → Secrets and variables → Actions → New repository secret에서 이름 `SUPABASE_ACCESS_TOKEN`, 값으로 토큰을 저장합니다. anon/publishable/service_role 키가 아니라 Management API 토큰입니다. 세분화 토큰을 사용한다면 대상 프로젝트에 `project_admin_read`, `project_admin_write` 권한이 필요합니다. 토큰을 코드나 채팅에 넣지 마세요.
3. Actions → Supabase auto restore → Run workflow에서 기본값인 상태 확인(dry run)을 실행합니다.
4. 확인이 성공하면 dry run 체크를 해제해 실제 복원을 시험합니다. 활성 프로젝트는 복원 요청을 보내지 않습니다. 이후 시간별 자동 실행은 실제 복원 모드입니다.

Actions 실행에 `SUPABASE_ACCESS_TOKEN is missing or empty` 오류가 표시되면 이 저장소의 Actions 저장소 시크릿에 위 이름으로 토큰을 저장한 뒤 dry run을 다시 실행하세요. 상태 확인에도 토큰이 필요합니다.

워크플로 파일은 기본 브랜치에 있어야 합니다. 토큰 미설정/만료 또는 권한 부족 시 실행은 실패하며 설정 후 다시 실행해야 합니다. 실패 알림은 GitHub 계정 Settings → Notifications → Actions에서 설정하세요. 이 봇은 별도 메시지를 전송하지 않습니다.

## 운영 시 유의할 점

- GitHub 예약 실행은 지연되거나 생략될 수 있어 정시 실행 또는 상시 가용성을 보장하지 않습니다. 중지 직후부터 다음 점검과 복원이 완료될 때까지 앱 접속이 안 될 수 있습니다.
- 공개 저장소는 저장소 활동이 60일 없으면 예약 실행이 비활성화될 수 있습니다. Actions 탭에서 재활성화하거나 비공개 저장소에서 운영하세요. 비공개 저장소는 계정의 Actions 사용량 제한을 확인하세요.
- 이 봇은 의도적으로 수동 중지한 프로젝트도 깨웁니다. 유지보수나 장기 중지가 필요하면 Actions에서 이 워크플로를 Disable 하세요.
- 복원 POST는 실패/타임아웃 시 자동 재시도하지 않습니다. 요청이 이미 처리되었을 수 있으므로 다음 실행에서 상태부터 확인합니다.
- `ACTIVE_HEALTHY`는 프로젝트 상태 확인입니다. FirstEduKit의 로그인/개별 API에 대한 종단 간 검사는 포함하지 않습니다.
- 복원 불가 상태나 데이터 복구가 필요한 프로젝트는 수동 처리가 필요합니다. 데이터 백업을 대체하지 않습니다.

## 로컬 검사

Python 3.10 이상, 외부 패키지 설치 불필요:

```sh
python -m unittest discover -s tests -v
```

## 공식 문서

- 상태 조회: https://supabase.com/docs/reference/api/v1-get-project
- 복원: https://supabase.com/docs/reference/api/v1-restore-a-project
- GitHub 예약 실행: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule

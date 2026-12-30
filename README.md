# Scene Stream TinyASR

한국어 우선 로컬 STT 동반 패키지입니다. **GPL-3.0-or-later**로 별도 관리하며 [Scene Stream Core](https://github.com/hoony5/scene-stream-core)의 Apache-2.0 소스에 링크하지 않습니다. 이 저장소에는 워커·설치 스크립트의 소스만 포함하며 업스트림 소스, 모델 가중치, 실행 파일은 포함하지 않습니다. 정확한 업스트림 파일과 모델을 사용자가 명시적으로 내려받고 로컬 빌드합니다.

## 설치

Python 3.10+, HTTPS 인증서 검증 가능한 네트워크, Rust/Cargo edition 2024 지원(실측 Rust 1.94 이상), 해당 플랫폼의 네이티브 링커(Windows MSVC Build Tools, macOS Command Line Tools, Linux C toolchain)가 필요합니다.

```sh
python setup.py --download
python setup.py
python setup.py --wav sample.wav
```

설치 위치는 기본 `.install`; `--root PATH`로 변경 가능합니다. curl이 있으면 사용하고, 없으면 Python의 TLS 검증 경로를 사용합니다. 다운로드는 약 40.57 MB이며 소스, 모델, GPL 원문 및 모델 카드를 각각 해시·크기 검증합니다. 모델 압축 해제 결과도 검증합니다. 설치 후 오프라인 재검증 및 전사가 가능하며 PATH·시스템 설치·마이크·클라우드 호출을 변경하거나 활성화하지 않습니다. 기존 불일치 설치는 보존하고 거부합니다. 중단된 잠금은 다른 설치 프로세스가 없음을 확인한 뒤 해당 설치 경로의 .install-lock 파일만 수동 제거하십시오.

입력은 16 kHz 모노 PCM16 WAV, 0초 초과 10초 이내입니다. 출력은 UTF-8 텍스트만이며 자동 명령 실행은 하지 않습니다.

## 코어 연결

전사 결과를 확인한 후 코어에서 명시적으로 텍스트 입력을 사용합니다(코어 디렉터리 기준).

```sh
target/setup/sqlite/scene-stream assist --text "화면 상태 알려줘." -- config/runtime.json --intents config/intent-ko.json
```

Windows에서는 코어 실행 파일에 .exe를 붙입니다. 승인되지 않은 실행이나 마이크 자동 활성화는 하지 않습니다.

## 라이선스 및 출처

- 워커와 설치 스크립트: GPL-3.0-or-later, [LICENSE](LICENSE).
- TinyASR 소스: [고정 커밋](https://github.com/dkaraush/tinyasr/tree/39021c5372df3d311c9968583c60331e03ab097b), GPL-3.0-or-later.
- 한국어 모델과 VAD: [고정 모델 저장소](https://huggingface.co/TelegramMessenger/TinyASR/tree/7a22af6ecb5b28aab96afb92be6b528b079a4d7d), 모델 카드 GPL-3.0. 원문은 설치 후 model-notices에 보존합니다. 구성 요소의 개별 권리까지 이 문서로 확정하지 않습니다.
- [핀 및 해시](artifacts.json). 가중치 및 빌드 바이너리 재배포 없음. 별도 프로세스 경계는 라이선스 법률 자문을 대체하지 않습니다.

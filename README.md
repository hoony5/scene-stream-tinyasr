# Scene Stream TinyASR

한국어 우선 로컬 STT 동반 패키지입니다. **GPL-3.0-or-later**로 별도 관리하며 [Scene Stream Core](https://github.com/hoony5/scene-stream-core)의 Apache-2.0 소스에 링크하지 않습니다. 이 저장소에는 워커·설치 스크립트의 소스만 포함하며 업스트림 소스, 모델 가중치, 실행 파일은 포함하지 않습니다. 정확한 업스트림 파일과 모델을 사용자가 명시적으로 내려받고 로컬 빌드합니다.

## 설치

macOS / Linux:

```sh
git clone https://github.com/hoony5/scene-stream-tinyasr.git
cd scene-stream-tinyasr
python3 setup.py --download
python3 setup.py --wav sample.wav
```

Windows (x64 Developer PowerShell 또는 개발자 명령 프롬프트에서 실행):

Python 3.10+, HTTPS 인증서 검증 가능한 네트워크, Rust/Cargo edition 2024 지원(실측 Rust 1.94 이상), 해당 플랫폼의 네이티브 링커(Windows MSVC Build Tools, macOS Command Line Tools, Linux C toolchain)가 필요합니다.

```powershell
git clone https://github.com/hoony5/scene-stream-tinyasr.git
cd scene-stream-tinyasr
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

## 실제 검증 (2026-12-30)

최종 설치기 커밋 `3cd192d`의 신규 설치를 3개 환경에서 검증했습니다. 27개 다운로드 아티팩트(합계 40,566,940 B), 압축 해제 한국어 모델/VAD, 로컬 네이티브 실행 파일을 검증했습니다. 동일한 16 kHz 모노 합성 WAV SHA-256 `a2efff284671ce62775136fcb21e4ce2c37370e847743e93c4474c967d917afd`를 사용했습니다.

| 환경 | 다운로드·빌드 | 동일 문장 전사 | 코어 읽기 과업/종료 | 전사 경로 ms |
| --- | --- | --- | --- | ---: |
| macOS ARM64 | 통과 | 일치 | verified / 정상 | 1,248.32 |
| Debian Linux x86_64 (WSL2) | 통과 (Python HTTPS) | 일치 | verified / 정상 | 595.66 |
| Windows AMD64 (MSVC) | 통과 | 일치 | verified / 정상 | 2,562.68 |

모든 환경에서 잘못된 PCM, 잘못된 WAV 샘플레이트, 미승인 다운로드 경로 및 동일 크기 해시 손상 파일을 거부했습니다. Windows/Linux에서 기존 6개 clean 합성 발화 (115자)를 추가 시험한 결과 각각 **CER 0/115 = 0%**, 중앙값 **1,161.55 / 580.59 ms**였습니다. CPU 2스레드, beam 4. 전사 경로 시간은 Python 시작·설치 무결성 해싱·WAV 처리·모델 로드·추론을 포함합니다(코어 실행 시간 제외). 각 조건 단일 cold-path 실행이며 OS 간 성능 순위 또는 실사용 정확도 보장이 아닙니다. macOS는 공통 1개 문장만 시험했습니다. 사람 발화·물리 마이크·장시간 시험은 미검증입니다.

[실측 원장](docs/verification.json) · [검증 도구](verify.py)

동일 의미의 자체 합성 또는 녹음 WAV로 재현하려면 (전사 기대문장: “화면 상태 알려줘”, 16 kHz 모노 PCM16, 최대 10초):

```sh
python3 verify.py --wav sample.wav --core /path/to/scene-stream
```

Windows에서는 `python` 및 `scene-stream.exe` 경로를 사용합니다. 테스트는 읽기 권한만 부여한 임시 설정을 생성합니다. 원본 시험 WAV는 배포하지 않으므로 동일한 음성 파일이 없으면 본인의 새로운 WAV에 대해 검증합니다. 기존 6개 데이터도 해시와 측정 결과만 공개합니다.

## 라이선스 및 출처

- 워커와 설치 스크립트: GPL-3.0-or-later, [LICENSE](LICENSE).
- TinyASR 소스: [고정 커밋](https://github.com/dkaraush/tinyasr/tree/39021c5372df3d311c9968583c60331e03ab097b), GPL-3.0-or-later.
- 한국어 ASR 모델: [고정 모델 저장소](https://huggingface.co/TelegramMessenger/TinyASR/tree/7a22af6ecb5b28aab96afb92be6b528b079a4d7d), 모델 카드 GPL-3.0. 원문은 설치 후 model-notices에 보존합니다.
- Silero VAD: **MIT**, 공식 v6.3 ONNX와 기존 압축 해제 모델의 SHA-256 및 바이트 일치 확인. [MIT 원문](LICENSES/Silero-VAD-MIT.txt) · [출처와 라이선스 검증](docs/vad-license.ko.md). 기존 모델 저장소의 GPL 고지와 구분하여 MIT 고지를 보관하며, 별도 배포물을 구성할 경우 함께 포함합니다. 구성 요소별 법률적 결론을 의미하지 않습니다.
- [핀 및 해시](artifacts.json). 가중치 및 빌드 바이너리 재배포 없음. 별도 프로세스 경계는 라이선스 법률 자문을 대체하지 않습니다.

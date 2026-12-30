# Silero VAD 라이선스·출처 검증

기준: 2026-12-30. 기존 TinyASR 설치기의 고정 아티팩트를 변경하지 않았다.

## 확인된 원본

| 항목 | 확인 결과 |
| --- | --- |
| 원본 | Silero VAD v6.3 |
| 모델 변경 커밋 | `57053ec6ef95ab4704d380e3ff5b98c2f093586c` |
| v6.3 태그 커밋 | `63d4a2a7bfce8cd9bb39ed8fa0afcb5236d73e01` |
| 원본 파일 | `src/silero_vad/data/silero_vad.onnx` |
| Git blob SHA-1 | `f3aa68d990e039c19832edc9c04f79e473bf71b3` (두 커밋 동일) |
| TinyASR 다운로드 압축 SHA-256 | `4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13` |
| 압축 해제 / Silero 원본 SHA-256 | `f6f4407b41e05e277e7f5cfd9b9ae957b1dfe763c6076a934734c0b448e09b31` |
| 압축 해제 / 원본 크기 | 2,204,103 B |
| 비교 | 실제 설치 파일, gzip 해제 결과, 공식 Git 원본을 바이트 단위 비교하여 일치 |
| 라이선스 | MIT (Silero Team, 2020-present) |

[공식 모델 원본](https://github.com/snakers4/silero-vad/blob/57053ec6ef95ab4704d380e3ff5b98c2f093586c/src/silero_vad/data/silero_vad.onnx) · [공식 MIT 원문](https://github.com/snakers4/silero-vad/blob/57053ec6ef95ab4704d380e3ff5b98c2f093586c/LICENSE) · [보관한 MIT 원문](../LICENSES/Silero-VAD-MIT.txt) · [기계 판독 검증 원장](vad-license-evidence.json)

## 판단 범위

- 고정 TinyASR 소스 README는 VAD가 Silero MIT임을 명시한다. TinyASR의 한국어 ASR 모델과 소스는 그 고정 버전의 GPL 조건을 별도로 유지한다.
- Silero v6.3 커밋의 LICENSE와 README 본문은 MIT이며, README 배지의 대체 텍스트에 CC BY-NC 4.0 표기가 남아 있지만 배지 이미지와 링크는 MIT이다. [공식 유지보수자 답변 #817](https://github.com/snakers4/silero-vad/discussions/817)도 앞선 v6.2.3 ONNX의 라이선스를 MIT라고 명시한다. 이 답변은 v6.3 개별 법적 의견이 아니라 보강 근거다.
- MIT는 사용·수정·배포 등의 허용 조건으로 저작권 및 허가 고지의 보존을 요구한다. 동반 저장소에 원문을 보관했다. 설치기가 다운로드하는 기존 모델 저장소의 GPL 원문과 이 MIT 원문을 구분해 함께 유지한다. 사용자가 설치 디렉터리를 별도 배포물로 구성할 경우 `LICENSES/Silero-VAD-MIT.txt`를 그 배포물에도 포함한다.
- 이 저장소는 ONNX, 압축 파일, 한국어 ASR 가중치 또는 실행 바이너리를 자체 배포하지 않는다. Apache 코어에 GPL 워커 또는 이 모델을 링크하거나 포함하지 않는다. 고정 버전의 원본 및 공개 라이선스 식별을 검증한 것이며, 결합 저작물 여부·데이터셋 권리·모든 국가에서의 재배포 가능성에 관한 법률 자문은 아니다.

## 재검증

```sh
git clone https://github.com/snakers4/silero-vad.git
git -C silero-vad show 57053ec6ef95ab4704d380e3ff5b98c2f093586c:src/silero_vad/data/silero_vad.onnx > upstream.onnx
shasum -a 256 upstream.onnx /path/to/install/models/silero_vad.onnx
cmp upstream.onnx /path/to/install/models/silero_vad.onnx
```

기존 3 OS 설치·전사·읽기 과업 원장은 그대로 유지된다. 모델, 워커, 다운로드 manifest, 설치기 동작을 변경하지 않았다.

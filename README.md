# PPT 템플릿 저장소

다브인터네셔널 PPT를 바탕으로 발표자료를 제작하는 **다브인터네셔널 탬플릿** 스킬입니다. 원본 PPT, AI 작업 지침, 문구 교체 스크립트를 포함합니다.

## 포함 파일

| 경로 | 용도 |
|---|---|
| `skills/dav-international-template/SKILL.md` | AI가 읽는 스킬 지침 |
| `skills/dav-international-template/assets/DAV_International_Template.pptx` | 16:9 비율, 5장 원본 템플릿 |
| `skills/dav-international-template/assets/DAV_Logo.png` | 템플릿에 적용된 다브인터네셔널 가로형 로고 원본 |
| `skills/dav-international-template/scripts/template_text.py` | 도형·표 텍스트 조회 및 문구 교체 |
| `requirements.txt` | Python 의존성 |

원본 5장은 **표지 → 목차 → 핵심 내용 → 비교표 → 마무리** 순서입니다.

## Codex에서 설치

이 저장소를 내려받아 `skills/dav-international-template` 폴더 전체를 본인의 Codex 스킬 폴더로 복사합니다. `SKILL.md` 파일만 복사하면 원본 PPT와 스크립트를 사용할 수 없습니다.

Windows PowerShell 예시:

```powershell
git clone https://github.com/thesave777-bit/ppt-template.git
New-Item -ItemType Directory -Force "$env:USERPROFILE\.codex\skills" | Out-Null
Copy-Item -Recurse '.\ppt-template\skills\dav-international-template' "$env:USERPROFILE\.codex\skills\dav-international-template"
```

이미 같은 이름의 스킬이 있다면 먼저 백업하고 필요한 파일만 갱신하세요. `CODEX_HOME`을 별도로 설정한 환경은 그 경로의 `skills` 폴더를 사용합니다. 설치 후 새 세션에서 스킬을 불러오세요. 이 저장소 업로드만으로 각 사용자의 Codex에 자동 설치되지는 않습니다.

## 스킬 사용법

Codex에 다음처럼 요청합니다.

```text
$dav-international-template
첨부한 사업계획서로 임원 보고용 PPT를 만들어줘.
다브인터네셔널 템플릿의 색상과 로고를 유지하고, 표지·목차·핵심 내용·비교표·마무리 5장으로 구성해줘.
발표자는 홍길동, 부서는 경영기획팀이야.
제공 자료에 없는 수치는 만들지 말고, 편집 가능한 PPTX로 저장해줘.
```

수정 요청 예시:

```text
$dav-international-template
기존 PPT의 비교표를 첨부한 최신 데이터로 바꿔줘.
브랜드 디자인과 슬라이드 비율을 유지하고, 긴 문장은 읽기 쉽게 줄여줘.
```

ChatGPT 등 설치 방식이 다른 환경에서는 해당 환경에서 스킬 폴더 가져오기를 지원하는지 확인하세요. 가져오기를 지원하지 않으면 원본 PPT와 `SKILL.md`를 함께 제공하고 지침에 따라 작업하도록 요청할 수 있습니다. Python 파일 실행과 PPT 편집이 가능한 환경이 필요합니다.

## 스크립트로 직접 문구 바꾸기

Python 3.10 이상을 권장합니다. 저장소 루트에서 실행합니다.

```bash
python -m pip install -r requirements.txt
python skills/dav-international-template/scripts/template_text.py inspect
```

조회 결과에서 바꿀 문구의 `slide`와 `shape_id`를 찾습니다. 슬라이드는 **1부터**, 표의 행·열은 **0부터** 시작합니다. 다음 `changes.json`의 ID는 설명용이므로 실제 조회 결과로 바꿉니다.

```json
{
  "replacements": [
    {"slide": 1, "shape_id": 8, "text": "2027년 사업계획"},
    {"slide": 4, "shape_id": 10, "row": 0, "col": 0, "text": "구분"}
  ]
}
```

```bash
python skills/dav-international-template/scripts/template_text.py apply changes.json output/report.pptx
```

다른 템플릿을 사용할 때는 두 명령 모두 `--template path/to/template.pptx`를 지정합니다. 기본 템플릿 자체를 교체하려면 assets의 동일 이름 파일을 바꾼 뒤 반드시 `inspect`를 다시 실행하세요. 파일마다 도형 ID와 구조가 달라질 수 있습니다.

## 지원 범위와 확인 사항

- 스크립트는 기존 도형과 표 셀을 유지하며 텍스트를 교체합니다. 첫 글자 서식을 유지하므로 한 상자 안의 여러 서식·하이퍼링크·글머리표 수준은 별도 편집이 필요합니다.
- 장수 추가, 이미지·차트 교체, 글자 크기 자동 조정, 넘침 검사, 렌더링은 자동화하지 않습니다. 스킬 사용 시 가능한 편집 도구로 처리하고 결과를 확인합니다.
- 결과 PPT를 PowerPoint 등에서 열어 글자 넘침, 겹침, 표 값, 안내 문구 잔존 여부를 확인하세요.
- 스크립트는 AI API를 호출하지 않습니다. AI 서비스 사용 비용과 외부 편집 도구의 이용 조건은 각 환경을 따릅니다.
- 템플릿과 포함 로고의 사용·배포 권한은 권리자의 조건을 따릅니다. 이 저장소에는 별도 오픈소스 라이선스를 부여하지 않았습니다.

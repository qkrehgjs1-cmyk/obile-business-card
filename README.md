# 전자명함 (Mobile Business Card)

QR 코드로 여는 모바일 전자명함 템플릿과 고객 카드 모음입니다.

## 구조
- `template.html.txt` — 디자인 템플릿 (테마 4종)
- `make_card.py` — 고객 JSON으로 카드 생성
- `client-sample.json` — 입력 예시
- `cards/<고객명>/index.html` — 배포되는 고객 카드

## 새 고객 카드 만들기
1. `client-sample.json` 복사 후 고객 정보 입력
2. `python3 make_card.py 고객.json cards/고객명 --qr https://<계정>.github.io/<repo>/cards/고객명/`
3. 커밋·푸시하면 GitHub Pages에 자동 배포

## 배포 설정 (최초 1회)
GitHub 저장소 Settings → Pages → Source: GitHub Actions 선택.
이후 `main` 브랜치 푸시마다 `.github/workflows/pages.yml`이 배포합니다.

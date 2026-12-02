포트폴리오 소개 (app_05_09.py)
: 본 포트폴리오는 미니 POS & 매출 분석기형태로 입력 파일(csv) 및 웹 입력을 기반으로한 데이터의 분석과 streamlit을 통한 웹 화면을 구현을 목표로 한다.

로컬/Streamlit 실행 명령어
: python -m streamlit run app_05_09.py --server.address 127.0.0.1

입력 데이터 형식
: 입력 데이터는 product,quantity,price(예: book,1,12000) 순서의 행으로 이루어진 csv로 한정한다.
: 챗봇이 참고할 운영 규약에 관련된 파일은 data/policies폴더에 위치시켜야하며 txt파일로 한정한다.

환경변수 및 배포 주의사항
: 

배포된 앱 URL(배포 안됨)
: ModuleNotFoundError: This app has encountered an error. The original error message is redacted to prevent data leaks. Full error details have been recorded in the logs (if you're on Streamlit Cloud, click on 'Manage app' in the lower right of your app).
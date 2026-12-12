"""pytest가 이 폴더를 프로젝트 뿌리로 삼아 `board` 패키지를 찾게 합니다. (제공 파일)"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

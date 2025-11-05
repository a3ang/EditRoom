# 커스텀 프롬프트 사용법 (초간단 가이드)

## 🚀 바로 사용하기

### 방법 1: 가장 간단한 사용

```python
from tools.room_info_formatter import RoomInfoFormatter
from tools.custom_prompt_config import CustomPromptConfig

# 1. 룸 정보 보기
formatter = RoomInfoFormatter(scene)
print(formatter.format_as_text())

# 2. 커스텀 프롬프트로 LLM 메시지 생성
config = CustomPromptConfig("configs/custom_prompts/example_korean.json")
message = config.build_prompt(
    prompt_type="command_generation",
    scene=scene,
    instruction="침대를 왼쪽으로 1미터 이동"
)

# 3. OpenAI API 호출
# response = openai.ChatCompletion.create(**message)
```

---

## 📂 필요한 파일들

이 파일들을 당신의 EditRoom 디렉토리에 복사하세요:

```
EditRoom/
├── tools/
│   ├── room_info_formatter.py          ← 새 파일
│   └── custom_prompt_config.py         ← 새 파일
├── configs/
│   └── custom_prompts/
│       ├── example_simple.json         ← 새 파일
│       ├── example_korean.json         ← 새 파일
│       └── example_advanced.json       ← 새 파일
└── simple_inference_with_custom_prompt.py  ← 예시 파일
```

---

## 🔧 설정 파일 만들기

`my_config.json` 파일 생성:

```json
{
    "use_custom_prompts": true,
    "room_info_format": "compact",
    "include_room_size": true,
    "prompts": {
        "command_generation": {
            "system_prompt": "당신은 3D 룸 편집 전문가입니다.",
            "user_prompt_template": "룸: {room_info}\n명령: {instruction}"
        }
    }
}
```

---

## 💡 실제 Inference에서 사용

### 케이스 1: 룸 정보만 필요할 때

```python
from tools.room_info_formatter import RoomInfoFormatter

formatter = RoomInfoFormatter(scene)

# 오브젝트 리스트
objects = formatter.get_objects_info()
for obj in objects:
    print(f"{obj['class']} at {obj['position']}")

# 방 크기
room_size = formatter.get_room_size()
print(f"방 크기: {room_size['width']} x {room_size['depth']} m")
```

### 케이스 2: LLM 프롬프트 커스터마이징

```python
from tools.custom_prompt_config import CustomPromptConfig

config = CustomPromptConfig("my_config.json")

message = config.build_prompt(
    prompt_type="command_generation",
    scene=scene,
    instruction="add a chair"
)

# message를 OpenAI API에 전달
```

### 케이스 3: 직접 프롬프트 만들기 (설정 파일 없이)

```python
from tools.room_info_formatter import RoomInfoFormatter

formatter = RoomInfoFormatter(scene)
room_info = formatter.format_for_llm_prompt(style="compact")

# 직접 프롬프트 구성
my_prompt = f"""
현재 방 상태:
{room_info}

목표: 침대를 왼쪽으로 1미터 이동

어떻게 해야 할까요?
"""

# LLM에 전달
```

---

## 📊 룸 정보 포맷 종류

```python
formatter = RoomInfoFormatter(scene)

# 1. Detailed (모든 정보 포함)
detailed = formatter.format_for_llm_prompt(style="detailed")
# 출력: 좌표계 설명 + 방 크기 + 모든 오브젝트 상세 정보

# 2. Compact (간결)
compact = formatter.format_for_llm_prompt(style="compact")
# 출력: "Room: 5x6m\nObj0: bed pos=[0,0,0] size=[1.2,0.5,2.0] rot=0°"

# 3. Minimal (최소)
minimal = formatter.format_for_llm_prompt(style="minimal")
# 출력: "Object 0: bed at [0,0,0]"

# 4. JSON
json_str = formatter.format_as_json()
# 출력: {"scene_id": "...", "objects": [...], ...}
```

---

## 🌐 다국어 지원

### 영어 프롬프트

```json
{
    "prompts": {
        "command_generation": {
            "system_prompt": "You are a 3D room editing expert.",
            "user_prompt_template": "Room: {room_info}\nCommand: {instruction}"
        }
    }
}
```

### 한국어 프롬프트

```json
{
    "prompts": {
        "command_generation": {
            "system_prompt": "당신은 3D 룸 편집 전문가입니다.",
            "user_prompt_template": "룸 정보: {room_info}\n명령: {instruction}"
        }
    }
}
```

---

## 🔍 테스트하기

```bash
# 간단한 예시 실행
python3 simple_inference_with_custom_prompt.py

# 전체 데모 실행
python3 examples/custom_prompt_demo.py
```

---

## 📝 주요 함수 정리

### RoomInfoFormatter

```python
formatter = RoomInfoFormatter(scene)

# 전체 정보 (딕셔너리)
room_info = formatter.get_full_room_info(include_room_size=True)

# 오브젝트 정보만
objects = formatter.get_objects_info()

# 방 크기
room_size = formatter.get_room_size()

# 텍스트 포맷
text = formatter.format_as_text()
text = formatter.format_for_llm_prompt(style="detailed")  # or "compact", "minimal"

# JSON 포맷
json_str = formatter.format_as_json()
```

### CustomPromptConfig

```python
config = CustomPromptConfig("config.json")

# 프롬프트 생성
message = config.build_prompt(
    prompt_type="command_generation",  # or "plan_generation"
    scene=scene,
    instruction="your instruction here",
    # 추가 파라미터 (선택사항)
    target_object_index=0,
    class_labels=["bed", "chair", "table"]
)
```

---

## ⚙️ 좌표계

EditRoom 좌표계:
- **좌표**: `[x, y, z]` (미터)
- **방향**:
  - `+x` = 오른쪽, `-x` = 왼쪽
  - `+y` = 위, `-y` = 아래
  - `+z` = 앞, `-z` = 뒤
- **크기**: 바운딩 박스의 절반 길이
- **각도**: Y축 회전, 도 단위, 반시계방향=양수

---

## 🎯 자주 묻는 질문

**Q: 기존 코드를 많이 수정해야 하나요?**
A: 아니요. 기존 코드는 그대로 두고, 필요한 부분만 새 함수를 호출하면 됩니다.

**Q: 룸 크기 정보가 정확한가요?**
A: 모든 오브젝트를 포함하는 바운딩 박스를 계산합니다. 실제 방 크기가 아니라 가구들이 차지하는 영역입니다.

**Q: 설정 파일 없이 사용할 수 있나요?**
A: 네, `RoomInfoFormatter`만 사용해서 룸 정보를 가져온 후 직접 프롬프트를 만들 수 있습니다.

**Q: OpenAI API가 아닌 다른 LLM을 사용할 수 있나요?**
A: 네, `message` 딕셔너리의 형식만 맞춰서 원하는 LLM에 전달하면 됩니다.

---

## 🎬 완전한 예시

```python
from src.data.threed_front import ThreedFront
from tools.room_info_formatter import RoomInfoFormatter
from tools.custom_prompt_config import CustomPromptConfig
import openai

# 1. 데이터 로드
scenes = ThreedFront.load_from_folder("path/to/your/data")
scene = scenes[0]

# 2. 룸 정보 확인
formatter = RoomInfoFormatter(scene)
print("현재 방 정보:")
print(formatter.format_as_text())

# 3. 커스텀 프롬프트로 LLM 호출
config = CustomPromptConfig("configs/custom_prompts/example_korean.json")
message = config.build_prompt(
    prompt_type="command_generation",
    scene=scene,
    instruction="침대를 왼쪽으로 1미터 이동하고 45도 회전"
)

# 4. OpenAI API 호출
response = openai.ChatCompletion.create(**message)
result = response['choices'][0]['message']['content']
print("LLM 응답:", result)
```

---

더 자세한 내용은 `docs/CUSTOM_PROMPTS_GUIDE.md`를 참고하세요.

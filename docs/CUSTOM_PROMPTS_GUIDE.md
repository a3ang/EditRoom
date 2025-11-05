# EditRoom 커스텀 프롬프트 가이드 / Custom Prompts Guide

이 가이드는 EditRoom의 inference (add object, object 이동 등) 시 룸 정보를 지정하고 LLM 프롬프트를 커스터마이징하는 방법을 설명합니다.

This guide explains how to specify room information and customize LLM prompts during EditRoom inference (add object, move object, etc.).

---

## 📋 목차 / Table of Contents

1. [개요 / Overview](#개요--overview)
2. [룸 정보 포맷터 / Room Info Formatter](#룸-정보-포맷터--room-info-formatter)
3. [커스텀 프롬프트 설정 / Custom Prompt Configuration](#커스텀-프롬프트-설정--custom-prompt-configuration)
4. [사용 예시 / Usage Examples](#사용-예시--usage-examples)
5. [고급 사용법 / Advanced Usage](#고급-사용법--advanced-usage)

---

## 개요 / Overview

EditRoom의 inference 과정은 두 단계의 LLM 호출을 포함합니다:

1. **Command Generation**: 템플릿 명령어 → 자연어 명령어
2. **Plan Generation**: 자연어 명령어 → API 계획

각 단계에서 **룸 정보**(오브젝트 위치, 모델, 회전, 크기, 방 크기 등)가 프롬프트에 포함됩니다.

이 시스템을 사용하면:
- ✅ 룸 정보 포맷을 선택 가능 (detailed, compact, minimal, JSON)
- ✅ 포함할 정보 커스터마이징 (방 크기, 좌표계 정보 등)
- ✅ LLM 프롬프트 완전 커스터마이징
- ✅ 한국어, 영어 등 다양한 언어 지원

---

## 룸 정보 포맷터 / Room Info Formatter

### 기본 사용법 / Basic Usage

```python
from tools.room_info_formatter import RoomInfoFormatter
from src.data.threed_front import ThreedFront

# 1. Scene 로드
scenes = ThreedFront.load_from_folder("path/to/scenes")
scene = scenes[0]

# 2. Formatter 초기화
formatter = RoomInfoFormatter(scene)
```

### 룸 정보 추출 / Extract Room Information

#### 1. 전체 정보 (딕셔너리) / Full Info (Dict)

```python
room_info = formatter.get_full_room_info(include_room_size=True)

# 결과 예시:
# {
#     "scene_id": "bedroom_001",
#     "room_type": "bedroom",
#     "objects": [...],
#     "num_objects": 5,
#     "room_size": {
#         "bounding_box": {"min": [-2.5, 0, -3.0], "max": [2.5, 2.5, 3.0]},
#         "floor_area_sqm": 30.0,
#         "dimensions_xyz": [5.0, 2.5, 6.0],
#         "width": 5.0,
#         "height": 2.5,
#         "depth": 6.0
#     },
#     "statistics": {
#         "total_objects": 5,
#         "object_class_counts": {"bed": 1, "nightstand": 2, "wardrobe": 1, "lamp": 1},
#         "unique_classes": 4
#     }
# }
```

#### 2. 오브젝트 정보만 / Objects Only

```python
objects = formatter.get_objects_info()

# 결과 예시:
# [
#     {
#         "index": 0,
#         "class": "bed",
#         "model_id": "3dfront_bed_001",
#         "position": [0.0, 0.0, 0.0],
#         "size": [1.2, 0.5, 2.0],
#         "rotation_degrees": 0.0,
#         "rotation_vector": [1.0, 0.0],
#         "description": "a white bed with wooden frame"
#     },
#     ...
# ]
```

#### 3. 방 크기 정보 / Room Size Info

```python
room_size = formatter.get_room_size()

# 결과:
# {
#     "bounding_box": {"min": [...], "max": [...]},
#     "floor_area_sqm": 30.0,
#     "dimensions_xyz": [5.0, 2.5, 6.0],
#     "width": 5.0,
#     "height": 2.5,
#     "depth": 6.0
# }
```

### 텍스트 포맷 / Text Formats

#### 1. 상세 형식 / Detailed Format

```python
text = formatter.format_as_text(
    include_room_size=True,
    include_descriptions=True,
    coordinate_system_info=True
)

print(text)
```

**출력 예시:**
```
=== Coordinate System ===
- Dimensions: [x, y, z] in meters
- Directions: +x=right, -x=left, +y=up, -y=down, +z=front, -z=back
- Sizes: half lengths of bounding box
- Angles: degrees, counterclockwise=positive, clockwise=negative

=== Room Size ===
Room dimensions (W×H×D): 5.0m × 2.5m × 6.0m
Floor area: 30.0 square meters
Bounding box: min=[-2.5, 0.0, -3.0], max=[2.5, 2.5, 3.0]

=== Scene Statistics ===
Total objects: 5
Object types: {
  "bed": 1,
  "nightstand": 2,
  "wardrobe": 1,
  "lamp": 1
}

=== Objects ===
Object 0: class=bed, position=[0.0, 0.0, 0.0], size=[1.2, 0.5, 2.0], rotation=0.0°, description="a white bed with wooden frame"
Object 1: class=nightstand, position=[1.5, 0.0, 0.0], size=[0.4, 0.4, 0.4], rotation=0.0°, description="a wooden nightstand"
...
```

#### 2. LLM 프롬프트 최적화 형식 / LLM-Optimized Formats

```python
# Detailed (상세)
detailed = formatter.format_for_llm_prompt(style="detailed", include_room_size=True)

# Compact (간결)
compact = formatter.format_for_llm_prompt(style="compact", include_room_size=True)
# 출력: "Room: 5.0×6.0m\nObj0: bed pos=[0.0, 0.0, 0.0] size=[1.2, 0.5, 2.0] rot=0.0°\n..."

# Minimal (최소)
minimal = formatter.format_for_llm_prompt(style="minimal", include_room_size=False)
# 출력: "Object 0: bed at [0.0, 0.0, 0.0]\nObject 1: nightstand at [1.5, 0.0, 0.0]\n..."

# JSON
json_str = formatter.format_as_json(include_room_size=True, indent=2)
```

### 공간 관계 조회 / Spatial Relationships

```python
from tools.room_info_formatter import get_spatial_relationships

# 특정 오브젝트(예: index 0)와 다른 오브젝트들의 공간 관계
relationships = get_spatial_relationships(scene, object_index=0)

# 결과 예시:
# [
#     "Object 1 (nightstand) is right of Object 0 (distance: 1.50m)",
#     "Object 2 (nightstand) is closely left of Object 0 (distance: 0.80m)",
#     "Object 3 (wardrobe) is behind of Object 0 (distance: 2.30m)",
#     ...
# ]
```

---

## 커스텀 프롬프트 설정 / Custom Prompt Configuration

### 설정 파일 생성 / Creating a Config File

설정 파일은 JSON 형식으로 작성합니다:

**`configs/custom_prompts/my_config.json`**:
```json
{
    "use_custom_prompts": true,
    "room_info_format": "detailed",
    "include_room_size": true,
    "include_coordinate_system": true,
    "model": "gpt-4o",
    "max_tokens": 2048,
    "prompts": {
        "command_generation": {
            "system_prompt": "Your custom system prompt for command generation...",
            "user_prompt_template": "Room:\n{room_info}\n\nCommand:\n{instruction}\n\nYour task..."
        },
        "plan_generation": {
            "system_prompt": "Your custom system prompt for plan generation...",
            "user_prompt_template": "Scene:\n{room_info}\n\nGoal:\n{instruction}\n\nGenerate plan..."
        }
    }
}
```

### 설정 옵션 / Configuration Options

| 옵션 | 타입 | 설명 | 기본값 |
|------|------|------|--------|
| `use_custom_prompts` | boolean | 커스텀 프롬프트 사용 여부 | `false` |
| `room_info_format` | string | 룸 정보 포맷: `"detailed"`, `"compact"`, `"minimal"`, `"json"`, `"text"` | `"detailed"` |
| `include_room_size` | boolean | 방 크기 정보 포함 여부 | `true` |
| `include_coordinate_system` | boolean | 좌표계 설명 포함 여부 | `true` |
| `model` | string | OpenAI 모델 이름 | `"gpt-4o"` |
| `max_tokens` | integer | 최대 토큰 수 | `2048` |
| `prompts.command_generation.system_prompt` | string | Command generation용 시스템 프롬프트 | - |
| `prompts.command_generation.user_prompt_template` | string | Command generation용 유저 프롬프트 템플릿 | - |
| `prompts.plan_generation.system_prompt` | string | Plan generation용 시스템 프롬프트 | - |
| `prompts.plan_generation.user_prompt_template` | string | Plan generation용 유저 프롬프트 템플릿 | - |

### 프롬프트 템플릿 변수 / Prompt Template Variables

유저 프롬프트 템플릿에서 사용 가능한 변수들:

| 변수 | 설명 |
|------|------|
| `{room_info}` | 포맷팅된 룸 정보 |
| `{scene_description}` | `{room_info}`의 별칭 |
| `{instruction}` | 입력 명령어 |
| `{command}` | `{instruction}`의 별칭 |
| `{class_labels}` | 사용 가능한 오브젝트 클래스 리스트 (plan generation에서만) |
| `{target_object_index}` | 대상 오브젝트 인덱스 (command generation에서만) |

---

## 사용 예시 / Usage Examples

### 예시 1: 간단한 커스텀 프롬프트 / Simple Custom Prompt

**설정 파일** (`configs/custom_prompts/simple.json`):
```json
{
    "use_custom_prompts": true,
    "room_info_format": "compact",
    "include_room_size": true,
    "prompts": {
        "command_generation": {
            "system_prompt": "Convert template commands to natural language.",
            "user_prompt_template": "Room:\n{room_info}\n\nTemplate:\n{instruction}\n\nNatural command:"
        }
    }
}
```

**사용:**
```python
from tools.custom_prompt_config import CustomPromptConfig

config = CustomPromptConfig("configs/custom_prompts/simple.json")

message = config.build_prompt(
    prompt_type="command_generation",
    scene=source_scene,
    instruction="move object left 1m: white bed"
)

# OpenAI API 호출
# response = openai.ChatCompletion.create(**message)
```

### 예시 2: 한국어 프롬프트 / Korean Prompts

제공된 예시 파일 사용:
```python
from tools.custom_prompt_config import CustomPromptConfig

config = CustomPromptConfig("configs/custom_prompts/example_korean.json")

message = config.build_prompt(
    prompt_type="plan_generation",
    scene=source_scene,
    instruction="침대를 왼쪽으로 1미터 이동하고 45도 회전",
    class_labels=["bed", "chair", "table", "wardrobe", "nightstand"]
)
```

### 예시 3: 기존 코드에 통합 / Integration with Existing Code

**`tools/get_llm_command.py` 수정:**

```python
from tools.custom_prompt_config import construct_custom_prompt

def construct_prompt(source_scene, target_scene, object_dataset, custom_config_path=None):
    # 커스텀 프롬프트 시도
    if custom_config_path is not None:
        custom_message = construct_custom_prompt(
            source_scene=source_scene,
            instruction=target_scene.command,
            prompt_type="command_generation",
            config_path=custom_config_path,
            target_object_index=target_scene.uid.split("_")[-2].split("-")[-1]
        )

        if custom_message is not None:
            return custom_message

    # 기본 프롬프트 사용
    scene_description = source_scene.get_room_description()
    instruction = target_scene.command
    # ... (기존 코드)
```

**사용:**
```bash
# 커스텀 프롬프트와 함께 실행
python3 tools/get_llm_command.py \
    --room_type bedroom \
    --splits test \
    --custom_config configs/custom_prompts/example_korean.json
```

### 예시 4: 룸 정보만 사용 / Using Room Info Only

```python
from tools.room_info_formatter import RoomInfoFormatter

# Scene 로드
formatter = RoomInfoFormatter(scene)

# 프롬프트에 포함할 룸 정보 생성
room_info_text = formatter.format_for_llm_prompt(
    style="detailed",
    include_room_size=True
)

# 직접 프롬프트 구성
my_prompt = f"""
다음 룸에서 침대를 왼쪽으로 1미터 이동해주세요:

{room_info_text}

이동 후 예상되는 결과를 설명해주세요.
"""

# LLM 호출
# response = call_llm(my_prompt)
```

---

## 고급 사용법 / Advanced Usage

### 1. 프로그래매틱 설정 / Programmatic Configuration

```python
from tools.custom_prompt_config import CustomPromptConfig

# 코드로 설정 생성
config_dict = {
    "use_custom_prompts": True,
    "room_info_format": "detailed",
    "include_room_size": True,
    "prompts": {
        "command_generation": {
            "system_prompt": "...",
            "user_prompt_template": "..."
        }
    }
}

# 임시 파일에 저장하고 로드
import json
import tempfile

with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
    json.dump(config_dict, f)
    temp_path = f.name

config = CustomPromptConfig(temp_path)
```

### 2. 동적 룸 정보 포맷 / Dynamic Room Info Formatting

```python
from tools.room_info_formatter import RoomInfoFormatter

formatter = RoomInfoFormatter(scene)

# 조건부 포맷팅
if scene.num_objects > 10:
    # 오브젝트가 많으면 간결한 형식
    room_info = formatter.format_for_llm_prompt(style="compact")
else:
    # 오브젝트가 적으면 상세한 형식
    room_info = formatter.format_for_llm_prompt(style="detailed")
```

### 3. 특정 오브젝트 정보만 추출 / Extract Specific Objects

```python
formatter = RoomInfoFormatter(scene)
objects = formatter.get_objects_info()

# 특정 클래스만 필터링
beds = [obj for obj in objects if obj["class"] == "bed"]
furniture = [obj for obj in objects if obj["class"] in ["bed", "chair", "table"]]

# 특정 영역의 오브젝트만 (예: x > 0)
right_side_objects = [obj for obj in objects if obj["position"][0] > 0]
```

### 4. 커스텀 룸 설명 생성 / Custom Room Description

```python
from tools.room_info_formatter import RoomInfoFormatter

formatter = RoomInfoFormatter(scene)

# 기본 정보 가져오기
objects = formatter.get_objects_info()
room_size = formatter.get_room_size()
stats = formatter.get_statistics()

# 커스텀 설명 생성
custom_description = f"""
이 방은 {room_size['width']}m × {room_size['depth']}m 크기의 {stats['total_objects']}개 오브젝트가 있는 공간입니다.

주요 가구:
"""

for obj in objects:
    custom_description += f"- {obj['class']}: {obj['description']} (위치: {obj['position']})\n"

print(custom_description)
```

### 5. 배치 처리 / Batch Processing

```python
from tools.room_info_formatter import RoomInfoFormatter
from src.data.threed_front import ThreedFront

# 여러 씬 로드
scenes = ThreedFront.load_from_folder("path/to/scenes")

# 모든 씬의 정보 추출
all_room_info = []
for scene in scenes:
    formatter = RoomInfoFormatter(scene)
    room_info = formatter.get_full_room_info(include_room_size=True)
    all_room_info.append(room_info)

# JSON 파일로 저장
import json
with open("all_rooms_info.json", "w") as f:
    json.dump(all_room_info, f, indent=2)
```

---

## 📝 예시 파일들 / Example Files

프로젝트에 포함된 예시 설정 파일들:

1. **`configs/custom_prompts/example_simple.json`**
   - 간단한 영어 프롬프트
   - Compact 룸 정보 포맷

2. **`configs/custom_prompts/example_korean.json`**
   - 한국어 프롬프트
   - Detailed 룸 정보 포맷
   - 한국어 좌표계 설명

3. **`configs/custom_prompts/example_advanced.json`**
   - 상세한 영어 프롬프트
   - 예시 포함
   - 상세한 지침

---

## 🔧 좌표계 정보 / Coordinate System

EditRoom은 다음 좌표계를 사용합니다:

- **좌표**: `[x, y, z]` (단위: 미터)
- **방향**:
  - `+x` = 오른쪽 (right)
  - `-x` = 왼쪽 (left)
  - `+y` = 위 (up)
  - `-y` = 아래 (down)
  - `+z` = 앞 (front)
  - `-z` = 뒤 (back)
- **크기**: 바운딩 박스의 절반 길이 `[half_x, half_y, half_z]`
- **각도**:
  - Y축 기준 회전 (vertical angle)
  - 단위: 도 (degrees)
  - 반시계방향 = 양수 (positive)
  - 시계방향 = 음수 (negative)
  - 저장 형식: `[cos(θ), sin(θ)]`

---

## 🚀 빠른 시작 / Quick Start

### 1. 룸 정보만 확인하고 싶을 때:

```python
from tools.room_info_formatter import RoomInfoFormatter
from src.data.threed_front import ThreedFront

scenes = ThreedFront.load_from_folder("your/scene/path")
formatter = RoomInfoFormatter(scenes[0])

# 간단히 출력
print(formatter.format_as_text())
```

### 2. 커스텀 프롬프트 사용하고 싶을 때:

```python
from tools.custom_prompt_config import CustomPromptConfig

# 예시 설정 파일 사용
config = CustomPromptConfig("configs/custom_prompts/example_korean.json")

# 프롬프트 생성
message = config.build_prompt(
    prompt_type="command_generation",
    scene=your_scene,
    instruction="your instruction"
)

# OpenAI API 호출
# response = openai.ChatCompletion.create(**message)
```

---

## ❓ FAQ

**Q: 룸 크기 정보가 부정확한 것 같아요.**
A: `get_room_size()`는 모든 오브젝트를 포함하는 바운딩 박스를 계산합니다. 실제 방 크기가 아니라 가구들이 차지하는 영역입니다.

**Q: 커스텀 프롬프트가 적용되지 않아요.**
A: `use_custom_prompts: true`로 설정되어 있는지 확인하세요.

**Q: 한국어와 영어를 혼용할 수 있나요?**
A: 네, 프롬프트 템플릿에서 자유롭게 혼용 가능합니다.

**Q: 룸 정보 포맷을 더 세밀하게 조정하고 싶어요.**
A: `RoomInfoFormatter` 클래스를 상속받아 커스텀 포맷 메서드를 추가할 수 있습니다.

---

## 📚 추가 자료 / Additional Resources

- **EditRoom Paper**: ICLR 2025
- **Main README**: `README.md`
- **Source Code**:
  - Room Info Formatter: `tools/room_info_formatter.py`
  - Custom Prompt Config: `tools/custom_prompt_config.py`
  - Original LLM Scripts: `tools/get_llm_command.py`, `tools/get_llm_plan.py`

---

## 💡 팁 / Tips

1. **프롬프트 최적화**: 작은 데이터셋으로 먼저 테스트하고 결과를 확인한 후 전체 데이터셋에 적용하세요.

2. **토큰 절약**: 오브젝트가 많은 씬의 경우 `"compact"` 또는 `"minimal"` 포맷을 사용하세요.

3. **디버깅**: 생성된 프롬프트를 먼저 출력해보고 확인하세요:
   ```python
   message = config.build_prompt(...)
   print(message["messages"][1]["content"][0]["text"])
   ```

4. **언어 혼용**: 시스템 프롬프트는 영어로, 예시는 한국어로 작성하는 등 혼용이 가능합니다.

5. **버전 관리**: 프롬프트 설정 파일도 git으로 관리하여 변경 이력을 추적하세요.

---

문의사항이나 이슈가 있으시면 GitHub Issues에 남겨주세요!

For questions or issues, please create a GitHub Issue!

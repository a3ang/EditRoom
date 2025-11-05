"""
커스텀 프롬프트를 사용한 inference 예시

이 스크립트는 EditRoom inference 시 커스텀 룸 정보와 LLM 프롬프트를 사용하는 방법을 보여줍니다.
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.room_info_formatter import RoomInfoFormatter
from tools.custom_prompt_config import CustomPromptConfig


# ============================================================================
# 예시 1: 룸 정보만 확인하기
# ============================================================================

def example_1_get_room_info(scene):
    """현재 scene의 모든 정보를 확인"""

    formatter = RoomInfoFormatter(scene)

    # 방법 1: 간단히 텍스트로 보기
    print("=" * 80)
    print("현재 룸 정보:")
    print("=" * 80)
    print(formatter.format_as_text(include_room_size=True))

    # 방법 2: 딕셔너리로 가져오기
    room_info = formatter.get_full_room_info(include_room_size=True)
    print("\n방 크기:", room_info['room_size'])
    print("오브젝트 수:", room_info['num_objects'])

    # 방법 3: 오브젝트 정보만
    objects = formatter.get_objects_info()
    print("\n오브젝트 리스트:")
    for obj in objects[:3]:  # 처음 3개만
        print(f"  - {obj['class']} at {obj['position']}, size {obj['size']}")


# ============================================================================
# 예시 2: 커스텀 프롬프트로 LLM 메시지 생성
# ============================================================================

def example_2_custom_prompt(scene, instruction):
    """커스텀 프롬프트로 LLM 메시지 생성"""

    # 설정 파일 사용
    config = CustomPromptConfig("configs/custom_prompts/example_korean.json")

    # 프롬프트 생성
    message = config.build_prompt(
        prompt_type="command_generation",
        scene=scene,
        instruction=instruction
    )

    print("\n" + "=" * 80)
    print("생성된 LLM 메시지:")
    print("=" * 80)
    print("Model:", message['model'])
    print("\nSystem Prompt (일부):")
    print(message['messages'][0]['content'][:200] + "...")
    print("\nUser Prompt (일부):")
    print(message['messages'][1]['content'][0]['text'][:300] + "...")

    return message


# ============================================================================
# 예시 3: 설정 없이 직접 프롬프트 만들기
# ============================================================================

def example_3_manual_prompt(scene, instruction):
    """설정 파일 없이 직접 프롬프트 생성"""

    formatter = RoomInfoFormatter(scene)

    # 원하는 형식으로 룸 정보 가져오기
    room_info = formatter.format_for_llm_prompt(style="compact", include_room_size=True)

    # 직접 프롬프트 구성
    my_prompt = f"""
다음은 현재 방의 상태입니다:

{room_info}

명령: {instruction}

위 명령을 수행하기 위한 API 계획을 생성해주세요.
"""

    print("\n" + "=" * 80)
    print("직접 만든 프롬프트:")
    print("=" * 80)
    print(my_prompt)

    return my_prompt


# ============================================================================
# 예시 4: 실제 inference에서 사용하기
# ============================================================================

def example_4_in_inference(source_scene, instruction, use_custom=True):
    """실제 inference 파이프라인에서 사용"""

    if use_custom:
        # 커스텀 프롬프트 사용
        try:
            config = CustomPromptConfig("configs/custom_prompts/example_korean.json")
            message = config.build_prompt(
                prompt_type="command_generation",
                scene=source_scene,
                instruction=instruction
            )
            print("✓ 커스텀 프롬프트 사용")
            return message
        except Exception as e:
            print(f"✗ 커스텀 프롬프트 로드 실패: {e}")
            print("  기본 프롬프트로 fallback")

    # 기본 프롬프트 사용 (기존 코드)
    print("✓ 기본 프롬프트 사용")
    scene_description = source_scene.get_room_description()

    # ... 기존 construct_prompt 로직
    message = {
        "model": "gpt-4o",
        "messages": [
            {"role": "system", "content": "..."},
            {"role": "user", "content": [{"type": "text", "text": f"Scene: {scene_description}\nInstruction: {instruction}"}]}
        ]
    }
    return message


# ============================================================================
# 메인 함수
# ============================================================================

def main():
    """데모 실행"""

    print("""
╔═══════════════════════════════════════════════════════════════════╗
║  EditRoom 커스텀 프롬프트 - Inference 사용 예시                  ║
╚═══════════════════════════════════════════════════════════════════╝
""")

    # Mock scene 생성 (실제로는 ThreedFront.load_from_folder로 로드)
    class MockBBox:
        def __init__(self, label, position, size, angle, jid):
            self.label = label
            self.position = np.array(position)
            self.size = np.array(size)
            self.z_angle = angle
            self.model_jid = jid
        def description(self):
            return f"a {self.label.replace('_', ' ')}"

    class MockScene:
        def __init__(self):
            self.uid = "test_scene_001"
            self.room_type = "bedroom"
            self.bboxes = [
                MockBBox("bed", [0.0, 0.0, 0.0], [1.2, 0.5, 2.0], 0.0, "bed_001"),
                MockBBox("nightstand", [1.5, 0.0, 0.0], [0.4, 0.4, 0.4], 0.0, "nightstand_001"),
                MockBBox("wardrobe", [0.0, 0.0, -2.5], [1.0, 1.2, 0.6], 0.0, "wardrobe_001"),
            ]
        def get_room_description(self):
            return "Object 0: bed at [0,0,0]\nObject 1: nightstand at [1.5,0,0]\nObject 2: wardrobe at [0,0,-2.5]"

    import numpy as np
    scene = MockScene()

    # 예시 실행
    print("\n[예시 1] 룸 정보 확인하기")
    example_1_get_room_info(scene)

    print("\n\n[예시 2] 커스텀 프롬프트로 LLM 메시지 생성")
    example_2_custom_prompt(scene, "침대를 왼쪽으로 1미터 이동")

    print("\n\n[예시 3] 설정 없이 직접 프롬프트 만들기")
    example_3_manual_prompt(scene, "add a chair next to the bed")

    print("\n\n[예시 4] 실제 inference에서 사용")
    example_4_in_inference(scene, "move bed left 1m", use_custom=True)

    print("\n\n" + "=" * 80)
    print("완료!")
    print("=" * 80)
    print("\n실제 사용 시:")
    print("1. 데이터 로드: scenes = ThreedFront.load_from_folder('path/to/data')")
    print("2. scene 선택: scene = scenes[0]")
    print("3. 위 예시 코드 사용")
    print()


if __name__ == "__main__":
    main()

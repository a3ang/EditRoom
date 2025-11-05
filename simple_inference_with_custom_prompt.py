#!/usr/bin/env python3
"""
가장 간단한 사용 예시

이 파일을 복사해서 inference 코드에 붙여넣으면 됩니다.
"""

# ============================================================================
# 1단계: Import
# ============================================================================
from tools.room_info_formatter import RoomInfoFormatter
from tools.custom_prompt_config import CustomPromptConfig


# ============================================================================
# 2단계: 사용하기
# ============================================================================

def get_room_info_and_custom_prompt(scene, instruction):
    """
    scene: ThreeDFrontScene 객체
    instruction: 실행할 명령어 (예: "침대를 왼쪽으로 1미터 이동")

    Returns:
        room_info: 룸 정보 딕셔너리
        llm_message: LLM에 보낼 메시지 (OpenAI API 형식)
    """

    # 룸 정보 추출
    formatter = RoomInfoFormatter(scene)
    room_info = formatter.get_full_room_info(include_room_size=True)

    # 커스텀 프롬프트 생성
    config = CustomPromptConfig("configs/custom_prompts/example_korean.json")
    llm_message = config.build_prompt(
        prompt_type="command_generation",  # 또는 "plan_generation"
        scene=scene,
        instruction=instruction
    )

    return room_info, llm_message


# ============================================================================
# 3단계: 실제 사용 예시
# ============================================================================

if __name__ == "__main__":
    # 실제 코드에서는 이렇게 scene을 로드:
    # from src.data.threed_front import ThreedFront
    # scenes = ThreedFront.load_from_folder("path/to/your/data")
    # scene = scenes[0]

    # 테스트용 mock scene
    import numpy as np

    class MockBBox:
        def __init__(self, label, pos, size, angle):
            self.label = label
            self.position = np.array(pos)
            self.size = np.array(size)
            self.z_angle = angle
            self.model_jid = f"{label}_001"
        def description(self):
            return f"a {self.label}"

    class MockScene:
        def __init__(self):
            self.uid = "test"
            self.room_type = "bedroom"
            self.bboxes = [
                MockBBox("bed", [0, 0, 0], [1.2, 0.5, 2.0], 0.0),
                MockBBox("nightstand", [1.5, 0, 0], [0.4, 0.4, 0.4], 0.0),
            ]

    scene = MockScene()

    # 사용!
    room_info, llm_message = get_room_info_and_custom_prompt(
        scene=scene,
        instruction="침대를 왼쪽으로 1미터 이동"
    )

    print("=" * 80)
    print("룸 정보:")
    print("=" * 80)
    print(f"방 크기: {room_info['room_size']}")
    print(f"오브젝트 수: {room_info['num_objects']}")

    print("\n" + "=" * 80)
    print("LLM 메시지 (OpenAI API에 보낼 것):")
    print("=" * 80)
    print(f"Model: {llm_message['model']}")
    print(f"\nSystem Prompt (처음 200자):")
    print(llm_message['messages'][0]['content'][:200] + "...")
    print(f"\nUser Prompt (처음 300자):")
    print(llm_message['messages'][1]['content'][0]['text'][:300] + "...")

    # 실제로는 이렇게 OpenAI API 호출:
    # import openai
    # response = openai.ChatCompletion.create(**llm_message)
    # result = response['choices'][0]['message']['content']

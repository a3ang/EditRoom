#!/usr/bin/env python3
"""
EditRoom 커스텀 프롬프트 데모 / Custom Prompt Demo

이 스크립트는 EditRoom에서 룸 정보를 추출하고
커스텀 LLM 프롬프트를 생성하는 방법을 보여줍니다.

This script demonstrates how to extract room information
and generate custom LLM prompts in EditRoom.
"""

import os
import sys
import json

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.room_info_formatter import RoomInfoFormatter, get_spatial_relationships
from tools.custom_prompt_config import CustomPromptConfig
from src.data.threed_front import ThreedFront


def demo_room_info_formatter(scene):
    """룸 정보 포맷터 데모 / Room Info Formatter Demo"""
    print("=" * 80)
    print("DEMO 1: Room Information Formatter")
    print("=" * 80)

    formatter = RoomInfoFormatter(scene)

    # 1. 전체 정보 (딕셔너리)
    print("\n1. Full Room Info (Dictionary):")
    print("-" * 80)
    room_info = formatter.get_full_room_info(include_room_size=True)
    print(json.dumps(room_info, indent=2, ensure_ascii=False))

    # 2. 오브젝트 정보만
    print("\n2. Objects Info Only:")
    print("-" * 80)
    objects = formatter.get_objects_info()
    for obj in objects[:3]:  # 처음 3개만 출력
        print(json.dumps(obj, indent=2, ensure_ascii=False))
    if len(objects) > 3:
        print(f"... and {len(objects) - 3} more objects")

    # 3. 방 크기 정보
    print("\n3. Room Size Info:")
    print("-" * 80)
    room_size = formatter.get_room_size()
    print(json.dumps(room_size, indent=2, ensure_ascii=False))

    # 4. 텍스트 포맷 (Detailed)
    print("\n4. Text Format (Detailed):")
    print("-" * 80)
    text_detailed = formatter.format_as_text(
        include_room_size=True,
        include_descriptions=True,
        coordinate_system_info=True
    )
    print(text_detailed)

    # 5. LLM 프롬프트 최적화 포맷들
    print("\n5. LLM-Optimized Formats:")
    print("-" * 80)

    print("\n[Compact Format]")
    compact = formatter.format_for_llm_prompt(style="compact", include_room_size=True)
    print(compact)

    print("\n[Minimal Format]")
    minimal = formatter.format_for_llm_prompt(style="minimal", include_room_size=False)
    print(minimal)

    # 6. 공간 관계
    if len(scene.bboxes) > 0:
        print("\n6. Spatial Relationships (for Object 0):")
        print("-" * 80)
        relationships = get_spatial_relationships(scene, object_index=0)
        for rel in relationships[:5]:  # 처음 5개만
            print(f"  - {rel}")
        if len(relationships) > 5:
            print(f"  ... and {len(relationships) - 5} more relationships")


def demo_custom_prompt_config(scene):
    """커스텀 프롬프트 설정 데모 / Custom Prompt Config Demo"""
    print("\n\n")
    print("=" * 80)
    print("DEMO 2: Custom Prompt Configuration")
    print("=" * 80)

    # 예시 설정 파일들
    example_configs = [
        "configs/custom_prompts/example_simple.json",
        "configs/custom_prompts/example_korean.json",
        "configs/custom_prompts/example_advanced.json"
    ]

    for i, config_path in enumerate(example_configs, 1):
        if not os.path.exists(config_path):
            print(f"\n{i}. Config file not found: {config_path}")
            continue

        print(f"\n{i}. Using config: {config_path}")
        print("-" * 80)

        config = CustomPromptConfig(config_path)

        # Command generation 프롬프트 생성
        instruction = "move object towards the left direction for 1 meters: a white bed"

        message = config.build_prompt(
            prompt_type="command_generation",
            scene=scene,
            instruction=instruction,
            target_object_index=0
        )

        if message is not None:
            print(f"Model: {message['model']}")
            print(f"Max Tokens: {message['max_tokens']}")
            print("\nSystem Prompt (first 200 chars):")
            system_prompt = message['messages'][0]['content']
            print(system_prompt[:200] + "..." if len(system_prompt) > 200 else system_prompt)
            print("\nUser Prompt (first 500 chars):")
            user_prompt = message['messages'][1]['content'][0]['text']
            print(user_prompt[:500] + "..." if len(user_prompt) > 500 else user_prompt)
        else:
            print("Custom prompt is disabled in this config")


def demo_integration_example(scene):
    """기존 코드 통합 예시 / Integration Example"""
    print("\n\n")
    print("=" * 80)
    print("DEMO 3: Integration with Existing Code")
    print("=" * 80)

    print("\nExample: How to use in get_llm_command.py")
    print("-" * 80)

    code_example = """
from tools.custom_prompt_config import construct_custom_prompt

def construct_prompt(source_scene, target_scene, object_dataset, custom_config_path=None):
    # 1. 커스텀 프롬프트 시도
    if custom_config_path is not None:
        custom_message = construct_custom_prompt(
            source_scene=source_scene,
            instruction=target_scene.command,
            prompt_type="command_generation",
            config_path=custom_config_path,
            target_object_index=target_scene.uid.split("_")[-2].split("-")[-1]
        )

        if custom_message is not None:
            print("Using custom prompt!")
            return custom_message

    # 2. 기본 프롬프트 사용
    print("Using default prompt")
    scene_description = source_scene.get_room_description()
    # ... (기존 코드)
"""
    print(code_example)

    print("\nUsage from command line:")
    print("-" * 80)
    print("""
python3 tools/get_llm_command.py \\
    --room_type bedroom \\
    --splits test \\
    --custom_config configs/custom_prompts/example_korean.json
""")


def main():
    """메인 함수 / Main Function"""
    print("""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                                                                               ║
║                   EditRoom 커스텀 프롬프트 데모                               ║
║                   EditRoom Custom Prompt Demo                                 ║
║                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
""")

    # 씬 데이터가 있는지 확인
    print("Checking for scene data...")

    # 예시 데이터 경로 (실제 환경에 맞게 수정 필요)
    example_paths = [
        "data/threed_front_bedroom/train_dataset",
        "data/bedroom_train",
        "../3D-FRONT-preprocessed/bedroom_train"
    ]

    scene_path = None
    for path in example_paths:
        if os.path.exists(path):
            scene_path = path
            break

    if scene_path is None:
        print("\n⚠️  Warning: No scene data found.")
        print("Please provide a path to your 3D-FRONT scene data.")
        print("\nThis demo will create a simple mock scene for demonstration.")

        # 간단한 mock scene 생성 (실제 데이터가 없을 경우)
        from src.data.common import BaseScene
        from src.data.threed_front_scene import ModelInfo

        class MockBBox:
            def __init__(self, label, position, size, angle, jid):
                self.label = label
                self.position = position
                self.size = size
                self.z_angle = angle
                self.model_jid = jid

            def description(self):
                return f"a {self.label.replace('_', ' ')}"

        class MockScene:
            def __init__(self):
                self.uid = "demo_scene_001"
                self.room_type = "bedroom"
                self.bboxes = [
                    MockBBox("bed", [0.0, 0.0, 0.0], [1.2, 0.5, 2.0], 0.0, "bed_001"),
                    MockBBox("nightstand", [1.5, 0.0, 0.0], [0.4, 0.4, 0.4], 0.0, "nightstand_001"),
                    MockBBox("nightstand", [-1.5, 0.0, 0.0], [0.4, 0.4, 0.4], 0.0, "nightstand_002"),
                    MockBBox("wardrobe", [0.0, 0.0, -2.5], [1.0, 1.2, 0.6], 0.0, "wardrobe_001"),
                    MockBBox("pendant_lamp", [0.0, 2.0, 0.0], [0.3, 0.3, 0.3], 0.0, "lamp_001")
                ]

        scene = MockScene()
        print("✓ Mock scene created for demo\n")
    else:
        print(f"✓ Found scene data at: {scene_path}")
        print("Loading scenes...")
        try:
            scenes = ThreedFront.load_from_folder(scene_path)
            scene = scenes[0]
            print(f"✓ Loaded scene: {scene.uid}\n")
        except Exception as e:
            print(f"✗ Error loading scenes: {e}")
            print("Please check the data path and try again.")
            return

    # 데모 실행
    try:
        demo_room_info_formatter(scene)
        demo_custom_prompt_config(scene)
        demo_integration_example(scene)
    except Exception as e:
        print(f"\n✗ Error during demo: {e}")
        import traceback
        traceback.print_exc()
        return

    print("\n\n")
    print("=" * 80)
    print("Demo completed successfully!")
    print("=" * 80)
    print("\nNext steps:")
    print("1. Check the documentation: docs/CUSTOM_PROMPTS_GUIDE.md")
    print("2. Explore example configs: configs/custom_prompts/")
    print("3. Try creating your own custom prompt configuration")
    print("4. Integrate with your inference pipeline")
    print("\n")


if __name__ == "__main__":
    main()

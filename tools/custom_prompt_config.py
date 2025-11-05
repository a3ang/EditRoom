"""
Custom Prompt Configuration System

이 시스템을 사용하면 EditRoom inference 시 사용되는 LLM 프롬프트를
커스터마이징할 수 있습니다.

This system allows you to customize LLM prompts used during EditRoom inference.
"""

import os
import json
from typing import Dict, Any, Optional, Callable
from tools.room_info_formatter import RoomInfoFormatter


class CustomPromptConfig:
    """커스텀 프롬프트 설정을 관리하는 클래스"""

    def __init__(self, config_path: Optional[str] = None):
        """
        Args:
            config_path: 설정 파일 경로 (JSON 또는 Python dict)
                        None인 경우 기본 설정 사용
        """
        self.config = self._load_config(config_path)

    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """설정 파일 로드"""
        if config_path is None:
            return self._get_default_config()

        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Config file not found: {config_path}")

        with open(config_path, 'r', encoding='utf-8') as f:
            if config_path.endswith('.json'):
                return json.load(f)
            else:
                # Python 파일로부터 config dict 로드
                import importlib.util
                spec = importlib.util.spec_from_file_location("config", config_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                return module.config

        return {}

    def _get_default_config(self) -> Dict[str, Any]:
        """기본 설정 반환"""
        return {
            "use_custom_prompts": False,
            "room_info_format": "detailed",  # "detailed", "compact", "minimal"
            "include_room_size": True,
            "include_coordinate_system": True,
            "prompts": {
                "command_generation": None,  # None = use default
                "plan_generation": None       # None = use default
            }
        }

    def get_system_prompt(self, prompt_type: str) -> Optional[str]:
        """
        시스템 프롬프트를 반환

        Args:
            prompt_type: "command_generation" 또는 "plan_generation"

        Returns:
            커스텀 시스템 프롬프트 또는 None (기본값 사용)
        """
        if not self.config.get("use_custom_prompts", False):
            return None

        prompts = self.config.get("prompts", {})
        prompt_config = prompts.get(prompt_type, None)

        if prompt_config is None:
            return None

        return prompt_config.get("system_prompt", None)

    def get_user_prompt_template(self, prompt_type: str) -> Optional[str]:
        """
        유저 프롬프트 템플릿을 반환

        Args:
            prompt_type: "command_generation" 또는 "plan_generation"

        Returns:
            커스텀 유저 프롬프트 템플릿 또는 None (기본값 사용)
        """
        if not self.config.get("use_custom_prompts", False):
            return None

        prompts = self.config.get("prompts", {})
        prompt_config = prompts.get(prompt_type, None)

        if prompt_config is None:
            return None

        return prompt_config.get("user_prompt_template", None)

    def format_room_info(self, scene) -> str:
        """
        씬 정보를 설정에 따라 포맷팅

        Args:
            scene: ThreeDFrontScene object

        Returns:
            포맷팅된 룸 정보 문자열
        """
        formatter = RoomInfoFormatter(scene)

        room_info_format = self.config.get("room_info_format", "detailed")
        include_room_size = self.config.get("include_room_size", True)

        if room_info_format == "json":
            return formatter.format_as_json(include_room_size=include_room_size)
        elif room_info_format == "text":
            return formatter.format_as_text(
                include_room_size=include_room_size,
                coordinate_system_info=self.config.get("include_coordinate_system", True)
            )
        else:
            return formatter.format_for_llm_prompt(
                style=room_info_format,
                include_room_size=include_room_size
            )

    def build_prompt(self,
                    prompt_type: str,
                    scene,
                    instruction: str,
                    **kwargs) -> Dict[str, Any]:
        """
        완전한 프롬프트를 구성

        Args:
            prompt_type: "command_generation" 또는 "plan_generation"
            scene: ThreeDFrontScene object
            instruction: 명령어 또는 템플릿 커맨드
            **kwargs: 추가 파라미터 (target_object_index, class_labels 등)

        Returns:
            OpenAI API 형식의 메시지 딕셔너리
        """
        # 커스텀 프롬프트가 설정되어 있으면 사용
        system_prompt = self.get_system_prompt(prompt_type)
        user_prompt_template = self.get_user_prompt_template(prompt_type)

        # 룸 정보 포맷팅
        room_info = self.format_room_info(scene)

        # 기본 프롬프트 사용
        if system_prompt is None or user_prompt_template is None:
            return None  # 기존 함수 사용

        # 템플릿 변수 치환
        template_vars = {
            "room_info": room_info,
            "scene_description": room_info,  # 호환성을 위해
            "instruction": instruction,
            "command": instruction,
            **kwargs
        }

        # 유저 프롬프트 생성
        user_prompt = user_prompt_template.format(**template_vars)

        # OpenAI API 메시지 형식
        message = {
            "model": self.config.get("model", "gpt-4o"),
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": user_prompt
                        }
                    ]
                }
            ],
            "max_tokens": self.config.get("max_tokens", 2048)
        }

        return message


def construct_custom_prompt(source_scene,
                            instruction,
                            prompt_type: str = "command_generation",
                            config_path: Optional[str] = None,
                            **kwargs) -> Optional[Dict[str, Any]]:
    """
    커스텀 프롬프트를 구성하는 헬퍼 함수

    Args:
        source_scene: ThreeDFrontScene object
        instruction: 명령어 또는 템플릿 커맨드
        prompt_type: "command_generation" 또는 "plan_generation"
        config_path: 설정 파일 경로
        **kwargs: 추가 파라미터

    Returns:
        OpenAI API 메시지 또는 None (기본 프롬프트 사용)
    """
    config = CustomPromptConfig(config_path)

    if not config.config.get("use_custom_prompts", False):
        return None

    return config.build_prompt(
        prompt_type=prompt_type,
        scene=source_scene,
        instruction=instruction,
        **kwargs
    )


# 사용 예시 / Usage example
if __name__ == "__main__":
    print("""
    === CustomPromptConfig 사용법 / Usage ===

    1. 설정 파일 생성 (JSON 형식):
    -----------------------------------
    {
        "use_custom_prompts": true,
        "room_info_format": "detailed",
        "include_room_size": true,
        "include_coordinate_system": true,
        "model": "gpt-4o",
        "max_tokens": 2048,
        "prompts": {
            "command_generation": {
                "system_prompt": "당신은 3D 룸 편집 전문가입니다...",
                "user_prompt_template": "씬 정보:\\n{room_info}\\n\\n명령: {instruction}"
            },
            "plan_generation": {
                "system_prompt": "당신은 API 계획을 생성하는 전문가입니다...",
                "user_prompt_template": "씬:\\n{room_info}\\n\\n목표: {instruction}"
            }
        }
    }

    2. Python 코드에서 사용:
    ------------------------
    from tools.custom_prompt_config import CustomPromptConfig

    # 설정 파일로부터 로드
    config = CustomPromptConfig("path/to/config.json")

    # 프롬프트 생성
    message = config.build_prompt(
        prompt_type="command_generation",
        scene=source_scene,
        instruction="침대를 왼쪽으로 1미터 이동"
    )

    # OpenAI API 호출
    # response = openai.ChatCompletion.create(**message)

    3. 기존 코드에 통합:
    ------------------
    # get_llm_command.py 또는 get_llm_plan.py 에서:

    from tools.custom_prompt_config import construct_custom_prompt

    # 커스텀 프롬프트 시도
    custom_message = construct_custom_prompt(
        source_scene=source_scene,
        instruction=instruction,
        prompt_type="command_generation",
        config_path="configs/custom_prompt.json"
    )

    if custom_message is not None:
        # 커스텀 프롬프트 사용
        message = custom_message
    else:
        # 기본 프롬프트 사용
        message = construct_prompt(source_scene, target_scene, object_dataset)
    """)

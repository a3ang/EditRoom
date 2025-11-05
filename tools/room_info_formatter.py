"""
Room Information Formatter Utility

이 유틸리티는 EditRoom inference 시 룸 정보를 포맷팅하고
커스텀 LLM 프롬프트에 사용할 수 있도록 도와줍니다.

This utility formats room information for use in custom LLM prompts
during EditRoom inference.
"""

import json
import numpy as np
from typing import Dict, List, Any, Optional


class RoomInfoFormatter:
    """Room 정보를 다양한 형식으로 포맷팅하는 클래스"""

    def __init__(self, scene):
        """
        Args:
            scene: ThreeDFrontScene object
        """
        self.scene = scene

    def get_full_room_info(self, include_room_size: bool = True) -> Dict[str, Any]:
        """
        모든 룸 정보를 딕셔너리 형태로 반환

        Returns all room information as a dictionary

        Args:
            include_room_size: room size 정보 포함 여부

        Returns:
            Dict containing:
                - scene_id: 씬 고유 ID
                - room_type: 방 타입 (bedroom, livingroom, etc.)
                - objects: 오브젝트 리스트
                - relationships: 오브젝트 간 관계
                - room_size: 방 크기 (optional)
                - statistics: 통계 정보
        """
        room_info = {
            "scene_id": self.scene.uid,
            "room_type": getattr(self.scene, "room_type", "unknown"),
            "objects": self.get_objects_info(),
            "num_objects": len(self.scene.bboxes),
        }

        # Room size 정보 추가
        if include_room_size:
            room_info["room_size"] = self.get_room_size()

        # 통계 정보
        room_info["statistics"] = self.get_statistics()

        return room_info

    def get_objects_info(self) -> List[Dict[str, Any]]:
        """
        모든 오브젝트의 상세 정보를 리스트로 반환

        Returns detailed information for all objects

        Returns:
            List of dicts, each containing:
                - index: 오브젝트 인덱스
                - class: 오브젝트 클래스 (bed, chair, etc.)
                - model_id: 3D 모델 ID (jid)
                - position: 중심 좌표 [x, y, z] (meters)
                - size: 크기 [half_x, half_y, half_z] (meters)
                - rotation: 회전 각도 (degrees)
                - rotation_vector: [cos(θ), sin(θ)]
                - description: 오브젝트 설명
        """
        objects_info = []

        for i, bbox in enumerate(self.scene.bboxes):
            obj_info = {
                "index": i,
                "class": bbox.label.replace("_", " "),
                "model_id": bbox.model_jid,
                "position": [round(p, 3) for p in bbox.position.tolist()],
                "size": [round(s, 3) for s in bbox.size.tolist()],
                "rotation_degrees": round(np.rad2deg(bbox.z_angle), 2),
                "rotation_vector": [round(float(c), 3) for c in [np.cos(bbox.z_angle), np.sin(bbox.z_angle)]],
                "description": bbox.description()
            }
            objects_info.append(obj_info)

        return objects_info

    def get_room_size(self) -> Dict[str, Any]:
        """
        방 크기 정보를 반환

        Returns room size information

        Returns:
            Dict containing:
                - bounding_box: 모든 오브젝트를 포함하는 바운딩 박스
                - floor_area: 바닥 면적 (approximate)
                - dimensions: [width, height, depth]
        """
        if len(self.scene.bboxes) == 0:
            return {
                "bounding_box": {"min": [0, 0, 0], "max": [0, 0, 0]},
                "floor_area": 0,
                "dimensions": [0, 0, 0]
            }

        # 모든 오브젝트의 위치 수집
        positions = np.array([bbox.position for bbox in self.scene.bboxes])
        sizes = np.array([bbox.size for bbox in self.scene.bboxes])

        # 바운딩 박스 계산
        min_coords = (positions - sizes).min(axis=0)
        max_coords = (positions + sizes).max(axis=0)

        dimensions = max_coords - min_coords
        floor_area = dimensions[0] * dimensions[2]  # x * z

        return {
            "bounding_box": {
                "min": [round(float(x), 3) for x in min_coords],
                "max": [round(float(x), 3) for x in max_coords]
            },
            "floor_area_sqm": round(float(floor_area), 2),
            "dimensions_xyz": [round(float(d), 3) for d in dimensions],
            "width": round(float(dimensions[0]), 3),
            "height": round(float(dimensions[1]), 3),
            "depth": round(float(dimensions[2]), 3)
        }

    def get_statistics(self) -> Dict[str, Any]:
        """
        씬 통계 정보를 반환

        Returns scene statistics
        """
        object_classes = [bbox.label for bbox in self.scene.bboxes]
        class_counts = {}
        for cls in object_classes:
            class_counts[cls] = class_counts.get(cls, 0) + 1

        return {
            "total_objects": len(self.scene.bboxes),
            "object_class_counts": class_counts,
            "unique_classes": len(class_counts)
        }

    def format_as_text(self,
                      include_room_size: bool = True,
                      include_descriptions: bool = True,
                      coordinate_system_info: bool = True) -> str:
        """
        룸 정보를 텍스트 형식으로 포맷팅 (LLM 프롬프트용)

        Formats room information as text for LLM prompts

        Args:
            include_room_size: room size 정보 포함 여부
            include_descriptions: 오브젝트 설명 포함 여부
            coordinate_system_info: 좌표계 설명 포함 여부

        Returns:
            Formatted text string
        """
        lines = []

        # 좌표계 정보
        if coordinate_system_info:
            lines.append("=== Coordinate System ===")
            lines.append("- Dimensions: [x, y, z] in meters")
            lines.append("- Directions: +x=right, -x=left, +y=up, -y=down, +z=front, -z=back")
            lines.append("- Sizes: half lengths of bounding box")
            lines.append("- Angles: degrees, counterclockwise=positive, clockwise=negative")
            lines.append("")

        # Room size 정보
        if include_room_size:
            room_size = self.get_room_size()
            lines.append("=== Room Size ===")
            lines.append(f"Room dimensions (W×H×D): {room_size['width']}m × {room_size['height']}m × {room_size['depth']}m")
            lines.append(f"Floor area: {room_size['floor_area_sqm']} square meters")
            lines.append(f"Bounding box: min={room_size['bounding_box']['min']}, max={room_size['bounding_box']['max']}")
            lines.append("")

        # 통계 정보
        stats = self.get_statistics()
        lines.append("=== Scene Statistics ===")
        lines.append(f"Total objects: {stats['total_objects']}")
        lines.append(f"Object types: {json.dumps(stats['object_class_counts'], indent=2)}")
        lines.append("")

        # 오브젝트 정보
        lines.append("=== Objects ===")
        for obj in self.get_objects_info():
            obj_line = (f"Object {obj['index']}: "
                       f"class={obj['class']}, "
                       f"position={obj['position']}, "
                       f"size={obj['size']}, "
                       f"rotation={obj['rotation_degrees']}°")
            if include_descriptions:
                obj_line += f", description=\"{obj['description']}\""
            lines.append(obj_line)

        return "\n".join(lines)

    def format_as_json(self, include_room_size: bool = True, indent: int = 2) -> str:
        """
        룸 정보를 JSON 문자열로 포맷팅

        Formats room information as JSON string
        """
        return json.dumps(
            self.get_full_room_info(include_room_size=include_room_size),
            indent=indent,
            ensure_ascii=False
        )

    def format_for_llm_prompt(self,
                             style: str = "detailed",
                             include_room_size: bool = True) -> str:
        """
        LLM 프롬프트에 최적화된 형식으로 포맷팅

        Formats room information optimized for LLM prompts

        Args:
            style: "detailed", "compact", or "minimal"
            include_room_size: room size 정보 포함 여부

        Returns:
            Formatted string for LLM prompt
        """
        if style == "minimal":
            # 최소 정보만 포함
            lines = []
            for obj in self.get_objects_info():
                lines.append(f"Object {obj['index']}: {obj['class']} at {obj['position']}")
            return "\n".join(lines)

        elif style == "compact":
            # 중요 정보만 포함
            lines = []
            if include_room_size:
                room_size = self.get_room_size()
                lines.append(f"Room: {room_size['width']}×{room_size['depth']}m")
            for obj in self.get_objects_info():
                lines.append(
                    f"Obj{obj['index']}: {obj['class']} "
                    f"pos={obj['position']} size={obj['size']} rot={obj['rotation_degrees']}°"
                )
            return "\n".join(lines)

        else:  # detailed (기본값)
            return self.format_as_text(
                include_room_size=include_room_size,
                include_descriptions=True,
                coordinate_system_info=True
            )


def get_spatial_relationships(scene, object_index: int) -> List[str]:
    """
    특정 오브젝트와 다른 오브젝트들 간의 공간 관계를 반환

    Returns spatial relationships between a specific object and others

    Args:
        scene: ThreeDFrontScene object
        object_index: 대상 오브젝트의 인덱스

    Returns:
        List of relationship descriptions
    """
    if object_index >= len(scene.bboxes):
        return []

    target_bbox = scene.bboxes[object_index]
    target_pos = target_bbox.position

    relationships = []

    for i, bbox in enumerate(scene.bboxes):
        if i == object_index:
            continue

        # 상대적 위치 계산
        relative_pos = bbox.position - target_pos
        distance = np.linalg.norm(relative_pos[[0, 2]])  # x-z plane distance

        # 방향 결정
        if abs(relative_pos[0]) > abs(relative_pos[2]):
            direction = "right" if relative_pos[0] > 0 else "left"
        else:
            direction = "front" if relative_pos[2] > 0 else "behind"

        # 거리 수식어
        distance_modifier = "closely " if distance < 1.0 else ""

        relationships.append(
            f"Object {i} ({bbox.label}) is {distance_modifier}{direction} of Object {object_index} "
            f"(distance: {distance:.2f}m)"
        )

    return relationships


# 사용 예시 / Usage example
if __name__ == "__main__":
    print("""
    === RoomInfoFormatter 사용법 / Usage ===

    from tools.room_info_formatter import RoomInfoFormatter
    from src.data.threed_front import ThreedFront

    # 1. Scene 로드
    scenes = ThreedFront.load_from_folder("path/to/scenes")
    scene = scenes[0]

    # 2. Formatter 초기화
    formatter = RoomInfoFormatter(scene)

    # 3. 다양한 포맷으로 정보 추출

    # 전체 정보 (딕셔너리)
    room_info = formatter.get_full_room_info(include_room_size=True)

    # 오브젝트 정보만
    objects = formatter.get_objects_info()

    # 방 크기 정보
    room_size = formatter.get_room_size()

    # 텍스트 형식 (LLM 프롬프트용)
    text_format = formatter.format_as_text()

    # JSON 형식
    json_format = formatter.format_as_json()

    # LLM 프롬프트 최적화 형식
    detailed = formatter.format_for_llm_prompt(style="detailed")
    compact = formatter.format_for_llm_prompt(style="compact")
    minimal = formatter.format_for_llm_prompt(style="minimal")
    """)

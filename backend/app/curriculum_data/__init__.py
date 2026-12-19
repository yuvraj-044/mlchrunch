"""Modular clean-room curriculum content registry for ByteML (13 Topics + Welcome, 110 Lessons)."""

from .topics_catalog import TOPICS_CATALOG
from .part_00_intro_and_1_1 import LESSONS_PART_00_1_1
from .part_01b_stats import LESSONS_PART_01B
from .part_01c_class import LESSONS_PART_01C
from .part_01d_unsup import LESSONS_PART_01D
from .part_02a_dl_foundations import LESSONS_PART_02A
from .part_02b_dl_vision_seq import LESSONS_PART_02B
from .part_03a_llm_build_scale import LESSONS_PART_03A
from .part_03b_llm_align_apps import LESSONS_PART_03B
from .part_04_05_06_modalities import LESSONS_PART_04_05_06
from .part_07_08_09_10_systems import LESSONS_PART_07_08_09_10
from .part_11_12_toolbox_sysdesign import LESSONS_PART_11_12

ALL_LESSON_SPECS: dict[str, dict] = {
    **LESSONS_PART_00_1_1,
    **LESSONS_PART_01B,
    **LESSONS_PART_01C,
    **LESSONS_PART_01D,
    **LESSONS_PART_02A,
    **LESSONS_PART_02B,
    **LESSONS_PART_03A,
    **LESSONS_PART_03B,
    **LESSONS_PART_04_05_06,
    **LESSONS_PART_07_08_09_10,
    **LESSONS_PART_11_12,
}

__all__ = ["TOPICS_CATALOG", "ALL_LESSON_SPECS"]

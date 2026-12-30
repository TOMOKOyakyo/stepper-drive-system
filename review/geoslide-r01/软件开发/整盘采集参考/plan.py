"""纯离线排程。执行前须确认槽位 1，执行中每个核验事件都须成功后才能继续。"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Literal
from uuid import uuid4


CONDITIONS = ("transmitted", "analyzed", "reflected")


@dataclass(frozen=True)
class Shot:
    shot_id: str
    seq: int  # 整盘曝光顺序，从 1 开始。不能用作文件身份。
    slot: int
    sample_code: str
    condition: str


@dataclass(frozen=True)
class Event:
    kind: Literal["capture", "advance", "verify_home", "park", "transfer_batch"]
    condition: str | None  # 停机和传输属于整批，不归属任何单圈
    slot: int
    shot: Shot | None = None
    to_slot: int | None = None
    delta_deg: int = 0
    shot_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class Plan:
    events: tuple[Event, ...]

    @property
    def shots(self) -> tuple[Shot, ...]:
        return tuple(event.shot for event in self.events if event.shot is not None)


@dataclass(frozen=True)
class Binding:
    """适配器须先核实曝光与文件的对应关系，并提供规范化的唯一文件标识。"""

    shot_id: str
    file_id: str
    verified: bool = False


def _valid_id(value: object) -> bool:
    return isinstance(value, str) and bool(value) and value == value.strip()


def build_plan(slots: Mapping[int, tuple[str, Iterable[str]]]) -> Plan:
    """输入如 {2: ('S002', {'transmitted', 'reflected'})}，缺席的槽位为空。"""
    selected = {}
    for slot, (code, requested) in slots.items():
        if type(slot) is not int or not 1 <= slot <= 8:
            raise ValueError(f"无效物理槽位 {slot!r}")
        if not _valid_id(code):
            raise ValueError(f"槽位 {slot} 样品号无效")
        if isinstance(requested, str):
            raise ValueError("工况须用集合或列表传入")
        choices = tuple(requested)
        if any(c not in CONDITIONS for c in choices) or len(set(choices)) != len(choices):
            raise ValueError(f"槽位 {slot} 含未知或重复工况")
        selected[slot] = (code, choices)

    events = []
    seq = 0
    batch = []
    for condition in CONDITIONS:
        targets = {n: code for n, (code, choices) in selected.items() if condition in choices}
        if not targets:
            continue
        for slot in range(1, 9):
            if slot in targets:
                seq += 1
                shot = Shot(uuid4().hex, seq, slot, targets[slot], condition)
                events.append(Event("capture", condition, slot, shot=shot))
                batch.append(shot.shot_id)
            # 8→1 同样沿正方向前进一步，禁止把它解释为反转 315°。
            events.append(Event("advance", condition, slot, to_slot=slot % 8 + 1, delta_deg=45))
        events.append(Event("verify_home", condition, 1))
    # 每圈只核位。全部工况完成、安全停车并确认最后写卡结束后才切换一次读卡。
    if batch:
        events.append(Event("park", None, 1))
        events.append(Event("transfer_batch", None, 1, shot_ids=tuple(batch)))
    return Plan(tuple(events))


def regroup(plan: Plan, bindings: Iterable[Binding]) -> dict[int, dict[str, str]]:
    """按原计划重组为 {物理槽位: {工况: 文件标识}}。校验全部通过才返回。

    保留原计划到归档结束，重建计划会生成新的 shot_id。适配器无法提供
    可信绑定时必须保持 verified=False，禁止按时间、文件名或接收次序猜测。
    """
    shots = plan.shots
    expected = {shot.shot_id for shot in shots}
    if len(expected) != len(shots):
        raise ValueError("计划内曝光标识重复")
    by_shot = {}
    files = set()
    for item in bindings:
        if not isinstance(item, Binding) or item.verified is not True:
            raise ValueError("文件绑定未核验")
        if not _valid_id(item.shot_id) or item.shot_id not in expected:
            raise ValueError("计划外曝光标识")
        if item.shot_id in by_shot:
            raise ValueError("重复曝光绑定")
        if not _valid_id(item.file_id) or item.file_id in files:
            raise ValueError("无效或重复文件标识")
        by_shot[item.shot_id] = item.file_id
        files.add(item.file_id)
    missing = expected.difference(by_shot)
    if missing:
        raise ValueError(f"缺少 {len(missing)} 张照片，曝光标识 {sorted(missing)}")

    grouped = {}
    for shot in shots:
        bucket = grouped.setdefault(shot.slot, {})
        if shot.condition in bucket:
            raise ValueError("计划内槽位和工况重复")
        bucket[shot.condition] = by_shot[shot.shot_id]
    return grouped

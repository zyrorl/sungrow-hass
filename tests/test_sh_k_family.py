"""Legacy SH-K hybrids (SH5K-20): register map that avoids ranges the firmware drops."""

from __future__ import annotations

from custom_components.sungrow.modbus_registers import (
    REGISTER_MAPS,
    SH_K_INPUT_POINTS,
    SH_K_UNSUPPORTED_RANGES,
    SH_RT_INPUT_POINTS,
    block_partitions,
    family_for_device_type_code,
)


def test_sh5k_20_device_type_maps_to_sh_k() -> None:
    assert family_for_device_type_code(3337) == "sh_k"
    assert REGISTER_MAPS["sh_k"] is SH_K_INPUT_POINTS


def test_sh_k_map_excludes_unsupported_ranges() -> None:
    for point in SH_K_INPUT_POINTS:
        last = point.address + point.register_count - 1
        for lo, hi in SH_K_UNSUPPORTED_RANGES:
            assert not (point.address <= hi and last >= lo), (point.code, point.address)


def test_sh_k_blocks_never_read_unsupported_ranges() -> None:
    for start, count in block_partitions(SH_K_INPUT_POINTS):
        end = start + count - 1
        for lo, hi in SH_K_UNSUPPORTED_RANGES:
            assert not (start <= hi and end >= lo), (start, count)


def test_sh_k_keeps_the_supported_core_points() -> None:
    codes = {p.code for p in SH_K_INPUT_POINTS}
    assert {"load_power", "battery_level", "battery_voltage", "daily_yield", "total_yield"} <= codes
    # Only the unsupported points are removed; everything else is shared with SH-RT.
    removed = {p.code for p in SH_RT_INPUT_POINTS} - codes
    assert removed
    assert all(
        any(p.address <= hi and p.address + p.register_count - 1 >= lo for lo, hi in SH_K_UNSUPPORTED_RANGES)
        for p in SH_RT_INPUT_POINTS
        if p.code in removed
    )

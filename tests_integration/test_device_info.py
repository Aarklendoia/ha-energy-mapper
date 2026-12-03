"""DeviceInfo as a mapping (Home Assistant up to 2026.11) and as a dataclass
(2026.12+), where unpacking it and reading ``__optional_keys__`` are
deprecated and stop working in 2027.12 (#146)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pytest
from homeassistant.helpers.device_registry import DeviceInfo

from custom_components.energy_mapper import sensor

SERVICE = {"identifiers": {("energy_mapper", "entry")}, "name": "Energy Mapper"}


@dataclass
class _DataclassDeviceInfo:
    """The shape of DeviceInfo in Home Assistant 2026.12: a dataclass whose
    ``as_dict`` returns the fields that are set, and no ``__optional_keys__``."""

    identifiers: set[tuple[str, str]] = field(default_factory=set)
    name: str | None = None
    via_device_id: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {k: v for k, v in vars(self).items() if v is not None}

    def keys(self) -> Any:  # what a ``**`` unpacking would call
        raise AssertionError("a dataclass DeviceInfo is unpacked")


def test_device_info_as_a_mapping() -> None:
    info = DeviceInfo(identifiers={("energy_mapper", "entry")}, name="Energy Mapper")
    assert sensor.device_info_dict(info) == SERVICE
    if hasattr(DeviceInfo, "__optional_keys__"):
        expected = "via_device_id" in DeviceInfo.__optional_keys__
        assert sensor.device_info_supports("via_device_id") == expected
    assert not sensor.device_info_supports("no_such_key")


def test_device_info_as_a_dataclass(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sensor, "DeviceInfo", _DataclassDeviceInfo)
    info = _DataclassDeviceInfo(identifiers={("energy_mapper", "entry")}, name="Energy Mapper")
    # unpacked through as_dict, never through keys()
    assert sensor.device_info_dict(info) == SERVICE
    # the fields of the dataclass, not __optional_keys__
    assert not hasattr(_DataclassDeviceInfo, "__optional_keys__")
    assert sensor.device_info_supports("via_device_id")
    assert not sensor.device_info_supports("no_such_key")

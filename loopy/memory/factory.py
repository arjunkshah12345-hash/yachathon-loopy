"""Memory backend selection — global config, set once, carries forward.

``memory_provider`` is a global setting (``~/.loopy/config.json``) chosen at
install. ``auto`` probes for an already-installed stack so existing users keep
their own memory; an explicit name pins one; ``off`` disables persistent memory.
"""

from __future__ import annotations

from typing import Dict, List

from loopy.config import UserSecrets
from loopy.memory.base import DisabledBridge, MemoryBridge, provider_label
from loopy.memory.mem0_bridge import Mem0Bridge
from loopy.memory.supermemory_bridge import SupermemoryBridge

# Provider id → class. Order matters for ``auto``.
PROVIDERS: Dict[str, type[MemoryBridge]] = {
    "mem0": Mem0Bridge,
    "supermemory": SupermemoryBridge,
}

# auto picks the first available stack in this priority order.
AUTO_ORDER: List[str] = ["mem0", "supermemory"]


def available_providers(secrets: UserSecrets) -> Dict[str, bool]:
    """Probe every backend — used by ``loopy doctor`` and onboarding."""
    return {name: cls(secrets).available() for name, cls in PROVIDERS.items()}


def resolve_provider(secrets: UserSecrets) -> str:
    """Return the provider id Loopy will use for this config."""
    pref = (getattr(secrets, "memory_provider", "auto") or "auto").lower()
    if pref == "off":
        return "off"
    if pref in PROVIDERS:
        return pref
    # auto — first installed/configured stack wins.
    for name in AUTO_ORDER:
        if PROVIDERS[name](secrets).available():
            return name
    # Nothing detected: fall back to mem0 (the historical default, demo-capable).
    return "mem0"


def build_memory_bridge(secrets: UserSecrets, *, demo: bool = False) -> MemoryBridge:
    """Construct the active memory backend per global config."""
    name = resolve_provider(secrets)
    if name == "off":
        return DisabledBridge(secrets, demo=demo)
    return PROVIDERS[name](secrets, demo=demo)


def memory_status(secrets: UserSecrets, *, demo: bool = False) -> Dict[str, object]:
    """Summary for doctor/dashboard: setting, resolved provider, availability."""
    resolved = resolve_provider(secrets)
    bridge = build_memory_bridge(secrets, demo=demo)
    return {
        "setting": (getattr(secrets, "memory_provider", "auto") or "auto").lower(),
        "resolved": resolved,
        "label": provider_label(resolved),
        "enabled": bridge.enabled,
        "available": available_providers(secrets),
    }

"""
Source registries — static, versioned JSON files describing known sources
with tier, independence, and category metadata.

The canonical source of truth is registry.json (the unified registry).
The individual regional files (us_sources.json, eu_sources.json, etc.) are
kept for backward compatibility but are DEPRECATED — do not add new sources
to them; add to registry.json directly.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

_REGISTRY_DIR = Path(__file__).parent

# Unified registry — single source of truth for all lookups.
_UNIFIED_REGISTRY = "registry.json"

# Deprecated: kept so that load_registry(filename) callers referencing individual
# files still work. Do not add new registries here.
_ALL_REGISTRIES: tuple[str, ...] = (_UNIFIED_REGISTRY,)


@lru_cache(maxsize=None)
def load_registry(filename: str) -> dict:
    """Load and cache a registry JSON file by filename (e.g. 'us_sources.json').

    The unified registry is 'registry.json'. Individual regional filenames are
    still accepted for backward compatibility.
    """
    path = _REGISTRY_DIR / filename
    with path.open(encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=None)
def _domain_index(registry: str) -> dict[str, dict]:
    """Return a lowercase domain→entry mapping for O(1) exact lookups."""
    data = load_registry(registry)
    return {e.get("domain", "").lower(): e for e in data.get("sources", [])}


def _hostname(url: str) -> str:
    """Extract the lowercase hostname from a full URL or a bare domain string."""
    url = url.strip()
    if not url:
        return ""
    if "://" not in url:
        url = "https://" + url
    try:
        return (urlparse(url).hostname or "").rstrip(".")  # FQDN form "bpb.de." == "bpb.de"
    except Exception:
        return ""


def lookup_source(domain: str, registry: str = _UNIFIED_REGISTRY) -> dict | None:
    """
    Look up a source entry by hostname with progressive subdomain stripping.

    Accepts a full URL or a bare domain.  Extracts the hostname then tries:
      1. Exact match against registry entry domains.
      2. Strip the leftmost label and retry.
    Stops when a match is found or only 2 labels remain (never strips to TLD).

    Examples:
      de.wikipedia.org  → wikipedia.org  (if in registry)
      www.bpb.de        → bpb.de
      news.bbc.co.uk    → bbc.co.uk
      www.bfs.admin.ch  → bfs.admin.ch   (more specific entry wins)

    Returns the matching entry dict, or None if no match.
    """
    index = _domain_index(registry)
    host = _hostname(domain)
    if not host:
        return None
    parts = host.split(".")
    while len(parts) >= 2:
        if parts_joined := ".".join(parts):
            if parts_joined in index:
                return index[parts_joined]
        parts = parts[1:]
    return None


def lookup_source_all_registries(domain: str) -> dict | None:
    """
    Search the unified registry and return the first matching entry.

    Previously iterated multiple regional files; now delegates entirely to
    registry.json. The function signature is preserved for backward compatibility.
    Returns None if the domain is not found.
    """
    return lookup_source(domain, _UNIFIED_REGISTRY)


def effective_tier(entry: dict) -> str:
    """Registry tier with the neutral rule applied (Marc decision 2026-12-01): a neutral
    source is never weighted as primary — a neutral primary entry counts as secondary.
    Used by the rating (apply_registry_override) and the render-time view (api)."""
    if entry.get("is_independent") == "neutral" and entry.get("tier") == "primary":
        return "secondary"
    return entry["tier"]


def apply_registry_override(source: dict) -> dict:
    """
    Enrich a source dict with curated metadata from the unified registry.

    When the URL matches a known registry entry:
      - is_independent is set from the registry (ground truth overrides Claude's judgment)
      - tier is set from the registry
      - counts_for_threshold is set from the registry when present
      - country and region are added from the registry
      - affiliation_note is set from the registry whenever present (any independence status)

    When the URL is NOT found in any registry, conservative defaults are applied:
      - tier: "tertiary"
      - is_independent: "neutral"
      - counts_for_threshold: False
    Claude's tier/independence judgment is not trusted for unregistered sources.

    The input dict is never mutated; a new dict is returned when changes are made.
    """
    url = source.get("url", "")
    entry = lookup_source_all_registries(url)
    if entry is None:
        # Unregistered source: cannot verify Claude's classification.
        # Conservative default — unknown ≠ independent; cannot count toward threshold.
        updated = dict(source)
        updated["tier"] = "tertiary"
        updated["is_independent"] = "neutral"
        updated["counts_for_threshold"] = False
        updated.pop("affiliation_note", None)
        updated.pop("political_pressure_documented", None)
        return updated

    updated = dict(source)
    updated["is_independent"] = entry["is_independent"]
    updated["tier"] = effective_tier(entry)
    if "counts_for_threshold" in entry:
        updated["counts_for_threshold"] = entry["counts_for_threshold"]
    for field in ("country", "region", "institution_type", "political_pressure_documented"):
        if field in entry:
            updated[field] = entry[field]
    if "affiliation_note" in entry:
        updated["affiliation_note"] = entry["affiliation_note"]
    elif "affiliation_note" in updated:
        del updated["affiliation_note"]
    return updated

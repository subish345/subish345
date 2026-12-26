#!/usr/bin/env python3
"""Generate themed dark/light GitHub profile SVG cards using Python stdlib only.

Fetches real public metrics for a GitHub user via GraphQL when ``GITHUB_TOKEN``
is available, and falls back gracefully to the public REST API (or an honest
offline snapshot if GitHub is unreachable). No stats are ever fabricated.

Default execution writes the 10 profile card SVGs into ``assets/generated/``:
  stats-{dark,light}.svg
  langs-{dark,light}.svg
  streak-{dark,light}.svg
  activity-{dark,light}.svg
  quote-{dark,light}.svg

Passing ``--init-snake-preview`` additionally writes clearly labeled initial
preview placeholders for ``github-snake-{dark,light}.svg`` (intended only for
Day-1 setup before ``.github/workflows/snake.yml`` runs).
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
import hashlib
import html
import json
import math
import os
from pathlib import Path
import re
import sys
import textwrap
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote as url_quote
from urllib.request import Request, urlopen

DEFAULT_USERNAME = "subish345"
DEFAULT_OUTPUT_DIR = Path("assets/generated")
GRAPHQL_ENDPOINT = "https://api.github.com/graphql"
REST_BASE_URL = "https://api.github.com"
REQUEST_TIMEOUT_SECONDS = 15
USER_AGENT = "subish345-profile-svg-generator/1.0"

USERNAME_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
XML_INVALID_CHARS_RE = re.compile(
    r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F\uFFFE\uFFFF]"
)
WHITESPACE_RE = re.compile(r"\s+")
LINK_NEXT_RE = re.compile(r'<([^>]+)>;\s*rel="next"')

FONT_SANS = (
    "'Plus Jakarta Sans', 'Inter', -apple-system, BlinkMacSystemFont, "
    "'Segoe UI', Helvetica, Arial, sans-serif"
)
FONT_MONO = (
    "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, "
    "Consolas, 'Liberation Mono', monospace"
)

LANGUAGE_COLORS: dict[str, str] = {
    "Python": "#3572A5",
    "Rust": "#DEA584",
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "Kotlin": "#A97BFF",
    "Java": "#E76F00",
    "HTML": "#E34C26",
    "CSS": "#663399",
    "Shell": "#89E051",
    "C": "#6B7280",
    "C++": "#F34B7D",
    "C#": "#178600",
    "Dart": "#00B4AB",
    "SQL": "#0EA5E9",
    "PLpgSQL": "#336791",
    "Dockerfile": "#384D54",
    "Other": "#64748B",
}

QUOTES: tuple[tuple[str, str], ...] = (
    (
        "Build software that still works when the Wi-Fi drops and the demo clock starts.",
        "Build Ethos · Offline-First",
    ),
    (
        "Profile before optimizing, then let the right language carry the hot path.",
        "Systems Note · Python + Rust",
    ),
    (
        "Clear boundaries and honest errors outlast clever abstractions every time.",
        "Engineering Note · Reliability",
    ),
    (
        "Small, shippable slices beat grand architectures trapped in a draft branch.",
        "Build Ethos · Shipping",
    ),
    (
        "Every silent fallback deserves a test; every user-facing claim deserves evidence.",
        "Engineering Note · Verification",
    ),
    (
        "Good tooling removes friction quietly so focus stays on the real problem.",
        "Systems Note · Tooling",
    ),
    (
        "Readable code is kindness paid forward to your future self during debugging.",
        "Engineering Note · Maintainability",
    ),
    (
        "Automate the boring repeats, verify the output, and keep the repo tidy.",
        "Systems Note · Automation",
    ),
    (
        "Explainable models earn trust faster than mysterious accuracy numbers.",
        "Applied AI Note · Interpretability",
    ),
    (
        "Cross-platform craft starts by respecting each platform's own constraints.",
        "Build Ethos · Multi-Platform",
    ),
    (
        "Measure latency on real hardware, not on assumptions in a slide deck.",
        "Systems Note · Performance",
    ),
    (
        "Curiosity starts the prototype; discipline turns it into a release.",
        "Build Ethos · Craft",
    ),
)

GRAPHQL_QUERY = """
query ProfileStats($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    name
    login
    createdAt
    followers {
      totalCount
    }
    following {
      totalCount
    }
    pullRequests {
      totalCount
    }
    issues {
      totalCount
    }
    repositoriesContributedTo(
      contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]
    ) {
      totalCount
    }
    repositories(
      first: 100
      ownerAffiliations: OWNER
      isFork: false
      orderBy: {field: UPDATED_AT, direction: DESC}
    ) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        pushedAt
        isFork
        primaryLanguage {
          name
        }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
            }
          }
        }
      }
    }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoryContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
""".strip()


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    card: str
    card_alt: str
    border: str
    accent: str
    accent_alt: str
    accent_soft: str
    text: str
    text_muted: str
    text_dim: str
    track: str
    good: str
    grid: str
    snake_dots: tuple[str, str, str, str, str]


THEMES: dict[str, Theme] = {
    "dark": Theme(
        name="dark",
        bg="#0D1117",
        card="#0F172A",
        card_alt="#161B22",
        border="#1E293B",
        accent="#22D3EE",
        accent_alt="#A855F7",
        accent_soft="#164E63",
        text="#F1F5F9",
        text_muted="#94A3B8",
        text_dim="#64748B",
        track="#1E293B",
        good="#34D399",
        grid="#1E293B",
        snake_dots=("#161B22", "#2E1065", "#581C87", "#7E22CE", "#A855F7"),
    ),
    "light": Theme(
        name="light",
        bg="#FFFFFF",
        card="#F8FAFC",
        card_alt="#F1F5F9",
        border="#CBD5E1",
        accent="#0891B2",
        accent_alt="#7C3AED",
        accent_soft="#CFFAFE",
        text="#0F172A",
        text_muted="#475569",
        text_dim="#64748B",
        track="#E2E8F0",
        good="#059669",
        grid="#E2E8F0",
        snake_dots=("#EBEDF0", "#CFFAFE", "#67E8F9", "#22D3EE", "#0891B2"),
    ),
}


@dataclass(frozen=True)
class ContributionDay:
    day: date
    count: int


@dataclass(frozen=True)
class LanguageStat:
    name: str
    value: int
    percentage: float
    color: str


@dataclass(frozen=True)
class StreakStats:
    current_streak: int
    longest_streak: int
    current_start: date | None
    current_end: date | None
    longest_start: date | None
    longest_end: date | None
    total_contributions: int
    active_days: int
    is_full_year: bool
    range_label: str


@dataclass(frozen=True)
class ActivityPoint:
    day: date
    count: int


@dataclass
class ProfileData:
    username: str
    display_name: str
    source: str  # "graphql", "rest", or "offline"
    generated_at: datetime
    account_created: date | None = None
    public_repos: int = 0
    original_repos: int = 0
    followers: int = 0
    following: int = 0
    total_stars: int = 0
    total_forks: int = 0
    total_commits: int | None = None
    total_prs: int | None = None
    total_issues: int | None = None
    contributed_to: int | None = None
    recent_public_events: int = 0
    recent_push_events: int = 0
    event_type_counts: dict[str, int] = field(default_factory=dict)
    languages: list[LanguageStat] = field(default_factory=list)
    languages_basis: str = "none"  # "bytes", "repos", or "none"
    contribution_days: list[ContributionDay] = field(default_factory=list)
    streak: StreakStats | None = None
    activity_days: list[ActivityPoint] = field(default_factory=list)
    status_note: str = ""


def validate_username(username: str) -> str:
    """Validate GitHub username to avoid malformed URLs or path injection."""
    cleaned = username.strip()
    if not USERNAME_RE.match(cleaned):
        raise ValueError(f"Invalid GitHub username: {username!r}")
    return cleaned


def sanitize_xml_text(value: object, max_len: int | None = None) -> str:
    """Strip invalid XML chars, normalize whitespace, truncate, and escape."""
    if value is None:
        return ""
    raw = str(value)
    raw = XML_INVALID_CHARS_RE.sub("", raw)
    raw = WHITESPACE_RE.sub(" ", raw).strip()
    if max_len is not None and max_len >= 1 and len(raw) > max_len:
        raw = raw[: max_len - 1].rstrip() + "…"
    return html.escape(raw, quote=True)


def parse_iso_date(value: str | None) -> date | None:
    """Parse an ISO-8601 date or timestamp string into a UTC ``date``."""
    if not value or not isinstance(value, str):
        return None
    text = value.strip()
    if len(text) >= 10:
        try:
            return date.fromisoformat(text[:10])
        except ValueError:
            return None
    return None


def format_compact_number(value: int | None) -> str:
    """Format integers compactly while preserving exact small numbers."""
    if value is None:
        return "—"
    abs_val = abs(value)
    if abs_val >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if abs_val >= 10_000:
        return f"{value / 1_000:.1f}k"
    return f"{value:,}"


def format_short_date(value: date | None) -> str:
    if value is None:
        return "—"
    return value.strftime("%b %d")


def format_date_range(start: date | None, end: date | None) -> str:
    if start is None or end is None:
        return "No active window"
    if start == end:
        return format_short_date(start)
    if start.year == end.year:
        return f"{start.strftime('%b %d')} – {end.strftime('%b %d, %Y')}"
    return f"{start.strftime('%b %d, %Y')} – {end.strftime('%b %d, %Y')}"


def language_color(name: str) -> str:
    """Return a known color for a language, or a deterministic fallback."""
    if name in LANGUAGE_COLORS:
        return LANGUAGE_COLORS[name]
    palette = ("#22D3EE", "#A855F7", "#06B6D4", "#8B5CF6", "#38BDF8", "#C084FC")
    digest = hashlib.sha256(name.encode("utf-8")).digest()
    return palette[digest[0] % len(palette)]


def compute_language_stats(
    raw_totals: dict[str, int], *, max_items: int = 6
) -> list[LanguageStat]:
    """Compute sorted language stats with exact largest-remainder percentages."""
    positive = {
        str(lang).strip(): int(val)
        for lang, val in raw_totals.items()
        if lang and str(lang).strip() and int(val) > 0
    }
    if not positive:
        return []

    sorted_items = sorted(positive.items(), key=lambda kv: (-kv[1], kv[0].lower()))
    if len(sorted_items) > max_items and max_items >= 2:
        kept = sorted_items[: max_items - 1]
        other_total = sum(v for _, v in sorted_items[max_items - 1 :])
        if other_total > 0:
            kept.append(("Other", other_total))
        sorted_items = kept
    else:
        sorted_items = sorted_items[: max(1, max_items)]

    total = sum(v for _, v in sorted_items)
    if total <= 0:
        return []

    # Largest-remainder allocation in tenths of a percent so sum == 100.0
    exact_tenths = [v * 1000.0 / total for _, v in sorted_items]
    floored = [math.floor(x) for x in exact_tenths]
    remainder = 1000 - sum(floored)
    order = sorted(
        range(len(exact_tenths)),
        key=lambda i: (exact_tenths[i] - floored[i], sorted_items[i][1]),
        reverse=True,
    )
    for idx in order[:remainder]:
        floored[idx] += 1

    return [
        LanguageStat(
            name=name,
            value=val,
            percentage=round(tenths / 10.0, 1),
            color=language_color(name),
        )
        for (name, val), tenths in zip(sorted_items, floored)
    ]


def compute_streaks(
    days: list[ContributionDay],
    *,
    today: date,
    is_full_year: bool,
) -> StreakStats:
    """Compute current and longest active-day streaks without fabrication."""
    aggregated: dict[date, int] = {}
    for entry in days:
        if entry.day <= today and entry.count > 0:
            aggregated[entry.day] = aggregated.get(entry.day, 0) + entry.count

    total_contributions = sum(aggregated.values())
    active_dates = sorted(aggregated.keys())
    active_days = len(active_dates)

    if is_full_year:
        range_label = f"{(today - timedelta(days=364)).strftime('%b %Y')} – {today.strftime('%b %Y')}"
    else:
        range_label = "Recent public events"

    if not active_dates:
        return StreakStats(
            current_streak=0,
            longest_streak=0,
            current_start=None,
            current_end=None,
            longest_start=None,
            longest_end=None,
            total_contributions=total_contributions,
            active_days=0,
            is_full_year=is_full_year,
            range_label=range_label,
        )

    # Longest streak (ties broken by the most recent run)
    longest_len = 1
    longest_start = active_dates[0]
    longest_end = active_dates[0]
    run_len = 1
    run_start = active_dates[0]

    for prev_day, cur_day in zip(active_dates, active_dates[1:]):
        if (cur_day - prev_day).days == 1:
            run_len += 1
        else:
            run_len = 1
            run_start = cur_day
        if run_len >= longest_len:
            longest_len = run_len
            longest_start = run_start
            longest_end = cur_day

    # Current streak: active ending today, or ending yesterday (grace window)
    active_set = set(active_dates)
    if today in active_set:
        cur_end: date | None = today
    elif (today - timedelta(days=1)) in active_set:
        cur_end = today - timedelta(days=1)
    else:
        cur_end = None

    if cur_end is None:
        cur_len = 0
        cur_start: date | None = None
    else:
        cur_len = 1
        cursor = cur_end
        while (cursor - timedelta(days=1)) in active_set:
            cursor -= timedelta(days=1)
            cur_len += 1
        cur_start = cursor

    return StreakStats(
        current_streak=cur_len,
        longest_streak=longest_len,
        current_start=cur_start,
        current_end=cur_end,
        longest_start=longest_start,
        longest_end=longest_end,
        total_contributions=total_contributions,
        active_days=active_days,
        is_full_year=is_full_year,
        range_label=range_label,
    )


def build_activity_series(
    days: list[ContributionDay],
    *,
    today: date,
    num_days: int = 30,
) -> list[ActivityPoint]:
    """Return a dense daily series of length ``num_days`` ending on ``today``."""
    count = max(2, num_days)
    totals: dict[date, int] = {}
    for entry in days:
        if entry.day <= today and entry.count > 0:
            totals[entry.day] = totals.get(entry.day, 0) + entry.count

    start = today - timedelta(days=count - 1)
    return [
        ActivityPoint(
            day=start + timedelta(days=offset),
            count=totals.get(start + timedelta(days=offset), 0),
        )
        for offset in range(count)
    ]


def select_daily_quote(target_date: date, seed: str = DEFAULT_USERNAME) -> tuple[str, str]:
    """Pick a deterministic engineering quote for a given date and handle."""
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    offset = int.from_bytes(digest[:4], "big")
    index = (target_date.toordinal() + offset) % len(QUOTES)
    return QUOTES[index]


def fetch_json(
    url: str,
    *,
    headers: dict[str, str],
    body: bytes | None = None,
    timeout: int = REQUEST_TIMEOUT_SECONDS,
) -> tuple[Any, dict[str, str]]:
    """Perform an HTTPS JSON request using stdlib ``urllib``."""
    req = Request(url, data=body, headers=headers, method="POST" if body else "GET")
    with urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
        resp_headers = {k.lower(): v for k, v in resp.headers.items()}
        return payload, resp_headers


def _next_link(headers: dict[str, str]) -> str | None:
    link = headers.get("link", "")
    match = LINK_NEXT_RE.search(link)
    return match.group(1) if match else None


def fetch_graphql_data(
    username: str,
    token: str,
    now: datetime,
) -> ProfileData:
    """Fetch complete 1-year contribution and language data from GitHub GraphQL."""
    safe_user = validate_username(username)
    today = now.date()
    from_dt = datetime(
        today.year, today.month, today.day, tzinfo=timezone.utc
    ) - timedelta(days=364)
    to_dt = now.astimezone(timezone.utc)

    headers = {
        "Authorization": f"bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/vnd.github+json",
        "User-Agent": USER_AGENT,
    }
    request_body = json.dumps(
        {
            "query": GRAPHQL_QUERY,
            "variables": {
                "login": safe_user,
                "from": from_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "to": to_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            },
        }
    ).encode("utf-8")

    payload, _ = fetch_json(GRAPHQL_ENDPOINT, headers=headers, body=request_body)
    if payload.get("errors"):
        messages = "; ".join(str(err.get("message", err)) for err in payload["errors"])
        raise RuntimeError(f"GraphQL error: {messages}")

    user = (payload.get("data") or {}).get("user")
    if not user:
        raise RuntimeError(f"GitHub user {safe_user!r} not found via GraphQL")

    repos_obj = user.get("repositories") or {}
    repo_nodes = repos_obj.get("nodes") or []
    total_stars = 0
    total_forks = 0
    lang_bytes: dict[str, int] = {}

    for node in repo_nodes:
        if not isinstance(node, dict) or node.get("isFork"):
            continue
        total_stars += int(node.get("stargazerCount") or 0)
        total_forks += int(node.get("forkCount") or 0)
        edges = ((node.get("languages") or {}).get("edges")) or []
        for edge in edges:
            size = int((edge or {}).get("size") or 0)
            lang_name = ((edge or {}).get("node") or {}).get("name")
            if lang_name and size > 0:
                lang_bytes[lang_name] = lang_bytes.get(lang_name, 0) + size

    if lang_bytes:
        languages = compute_language_stats(lang_bytes, max_items=6)
        languages_basis = "bytes"
    else:
        repo_lang_counts: dict[str, int] = {}
        for node in repo_nodes:
            if not isinstance(node, dict) or node.get("isFork"):
                continue
            primary = (node.get("primaryLanguage") or {}).get("name")
            if primary:
                repo_lang_counts[primary] = repo_lang_counts.get(primary, 0) + 1
        languages = compute_language_stats(repo_lang_counts, max_items=6)
        languages_basis = "repos" if languages else "none"

    contrib = user.get("contributionsCollection") or {}
    calendar = contrib.get("contributionCalendar") or {}
    days: list[ContributionDay] = []
    for week in calendar.get("weeks") or []:
        for entry in (week or {}).get("contributionDays") or []:
            parsed = parse_iso_date((entry or {}).get("date"))
            if parsed is not None:
                days.append(
                    ContributionDay(
                        day=parsed,
                        count=max(0, int((entry or {}).get("contributionCount") or 0)),
                    )
                )

    streak = compute_streaks(days, today=today, is_full_year=True)
    activity = build_activity_series(days, today=today, num_days=30)
    total_commits = int(contrib.get("totalCommitContributions") or 0) + int(
        contrib.get("restrictedContributionsCount") or 0
    )
    total_prs = int((user.get("pullRequests") or {}).get("totalCount") or 0)
    total_issues = int((user.get("issues") or {}).get("totalCount") or 0)
    contributed_to = int(
        (user.get("repositoriesContributedTo") or {}).get("totalCount") or 0
    )
    original_repos = int(repos_obj.get("totalCount") or len(repo_nodes))

    return ProfileData(
        username=str(user.get("login") or safe_user),
        display_name=str(user.get("name") or safe_user),
        source="graphql",
        generated_at=now.astimezone(timezone.utc),
        account_created=parse_iso_date(user.get("createdAt")),
        public_repos=original_repos,
        original_repos=original_repos,
        followers=int((user.get("followers") or {}).get("totalCount") or 0),
        following=int((user.get("following") or {}).get("totalCount") or 0),
        total_stars=total_stars,
        total_forks=total_forks,
        total_commits=total_commits,
        total_prs=total_prs,
        total_issues=total_issues,
        contributed_to=contributed_to,
        languages=languages,
        languages_basis=languages_basis,
        contribution_days=days,
        streak=streak,
        activity_days=activity,
        status_note="Source: GitHub GraphQL API (1-year contributions)",
    )


def fetch_rest_data(
    username: str,
    token: str | None,
    now: datetime,
    *,
    max_repo_pages: int = 3,
) -> ProfileData:
    """Fetch honest public metrics from GitHub REST API without fabricating gaps."""
    safe_user = validate_username(username)
    encoded_user = url_quote(safe_user, safe="")
    today = now.date()

    headers: dict[str, str] = {
        "Accept": "application/vnd.github+json",
        "User-Agent": USER_AGENT,
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"bearer {token}"

    user_json, user_headers = fetch_json(
        f"{REST_BASE_URL}/users/{encoded_user}", headers=headers
    )
    rate_remaining = _parse_int_header(user_headers, "x-ratelimit-remaining")

    # Fetch owner repositories (paginated up to max_repo_pages)
    repos: list[dict[str, Any]] = []
    next_url: str | None = (
        f"{REST_BASE_URL}/users/{encoded_user}/repos?per_page=100&type=owner&sort=updated"
    )
    pages_fetched = 0
    while next_url and pages_fetched < max_repo_pages:
        page_data, page_headers = fetch_json(next_url, headers=headers)
        if isinstance(page_data, list):
            repos.extend(item for item in page_data if isinstance(item, dict))
        rate_remaining = _parse_int_header(page_headers, "x-ratelimit-remaining")
        next_url = _next_link(page_headers)
        pages_fetched += 1

    original_repos_list = [r for r in repos if not r.get("fork")]
    total_stars = sum(int(r.get("stargazers_count") or 0) for r in original_repos_list)
    total_forks = sum(int(r.get("forks_count") or 0) for r in original_repos_list)

    # Fetch public events (single page unauthenticated to stay gentle on rate limits)
    events_json, events_headers = fetch_json(
        f"{REST_BASE_URL}/users/{encoded_user}/events/public?per_page=100",
        headers=headers,
    )
    rate_remaining = _parse_int_header(events_headers, "x-ratelimit-remaining")
    events = (
        [e for e in events_json if isinstance(e, dict)]
        if isinstance(events_json, list)
        else []
    )

    event_type_counts: dict[str, int] = {}
    day_counts: dict[date, int] = {}
    push_events = 0
    for event in events:
        etype = str(event.get("type") or "Other")
        event_type_counts[etype] = event_type_counts.get(etype, 0) + 1
        if etype == "PushEvent":
            push_events += 1
        edate = parse_iso_date(event.get("created_at"))
        if edate is not None and edate <= today:
            day_counts[edate] = day_counts.get(edate, 0) + 1

    contribution_days = [
        ContributionDay(day=d, count=c) for d, c in sorted(day_counts.items())
    ]

    # Fetch per-repo language bytes only if quota comfortably allows it
    lang_bytes: dict[str, int] = {}
    can_fetch_langs = bool(original_repos_list) and (
        bool(token)
        or (rate_remaining is not None and rate_remaining >= len(original_repos_list) + 5)
    )
    if can_fetch_langs:
        for repo in original_repos_list:
            lang_url = repo.get("languages_url")
            if not isinstance(lang_url, str) or not lang_url.startswith(
                f"{REST_BASE_URL}/repos/"
            ):
                continue
            try:
                per_repo, _ = fetch_json(lang_url, headers=headers)
                if isinstance(per_repo, dict):
                    for lang_name, size in per_repo.items():
                        val = int(size or 0)
                        if val > 0:
                            lang_bytes[str(lang_name)] = (
                                lang_bytes.get(str(lang_name), 0) + val
                            )
            except (HTTPError, URLError, TimeoutError, ValueError, OSError):
                lang_bytes = {}
                break

    if lang_bytes:
        languages = compute_language_stats(lang_bytes, max_items=6)
        languages_basis = "bytes"
    else:
        repo_lang_counts: dict[str, int] = {}
        for repo in original_repos_list:
            primary = repo.get("language")
            if primary:
                name = str(primary)
                repo_lang_counts[name] = repo_lang_counts.get(name, 0) + 1
        languages = compute_language_stats(repo_lang_counts, max_items=6)
        languages_basis = "repos" if languages else "none"

    streak = compute_streaks(contribution_days, today=today, is_full_year=False)
    activity = build_activity_series(contribution_days, today=today, num_days=30)

    return ProfileData(
        username=str(user_json.get("login") or safe_user),
        display_name=str(user_json.get("name") or safe_user),
        source="rest",
        generated_at=now.astimezone(timezone.utc),
        account_created=parse_iso_date(user_json.get("created_at")),
        public_repos=int(user_json.get("public_repos") or len(repos)),
        original_repos=len(original_repos_list),
        followers=int(user_json.get("followers") or 0),
        following=int(user_json.get("following") or 0),
        total_stars=total_stars,
        total_forks=total_forks,
        total_commits=None,
        total_prs=None,
        total_issues=None,
        contributed_to=None,
        recent_public_events=len(events),
        recent_push_events=push_events,
        event_type_counts=event_type_counts,
        languages=languages,
        languages_basis=languages_basis,
        contribution_days=contribution_days,
        streak=streak,
        activity_days=activity,
        status_note="Source: Public REST API · Enable Actions for 365d stats",
    )


def _parse_int_header(headers: dict[str, str], name: str) -> int | None:
    raw = headers.get(name.lower())
    if raw is None:
        return None
    try:
        return int(raw)
    except ValueError:
        return None


def build_offline_data(
    username: str,
    now: datetime,
    reason: str = "GitHub API unreachable",
) -> ProfileData:
    """Honest offline fallback containing zero fabricated statistics."""
    safe_user = validate_username(username)
    today = now.date()
    return ProfileData(
        username=safe_user,
        display_name=safe_user,
        source="offline",
        generated_at=now.astimezone(timezone.utc),
        languages=[],
        languages_basis="none",
        contribution_days=[],
        streak=compute_streaks([], today=today, is_full_year=False),
        activity_days=build_activity_series([], today=today, num_days=30),
        status_note=f"Offline snapshot ({reason}) · Run stats.yml in Actions",
    )


def load_profile_data(
    username: str,
    token: str | None = None,
    *,
    now: datetime | None = None,
) -> ProfileData:
    """Load profile data preferring GraphQL with token, then REST, then offline."""
    safe_user = validate_username(username)
    timestamp = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    clean_token = token.strip() if token else None

    if clean_token:
        try:
            return fetch_graphql_data(safe_user, clean_token, timestamp)
        except Exception as exc:  # noqa: BLE001 - intentional fallback boundary
            print(
                f"[warn] GraphQL fetch failed ({exc}); falling back to REST API.",
                file=sys.stderr,
            )

    try:
        return fetch_rest_data(safe_user, clean_token, timestamp)
    except Exception as exc:  # noqa: BLE001 - intentional fallback boundary
        print(
            f"[warn] REST API fetch failed ({exc}); using honest offline fallback.",
            file=sys.stderr,
        )
        return build_offline_data(safe_user, timestamp, reason=type(exc).__name__)


def _svg_open(width: int, height: int, title: str, desc: str) -> str:
    safe_title = sanitize_xml_text(title)
    safe_desc = sanitize_xml_text(desc)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{safe_title}">\n'
        f"  <title>{safe_title}</title>\n"
        f"  <desc>{safe_desc}</desc>\n"
    )


def _card_defs(theme: Theme, uid: str, *, include_area: bool = False) -> str:
    area_grad = ""
    if include_area:
        area_grad = f"""
    <linearGradient id="{uid}-area" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{theme.accent}" stop-opacity="0.34"/>
      <stop offset="55%" stop-color="{theme.accent_alt}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{theme.accent_alt}" stop-opacity="0.0"/>
    </linearGradient>"""
    return f"""  <defs>
    <linearGradient id="{uid}-accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{theme.accent}"/>
      <stop offset="100%" stop-color="{theme.accent_alt}"/>
    </linearGradient>
    <linearGradient id="{uid}-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{theme.card}"/>
      <stop offset="100%" stop-color="{theme.bg}"/>
    </linearGradient>{area_grad}
    <style>
      .title {{ font-family: {FONT_SANS}; font-size: 15px; font-weight: 700; fill: {theme.text}; }}
      .label {{ font-family: {FONT_SANS}; font-size: 11.5px; font-weight: 500; fill: {theme.text_muted}; }}
      .value {{ font-family: {FONT_MONO}; font-size: 13px; font-weight: 700; fill: {theme.text}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      .badge {{ font-family: {FONT_MONO}; font-size: 9px; font-weight: 700; letter-spacing: 0.6px; }}
      .dim {{ font-family: {FONT_MONO}; font-size: 9.5px; fill: {theme.text_dim}; }}
      .c-text {{ fill: {theme.text}; }}
      .c-accent {{ fill: {theme.accent}; }}
      .c-accent-alt {{ fill: {theme.accent_alt}; }}
      @keyframes fadeIn {{
        from {{ opacity: 0.92; }}
        to {{ opacity: 1; }}
      }}
      @keyframes growBar {{
        from {{ transform: scaleX(0); }}
        to {{ transform: scaleX(1); }}
      }}
      @keyframes drawLine {{
        from {{ stroke-dashoffset: 1600; }}
        to {{ stroke-dashoffset: 0; }}
      }}
      @keyframes pulseRing {{
        0%, 100% {{ opacity: 0.88; }}
        50% {{ opacity: 1; }}
      }}
      .anim-fade {{ animation: fadeIn 0.45s ease-out both; }}
      .anim-bar {{ transform-origin: left center; animation: growBar 0.8s cubic-bezier(.22,.61,.36,1) both; }}
      .anim-line {{ stroke-dasharray: 1600; stroke-dashoffset: 0; animation: drawLine 1.4s ease-out both; }}
      .anim-pulse {{ animation: pulseRing 3s ease-in-out infinite; }}
      @media (prefers-reduced-motion: reduce) {{
        .anim-fade, .anim-bar, .anim-line, .anim-pulse {{
          animation: none !important;
          opacity: 1 !important;
          transform: none !important;
          stroke-dashoffset: 0 !important;
        }}
      }}
    </style>
  </defs>
"""


def _card_frame(width: int, height: int, theme: Theme, uid: str) -> str:
    return (
        f'  <rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" '
        f'rx="12" fill="url(#{uid}-bg)" stroke="{theme.border}" stroke-width="1.5"/>\n'
        f'  <rect x="0.75" y="0.75" width="{width - 1.5}" height="3.5" '
        f'rx="1.75" fill="url(#{uid}-accent)"/>\n'
    )


def _source_pill(x_right: int, y: int, text: str, color: str, theme: Theme) -> str:
    safe = sanitize_xml_text(text)
    approx_w = max(56, len(text) * 6 + 16)
    x = x_right - approx_w
    return (
        f'  <g>\n'
        f'    <rect x="{x}" y="{y}" width="{approx_w}" height="19" rx="9.5" '
        f'fill="{theme.card_alt}" stroke="{color}" stroke-opacity="0.55" stroke-width="1"/>\n'
        f'    <text x="{x + approx_w / 2:.1f}" y="{y + 12.7}" text-anchor="middle" '
        f'class="badge" fill="{color}">{safe}</text>\n'
        f'  </g>\n'
    )


def render_stats_svg(data: ProfileData, theme: Theme) -> str:
    """Render the GitHub Stats overview SVG card."""
    w, h = 495, 210
    uid = f"stats-{theme.name}"
    safe_user = sanitize_xml_text(data.username, max_len=24)

    pill_map = {
        "graphql": ("LIVE GRAPHQL", theme.good),
        "rest": ("PUBLIC REST", theme.accent),
        "offline": ("OFFLINE", theme.accent_alt),
    }
    pill_label, pill_color = pill_map.get(data.source, ("PUBLIC REST", theme.accent))

    offline = data.source == "offline"
    repos_str = "—" if offline else format_compact_number(data.public_repos)
    stars_str = "—" if offline else format_compact_number(data.total_stars)
    follow_str = (
        "—"
        if offline
        else f"{format_compact_number(data.followers)} / {format_compact_number(data.following)}"
    )

    if data.source == "graphql" and data.streak is not None:
        rows = [
            ("Public Repos", repos_str, "repo"),
            ("Total Stars", stars_str, "star"),
            ("Commits (1Y)", format_compact_number(data.total_commits), "commit"),
            ("PRs / Issues", f"{format_compact_number(data.total_prs)} / {format_compact_number(data.total_issues)}", "pr"),
            ("Followers / Following", follow_str, "user"),
        ]
        ring_big = format_compact_number(data.streak.total_contributions)
        ring_caption = "CONTRIBS (1Y)"
        ring_sub = f"Active {data.streak.active_days}d"
        ring_ratio = min(1.0, max(0.08, data.streak.active_days / 365.0))
    else:
        since_str = str(data.account_created.year) if data.account_created else "—"
        events_str = "—" if offline else format_compact_number(data.recent_public_events)
        pushes_str = "—" if offline else format_compact_number(data.recent_push_events)
        rows = [
            ("Public Repos", repos_str, "repo"),
            ("Total Stars", stars_str, "star"),
            ("Recent Public Events", events_str, "commit"),
            ("Recent Push Events", pushes_str, "pr"),
            ("Followers / Following", follow_str, "user"),
        ]
        ring_big = "—" if offline else format_compact_number(data.public_repos)
        ring_caption = "OFFLINE" if offline else "PUBLIC REPOS"
        ring_sub = (
            "No live data"
            if offline
            else (f"Since {since_str}" if data.account_created else "REST Window")
        )
        ring_ratio = 0.0 if offline else min(1.0, max(0.18, data.public_repos / 25.0))

    icon_paths = {
        "repo": "M2 2.5A2.5 2.5 0 0 1 4.5 0h7.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-7a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8Z",
        "star": "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.75.75 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z",
        "commit": "M11.93 8.5a4.002 4.002 0 0 1-7.86 0H.75a.75.75 0 0 1 0-1.5h3.32a4.002 4.002 0 0 1 7.86 0h3.32a.75.75 0 0 1 0 1.5Zm-1.43-.75a2.5 2.5 0 1 0-5 0 2.5 2.5 0 0 0 5 0Z",
        "pr": "M1.5 3.25a2.25 2.25 0 1 1 3 2.122v5.256a2.251 2.251 0 1 1-1.5 0V5.372A2.25 2.25 0 0 1 1.5 3.25Zm5.677-.177L9.573.677A.25.25 0 0 1 10 .854V2.5h1A2.5 2.5 0 0 1 13.5 5v5.628a2.251 2.251 0 1 1-1.5 0V5a1 1 0 0 0-1-1h-1v1.646a.25.25 0 0 1-.427.177L7.177 3.427a.25.25 0 0 1 0-.354Z",
        "user": "M10.561 8.073a6.005 6.005 0 0 1 3.432 5.142.75.75 0 1 1-1.498.07 4.5 4.5 0 0 0-8.99 0 .75.75 0 0 1-1.498-.07 6.004 6.004 0 0 1 3.431-5.142 3.999 3.999 0 1 1 5.123 0Z",
    }

    rows_svg = []
    for idx, (label, val, icon_key) in enumerate(rows):
        y = 66 + idx * 24
        icon_color = theme.accent if idx % 2 == 0 else theme.accent_alt
        safe_label = sanitize_xml_text(label)
        safe_val = sanitize_xml_text(val)
        rows_svg.append(
            f'  <g class="anim-fade" style="animation-delay:{idx * 70}ms">\n'
            f'    <g transform="translate(24, {y - 11}) scale(0.88)" fill="{icon_color}">'
            f'<path d="{icon_paths[icon_key]}"/></g>\n'
            f'    <text x="46" y="{y}" class="label">{safe_label}</text>\n'
            f'    <text x="318" y="{y}" text-anchor="end" class="value">{safe_val}</text>\n'
            f'  </g>\n'
        )

    radius = 42
    circumference = 2 * math.pi * radius
    dash_offset = circumference * (1.0 - ring_ratio)
    ring_font_size = 22 if len(ring_big) <= 3 else (18 if len(ring_big) <= 5 else 15)
    updated_str = data.generated_at.strftime("%Y-%m-%d UTC")
    footer_note = sanitize_xml_text(
        f"{data.source.upper()} · Updated {updated_str}"
        if data.source == "graphql"
        else f"{data.status_note} · {updated_str}",
        max_len=74,
    )

    return (
        _svg_open(
            w,
            h,
            f"{data.username} GitHub Stats",
            f"Real GitHub statistics for {data.username} ({data.source})",
        )
        + _card_defs(theme, uid)
        + _card_frame(w, h, theme, uid)
        + f'  <text x="24" y="34" class="title"><tspan fill="{theme.accent}" class="mono">&gt;_</tspan> '
        f'GitHub Stats <tspan class="dim">@{safe_user}</tspan></text>\n'
        + _source_pill(w - 22, 18, pill_label, pill_color, theme)
        + f'  <line x1="24" y1="45" x2="{w - 24}" y2="45" stroke="{theme.border}" stroke-width="1"/>\n'
        + "".join(rows_svg)
        + f'  <g transform="translate(405, 114)">\n'
        f'    <g class="anim-pulse">\n'
        f'      <circle cx="0" cy="0" r="{radius}" fill="{theme.card_alt}" stroke="{theme.track}" stroke-width="6"/>\n'
        f'      <circle cx="0" cy="0" r="{radius}" fill="none" stroke="url(#{uid}-accent)" '
        f'stroke-width="6" stroke-linecap="round" stroke-dasharray="{circumference:.1f}" '
        f'stroke-dashoffset="{dash_offset:.1f}" transform="rotate(-90)"/>\n'
        f'      <text x="0" y="2" text-anchor="middle" class="mono" font-size="{ring_font_size}" font-weight="800" fill="{theme.text}">{sanitize_xml_text(ring_big)}</text>\n'
        f'      <text x="0" y="18" text-anchor="middle" class="badge" fill="{theme.accent}">{sanitize_xml_text(ring_caption)}</text>\n'
        f'      <text x="0" y="59" text-anchor="middle" class="dim">{sanitize_xml_text(ring_sub)}</text>\n'
        f'    </g>\n'
        f'  </g>\n'
        + f'  <text x="24" y="194" class="dim">{footer_note}</text>\n'
        + "</svg>\n"
    )


def render_langs_svg(data: ProfileData, theme: Theme) -> str:
    """Render the Top Languages SVG card with exact percentage bar and legend."""
    w, h = 495, 210
    uid = f"langs-{theme.name}"
    basis_map = {
        "bytes": ("BY BYTES", theme.good),
        "repos": ("BY REPOS", theme.accent),
        "none": ("NO DATA", theme.accent_alt),
    }
    pill_label, pill_color = basis_map.get(data.languages_basis, ("BY REPOS", theme.accent))

    body_parts: list[str] = []
    if not data.languages:
        body_parts.append(
            f'  <rect x="24" y="70" width="{w - 48}" height="10" rx="5" fill="{theme.track}"/>\n'
            f'  <text x="{w / 2:.1f}" y="122" text-anchor="middle" class="label">'
            f'No public language data available yet.</text>\n'
            f'  <text x="{w / 2:.1f}" y="142" text-anchor="middle" class="dim">'
            f'Run stats.yml in GitHub Actions to refresh.</text>\n'
        )
        footer_text = "No repositories with detected languages"
    else:
        bar_x = 24.0
        bar_w = float(w - 48)
        bar_y = 66.0
        bar_h = 12.0
        clip_id = f"{uid}-bar-clip"
        body_parts.append(
            f'  <clipPath id="{clip_id}">'
            f'<rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6"/></clipPath>\n'
            f'  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="6" fill="{theme.track}"/>\n'
            f'  <g clip-path="url(#{clip_id})" class="anim-bar">\n'
        )
        cursor = bar_x
        for idx, lang in enumerate(data.languages):
            seg_w = bar_w * (lang.percentage / 100.0)
            if idx == len(data.languages) - 1:
                seg_w = max(0.0, (bar_x + bar_w) - cursor)
            if seg_w > 0:
                body_parts.append(
                    f'    <rect x="{cursor:.2f}" y="{bar_y}" width="{seg_w:.2f}" '
                    f'height="{bar_h}" fill="{lang.color}"/>\n'
                )
            cursor += seg_w
        body_parts.append("  </g>\n")

        # 2-column legend up to 6 entries
        col_x = (28, 260)
        for idx, lang in enumerate(data.languages[:6]):
            col = idx % 2
            row = idx // 2
            lx = col_x[col]
            ly = 104 + row * 28
            safe_name = sanitize_xml_text(lang.name, max_len=16)
            pct_str = f"{lang.percentage:.1f}%"
            body_parts.append(
                f'  <g class="anim-fade" style="animation-delay:{idx * 65}ms">\n'
                f'    <circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{lang.color}"/>\n'
                f'    <text x="{lx + 18}" y="{ly}" class="label c-text">{safe_name}</text>\n'
                f'    <text x="{lx + 204}" y="{ly}" text-anchor="end" class="mono" '
                f'font-size="11.5" font-weight="700" fill="{theme.text_muted}">{pct_str}</text>\n'
                f'  </g>\n'
            )

        if data.languages_basis == "bytes":
            footer_text = f"Share of detected codebase bytes · {data.original_repos} original public repos"
        else:
            footer_text = f"Share of primary language across {sum(l.value for l in data.languages)} public repos"

    return (
        _svg_open(
            w,
            h,
            f"{data.username} Most Used Languages",
            f"Top programming languages for {data.username} ({data.languages_basis})",
        )
        + _card_defs(theme, uid)
        + _card_frame(w, h, theme, uid)
        + f'  <text x="24" y="34" class="title"><tspan fill="{theme.accent_alt}" class="mono">&gt;_</tspan> '
        f'Top Languages</text>\n'
        + _source_pill(w - 22, 18, pill_label, pill_color, theme)
        + f'  <line x1="24" y1="45" x2="{w - 24}" y2="45" stroke="{theme.border}" stroke-width="1"/>\n'
        + "".join(body_parts)
        + f'  <text x="24" y="194" class="dim">{sanitize_xml_text(footer_text, max_len=74)}</text>\n'
        + "</svg>\n"
    )


def render_streak_svg(data: ProfileData, theme: Theme) -> str:
    """Render the Streak & Consistency card honestly reflecting token availability."""
    w, h = 495, 210
    uid = f"streak-{theme.name}"
    streak = data.streak or compute_streaks(
        [], today=data.generated_at.date(), is_full_year=False
    )
    offline = data.source == "offline"

    if streak.is_full_year and not offline:
        pill_label, pill_color = "365D WINDOW", theme.good
        left_big = format_compact_number(streak.total_contributions)
        left_label = "Total Contribs"
        left_sub = streak.range_label
        center_big = str(streak.current_streak)
        center_label = "Current Streak"
        center_sub = (
            format_date_range(streak.current_start, streak.current_end)
            if streak.current_streak > 0
            else "No active streak"
        )
        right_big = f"{streak.longest_streak}d"
        right_label = "Longest Streak"
        right_sub = (
            format_date_range(streak.longest_start, streak.longest_end)
            if streak.longest_streak > 0
            else "No active streak"
        )
        footer = f"Active {streak.active_days} of 365 days · Updated {data.generated_at.strftime('%Y-%m-%d UTC')}"
    elif offline:
        pill_label, pill_color = "OFFLINE", theme.accent_alt
        left_big, left_label, left_sub = "—", "Public Events", "API unreachable"
        center_big, center_label, center_sub = "—", "365d Streak", "Enable Actions"
        right_big, right_label, right_sub = "—", "Active Days", "No data yet"
        footer = "Enable Actions for 365d streak · No stats fabricated"
    else:
        pill_label, pill_color = "REST PREVIEW", theme.accent
        left_big = format_compact_number(data.recent_public_events)
        left_label = "Public Events"
        left_sub = "Recent API window"
        center_big = f"{streak.current_streak}d"
        center_label = "Event Streak"
        center_sub = (
            format_date_range(streak.current_start, streak.current_end)
            if streak.current_streak > 0
            else "Recent events only"
        )
        right_big = f"{streak.active_days}d"
        right_label = "Active Event Days"
        right_sub = (
            f"Since {data.account_created.strftime('%b %Y')}"
            if data.account_created
            else "Public window"
        )
        footer = "Enable Actions for 365d streak · GraphQL token unlocks full year"

    return (
        _svg_open(
            w,
            h,
            f"{data.username} Coding Streak",
            f"Streak summary for {data.username}: {footer}",
        )
        + _card_defs(theme, uid)
        + _card_frame(w, h, theme, uid)
        + f'  <text x="24" y="34" class="title"><tspan fill="{theme.accent}" class="mono">&gt;_</tspan> '
        f'Streak &amp; Consistency</text>\n'
        + _source_pill(w - 22, 18, pill_label, pill_color, theme)
        + f'  <line x1="24" y1="45" x2="{w - 24}" y2="45" stroke="{theme.border}" stroke-width="1"/>\n'
        + f'  <line x1="168" y1="62" x2="168" y2="168" stroke="{theme.border}" stroke-width="1"/>\n'
        + f'  <line x1="327" y1="62" x2="327" y2="168" stroke="{theme.border}" stroke-width="1"/>\n'
        # Left column
        + f'  <g transform="translate(88, 114)">\n'
        f'    <g class="anim-fade">\n'
        f'      <text x="0" y="-2" text-anchor="middle" class="mono" font-size="27" font-weight="800" fill="{theme.text}">{sanitize_xml_text(left_big)}</text>\n'
        f'      <text x="0" y="20" text-anchor="middle" class="label c-accent">{sanitize_xml_text(left_label)}</text>\n'
        f'      <text x="0" y="36" text-anchor="middle" class="dim">{sanitize_xml_text(left_sub, max_len=24)}</text>\n'
        f'    </g>\n'
        f'  </g>\n'
        # Center ring
        + f'  <g transform="translate(247.5, 108)">\n'
        f'    <g class="anim-pulse">\n'
        f'      <circle cx="0" cy="-4" r="34" fill="{theme.card_alt}" stroke="url(#{uid}-accent)" stroke-width="3.5"/>\n'
        f'      <text x="0" y="4" text-anchor="middle" class="mono" font-size="{22 if len(center_big) <= 3 else 17}" font-weight="800" fill="{theme.text}">{sanitize_xml_text(center_big)}</text>\n'
        f'      <text x="0" y="44" text-anchor="middle" class="label c-text" font-weight="700">{sanitize_xml_text(center_label)}</text>\n'
        f'      <text x="0" y="58" text-anchor="middle" class="dim">{sanitize_xml_text(center_sub, max_len=24)}</text>\n'
        f'    </g>\n'
        f'  </g>\n'
        # Right column
        + f'  <g transform="translate(407, 114)">\n'
        f'    <g class="anim-fade" style="animation-delay:120ms">\n'
        f'      <text x="0" y="-2" text-anchor="middle" class="mono" font-size="27" font-weight="800" fill="{theme.text}">{sanitize_xml_text(right_big)}</text>\n'
        f'      <text x="0" y="20" text-anchor="middle" class="label c-accent-alt">{sanitize_xml_text(right_label)}</text>\n'
        f'      <text x="0" y="36" text-anchor="middle" class="dim">{sanitize_xml_text(right_sub, max_len=24)}</text>\n'
        f'    </g>\n'
        f'  </g>\n'
        + f'  <text x="24" y="194" class="dim">{sanitize_xml_text(footer, max_len=74)}</text>\n'
        + "</svg>\n"
    )


def render_quote_svg(data: ProfileData, theme: Theme) -> str:
    """Render a deterministic daily engineering quote SVG card."""
    w, h = 495, 210
    uid = f"quote-{theme.name}"
    quote_text, attribution = select_daily_quote(
        data.generated_at.date(), seed=data.username
    )
    wrapped = textwrap.wrap(quote_text, width=42)[:4]
    date_label = data.generated_at.strftime("%Y-%m-%d")

    start_y = 92 if len(wrapped) >= 3 else 102
    line_tspans = "".join(
        f'    <tspan x="36" dy="{0 if i == 0 else 22}">{sanitize_xml_text(line)}</tspan>\n'
        for i, line in enumerate(wrapped)
    )

    return (
        _svg_open(
            w,
            h,
            f"Daily Build Note for {data.username}",
            f"{quote_text} — {attribution}",
        )
        + _card_defs(theme, uid)
        + _card_frame(w, h, theme, uid)
        + f'  <text x="24" y="34" class="title"><tspan fill="{theme.accent_alt}" class="mono">&gt;_</tspan> '
        f'Daily Build Note</text>\n'
        + _source_pill(w - 22, 18, date_label, theme.accent_alt, theme)
        + f'  <line x1="24" y1="45" x2="{w - 24}" y2="45" stroke="{theme.border}" stroke-width="1"/>\n'
        + f'  <text x="22" y="92" font-family="Georgia, serif" font-size="60" fill="{theme.accent}" fill-opacity="0.16">&#8220;</text>\n'
        + f'  <text x="36" y="{start_y}" font-family="{FONT_SANS}" font-size="15.5" font-weight="600" '
        f'fill="{theme.text}" class="anim-fade">\n{line_tspans}  </text>\n'
        + f'  <rect x="36" y="162" width="48" height="3" rx="1.5" fill="url(#{uid}-accent)"/>\n'
        + f'  <text x="96" y="168" class="mono" font-size="11" font-weight="600" fill="{theme.accent}">'
        f'{sanitize_xml_text(attribution)}</text>\n'
        + f'  <text x="24" y="194" class="dim">Deterministic daily note · Rotates automatically each UTC day</text>\n'
        + "</svg>\n"
    )


def _nice_y_ticks(max_value: int) -> tuple[int, list[int]]:
    if max_value <= 0:
        return 4, [0, 2, 4]
    if max_value <= 4:
        return 4, [0, 2, 4]
    step = math.ceil(max_value / 4)
    ceiling = step * 4
    return ceiling, [0, step * 2, ceiling]


def render_activity_svg(data: ProfileData, theme: Theme) -> str:
    """Render a 30-day activity line/area sparkline SVG card."""
    w, h = 1000, 260
    uid = f"activity-{theme.name}"
    points = data.activity_days or build_activity_series(
        [], today=data.generated_at.date(), num_days=30
    )

    is_graphql = data.source == "graphql"
    subtitle = (
        "Daily Contributions · Last 30 Days"
        if is_graphql
        else (
            "Recent Public Events · Last 30 Days"
            if data.source == "rest"
            else "Activity Unavailable (Offline)"
        )
    )
    pill_label = "30D LIVE" if is_graphql else ("REST WINDOW" if data.source == "rest" else "OFFLINE")
    pill_color = theme.good if is_graphql else (theme.accent if data.source == "rest" else theme.accent_alt)

    plot_x0, plot_x1 = 56.0, 964.0
    plot_y0, plot_y1 = 68.0, 200.0
    plot_w = plot_x1 - plot_x0
    plot_h = plot_y1 - plot_y0

    max_count = max((p.count for p in points), default=0)
    total_30d = sum(p.count for p in points)
    active_30d = sum(1 for p in points if p.count > 0)
    y_ceil, y_ticks = _nice_y_ticks(max_count)

    def x_for(index: int) -> float:
        if len(points) <= 1:
            return plot_x0
        return plot_x0 + (plot_w * index) / (len(points) - 1)

    def y_for(val: int) -> float:
        return plot_y1 - (plot_h * val) / float(y_ceil)

    grid_svg = []
    for tick in y_ticks:
        ty = y_for(tick)
        grid_svg.append(
            f'  <line x1="{plot_x0}" y1="{ty:.1f}" x2="{plot_x1}" y2="{ty:.1f}" '
            f'stroke="{theme.grid}" stroke-width="1" stroke-dasharray="4 4"/>\n'
            f'  <text x="{plot_x0 - 10}" y="{ty + 3.5:.1f}" text-anchor="end" class="dim">{tick}</text>\n'
        )

    coords = [(x_for(i), y_for(p.count)) for i, p in enumerate(points)]
    line_d = " ".join(
        f"{'M' if i == 0 else 'L'} {cx:.1f} {cy:.1f}" for i, (cx, cy) in enumerate(coords)
    )
    area_d = (
        f"M {coords[0][0]:.1f} {plot_y1:.1f} "
        + " ".join(f"L {cx:.1f} {cy:.1f}" for cx, cy in coords)
        + f" L {coords[-1][0]:.1f} {plot_y1:.1f} Z"
    )

    dots_svg = []
    for (cx, cy), point in zip(coords, points):
        if point.count > 0:
            dots_svg.append(
                f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.2" fill="{theme.bg}" '
                f'stroke="{theme.accent}" stroke-width="2">'
                f'<title>{sanitize_xml_text(f"{point.day.isoformat()}: {point.count}")}</title></circle>\n'
            )

    x_labels_svg = []
    step = max(1, (len(points) - 1) // 5)
    label_indices = list(range(0, len(points), step))
    if label_indices[-1] != len(points) - 1:
        if (len(points) - 1) - label_indices[-1] < 3:
            label_indices[-1] = len(points) - 1
        else:
            label_indices.append(len(points) - 1)
    for idx in label_indices:
        cx = x_for(idx)
        label = sanitize_xml_text(points[idx].day.strftime("%b %d"))
        anchor = "start" if idx == 0 else ("end" if idx == len(points) - 1 else "middle")
        x_labels_svg.append(
            f'  <text x="{cx:.1f}" y="{plot_y1 + 20}" text-anchor="{anchor}" class="dim">{label}</text>\n'
        )

    summary_text = (
        f"30d total: {total_30d} · Active days: {active_30d} · Peak: {max_count}/day"
        if data.source != "offline"
        else "Offline snapshot — run stats.yml in GitHub Actions for live activity"
    )
    footer_note = (
        f"Updated {data.generated_at.strftime('%Y-%m-%d UTC')} · Hover points for exact daily counts"
        if is_graphql
        else (
            "Public Events API window · Enable Actions (GITHUB_TOKEN) for 365d graph"
            if data.source == "rest"
            else f"Updated {data.generated_at.strftime('%Y-%m-%d UTC')} · No stats fabricated"
        )
    )

    return (
        _svg_open(
            w,
            h,
            f"{data.username} Activity Graph",
            f"{subtitle}. {summary_text}",
        )
        + _card_defs(theme, uid, include_area=True)
        + _card_frame(w, h, theme, uid)
        + f'  <text x="26" y="34" class="title"><tspan fill="{theme.accent}" class="mono">&gt;_</tspan> '
        f'Activity Graph <tspan class="dim">· {sanitize_xml_text(subtitle)}</tspan></text>\n'
        + _source_pill(w - 24, 18, pill_label, pill_color, theme)
        + f'  <line x1="26" y1="45" x2="{w - 26}" y2="45" stroke="{theme.border}" stroke-width="1"/>\n'
        + "".join(grid_svg)
        + f'  <path d="{area_d}" fill="url(#{uid}-area)"/>\n'
        + f'  <path d="{line_d}" fill="none" stroke="url(#{uid}-accent)" stroke-width="2.6" '
        f'stroke-linejoin="round" stroke-linecap="round" class="anim-line"/>\n'
        + "".join(dots_svg)
        + "".join(x_labels_svg)
        + f'  <text x="26" y="244" class="dim">{sanitize_xml_text(footer_note)}</text>\n'
        + f'  <text x="{w - 26}" y="244" text-anchor="end" class="dim c-accent">'
        f'{sanitize_xml_text(summary_text)}</text>\n'
        + "</svg>\n"
    )


def render_snake_preview_svg(theme: Theme, username: str = DEFAULT_USERNAME) -> str:
    """Render a clearly labeled initial animated preview SVG for Day-1 display."""
    w, h = 900, 210
    uid = f"snake-preview-{theme.name}"
    safe_user = sanitize_xml_text(username, max_len=24)

    cols, rows = 52, 7
    cell = 11.5
    gap = 3.5
    step = cell + gap
    grid_w = cols * step - gap
    grid_x = (w - grid_w) / 2.0
    grid_y = 58.0

    # Neutral decorative wave pattern — clearly labeled as preview, never fake commits
    cells = []
    for c in range(cols):
        for r in range(rows):
            cx = grid_x + c * step
            cy = grid_y + r * step
            delay = ((c * 0.06) + (r * 0.08)) % 3.2
            level_idx = 0
            if (c + r) % 13 == 0 or (c * 3 + r) % 17 == 0:
                level_idx = 1
            fill = theme.snake_dots[level_idx]
            cells.append(
                f'    <rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" '
                f'rx="2.6" fill="{fill}" class="cell" style="animation-delay:{delay:.2f}s"/>\n'
            )

    snake_y_top = grid_y + 1 * step + cell / 2.0
    snake_y_mid = grid_y + 3 * step + cell / 2.0
    snake_y_bot = grid_y + 5 * step + cell / 2.0
    snake_path = (
        f"M {grid_x + 12:.1f} {snake_y_top:.1f} "
        f"H {grid_x + grid_w - 18:.1f} "
        f"Q {grid_x + grid_w - 6:.1f} {snake_y_top:.1f} {grid_x + grid_w - 6:.1f} {snake_y_top + 12:.1f} "
        f"V {snake_y_mid - 12:.1f} "
        f"Q {grid_x + grid_w - 6:.1f} {snake_y_mid:.1f} {grid_x + grid_w - 18:.1f} {snake_y_mid:.1f} "
        f"H {grid_x + 18:.1f} "
        f"Q {grid_x + 6:.1f} {snake_y_mid:.1f} {grid_x + 6:.1f} {snake_y_mid + 12:.1f} "
        f"V {snake_y_bot - 12:.1f} "
        f"Q {grid_x + 6:.1f} {snake_y_bot:.1f} {grid_x + 18:.1f} {snake_y_bot:.1f} "
        f"H {grid_x + grid_w - 12:.1f}"
    )
    head_color = theme.accent if theme.name == "dark" else theme.accent_alt
    tail_color = theme.accent_alt if theme.name == "dark" else theme.accent

    return (
        _svg_open(
            w,
            h,
            f"Contribution Snake Preview for {username}",
            "Initial preview placeholder; replaced automatically by Platane/snk workflow on first GitHub Actions run.",
        )
        + f"""  <defs>
    <linearGradient id="{uid}-snake" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{tail_color}"/>
      <stop offset="100%" stop-color="{head_color}"/>
    </linearGradient>
    <linearGradient id="{uid}-accent" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{theme.accent}"/>
      <stop offset="100%" stop-color="{theme.accent_alt}"/>
    </linearGradient>
    <style>
      .title {{ font-family: {FONT_SANS}; font-size: 13.5px; font-weight: 700; fill: {theme.text}; }}
      .dim {{ font-family: {FONT_MONO}; font-size: 9.5px; fill: {theme.text_dim}; }}
      .badge {{ font-family: {FONT_MONO}; font-size: 9px; font-weight: 700; letter-spacing: 0.6px; }}
      @keyframes snakeGlide {{
        0% {{ stroke-dashoffset: -420; }}
        100% {{ stroke-dashoffset: -2920; }}
      }}
      @keyframes cellBreath {{
        0%, 100% {{ opacity: 0.78; }}
        50% {{ opacity: 1; }}
      }}
      .snake-line {{
        stroke-dasharray: 185 2320;
        stroke-dashoffset: -420;
        animation: snakeGlide 9.5s linear infinite;
      }}
      .cell {{
        animation: cellBreath 4.2s ease-in-out infinite;
      }}
      @media (prefers-reduced-motion: reduce) {{
        .snake-line, .cell {{ animation: none !important; opacity: 1 !important; stroke-dashoffset: -520; }}
      }}
    </style>
  </defs>
"""
        + f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="12" '
        f'fill="{theme.bg}" stroke="{theme.border}" stroke-width="1.5"/>\n'
        + f'  <rect x="0.75" y="0.75" width="{w - 1.5}" height="3" rx="1.5" fill="url(#{uid}-accent)"/>\n'
        + f'  <text x="62" y="34" class="title"><tspan fill="{head_color}" class="mono">&gt;_</tspan> '
        f'Contribution Snake <tspan class="dim">@{safe_user} · Initial Preview</tspan></text>\n'
        + f'  <rect x="{w - 224}" y="18" width="162" height="20" rx="10" fill="{theme.card_alt}" '
        f'stroke="{head_color}" stroke-opacity="0.6" stroke-width="1"/>\n'
        + f'  <text x="{w - 143}" y="31" text-anchor="middle" class="badge" fill="{head_color}">PREVIEW PLACEHOLDER</text>\n'
        + "  <g>\n"
        + "".join(cells)
        + "  </g>\n"
        + f'  <path d="{snake_path}" fill="none" stroke="url(#{uid}-snake)" stroke-width="10.5" '
        f'stroke-linecap="round" stroke-linejoin="round" class="snake-line"/>\n'
        + f'  <text x="62" y="188" class="dim">'
        f'Preview only (not live commit data) · Auto-replaced by .github/workflows/snake.yml on first Actions run</text>\n'
        + f'  <g transform="translate({w - 146}, 178)">\n'
        + "".join(
            f'    <rect x="{i * 15}" y="0" width="10" height="10" rx="2" fill="{c}"/>\n'
            for i, c in enumerate(theme.snake_dots)
        )
        + "  </g>\n"
        + "</svg>\n"
    )


def render_all_profile_svgs(data: ProfileData) -> dict[str, str]:
    """Render all 10 profile card SVGs into a filename -> SVG content mapping."""
    outputs: dict[str, str] = {}
    for theme_name, theme in THEMES.items():
        outputs[f"stats-{theme_name}.svg"] = render_stats_svg(data, theme)
        outputs[f"langs-{theme_name}.svg"] = render_langs_svg(data, theme)
        outputs[f"streak-{theme_name}.svg"] = render_streak_svg(data, theme)
        outputs[f"activity-{theme_name}.svg"] = render_activity_svg(data, theme)
        outputs[f"quote-{theme_name}.svg"] = render_quote_svg(data, theme)
    return outputs


def write_svg_bundle(
    output_dir: Path,
    svgs: dict[str, str],
) -> list[Path]:
    """Write SVG documents safely to ``output_dir`` using UTF-8 encoding."""
    output_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for filename, content in sorted(svgs.items()):
        dest = output_dir / filename
        dest.write_text(content, encoding="utf-8")
        written.append(dest)
    return written


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate dark and light SVG stat cards for a GitHub profile README."
    )
    parser.add_argument(
        "--username",
        default=os.environ.get("GITHUB_USERNAME", DEFAULT_USERNAME),
        help="GitHub username (defaults to GITHUB_USERNAME env var or subish345).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory where SVG files are written (default: assets/generated).",
    )
    parser.add_argument(
        "--init-snake-preview",
        action="store_true",
        help="Also write initial preview placeholders for github-snake-{dark,light}.svg.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    username = validate_username(args.username)
    token = os.environ.get("GITHUB_TOKEN") or None

    data = load_profile_data(username, token)
    svgs = render_all_profile_svgs(data)
    if args.init_snake_preview:
        svgs["github-snake-dark.svg"] = render_snake_preview_svg(
            THEMES["dark"], username
        )
        svgs["github-snake-light.svg"] = render_snake_preview_svg(
            THEMES["light"], username
        )

    written = write_svg_bundle(args.output_dir, svgs)
    print(
        f"Generated {len(written)} SVG(s) in {args.output_dir} "
        f"[source={data.source}, langs={data.languages_basis}, repos={data.public_repos}]"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

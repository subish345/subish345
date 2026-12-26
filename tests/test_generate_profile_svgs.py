"""Unit tests for scripts/generate_profile_svgs.py (100% offline)."""

from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import generate_profile_svgs as gps  # noqa: E402

EXPECTED_TEN_SVGS = sorted(
    [
        "stats-dark.svg",
        "stats-light.svg",
        "langs-dark.svg",
        "langs-light.svg",
        "streak-dark.svg",
        "streak-light.svg",
        "activity-dark.svg",
        "activity-light.svg",
        "quote-dark.svg",
        "quote-light.svg",
    ]
)


def _sample_profile(source: str = "graphql") -> gps.ProfileData:
    today = date(2026, 12, 26)
    now = datetime(2026, 12, 26, 6, 30, 0, tzinfo=timezone.utc)
    days = [
        gps.ContributionDay(day=date(2026, 12, 20), count=2),
        gps.ContributionDay(day=date(2026, 12, 21), count=5),
        gps.ContributionDay(day=date(2026, 12, 22), count=1),
        gps.ContributionDay(day=date(2026, 12, 24), count=4),
        gps.ContributionDay(day=date(2026, 12, 25), count=3),
        gps.ContributionDay(day=date(2026, 12, 26), count=6),
    ]
    langs = gps.compute_language_stats(
        {
            "Python": 54000,
            "Rust": 28000,
            "TypeScript": 19000,
            "Kotlin": 12000,
            "Java": 6000,
            "Shell": 2000,
            "HTML": 1500,
        }
    )
    return gps.ProfileData(
        username="subish345",
        display_name="S.P. Subish",
        source=source,
        generated_at=now,
        account_created=date(2024, 7, 21),
        public_repos=15,
        original_repos=15,
        followers=4,
        following=10,
        total_stars=3,
        total_forks=1,
        total_commits=142 if source == "graphql" else None,
        total_prs=9 if source == "graphql" else None,
        total_issues=4 if source == "graphql" else None,
        contributed_to=6 if source == "graphql" else None,
        recent_public_events=13,
        recent_push_events=9,
        languages=langs,
        languages_basis="bytes" if source == "graphql" else "repos",
        contribution_days=days,
        streak=gps.compute_streaks(
            days, today=today, is_full_year=(source == "graphql")
        ),
        activity_days=gps.build_activity_series(days, today=today, num_days=30),
        status_note="Source: Public REST API · Enable Actions for 365d stats",
    )


class GenerateProfileSvgsTests(unittest.TestCase):
    def test_all_ten_svgs_are_well_formed_xml_without_external_refs(self) -> None:
        for mode in ("graphql", "rest", "offline"):
            data = (
                gps.build_offline_data(
                    "subish345",
                    datetime(2026, 12, 26, 6, 30, 0, tzinfo=timezone.utc),
                )
                if mode == "offline"
                else _sample_profile(source=mode)
            )
            svgs = gps.render_all_profile_svgs(data)
            self.assertEqual(sorted(svgs.keys()), EXPECTED_TEN_SVGS)
            for name, content in svgs.items():
                with self.subTest(mode=mode, file=name):
                    root = ET.fromstring(content)
                    self.assertTrue(root.tag.endswith("svg"))
                    self.assertIn("viewBox", root.attrib)
                    self.assertNotIn("http://", content.replace("http://www.w3.org/2000/svg", ""))
                    self.assertNotIn("https://", content)
                    self.assertIn("prefers-reduced-motion: reduce", content)
                    # Regression guard: CSS animations must never sit on elements with SVG transform
                    for elem in root.iter():
                        if elem.attrib.get("class") in ("anim-fade", "anim-pulse", "anim-bar"):
                            self.assertNotIn("transform", elem.attrib)

    def test_dark_and_light_palettes_applied(self) -> None:
        svgs = gps.render_all_profile_svgs(_sample_profile("rest"))
        for card in ("stats", "langs", "streak", "activity", "quote"):
            dark = svgs[f"{card}-dark.svg"]
            light = svgs[f"{card}-light.svg"]
            with self.subTest(card=card):
                self.assertIn("#0D1117", dark)
                self.assertIn("#22D3EE", dark)
                self.assertIn("#A855F7", dark)
                self.assertIn("#FFFFFF", light)
                self.assertIn("#0891B2", light)
                self.assertIn("#7C3AED", light)
        # Honest fallback note when REST-only (no full-year GraphQL token)
        self.assertIn("Enable Actions for 365d streak", svgs["streak-dark.svg"])
        self.assertIn("Enable Actions for 365d streak", svgs["streak-light.svg"])

    def test_xml_escaping_and_control_char_stripping(self) -> None:
        tricky = 'C<>&"\'\x00\x07\x1f  Script\nLang'
        escaped = gps.sanitize_xml_text(tricky)
        self.assertNotIn("<", escaped)
        self.assertNotIn(">", escaped)
        self.assertNotIn("\x00", escaped)
        self.assertNotIn("\x07", escaped)
        self.assertNotIn("\x1f", escaped)
        self.assertIn("&lt;", escaped)
        self.assertIn("&gt;", escaped)
        self.assertIn("&amp;", escaped)
        self.assertIn("&quot;", escaped)

        data = _sample_profile("rest")
        data.display_name = 'Bad <Name> & "Tag"'
        data.status_note = 'Note <script>&"x"</script>'
        data.languages = gps.compute_language_stats({'C<> & "Q"': 10, "Python": 20})
        svgs = gps.render_all_profile_svgs(data)
        for name, content in svgs.items():
            with self.subTest(file=name):
                ET.fromstring(content)
        self.assertIn("C&lt;&gt; &amp; &quot;Q&quot;", svgs["langs-dark.svg"])

    def test_empty_zero_repo_fallback(self) -> None:
        now = datetime(2026, 12, 26, 6, 30, 0, tzinfo=timezone.utc)
        empty = gps.ProfileData(
            username="subish345",
            display_name="subish345",
            source="rest",
            generated_at=now,
            public_repos=0,
            original_repos=0,
            languages=[],
            languages_basis="none",
            contribution_days=[],
            streak=gps.compute_streaks([], today=now.date(), is_full_year=False),
            activity_days=gps.build_activity_series([], today=now.date(), num_days=30),
            status_note="Source: Public REST API · Enable Actions for 365d stats",
        )
        svgs = gps.render_all_profile_svgs(empty)
        self.assertIn("No public language data available yet.", svgs["langs-dark.svg"])
        for name, content in svgs.items():
            with self.subTest(file=name):
                ET.fromstring(content)

    def test_language_percentage_sums_to_100(self) -> None:
        cases = [
            {},
            {"Python": 0, "Rust": -5},
            {"Python": 1},
            {"Python": 1, "Rust": 1, "TypeScript": 1},
            {"A": 17, "B": 13, "C": 7, "D": 3, "E": 2, "F": 1, "G": 1, "H": 1},
            {"Python": 59052, "Rust": 14127, "TypeScript": 1465, "Java": 2362},
        ]
        for raw in cases:
            with self.subTest(raw=raw):
                stats = gps.compute_language_stats(raw, max_items=6)
                if not any(v > 0 for v in raw.values()):
                    self.assertEqual(stats, [])
                else:
                    total_pct = round(sum(item.percentage for item in stats), 1)
                    self.assertEqual(total_pct, 100.0)
                    self.assertLessEqual(len(stats), 6)
        # Verify rollover into "Other"
        rolled = gps.compute_language_stats(
            {f"Lang{i}": 10 - i for i in range(8)}, max_items=6
        )
        self.assertEqual(rolled[-1].name, "Other")

    def test_streak_helper_calculations(self) -> None:
        today = date(2026, 12, 26)
        # Empty input
        empty = gps.compute_streaks([], today=today, is_full_year=True)
        self.assertEqual(empty.current_streak, 0)
        self.assertEqual(empty.longest_streak, 0)
        self.assertEqual(empty.active_days, 0)

        # Active ending today, with a longer historical streak and a future date ignored
        days = [
            gps.ContributionDay(date(2026, 11, 1), 1),
            gps.ContributionDay(date(2026, 11, 2), 2),
            gps.ContributionDay(date(2026, 11, 3), 3),
            gps.ContributionDay(date(2026, 11, 4), 1),
            gps.ContributionDay(date(2026, 12, 24), 2),
            gps.ContributionDay(date(2026, 12, 25), 1),
            gps.ContributionDay(date(2026, 12, 26), 4),
            gps.ContributionDay(date(2026, 12, 27), 9),  # future: ignored
        ]
        res = gps.compute_streaks(days, today=today, is_full_year=True)
        self.assertEqual(res.current_streak, 3)
        self.assertEqual(res.longest_streak, 4)
        self.assertEqual(res.longest_start, date(2026, 11, 1))
        self.assertEqual(res.longest_end, date(2026, 11, 4))
        self.assertEqual(res.total_contributions, 14)

        # Grace window: active yesterday, 0 today
        grace_days = [
            gps.ContributionDay(date(2026, 12, 23), 1),
            gps.ContributionDay(date(2026, 12, 24), 1),
            gps.ContributionDay(date(2026, 12, 25), 2),
        ]
        grace = gps.compute_streaks(grace_days, today=today, is_full_year=False)
        self.assertEqual(grace.current_streak, 3)
        self.assertEqual(grace.current_end, date(2026, 12, 25))

        # Broken streak: last active 2 days ago
        broken_days = [gps.ContributionDay(date(2026, 12, 24), 5)]
        broken = gps.compute_streaks(broken_days, today=today, is_full_year=False)
        self.assertEqual(broken.current_streak, 0)
        self.assertEqual(broken.longest_streak, 1)

        # Leap year boundary continuity (2024-02-28 -> 2024-02-29 -> 2024-03-01)
        leap = gps.compute_streaks(
            [
                gps.ContributionDay(date(2024, 2, 28), 1),
                gps.ContributionDay(date(2024, 2, 29), 1),
                gps.ContributionDay(date(2024, 3, 1), 1),
            ],
            today=date(2024, 3, 1),
            is_full_year=True,
        )
        self.assertEqual(leap.current_streak, 3)
        self.assertEqual(leap.longest_streak, 3)

    def test_quote_determinism(self) -> None:
        d1 = date(2026, 12, 26)
        q1 = gps.select_daily_quote(d1, seed="subish345")
        q2 = gps.select_daily_quote(d1, seed="subish345")
        self.assertEqual(q1, q2)
        self.assertTrue(q1[0])
        self.assertTrue(q1[1])
        # Consecutive days cover multiple distinct quotes
        seen = {
            gps.select_daily_quote(date(2026, 12, day), seed="subish345")
            for day in range(1, 13)
        }
        self.assertEqual(len(seen), len(gps.QUOTES))

    def test_snake_preview_svgs_well_formed_and_labeled(self) -> None:
        for theme_name, theme in gps.THEMES.items():
            svg = gps.render_snake_preview_svg(theme, "subish345")
            root = ET.fromstring(svg)
            self.assertTrue(root.tag.endswith("svg"))
            self.assertIn("PREVIEW", svg)
            self.assertIn("snake.yml", svg)
            self.assertIn(theme.bg, svg)

    def test_main_does_not_overwrite_snake_svgs_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            sentinel = out / "github-snake-dark.svg"
            sentinel.write_text("<svg>keep-me</svg>", encoding="utf-8")
            with mock.patch.object(
                gps, "load_profile_data", return_value=_sample_profile("rest")
            ):
                rc = gps.main(["--username", "subish345", "--output-dir", str(out)])
            self.assertEqual(rc, 0)
            self.assertEqual(sentinel.read_text(encoding="utf-8"), "<svg>keep-me</svg>")
            generated = sorted(p.name for p in out.glob("*.svg"))
            self.assertEqual(
                generated, sorted(EXPECTED_TEN_SVGS + ["github-snake-dark.svg"])
            )

    def test_validate_username_rejects_bad_input(self) -> None:
        self.assertEqual(gps.validate_username("subish345"), "subish345")
        for bad in ("", "subish.sp", "../etc", "a b", "-leading"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    gps.validate_username(bad)


if __name__ == "__main__":
    unittest.main()

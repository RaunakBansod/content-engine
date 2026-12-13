from typing import List
from content_engine.models import WeeklyPageMetrics


class GA4GSCTracker:
    '''Fetches weekly GA4 (bounce rate, time on page) and GSC (impressions, clicks, CTR, position).'''

    def fetch_last_4_weeks(self, url: str, asset_type: str = "blog", demo_mode: bool = True) -> List[WeeklyPageMetrics]:
        if demo_mode:
            return [
                WeeklyPageMetrics(
                    week_label="Week 1",
                    url=url,
                    asset_type=asset_type,
                    impressions=1450,
                    clicks=41,
                    ctr=2.83,
                    avg_position=11.4,
                    bounce_rate=64.2,
                    avg_time_on_page_sec=92.0,
                ),
                WeeklyPageMetrics(
                    week_label="Week 2",
                    url=url,
                    asset_type=asset_type,
                    impressions=1890,
                    clicks=53,
                    ctr=2.80,
                    avg_position=9.8,
                    bounce_rate=61.5,
                    avg_time_on_page_sec=104.0,
                ),
                WeeklyPageMetrics(
                    week_label="Week 3",
                    url=url,
                    asset_type=asset_type,
                    impressions=2310,
                    clicks=58,
                    ctr=2.51,
                    avg_position=8.9,
                    bounce_rate=66.8,
                    avg_time_on_page_sec=86.0,
                ),
                WeeklyPageMetrics(
                    week_label="Week 4",
                    url=url,
                    asset_type=asset_type,
                    impressions=2640,
                    clicks=62,
                    ctr=2.35,
                    avg_position=8.2,
                    bounce_rate=68.1,
                    avg_time_on_page_sec=79.0,
                ),
            ]

        raise NotImplementedError(
            "Wire Google Analytics Data API (GA4) and Google Search Console API credentials."
        )

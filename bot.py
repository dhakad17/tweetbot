"""
Twitter/X Automation Bot
Posts: Tech News | DSA Problems | Algorithm Explanations
Schedule: 8AM | 1PM | 8PM IST (GitHub Actions cron)
"""

import os
import sys
import random
import logging
import requests
import tweepy
from datetime import datetime, timezone, timedelta

# ─── Logging ────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger(__name__)

# ─── IST Timezone ────────────────────────────────────────────────────────────
IST = timezone(timedelta(hours=5, minutes=30))
REQUEST_HEADERS = {"User-Agent": "tweetbot/1.0"}


def require_env(name):
    value = os.getenv(name)
    if not value:
        log.error("Missing required environment variable: %s", name)
        sys.exit(1)
    return value

# ─── Twitter Client ──────────────────────────────────────────────────────────
def get_twitter_client():
    return tweepy.Client(
        consumer_key=require_env("TWITTER_API_KEY"),
        consumer_secret=require_env("TWITTER_API_SECRET"),
        access_token=require_env("TWITTER_ACCESS_TOKEN"),
        access_token_secret=require_env("TWITTER_ACCESS_SECRET"),
    )


# ─── Content: Tech News (Hacker News API) ───────────────────────────────────
def get_tech_news():
    """Fetch top tech story from Hacker News."""
    try:
        response = requests.get(
            "https://hacker-news.firebaseio.com/v0/topstories.json",
            headers=REQUEST_HEADERS,
            timeout=10,
        )
        response.raise_for_status()
        top_ids = response.json()

        # Try first 20 stories, pick one that has a URL and fits in 280 chars
        for story_id in top_ids[:20]:
            story_response = requests.get(
                f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json",
                headers=REQUEST_HEADERS,
                timeout=10,
            )
            story_response.raise_for_status()
            story = story_response.json()
            if story.get("url") and story.get("title"):
                url = story["url"]
                tags = "#TechNews #Dev #HackerNews"
                # Calculate max title length dynamically
                base = f"🔥 Tech News\n\n\n\n{url}\n\n{tags}"
                max_title = 280 - len(base) - 2  # -2 for safety
                title = story["title"][:max_title]

                tweet = (
                    f"🔥 Tech News\n\n"
                    f"{title}\n\n"
                    f"{url}\n\n"
                    f"{tags}"
                )
                if len(tweet) <= 280:
                    return tweet

        log.warning("No suitable HN story found.")
        return None

    except Exception as e:
        log.error(f"Tech news fetch failed: {e}")
        return None


# ─── Content: DSA Problem (LeetCode GraphQL) ────────────────────────────────
def get_daily_dsa():
    """Fetch LeetCode daily challenge."""
    query = """
    {
      activeDailyCodingChallengeQuestion {
        date
        link
        question {
          title
          difficulty
          topicTags { name }
          acRate
        }
      }
    }
    """
    try:
        resp = requests.post(
            "https://leetcode.com/graphql",
            json={"query": query},
            headers={
                "Content-Type": "application/json",
                "Referer": "https://leetcode.com",
                "User-Agent": REQUEST_HEADERS["User-Agent"],
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()["data"]["activeDailyCodingChallengeQuestion"]
        if not data:
            raise ValueError("LeetCode daily challenge data missing")
        q = data["question"]
        link = f"https://leetcode.com{data['link']}"
        tags = " · ".join(t["name"] for t in q["topicTags"][:3])
        ac_rate = round(float(q.get("acRate", 0)), 1)

        diff_emoji = {"Easy": "🟢", "Medium": "🟡", "Hard": "🔴"}.get(q["difficulty"], "⚪")

        tweet = (
            f"💡 DSA Problem of the Day\n\n"
            f"{q['title']}\n"
            f"{diff_emoji} {q['difficulty']} · ✅ {ac_rate}% acceptance\n\n"
            f"Topics: {tags}\n\n"
            f"Solve it 👇\n{link}\n\n"
            f"#DSA #LeetCode #CodingChallenge #Programming #India"
        )
        return tweet if len(tweet) <= 280 else tweet[:277] + "..."

    except Exception as e:
        log.error(f"DSA fetch failed: {e}")
        return None


# ─── Content: Algorithm Tip / Approach ──────────────────────────────────────
ALGO_TIPS = [
    {
        "title": "Two Pointer Technique",
        "body": (
            "Use on sorted arrays to find pairs.\n\n"
            "left=0, right=n-1\n"
            "→ sum too big? move right left\n"
            "→ sum too small? move left right\n\n"
            "O(n²) brute force → O(n)\n\n"
            "Classic: Two Sum II, Container With Most Water"
        ),
        "tags": "#TwoPointers #DSA #Algorithms #CodingTips",
    },
    {
        "title": "Sliding Window",
        "body": (
            "Best for contiguous subarrays/substrings.\n\n"
            "• Expand right pointer\n"
            "• Shrink left when condition breaks\n"
            "• Track max/min window size\n\n"
            "Classic: Longest substring without repeating chars"
        ),
        "tags": "#SlidingWindow #DSA #Algorithms #CodingTips",
    },
    {
        "title": "Binary Search the Answer",
        "body": (
            "Works on any monotonic function.\n\n"
            "Ask: 'Can I search the ANSWER space?'\n"
            "• lo/hi = min/max possible answer\n"
            "• Check feasibility at mid\n\n"
            "Classic: Koko Eating Bananas, Capacity to Ship"
        ),
        "tags": "#BinarySearch #DSA #Algorithms #CodingTips",
    },
    {
        "title": "BFS vs DFS",
        "body": (
            "BFS — shortest path, level-order, nearest node\n\n"
            "DFS — all paths, cycle detection, topological sort\n\n"
            "Rule of thumb:\n"
            "→ Want shortest? BFS\n"
            "→ Want all options? DFS"
        ),
        "tags": "#BFS #DFS #GraphAlgorithms #DSA #CodingTips",
    },
    {
        "title": "Spot a DP Problem Fast",
        "body": (
            "DP checklist:\n"
            "1. Overlapping subproblems?\n"
            "2. Optimal substructure?\n"
            "3. Clear state definition?\n\n"
            "Start → recursion + memo → then tabulation\n\n"
            "Classic: Knapsack, LCS, Coin Change"
        ),
        "tags": "#DynamicProgramming #DP #DSA #CodingTips",
    },
    {
        "title": "HashMap = O(n) Shortcut",
        "body": (
            "Reach for a HashMap when you need:\n"
            "• Frequency count\n"
            "• Complement/pair lookup\n"
            "• Seen before? (HashSet)\n\n"
            "Turns O(n²) nested loops → O(n)\n\n"
            "Classic: Two Sum, Group Anagrams"
        ),
        "tags": "#HashMap #DSA #Algorithms #CodingTips",
    },
    {
        "title": "When to Use a Stack",
        "body": (
            "Stack patterns to recognise:\n"
            "• Next greater/smaller element\n"
            "• Valid brackets/parentheses\n"
            "• Monotonic sequence\n\n"
            "Monotonic stack = O(n) for span problems\n\n"
            "Classic: Daily Temperatures, Min Stack"
        ),
        "tags": "#Stack #DSA #Algorithms #CodingTips",
    },
    {
        "title": "Recursion in 3 Steps",
        "body": (
            "1. Base case — when to stop\n"
            "2. Recursive case — smaller subproblem\n"
            "3. Trust it works on n-1\n\n"
            "Draw the tree first.\n"
            "See repeated calls? Add memoisation.\n\n"
            "Classic: Subsets, Permutations, Fibonacci"
        ),
        "tags": "#Recursion #DSA #CodingTips #Backtracking",
    },
    {
        "title": "Big-O Cheat Sheet",
        "body": (
            "O(1)      → HashMap get/put\n"
            "O(log n)  → Binary search\n"
            "O(n)      → Single loop\n"
            "O(n log n)→ Sorting\n"
            "O(n²)     → Nested loops\n"
            "O(2ⁿ)     → Subsets\n"
            "O(n!)     → Permutations"
        ),
        "tags": "#BigO #TimeComplexity #DSA #CodingTips",
    },
    {
        "title": "Prefix Sum Trick",
        "body": (
            "Precompute once, query in O(1).\n\n"
            "prefix[i] = prefix[i-1] + arr[i]\n"
            "rangeSum(l,r) = prefix[r] - prefix[l-1]\n\n"
            "Pair with HashMap:\n"
            "→ Subarray sum = K in O(n)\n\n"
            "Classic: Subarray Sum Equals K"
        ),
        "tags": "#PrefixSum #DSA #Algorithms #CodingTips",
    },
]


def get_algo_tip():
    """Return a random algorithm tip tweet."""
    tip = random.choice(ALGO_TIPS)
    tweet = f"🧠 Algo Approach: {tip['title']}\n\n{tip['body']}\n\n{tip['tags']}"
    return tweet if len(tweet) <= 280 else tweet[:277] + "..."


# ─── Post Tweet ──────────────────────────────────────────────────────────────
def post_tweet(client, text):
    if not text:
        log.error("No content to tweet.")
        sys.exit(1)
    log.info(f"Posting tweet ({len(text)} chars):\n{text}\n")
    response = client.create_tweet(text=text)
    log.info(f"✅ Tweet posted! ID: {response.data['id']}")


# ─── Main ────────────────────────────────────────────────────────────────────
def main():
    now_ist = datetime.now(IST)
    hour = now_ist.hour
    log.info(f"Current IST time: {now_ist.strftime('%Y-%m-%d %H:%M')} → hour={hour}")

    # Determine content type from CLI arg or time
    if len(sys.argv) > 1:
        mode = sys.argv[1]  # 'news' | 'dsa' | 'algo'
    elif hour < 10:
        mode = "news"
    elif 10 <= hour < 15:
        mode = "dsa"
    else:
        mode = "algo"

    log.info(f"Mode: {mode}")

    client = get_twitter_client()

    if mode == "news":
        content = get_tech_news()
    elif mode == "dsa":
        content = get_daily_dsa()
    elif mode == "algo":
        content = get_algo_tip()
    else:
        log.error(f"Unknown mode: {mode}")
        sys.exit(1)

    post_tweet(client, content)


if __name__ == "__main__":
    main()

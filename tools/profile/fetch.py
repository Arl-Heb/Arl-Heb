"""Fetch public GitHub numbers for the profile README.

Writes two files into tools/profile/data:
  stats.json     totals, streaks, languages, lines of code
  calendar.json  one entry per day for the last year

Only uses the standard library, so there is nothing to install.
The lines of code are counted by lines.py.
"""

import datetime
import json
import os
import pathlib
import sys
import urllib.request

import lines

HERE = pathlib.Path(__file__).parent
DATA = HERE / "data"
API = "https://api.github.com/graphql"

WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def ask(query, variables):
    """Send one GraphQL query and return the data part of the answer."""
    token = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("No token found. Set GITHUB_TOKEN (or PROFILE_TOKEN).")

    body = json.dumps({"query": query, "variables": variables}).encode()
    request = urllib.request.Request(API, data=body, headers={
        "Authorization": "bearer " + token,
        "Content-Type": "application/json",
        "User-Agent": "profile-readme",
    })
    with urllib.request.urlopen(request, timeout=30) as response:
        answer = json.load(response)

    if answer.get("errors"):
        sys.exit("GitHub API error: " + json.dumps(answer["errors"]))
    return answer["data"]


USER_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    pullRequests { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        name
        stargazerCount
        forkCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
    contributionsCollection {
      contributionYears
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

YEAR_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def flatten(calendar):
    """Turn GitHub's weeks into one flat list of days."""
    days = []
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            days.append({"date": day["date"], "count": day["contributionCount"]})
    return days


def streaks(counts_by_date, today):
    """Work out the longest streak ever and the streak running right now."""
    if not counts_by_date:
        return 0, 0

    first = min(counts_by_date)
    longest = 0
    run = 0
    day = datetime.date.fromisoformat(first)
    while day <= today:
        if counts_by_date.get(day.isoformat(), 0) > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
        day += datetime.timedelta(days=1)

    # today may not have anything yet, so the current streak can end yesterday
    current = 0
    day = today
    if counts_by_date.get(day.isoformat(), 0) == 0:
        day -= datetime.timedelta(days=1)
    while counts_by_date.get(day.isoformat(), 0) > 0:
        current += 1
        day -= datetime.timedelta(days=1)

    return longest, current


def main():
    profile = json.loads((HERE / "profile.json").read_text(encoding="utf-8"))
    login = profile["login"]
    today = datetime.datetime.now(datetime.timezone.utc).date()

    user = ask(USER_QUERY, {"login": login})["user"]
    collection = user["contributionsCollection"]
    last_year = flatten(collection["contributionCalendar"])
    last_year = [d for d in last_year if d["date"] <= today.isoformat()]

    # every year separately, for the all time total and the streaks
    all_days = {}
    total_all = 0
    for year in collection["contributionYears"]:
        data = ask(YEAR_QUERY, {
            "login": login,
            "from": "%d-01-01T00:00:00Z" % year,
            "to": "%d-12-31T23:59:59Z" % year,
        })
        calendar = data["user"]["contributionsCollection"]["contributionCalendar"]
        total_all += calendar["totalContributions"]
        for day in flatten(calendar):
            all_days[day["date"]] = day["count"]

    longest, current = streaks(all_days, today)

    # languages by bytes of code across her own public repos
    languages = {}
    stars = 0
    forks = 0
    for repo in user["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        forks += repo["forkCount"]
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            languages[name] = languages.get(name, 0) + edge["size"]

    # which weekday gets the most work, and the single busiest day
    by_weekday = [0] * 7
    for day in last_year:
        by_weekday[datetime.date.fromisoformat(day["date"]).weekday()] += day["count"]
    busiest = max(last_year, key=lambda d: d["count"]) if last_year else None

    # lines of code across the same public repos. if a repo can't be downloaded
    # today its last count is kept, so the total doesn't dip for a day
    names = [repo["name"] for repo in user["repositories"]["nodes"]]
    try:
        before = json.loads((DATA / "stats.json").read_text(encoding="utf-8")).get("lines_by_repo", {})
    except (OSError, ValueError):
        before = {}
    counted = lines.count_repos(login, names, profile.get("lines_skip", []))
    lines_by_repo = {name: counted.get(name, before.get(name, 0)) for name in names}

    stats = {
        "login": login,
        "created_at": user["createdAt"],
        "followers": user["followers"]["totalCount"],
        "pull_requests": user["pullRequests"]["totalCount"],
        "repos": user["repositories"]["totalCount"],
        "public_repos": [repo["name"] for repo in user["repositories"]["nodes"]],
        "stars": stars,
        "forks": forks,
        "languages": dict(sorted(languages.items(), key=lambda item: -item[1])),
        "lines_of_code": sum(lines_by_repo.values()),
        "lines_by_repo": dict(sorted(lines_by_repo.items(), key=lambda item: -item[1])),
        "contributions_year": sum(d["count"] for d in last_year),
        "contributions_all": total_all,
        "active_days": sum(1 for d in last_year if d["count"] > 0),
        "streak_longest": longest,
        "streak_current": current,
        "busiest_weekday": WEEKDAYS[by_weekday.index(max(by_weekday))] if any(by_weekday) else "",
        "busiest_day": busiest,
    }

    DATA.mkdir(exist_ok=True)
    (DATA / "stats.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    (DATA / "calendar.json").write_text(json.dumps(last_year) + "\n", encoding="utf-8")
    print("Fetched", stats["contributions_year"], "contributions in the last year for", login)
    print("Counted {:,} lines of code in {} public repos".format(stats["lines_of_code"], len(names)))
    for name, count in stats["lines_by_repo"].items():
        print("  {:>8,}  {}".format(count, name))


if __name__ == "__main__":
    main()

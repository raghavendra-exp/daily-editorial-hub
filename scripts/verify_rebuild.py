import sys
import os
import json
from collections import Counter
from datetime import datetime, timezone, timedelta

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ca_path = os.path.join(project_root, 'data', 'current_affairs.json')
ed_path = os.path.join(project_root, 'data', 'editorials.json')

now_utc = datetime.now(timezone.utc)
today_str = now_utc.strftime('%Y-%m-%d')
one_year_ago_str = (now_utc - timedelta(days=366)).strftime('%Y-%m-%d')

with open(ca_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

items = data.get('items', [])
print(f"Total items in current_affairs.json: {len(items)}")
print(f"Last updated: {data.get('last_updated')}")

dates = [it['date'] for it in items]
min_date = min(dates)
max_date = max(dates)
print(f"Earliest date: {min_date}")
print(f"Latest date:   {max_date}")

year_counts = Counter([d[:4] for d in dates])
print("\n--- Year Distribution ---")
for y, c in sorted(year_counts.items()):
    print(f"  Year {y}: {c} items")

month_counts = Counter([d[:7] for d in dates])
print("\n--- Monthly Distribution ---")
for m, c in sorted(month_counts.items()):
    print(f"  {m}: {c} items")

future_items = [it for it in items if it['date'] > today_str]
old_2024_items = [it for it in items if it['date'].startswith('2024')]
pre_1year_items = [it for it in items if it['date'] < one_year_ago_str]
trailing_hyphen_ids = [it for it in items if not it.get('id') or it['id'].endswith('-')]
dup_ids = len(items) - len(set(it['id'] for it in items))
urls = [it.get('url', '').strip().rstrip('/') for it in items if it.get('url') and not it.get('is_vault')]
dup_urls = len(urls) - len(set(urls))
vault_items = [it for it in items if it.get('is_vault') or it.get('id', '').startswith('ca-vault-')]

print("\n--- Strict Current Affairs Verification ---")
print(f"Items with future dates (> {today_str}): {len(future_items)}")
print(f"Items with 2024 dates:                     {len(old_2024_items)}")
print(f"Items older than 1 year (< {one_year_ago_str}): {len(pre_1year_items)}")
print(f"Empty/trailing-hyphen IDs:                 {len(trailing_hyphen_ids)}")
print(f"Duplicate IDs:                             {dup_ids}")
print(f"Duplicate URLs:                            {dup_urls}")
print(f"Vault items count:                         {len(vault_items)}")

assert len(future_items) == 0, f"FAIL: Found {len(future_items)} future items!"
assert len(old_2024_items) == 0, f"FAIL: Found {len(old_2024_items)} 2024 items!"
assert len(pre_1year_items) == 0, f"FAIL: Found {len(pre_1year_items)} items older than 1 year!"
assert len(trailing_hyphen_ids) == 0, f"FAIL: Found {len(trailing_hyphen_ids)} malformed IDs!"
assert dup_ids == 0, f"FAIL: Found {dup_ids} duplicate IDs!"
assert dup_urls == 0, f"FAIL: Found {dup_urls} duplicate URLs!"
assert len(vault_items) == 74, f"FAIL: Expected 74 vault items, found {len(vault_items)}"

with open(ed_path, 'r', encoding='utf-8') as f:
    ed_data = json.load(f)

articles = ed_data.get('articles', [])
ed_dates = [a['date'] for a in articles]
ed_future = [a for a in articles if a['date'] > today_str]
ed_dup_ids = len(articles) - len(set(a['id'] for a in articles))

print("\n--- Strict Editorials Verification ---")
print(f"Total articles in editorials.json: {len(articles)}")
print(f"Last updated: {ed_data.get('last_updated')}")
print(f"Earliest date: {min(ed_dates)}, Latest date: {max(ed_dates)}")
print(f"Future dates (> {today_str}): {len(ed_future)}, Duplicate IDs: {ed_dup_ids}")

assert len(articles) > 0, "FAIL: No editorial articles found!"
assert len(ed_future) == 0, f"FAIL: Found {len(ed_future)} future editorial articles!"
assert ed_dup_ids == 0, f"FAIL: Found {ed_dup_ids} duplicate editorial IDs!"

print("\n>>> ALL VERIFICATION CHECKS PASSED PERFECTLY! <<<")

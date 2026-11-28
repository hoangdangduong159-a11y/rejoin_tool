"""
Remote Cookie Pool & Account Status Sync Module for Rejoin Tool v4.0.
Extracted and enhanced from QH-Rejoin remote manager patterns.
Supports importing cookies from remote pools and reporting account lifecycle events.
"""

import json
import os
import sys
import time
import requests

from rjcore import console

DEFAULT_USER_AGENT = "RejoinTool/4.0 (Android; Termux; aarch64)"

def fetch_cookie_pool(api_url, token=None, timeout=10):
    """
    Fetch active cookies from a remote manager cookie pool.
    Matches QH-Rejoin endpoint: /api/tool/cookie-pool
    """
    url = api_url.rstrip("/")
    if not url.endswith("/cookie-pool"):
        url += "/api/tool/cookie-pool" if "/api" not in url else "/cookie-pool"

    headers = {"User-Agent": DEFAULT_USER_AGENT}
    if token:
        headers["Authorization"] = f"Bearer {token}"
        headers["X-Tool-Key"] = token

    try:
        resp = requests.get(url, headers=headers, timeout=timeout)
        if resp.status_code == 200:
            data = resp.json()
            cookies = []
            if isinstance(data, list):
                cookies = data
            elif isinstance(data, dict):
                cookies = data.get("cookies") or data.get("pool") or data.get("data") or []
            return True, cookies
        return False, f"Server returned HTTP {resp.status_code}: {resp.text[:200]}"
    except Exception as e:
        return False, str(e)


def report_account_status(api_url, username, event_type, details=None, token=None, timeout=8):
    """
    Report account changes and milestones to remote manager.
    Matches QH-Rejoin endpoint: /api/tool/account-changes/report
    """
    url = api_url.rstrip("/")
    if not url.endswith("/account-changes/report"):
        url += "/api/tool/account-changes/report" if "/api" not in url else "/account-changes/report"

    headers = {"User-Agent": DEFAULT_USER_AGENT, "Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
        headers["X-Tool-Key"] = token

    payload = {
        "username": username,
        "event": event_type,
        "details": details or {},
        "timestamp": time.time(),
        "client": "rejoin_tool_v4"
    }

    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=timeout)
        return resp.status_code in (200, 201), resp.text[:200]
    except Exception as e:
        return False, str(e)


def sync_cookies_into_store(store, api_url, token=None):
    """Fetch remote cookies and enqueue them into local RejoinTool store."""
    console.print(f"[*] Đang đồng bộ cookie từ máy chủ: [cyan]{api_url}[/cyan]...")
    ok, result = fetch_cookie_pool(api_url, token)
    if not ok:
        console.print(f"[bold red]❌ Lỗi tải cookie pool:[/bold red] {result}")
        return 0

    added = 0
    for item in result:
        cookie_str = ""
        user = "?"
        if isinstance(item, str):
            cookie_str = item
        elif isinstance(item, dict):
            cookie_str = item.get("cookie") or item.get("cookie_value") or ""
            user = item.get("username") or "?"

        if cookie_str.startswith("_|WARNING:"):
            if store.enqueue(user, cookie_str):
                added += 1

    console.print(f"[bold green]✔[/bold green] Đã nạp thành công [bold]{added}[/bold] cookie mới vào hàng đợi.")
    return added

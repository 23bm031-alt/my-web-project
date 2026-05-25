#!/usr/bin/env python3
"""
replay_payload.py

Usage:
 1) Save the browser POST body (JSON) to a file, e.g. payload.json
 2) Run: python replay_payload.py payload.json --host http://127.0.0.1:6004
    or: python replay_payload.py payload.json --host http://127.0.0.1:5177 (Vite proxy)

This tool posts the exact JSON to the configured host (path /predict) and prints the response.
"""
import sys
import json
import argparse
import requests


def main():
    p = argparse.ArgumentParser()
    p.add_argument('file', help='JSON file containing the request body (object)')
    p.add_argument('--host', default='http://127.0.0.1:6004', help='Host to post to (default http://127.0.0.1:6004)')
    p.add_argument('--path', default='/predict', help='Path on the host to post to (default /predict)')
    args = p.parse_args()

    try:
        with open(args.file, 'r', encoding='utf-8') as f:
            body = json.load(f)
    except Exception as e:
        print('Failed to load JSON file:', e)
        sys.exit(2)

    url = args.host.rstrip('/') + args.path
    print('Posting to', url)
    try:
        resp = requests.post(url, json=body, timeout=20)
    except Exception as e:
        print('Request failed:', e)
        sys.exit(3)

    print('Status:', resp.status_code)
    try:
        print(json.dumps(resp.json(), indent=2))
    except Exception:
        print(resp.text)


if __name__ == '__main__':
    main()

#!/bin/bash
# Air-Gap Protocol Enforcement
# Per Constitution Article I: No network imports allowed in vip_engine/

FORBIDDEN_IMPORTS="import requests|import urllib|import httpx|import aiohttp|import socket|from requests|from urllib|from httpx|from aiohttp|from socket"

if grep -rn -E "$FORBIDDEN_IMPORTS" vip_engine/; then
    echo ""
    echo "❌ FORBIDDEN: Network imports detected in vip_engine/"
    echo "Constitution Article I prohibits network libraries."
    exit 1
fi

echo "✓ Air-gap check passed: No forbidden network imports"
exit 0

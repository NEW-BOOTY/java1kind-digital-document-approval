#!/usr/bin/env bash
# Copyright © Devin B. Royal. All Rights Reserved.
# Digital Document Approval Platform — Uninstall Script
set -euo pipefail
PRODUCT_ID="J1K-MS-DDA-003"
DATA_DIR="${HOME}/.java1kind/${PRODUCT_ID}"
./stop.sh 2>/dev/null || true
rm -rf "$DATA_DIR"
echo "Digital Document Approval Platform uninstalled."
# Copyright © Devin B. Royal. All Rights Reserved.

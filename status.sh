#!/usr/bin/env bash
# Copyright © Devin B. Royal. All Rights Reserved.
# Digital Document Approval Platform — Status Script
PRODUCT_ID="J1K-MS-DDA-003"
DATA_DIR="${HOME}/.java1kind/${PRODUCT_ID}"
if [ -f "$DATA_DIR/app.pid" ] && kill -0 "$(cat "$DATA_DIR/app.pid")" 2>/dev/null; then
    echo "Digital Document Approval Platform is RUNNING (PID: $(cat $DATA_DIR/app.pid))"
else
    echo "Digital Document Approval Platform is STOPPED"
fi
# Copyright © Devin B. Royal. All Rights Reserved.

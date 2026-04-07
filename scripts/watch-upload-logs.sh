#!/bin/bash
# Real-time Firebase Function Log Viewer for Upload Issues
# Usage: ./watch-upload-logs.sh

echo "=========================================="
echo "📊 WATCHING UPLOAD LOGS IN REAL-TIME"
echo "=========================================="
echo ""
echo "Instructions:"
echo "1. Keep this terminal open"
echo "2. Upload your document in the app"
echo "3. Watch for errors below marked with ⚠️ or ❌"
echo ""
echo "Press Ctrl+C to stop"
echo ""
echo "=========================================="
echo ""

# Watch Firebase logs and filter for upload-related messages
# Color coding: Green for success, Yellow for warnings, Red for errors
firebase functions:log --only upload_document 2>&1 | while read line; do
    # Highlight errors in red
    if echo "$line" | grep -qi "error\|failed\|exception\|❌"; then
        echo -e "\033[0;31m$line\033[0m"  # Red
    # Highlight warnings in yellow
    elif echo "$line" | grep -qi "warning\|⚠️"; then
        echo -e "\033[0;33m$line\033[0m"  # Yellow
    # Highlight success in green
    elif echo "$line" | grep -qi "success\|✅\|completed"; then
        echo -e "\033[0;32m$line\033[0m"  # Green
    # Highlight image analysis messages in cyan
    elif echo "$line" | grep -qi "image\|description"; then
        echo -e "\033[0;36m$line\033[0m"  # Cyan
    # Highlight RAG processing in magenta
    elif echo "$line" | grep -qi "rag\|processing\|chunk"; then
        echo -e "\033[0;35m$line\033[0m"  # Magenta
    # Everything else in default color
    else
        echo "$line"
    fi
done

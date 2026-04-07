#!/bin/bash

# Test Summary Script for Team 89 Chatbot Project
# Runs backend and frontend tests and provides a comprehensive summary

echo "🧪 Running comprehensive test suite..."

# Initialize variables
BACKEND_PASSED=0
BACKEND_FAILED=0
BACKEND_WARNING=""
BACKEND_TIME=""
BACKEND_EXIT_CODE=0

FRONTEND_PASSED=0
FRONTEND_FAILED=0
FRONTEND_TIME=""
FRONTEND_EXIT_CODE=0

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color
BOLD='\033[1m'

echo ""
echo "🐍 Running backend tests..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Ensure backend test dependencies
backend/venv/bin/pip install -q requests pytest 2>/dev/null || echo "Backend dependencies already installed"

# Run backend tests and capture output
cd backend
BACKEND_OUTPUT=$(PYTHONPATH="$PWD" ./venv/bin/python3.12 -m pytest 2>&1)
BACKEND_EXIT_CODE=$?
cd ..

# Parse backend results
echo "$BACKEND_OUTPUT"

if echo "$BACKEND_OUTPUT" | grep -q "passed"; then
    BACKEND_PASSED=$(echo "$BACKEND_OUTPUT" | grep -o '[0-9]\+ passed' | head -1 | grep -o '[0-9]\+')
fi

if echo "$BACKEND_OUTPUT" | grep -q "failed"; then
    BACKEND_FAILED=$(echo "$BACKEND_OUTPUT" | grep -o '[0-9]\+ failed' | head -1 | grep -o '[0-9]\+')
fi

if echo "$BACKEND_OUTPUT" | grep -q "warning"; then
    BACKEND_WARNING=" (with warnings)"
fi

if echo "$BACKEND_OUTPUT" | grep -q "in [0-9]"; then
    BACKEND_TIME=$(echo "$BACKEND_OUTPUT" | grep -o 'in [0-9.]\+s' | head -1 | grep -o '[0-9.]\+s')
fi

echo ""
echo "⚛️  Running frontend tests..."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Run frontend tests and capture output
cd frontend/chatbot-app
FRONTEND_OUTPUT=$(npm test 2>&1)
FRONTEND_EXIT_CODE=$?
cd ../..

# Parse frontend results
echo "$FRONTEND_OUTPUT"

if echo "$FRONTEND_OUTPUT" | grep -q "Tests:.*passed"; then
    FRONTEND_PASSED=$(echo "$FRONTEND_OUTPUT" | grep -o 'Tests:.*[0-9]\+ passed' | grep -o '[0-9]\+ passed' | grep -o '[0-9]\+')
fi

if echo "$FRONTEND_OUTPUT" | grep -q "Tests:.*failed"; then
    FRONTEND_FAILED=$(echo "$FRONTEND_OUTPUT" | grep -o 'Tests:.*[0-9]\+ failed' | grep -o '[0-9]\+ failed' | grep -o '[0-9]\+')
fi

if echo "$FRONTEND_OUTPUT" | grep -q "Time:"; then
    FRONTEND_TIME=$(echo "$FRONTEND_OUTPUT" | grep -o 'Time:.*[0-9.]\+s' | grep -o '[0-9.]\+s')
fi

# Calculate totals
TOTAL_PASSED=$((BACKEND_PASSED + FRONTEND_PASSED))
TOTAL_FAILED=$((BACKEND_FAILED + FRONTEND_FAILED))
TOTAL_TESTS=$((TOTAL_PASSED + TOTAL_FAILED))

# Determine overall status
OVERALL_STATUS="PASSED"
if [ $BACKEND_EXIT_CODE -ne 0 ] || [ $FRONTEND_EXIT_CODE -ne 0 ] || [ $TOTAL_FAILED -gt 0 ]; then
    OVERALL_STATUS="FAILED"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo -e "${BOLD}📊 TEST SUMMARY${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Backend summary
if [ $BACKEND_EXIT_CODE -eq 0 ]; then
    echo -e "🐍 ${BOLD}Backend Tests:${NC} ${GREEN}✅ $BACKEND_PASSED passed${NC}${BACKEND_WARNING}"
else
    echo -e "🐍 ${BOLD}Backend Tests:${NC} ${RED}❌ $BACKEND_FAILED failed${NC}, ${GREEN}$BACKEND_PASSED passed${NC}${BACKEND_WARNING}"
fi
if [ -n "$BACKEND_TIME" ]; then
    echo -e "   ${BLUE}Time: $BACKEND_TIME${NC}"
fi

echo ""

# Frontend summary  
if [ $FRONTEND_EXIT_CODE -eq 0 ]; then
    echo -e "⚛️  ${BOLD}Frontend Tests:${NC} ${GREEN}✅ $FRONTEND_PASSED passed${NC}"
else
    echo -e "⚛️  ${BOLD}Frontend Tests:${NC} ${RED}❌ $FRONTEND_FAILED failed${NC}, ${GREEN}$FRONTEND_PASSED passed${NC}"
fi
if [ -n "$FRONTEND_TIME" ]; then
    echo -e "   ${BLUE}Time: $FRONTEND_TIME${NC}"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Overall summary
if [ "$OVERALL_STATUS" = "PASSED" ]; then
    echo -e "${BOLD}🎉 OVERALL: ${GREEN}ALL TESTS PASSED${NC} ${BOLD}($TOTAL_PASSED/$TOTAL_TESTS)${NC}"
    if [ $TOTAL_FAILED -gt 0 ]; then
        echo -e "${YELLOW}⚠️  Note: $TOTAL_FAILED tests failed but may be expected failures${NC}"
    fi
else
    echo -e "${BOLD}❌ OVERALL: ${RED}SOME TESTS FAILED${NC} ${BOLD}($TOTAL_PASSED passed, $TOTAL_FAILED failed)${NC}"
fi

echo ""

# Test breakdown
echo -e "${BOLD}📈 Test Breakdown:${NC}"
echo "├─ Backend: $BACKEND_PASSED tests"
echo "├─ Frontend: $FRONTEND_PASSED tests"
echo "└─ Total: $TOTAL_TESTS tests"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Exit with appropriate code
if [ "$OVERALL_STATUS" = "FAILED" ]; then
    exit 1
else
    exit 0
fi

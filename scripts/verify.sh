#!/bin/bash
set -euo pipefail

BASE="http://localhost:8000/api/v1"
PASS=0
FAIL=0
TOTAL=0

pass() {
    PASS=$((PASS + 1))
    TOTAL=$((TOTAL + 1))
    echo "  [PASS] $1"
}

fail() {
    FAIL=$((FAIL + 1))
    TOTAL=$((TOTAL + 1))
    echo "  [FAIL] $1"
    if [ -n "${2:-}" ]; then echo "         $2"; fi
}

check_json() {
    local desc="$1"
    local response="$2"
    local expected="$3"
    if echo "$response" | grep -q "$expected" 2>/dev/null; then
        pass "$desc"
    else
        fail "$desc" "Expected '$expected' in response"
    fi
}

extract_field() {
    echo "$1" | python3 -c "
import sys, json
try:
    d = json.loads(sys.stdin.read())
    keys = '$2'.split('.')
    v = d
    for k in keys:
        v = v[k]
    print(v)
except:
    print('')
" 2>/dev/null
}

echo ""
echo "============================================"
echo "  BlockDiploma — Endpoint Verification"
echo "============================================"
echo ""

# Generate unique suffix for idempotent reruns
RAND=$(python3 -c "import random,string; print(''.join(random.choices(string.digits, k=7)))")
TEST_EMAIL="verify_${RAND}@test.uz"
TEST_DIPLOMA="VV ${RAND}"

# --- Health ---
echo "[1] Health Checks"
R=$(curl -sf "$BASE/health" 2>&1 || echo '{"error":"curl failed"}')
check_json "GET /health" "$R" '"healthy"'

R=$(curl -sf "$BASE/ready" 2>&1 || echo '{"error":"curl failed"}')
check_json "GET /ready" "$R" '"postgres"'

# --- Public ---
echo ""
echo "[2] Public Endpoints"
R=$(curl -sf "$BASE/stats/public" 2>&1 || echo '{"error":"curl failed"}')
check_json "GET /stats/public" "$R" '"success"'

# --- Auth: Admin ---
echo ""
echo "[3] Authentication"
R=$(curl -sf -X POST "$BASE/auth/login" \
    -H "Content-Type: application/json" \
    -d '{"email":"admin@blockdiploma.uz","password":"Admin123!@#"}' 2>&1 || echo '{}')
check_json "POST /auth/login (admin)" "$R" '"access_token"'
ADMIN_TOKEN=$(extract_field "$R" "data.access_token")

if [ -z "$ADMIN_TOKEN" ]; then
    echo ""
    echo "  [FATAL] Cannot get admin token. Cannot continue."
    echo "============================================"
    echo "  RESULT: $PASS passed, $((FAIL+1)) failed out of $((TOTAL+1))"
    echo "============================================"
    exit 1
fi

R=$(curl -sf "$BASE/auth/me" -H "Authorization: Bearer $ADMIN_TOKEN" 2>&1 || echo '{}')
check_json "GET /auth/me" "$R" '"admin@blockdiploma.uz"'

R=$(curl -sf -X POST "$BASE/auth/users" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -d "{\"email\":\"$TEST_EMAIL\",\"password\":\"VerifyScript123!@#\",\"full_name\":\"Script Test\",\"role\":\"MINISTRY\"}" 2>&1 || echo '{}')
check_json "POST /auth/users (create)" "$R" '"success"'

R=$(curl -sf -X POST "$BASE/auth/refresh" \
    -H "Content-Type: application/json" \
    -d "{\"refresh_token\":\"$(extract_field "$(curl -sf -X POST "$BASE/auth/login" -H "Content-Type: application/json" -d '{"email":"admin@blockdiploma.uz","password":"Admin123!@#"}')" "data.refresh_token")\"}" 2>&1 || echo '{}')
check_json "POST /auth/refresh" "$R" '"access_token"'

# --- Auth: Operator ---
echo ""
echo "[4] Diploma Lifecycle"
R=$(curl -sf -X POST "$BASE/auth/login" \
    -H "Content-Type: application/json" \
    -d '{"email":"operator@buxdu.uz","password":"Operator123!@#"}' 2>&1 || echo '{}')
check_json "POST /auth/login (operator)" "$R" '"access_token"'
OP_TOKEN=$(extract_field "$R" "data.access_token")

R=$(curl -sf -X POST "$BASE/diplomas" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $OP_TOKEN" \
    -d "{
        \"diploma_number\":\"$TEST_DIPLOMA\",
        \"student_full_name\":\"Verification Test Student\",
        \"degree\":\"BACHELOR\",
        \"education_form\":\"KUNDUZGI\",
        \"graduation_year\":2025
    }" 2>&1 || echo '{}')
check_json "POST /diplomas (create)" "$R" '"success"'
DIPLOMA_ID=$(extract_field "$R" "data.id")
DIPLOMA_HASH=$(extract_field "$R" "data.blockchain_diploma_hash")

R=$(curl -sf "$BASE/diplomas" -H "Authorization: Bearer $OP_TOKEN" 2>&1 || echo '{}')
check_json "GET /diplomas (list)" "$R" '"success"'

if [ -n "$DIPLOMA_ID" ]; then
    R=$(curl -sf "$BASE/diplomas/$DIPLOMA_ID" -H "Authorization: Bearer $OP_TOKEN" 2>&1 || echo '{}')
    check_json "GET /diplomas/{id}" "$R" '"diploma_number"'

    R=$(curl -sf "$BASE/diplomas/$DIPLOMA_ID/qr" -H "Authorization: Bearer $OP_TOKEN" 2>&1 || echo '{}')
    check_json "GET /diplomas/{id}/qr" "$R" '"success"'

    R=$(curl -sf -X PATCH "$BASE/diplomas/$DIPLOMA_ID" \
        -H "Content-Type: application/json" \
        -H "Authorization: Bearer $OP_TOKEN" \
        -d '{"gpa":"4.5"}' 2>&1 || echo '{}')
    check_json "PATCH /diplomas/{id} (update)" "$R" '"success"'

    R=$(curl -sf "$BASE/diplomas/$DIPLOMA_ID/history" -H "Authorization: Bearer $OP_TOKEN" 2>&1 || echo '{}')
    check_json "GET /diplomas/{id}/history" "$R" '"success"'
else
    fail "Diploma CRUD" "Could not get diploma ID from create response"
fi

# --- Verification ---
echo ""
echo "[5] Verification (Public)"
R=$(curl -sf -X POST "$BASE/verify/by-number" \
    -H "Content-Type: application/json" \
    -d "{\"diploma_number\":\"$TEST_DIPLOMA\",\"university_code\":\"BUXDU\"}" 2>&1 || echo '{}')
check_json "POST /verify/by-number" "$R" '"found"'

if [ -n "$DIPLOMA_HASH" ]; then
    R=$(curl -sf -X POST "$BASE/verify/by-hash" \
        -H "Content-Type: application/json" \
        -d "{\"diploma_hash\":\"$DIPLOMA_HASH\"}" 2>&1 || echo '{}')
    check_json "POST /verify/by-hash" "$R" '"found"'

    R=$(curl -sf "$BASE/verify/$DIPLOMA_HASH" 2>&1 || echo '{}')
    check_json "GET /verify/{hash}" "$R" '"found"'
fi

# --- Revocation ---
echo ""
echo "[6] Revocation"
R=$(curl -sf -X POST "$BASE/auth/login" \
    -H "Content-Type: application/json" \
    -d '{"email":"admin@buxdu.uz","password":"BuxDU123!@#"}' 2>&1 || echo '{}')
UA_TOKEN=$(extract_field "$R" "data.access_token")

if [ -n "$UA_TOKEN" ] && [ -n "$DIPLOMA_ID" ]; then
    R=$(curl -sf -X POST "$BASE/diplomas/$DIPLOMA_ID/revoke" \
        -H "Content-Type: application/json" \
        -H "Authorization: Bearer $UA_TOKEN" \
        -d '{"reason":"Verification script test revocation"}' 2>&1 || echo '{}')
    check_json "POST /diplomas/{id}/revoke" "$R" '"success"'

    R=$(curl -sf -X POST "$BASE/verify/by-number" \
        -H "Content-Type: application/json" \
        -d "{\"diploma_number\":\"$TEST_DIPLOMA\",\"university_code\":\"BUXDU\"}" 2>&1 || echo '{}')
    check_json "Verify revoked diploma shows revoked" "$R" '"is_revoked"'
fi

# --- Admin ---
echo ""
echo "[7] Admin Endpoints"
R=$(curl -sf "$BASE/universities" -H "Authorization: Bearer $ADMIN_TOKEN" 2>&1 || echo '{}')
check_json "GET /universities" "$R" '"success"'

R=$(curl -sf "$BASE/stats/admin" -H "Authorization: Bearer $ADMIN_TOKEN" 2>&1 || echo '{}')
check_json "GET /stats/admin" "$R" '"success"'

R=$(curl -sf "$BASE/admin/audit-logs" -H "Authorization: Bearer $ADMIN_TOKEN" 2>&1 || echo '{}')
check_json "GET /admin/audit-logs" "$R" '"success"'

R=$(curl -sf "$BASE/auth/users" -H "Authorization: Bearer $ADMIN_TOKEN" 2>&1 || echo '{}')
check_json "GET /auth/users" "$R" '"success"'

# --- Password Change ---
echo ""
echo "[8] Password Change"
R=$(curl -sf -X POST "$BASE/auth/change-password" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $ADMIN_TOKEN" \
    -d '{"current_password":"Admin123!@#","new_password":"Admin123!@#New"}' 2>&1 || echo '{}')
check_json "POST /auth/change-password" "$R" '"success"'

# Login with old password should fail, restore original
R=$(curl -sf -X POST "$BASE/auth/login" \
    -H "Content-Type: application/json" \
    -d '{"email":"admin@blockdiploma.uz","password":"Admin123!@#New"}' 2>&1 || echo '{}')
check_json "Login with new password" "$R" '"access_token"'

NEW_ADMIN_TOKEN=$(extract_field "$R" "data.access_token")
# Restore old password
curl -sf -X POST "$BASE/auth/change-password" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $NEW_ADMIN_TOKEN" \
    -d '{"current_password":"Admin123!@#New","new_password":"Admin123!@#"}' > /dev/null 2>&1

# --- Batch Import ---
echo ""
echo "[9] Batch Import & Export"
BATCH_NUM1="BB ${RAND}"
BATCH_NUM2_RAND=$(python3 -c "import random,string; print(''.join(random.choices(string.digits, k=7)))")
BATCH_NUM2="BB ${BATCH_NUM2_RAND}"
R=$(curl -sf -X POST "$BASE/diplomas/batch" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer $OP_TOKEN" \
    -d "{\"diplomas\":[{\"diploma_number\":\"$BATCH_NUM1\",\"student_full_name\":\"Batch Test 1\",\"degree\":\"BACHELOR\",\"education_form\":\"KUNDUZGI\",\"graduation_year\":2025},{\"diploma_number\":\"$BATCH_NUM2\",\"student_full_name\":\"Batch Test 2\",\"degree\":\"MASTER\",\"education_form\":\"SIRTQI\",\"graduation_year\":2025}]}" 2>&1 || echo '{}')
check_json "POST /diplomas/batch" "$R" '"created"'

R=$(curl -sf "$BASE/diplomas/export/json" -H "Authorization: Bearer $OP_TOKEN" 2>&1 || echo '{}')
if echo "$R" | grep -q "diploma_number" 2>/dev/null; then
    pass "GET /diplomas/export/json"
else
    fail "GET /diplomas/export/json" "Expected diploma data in export"
fi

# --- Frontend ---
echo ""
echo "[10] Frontend"
R=$(curl -sf http://nginx:80/ 2>&1 || curl -sf http://localhost:80/ 2>&1 || echo "")
if echo "$R" | grep -qi "html\|root\|blockdiploma" 2>/dev/null; then
    pass "Frontend serves HTML"
else
    fail "Frontend not responding" ""
fi

# --- Summary ---
echo ""
echo "============================================"
echo "  RESULT: $PASS passed, $FAIL failed (total: $TOTAL)"
echo "============================================"
if [ "$FAIL" -gt 0 ]; then
    echo "  STATUS: SOME CHECKS FAILED"
    exit 1
else
    echo "  STATUS: ALL CHECKS PASSED"
fi

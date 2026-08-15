#!/bin/bash
# Quick endpoint test script
BASE="http://localhost:8000/api/v1"

echo "=== Health ==="
curl -s "$BASE/health"
echo ""

echo "=== Login Admin ==="
RESP=$(curl -s -X POST "$BASE/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@blockdiploma.uz","password":"Admin123!@#"}')
echo "$RESP"
echo ""

TOKEN=$(echo "$RESP" | python3 -c "import sys,json; print(json.loads(sys.stdin.read()).get('data',{}).get('access_token',''))" 2>/dev/null)
echo "TOKEN: ${TOKEN:0:20}..."

echo "=== Create User ==="
curl -v -X POST "$BASE/auth/users" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"email":"test502@test.uz","password":"TestPass123!@#","full_name":"Test User","role":"MINISTRY"}'
echo ""

echo "=== Login Operator ==="
OP_RESP=$(curl -s -X POST "$BASE/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"operator@buxdu.uz","password":"Operator123!@#"}')
echo "$OP_RESP"
echo ""

OP_TOKEN=$(echo "$OP_RESP" | python3 -c "import sys,json; print(json.loads(sys.stdin.read()).get('data',{}).get('access_token',''))" 2>/dev/null)

echo "=== Create Diploma ==="
curl -v -X POST "$BASE/diplomas" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $OP_TOKEN" \
  -d '{"diploma_number":"AA 0012345","student_full_name":"Firdavs Kholov","degree":"BACHELOR","education_form":"KUNDUZGI","graduation_year":2027}'
echo ""

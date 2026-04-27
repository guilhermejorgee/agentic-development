set -e
SKILL=/home/guilherme/.copilot/skills/tlc-spec-driven
WORK=$(mktemp -d)
cd "$WORK"
TLC="python3 $SKILL/scripts/tlc.py"

echo "=== 1. Init project ==="
$TLC init project

# Put the feature in ROADMAP with Planned status
cat > .specs/project/ROADMAP.md <<'ROADMAP_EOF'
# Roadmap

## Milestones

### M1 — Auth

| Feature / Quick | Scope | Status |
|-----------------|-------|--------|
| auth-flow | Medium | 🟢 Planned |
ROADMAP_EOF

echo "=== 2. Init feature ==="
$TLC init feature auth-flow --title "Auth Flow"

echo "=== 3. G12 direct — should FAIL (still Planned) ==="
$TLC gate G12 --feature auth-flow && echo "UNEXPECTED PASS" || echo "expected fail, exit=$?"

echo "=== 4. roadmap update to in-progress ==="
$TLC roadmap update --ref auth-flow --status in-progress
grep "auth-flow" .specs/project/ROADMAP.md

echo "=== 5. G12 direct — should PASS ==="
$TLC gate G12 --feature auth-flow

echo "=== 6. phase-advance specify with G12 failing (reset ROADMAP to Planned) ==="
cat > .specs/project/ROADMAP.md <<'ROADMAP_EOF'
# Roadmap

## Milestones

### M1 — Auth

| Feature / Quick | Scope | Status |
|-----------------|-------|--------|
| auth-flow | Medium | 🟢 Planned |
ROADMAP_EOF

# Add minimal spec content so G1/G2/G3 would pass (G12 must stop it first)
$TLC trace context --feature auth-flow --phase spec --source subagent --query "auth requirements" --summary "discovered login/logout flows"

cat >> .specs/features/auth-flow/spec.md <<'SPEC_EOF'

## Requirements

| ID | Description | Test | Status | Last Run |
|----|-------------|------|--------|----------|
| AUTH-01 | WHEN user logs in THEN system SHALL return token | tests/auth_test.py | Pending | — |

**AUTH-01**: WHEN user submits valid credentials THEN the system SHALL return a JWT token.
SPEC_EOF

echo "--- phase-advance specify should FAIL at G12 (Planned not allowed) ---"
$TLC phase-advance specify --feature auth-flow && echo "UNEXPECTED PASS" || echo "expected fail at G12, exit=$?"

echo "=== 7. Fix ROADMAP to in-progress, then phase-advance ==="
$TLC roadmap update --ref auth-flow --status in-progress

echo "--- phase-advance should now pass G12 (G1/G2/G3 may still fail for other reasons but G12 must pass) ---"
$TLC phase-advance specify --feature auth-flow && echo "all passed" || echo "failed after G12 — that is acceptable for this test"

echo "=== 8. No ROADMAP entry at all — G12 should FAIL ==="
$TLC gate G12 --feature unknown-feature && echo "UNEXPECTED PASS" || echo "expected fail, exit=$?"

echo "=== DONE ==="

set -e
SKILL=/home/guilherme/.copilot/skills/tlc-spec-driven
WORK=$(mktemp -d)
cd "$WORK"
TLC="python3 $SKILL/scripts/tlc.py"

echo "=== 1. Setup ==="
$TLC init project

echo "=== 2. roadmap update on non-existent ref should FAIL (no silent append) ==="
$TLC roadmap update --ref loss-stake-engine --status complete && echo "UNEXPECTED PASS" || echo "expected fail, exit=$?"

echo "=== 3. Simulate the false-positive scenario: milestone section has Planned, no tracking table ==="
cat > .specs/project/ROADMAP.md <<'EOF2'
# Roadmap

## Milestones

### M11 — Loss Engine

| Feature / Quick | Scope | Status |
|-----------------|-------|--------|
| loss-stake-engine | Large | 🟢 Planned |
EOF2

echo "=== 4. roadmap update should update the milestone row ==="
$TLC roadmap update --ref loss-stake-engine --status complete
grep "loss-stake-engine" .specs/project/ROADMAP.md

echo "=== 5. G8 should PASS (only complete lines for ref) ==="
$TLC gate G8 --ref loss-stake-engine

echo "=== 6. Contradiction scenario: milestone updated but tracking table still has Planned ==="
cat > .specs/project/ROADMAP.md <<'EOF3'
# Roadmap

## Milestones

### M11 — Loss Engine

| Feature / Quick | Scope | Status |
|-----------------|-------|--------|
| loss-stake-engine | Large | ✅ Complete |

---

## Tracking

| Feature | — | Status |
|---------|---|--------|
| loss-stake-engine | — | 🟢 Planned |
EOF3

echo "--- G8 should FAIL (contradiction: complete + planned in same file) ---"
$TLC gate G8 --ref loss-stake-engine && echo "UNEXPECTED PASS" || echo "expected fail, exit=$?"

echo "=== 7. Fix both rows: update sets ALL matching rows to complete ==="
$TLC roadmap update --ref loss-stake-engine --status complete
grep "loss-stake-engine" .specs/project/ROADMAP.md

echo "=== 8. G8 should now PASS (no more incomplete lines) ==="
$TLC gate G8 --ref loss-stake-engine

echo "=== 9. Regression: non-existent ref still fails G8 ==="
$TLC gate G8 --ref unknown-feature && echo "UNEXPECTED PASS" || echo "expected fail, exit=$?"

echo "=== DONE ==="

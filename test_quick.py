"""Quick test script to verify the three functions work."""

from pathlib import Path
import build_index

# Test split_into_rules
handbook_path = Path("handbook/finance-policy.md")
text = handbook_path.read_text(encoding="utf-8")
cleaned = build_index.clean_markdown(text)
rules = build_index.split_into_rules(cleaned)

print(f"✓ split_into_rules: Found {len(rules)} rules")
print(f"  Rule IDs: {[r['rule_id'] for r in rules]}")

# Check FIN-001 specifically
fin_001 = next(r for r in rules if r['rule_id'] == 'FIN-001')
print(f"\n✓ FIN-001 details:")
print(f"  Title: {fin_001['title']}")
print(f"  Has '2,500': {'2,500' in fin_001['text']}")
print(f"  Has 'FIN-003': {'FIN-003' in fin_001['text']}")
print(f"  Text length: {len(fin_001['text'])} chars")

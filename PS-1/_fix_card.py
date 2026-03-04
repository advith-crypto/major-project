filepath = r'c:\Users\Satti\Desktop\PS-1\static\dashboard.html'

with open(filepath, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find start and end lines of the old card
start_idx = None
end_idx = None

for i, line in enumerate(lines):
    if 'marketWatchCard' in line:
        # Look back one line for the comment
        start_idx = i - 1 if i > 0 and 'Market Watch' in lines[i-1] else i
        break

if start_idx is not None:
    # Find the closing </div> for this card by tracking nesting
    depth = 0
    for i in range(start_idx, len(lines)):
        depth += lines[i].count('<div')
        depth -= lines[i].count('</div>')
        if depth <= 0 and i > start_idx:
            end_idx = i
            break

print(f"Old card: lines {start_idx+1} to {end_idx+1}")
print(f"First line: {repr(lines[start_idx])}")
print(f"Last line: {repr(lines[end_idx])}")

if start_idx is not None and end_idx is not None:
    new_card = """            <!-- 📈 LIVE: Market Watch -->
            <div class="feature-card active" onclick="toggleMarketPanel()">
                <div class="card-header">
                    <div class="card-icon icon-amber">📈</div>
                    <span class="card-badge badge-live"><span class="pulse-live"></span>LIVE DATA</span>
                </div>
                <div class="card-title">Market Watch</div>
                <div class="card-desc">
                    Get real-time mandi prices directly from the Government of India portal. Track crop
                    valuation, price trends, and market arrivals in your specific region.
                </div>
                <div class="card-tags">
                    <span class="tag">Live Prices</span>
                    <span class="tag">All India</span>
                    <span class="tag">data.gov.in</span>
                </div>
                <div class="card-action">
                    <span class="card-action-text">Fully operational</span>
                    <button class="action-btn action-btn-primary" onclick="event.stopPropagation(); toggleMarketPanel()">
                        Open →
                    </button>
                </div>
            </div>
"""
    
    # Detect line ending used in file
    line_ending = '\r\n' if '\r\n' in lines[0] else '\n'
    new_lines = [l + line_ending for l in new_card.rstrip('\n').split('\n')]
    
    lines[start_idx:end_idx+1] = new_lines
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print("✅ Card replaced successfully!")
else:
    print("❌ Could not find card boundaries")

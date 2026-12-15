"""SMART INVENTORY HUB - simple offline forecasting helper.
Input JSON: {"sales":[{"date":"2026-06-21","grand":1200}], "products":[{"name":"Atta","stock":5,"reorder":10}]}
"""
import json, sys, statistics

def forecast(data):
    sales = data.get('sales', [])
    products = data.get('products', [])
    daily = {}
    for s in sales:
        d = str(s.get('date',''))[:10]
        daily[d] = daily.get(d, 0) + float(s.get('grand', 0))
    values = list(daily.values()) or [0]
    avg = statistics.mean(values)
    low = [p for p in products if float(p.get('stock',0)) <= float(p.get('reorder',0))]
    score = max(20, min(98, 82 - len(low) * 3 + (8 if avg > 1000 else 0)))
    return {
        'predicted_tomorrow_sales': round(avg, 2),
        'business_health_score': round(score),
        'low_stock_count': len(low),
        'message': f"Average daily sales are ₹{avg:.0f}. {len(low)} products need reorder."
    }

if __name__ == '__main__':
    raw = sys.stdin.read() or '{}'
    print(json.dumps(forecast(json.loads(raw)), ensure_ascii=False, indent=2))

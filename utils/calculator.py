
def compute_totals(items, gst_percent=5.0, discount_amount=0.0):
    """Compute subtotal, gst, discount and total.
    items: list of dicts with keys price and qty
    discount_amount: absolute amount to subtract
    """
    subtotal = 0.0
    for it in items:
        subtotal += float(it.get('price',0.0)) * int(it.get('qty',1))
    gst = round(subtotal * (gst_percent/100.0), 2)
    total = round(subtotal + gst - float(discount_amount), 2)
    return {
        'subtotal': round(subtotal,2),
        'gst': gst,
        'discount': round(float(discount_amount),2),
        'total': total
    }

def apply_sort(query, model, sort: str):
    descending = sort.startswith("-")
    key = sort.removeprefix("-")
    col = getattr(model, key)
    ordering = col.desc() if descending else col.asc()
    return query.order_by(ordering)


def apply_limit_offset(query, offset: int = None, limit: int = None):
    if offset:
        query = query.offset(offset)
    if limit:
        query = query.limit(limit)
    return query

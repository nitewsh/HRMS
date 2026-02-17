def build_region_tree(regions):
    tree = {}

    for r in regions:
        tree[r.id] = {
            "name": r.name,
            "parent_id": r.parent_id
        }

    return tree
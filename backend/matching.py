
from difflib import SequenceMatcher

def similarity(a, b):
    if not a or not b:
        return 0

    a = str(a).lower().strip()
    b = str(b).lower().strip()

    if a == "unknown" or b == "unknown":
        return 0

    return SequenceMatcher(None, a, b).ratio()


def compare_items(lost, found):

    weights = {
        "item_name": 25,
        "category": 20,
        "color": 15,
        "brand": 15,
        "shape": 5,
        "material": 5,
        "visible_features": 15
    }

    total = 0

    for feature, weight in weights.items():

        if feature == "visible_features":

            lost_features = lost.get(feature, [])
            found_features = found.get(feature, [])

            if not lost_features or not found_features:
                continue

            scores = [
                max(
                    similarity(x, y)
                    for y in found_features
                )
                for x in lost_features
            ]

            score = sum(scores) / len(scores)

        else:
            score = similarity(
                lost.get(feature),
                found.get(feature)
            )

        total += score * weight

    return round(total, 2)

"""Project derived island land outlines onto exported map images."""
from functools import lru_cache
import json
from pathlib import Path


@lru_cache(maxsize=1)
def shapes():
    return json.loads((Path(__file__).resolve().parents[1]/'templates/island_shapes.json').read_text(encoding='utf-8'))


def modern_points(game, row, rotation):
    model = shapes().get(game, {}).get(row['file'], {})
    polygon = model.get('areas', {}).get(str(row['area']), [])
    result = []
    for point in polygon:
        x,y = rotate_point(point, model.get('size',[0,0]), rotation)
        result.append([row['position'][0]+x, row['position'][1]+y])
    return result


def rotate_point(point, size, rotation):
    x,y = point
    w,h = size
    for _ in range(rotation % 4):
        x,y = h-y,x
        w,h = h,w
    return x,y


def set_projection(inventory, image_size, projector, game=None):
    if not inventory:
        return
    inventory['image_size'] = list(image_size)
    for row in inventory['islands']:
        if row['state'] != 'buildable':
            continue
        if game:
            points = modern_points(game, row, row.get('rotation', 0))
        else:
            x, y = row['position']
            w, h = row.get('extent', [0, 0])
            points = [[x,y], [x+w,y], [x+w,y+h], [x,y+h]] if w and h else []
        row['map_polygon'] = [[round(v, 2) for v in projector(point)] for point in points]

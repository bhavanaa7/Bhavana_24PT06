import math
import json

def parse_json(filename):
    with open(filename, "r") as f:
        data = json.load(f)

    return data


def clip_polygon(poly, axis, value, greater):
    if not poly:
        return []

    result = []

    for i in range(len(poly)):
        p1 = poly[i - 1]
        p2 = poly[i]

        v1 = p1[axis]
        v2 = p2[axis]

        in1 = v1 >= value if greater else v1 <= value
        in2 = v2 >= value if greater else v2 <= value

        if in1 != in2:
            t = (value - v1) / (v2 - v1)

            result.append((
                p1[0] + t * (p2[0] - p1[0]),
                p1[1] + t * (p2[1] - p1[1])
            ))

        if in2:
            result.append(p2)

    return result


def intersection_area(cx, cy, a, rect):
    x, y, w, h = rect

    half_h = math.sqrt(3) * a / 2

    vertices = [
        (cx + a, cy),
        (cx + a / 2, cy + half_h),
        (cx - a / 2, cy + half_h),
        (cx - a, cy),
        (cx - a / 2, cy - half_h),
        (cx + a / 2, cy - half_h)
    ]

    poly = clip_polygon(vertices, 0, x, True)
    poly = clip_polygon(poly, 0, x + w, False)
    poly = clip_polygon(poly, 1, y, True)
    poly = clip_polygon(poly, 1, y + h, False)

    if len(poly) < 3:
        return 0

    area = 0
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        area += poly[i][0] * poly[j][1]
        area -= poly[j][0] * poly[i][1]

    return abs(area) / 2


def find_hexagon_centres(care_areas, a):

    hor_dist = 1.5 * a
    vert_dist = math.sqrt(3) * a
    half_h = vert_dist / 2

    centers = set()

    for rect in care_areas:

        x, y, w, h = rect

        col_start = math.floor((x - a) / hor_dist) - 1
        col_end = math.ceil((x + w + a) / hor_dist) + 1

        for col in range(col_start, col_end + 1):

            cx = col * hor_dist

            if col % 2 == 0:
                offset = 0
            else:
                offset = half_h

            row_start = math.floor(
                (y - half_h - offset) / vert_dist
            ) - 1

            row_end = math.ceil(
                (y + h + half_h - offset) / vert_dist
            ) + 1

            for row in range(row_start, row_end + 1):

                cy = row * vert_dist + offset

                area = intersection_area(cx, cy, a, rect)

                if area > 1e-10:
                    centers.add((col, row))

    result = []

    for col, row in sorted(centers):
        cx = col * hor_dist
        cy = row * vert_dist
        if col % 2 != 0:
            cy += half_h
        result.append((cx, cy))

    return result


def solve(data):

    output = []

    for case in data:

        side = case["side"]
        stage_error = case.get("stage_error", 0)
        care_areas = case["care_areas"]

        centers = find_hexagon_centres(care_areas, side)

        if len(centers) > 20000:
            raise ValueError("Shot limit exceeded")

        output.append(centers)

    return output


def main():

    filename = "Milestone1_input (2).json"
    data = parse_json(filename)

    output = solve(data)

    with open("output.json", "w") as f:

        f.write("[\n")

        for i, case in enumerate(output):

            f.write("  [\n")

            for j, (cx, cy) in enumerate(case):

                comma = "," if j < len(case) - 1 else ""

                f.write(
                    "    [{:.6f}, {:.6f}]{}\n".format(
                        cx, cy, comma
                    )
                )

            comma = "," if i < len(output) - 1 else ""

            f.write("  ]{}\n".format(comma))

        f.write("]\n")


if __name__ == "__main__":
    main()

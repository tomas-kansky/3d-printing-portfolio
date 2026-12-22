// Reusable DFAM-friendly parametric primitives
// Compatible with OpenSCAD 2021.01 (UTF-8 without BOM)

include <x2d_constants.scad>;

// Box with rounded vertical (XY) edges only so bottom stays flat on Textured PEI
module rounded_box(size, r = 2, center = false) {
    x = size[0];
    y = size[1];
    z = size[2];
    max_r = min(x, y) / 2 - EPS;
    rr = max(0, min(r, max_r));

    tx = center ? -x / 2 : 0;
    ty = center ? -y / 2 : 0;
    tz = center ? -z / 2 : 0;

    translate([tx, ty, tz]) {
        if (rr <= 0) {
            cube([x, y, z], center = false);
        } else {
            hull() {
                for (px = [rr, x - rr]) {
                    for (py = [rr, y - rr]) {
                        translate([px, py, 0])
                            cylinder(r = rr, h = z, center = false);
                    }
                }
            }
        }
    }
}

// Open-top hollow container with rounded vertical corners
module hollow_rounded_box(size, wall = WALL_STRUCTURAL, floor_h = 1.2, r = 3, center_xy = false) {
    x = size[0];
    y = size[1];
    z = size[2];
    inner_x = x - 2 * wall;
    inner_y = y - 2 * wall;
    inner_r = max(0.2, r - wall);

    tx = center_xy ? -x / 2 : 0;
    ty = center_xy ? -y / 2 : 0;

    translate([tx, ty, 0])
        difference() {
            rounded_box([x, y, z], r = r, center = false);
            translate([wall, wall, floor_h])
                rounded_box([inner_x, inner_y, z - floor_h + EPS], r = inner_r, center = false);
        }
}

// Subtractable countersunk metric screw hole (head flush at z = 0, shaft goes down along -Z)
module countersunk_hole(d_shaft = M3_CLEAR, d_head = 6.5, h_total = 10, h_head = 2.0) {
    translate([0, 0, -h_total - EPS])
        cylinder(d = d_shaft, h = h_total + 2 * EPS, center = false);
    translate([0, 0, -h_head])
        cylinder(d1 = d_shaft, d2 = d_head, h = h_head + EPS, center = false);
}

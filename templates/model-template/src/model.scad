// Model template for 3d-printing-portfolio
// Compatible with OpenSCAD 2021.01 (UTF-8 without BOM)
//
// For a model inside models/<category>/<slug>/src/, uncomment these shared imports:
// include <../../../../shared/openscad/x2d_constants.scad>;
// use <../../../../shared/openscad/primitives.scad>;

/* [Dimensions] */
part_width  = 60; // [mm]
part_depth  = 40; // [mm]
part_height = 20; // [mm]
wall_thick  = 1.65; // [mm]
floor_thick = 1.2;  // [mm]
corner_r    = 3.0;  // [mm]

/* [Resolution] */
$fn = $preview ? 48 : 128;

// Minimal valid preview/export example
module model_body() {
    difference() {
        translate([-part_width / 2, -part_depth / 2, 0])
            cube([part_width, part_depth, part_height]);
        translate([-(part_width - 2 * wall_thick) / 2, -(part_depth - 2 * wall_thick) / 2, floor_thick])
            cube([part_width - 2 * wall_thick, part_depth - 2 * wall_thick, part_height]);
    }
}

model_body();

// Elyssa drone frame, concept A. Body of an Onshape Feature Studio:
// keep the "FeatureScript ...;" and "import" lines Onshape puts at the top, paste this below them.
// Origin = frame centre, +Y = front, Z = 0 at the bottom of the centre plate. Numbers are in mm.

annotation { "Feature Type Name" : "Elyssa drone frame" }
export const elyssaFrame = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Motor hole diameter" }
        isLength(definition.motorHole, { (millimeter) : [7, 8.4, 10] } as LengthBoundSpec);
    }
    {
        const bore = definition.motorHole / millimeter / 2;
        const corners = [[1, 1], [-1, 1], [-1, -1], [1, -1]];

        // ---------- material ----------
        roundBox(context, id + "add" + "plate", 0, 0, 42, 80, 4, 0, 2.5);
        for (var i = 0; i < 4; i += 1)
        {
            const sx = corners[i][0];
            const sy = corners[i][1];
            bar(context, id + "add" + ("arm" ~ i), [sx * 17.5, sy * 36.5], [sx * 57, sy * 57], 7, 0, 4);
            cyl(context, id + "add" + ("boss" ~ i), sx * 17.5, sy * 36.5, 2.6, 0, 5.5);
            cyl(context, id + "add" + ("holder" ~ i), sx * 57, sy * 57, 5.9, -1.5, 13);
            fCone(context, id + "add" + ("leg" ~ i), {
                        "bottomCenter" : vector(sx * 57, sy * 57, -15) * millimeter,
                        "topCenter" : vector(sx * 57, sy * 57, -1.5) * millimeter,
                        "bottomRadius" : 2 * millimeter,
                        "topRadius" : 3.5 * millimeter });
        }
        opBoolean(context, id + "union", {
                    "tools" : qCreatedBy(id + "add", EntityType.BODY),
                    "operationType" : BooleanOperationType.UNION });

        // ---------- holes ----------
        roundBox(context, id + "cut" + "windowFront", 0, 19, 28, 28, 4, -1, 6);
        roundBox(context, id + "cut" + "windowRear", 0, -19, 28, 28, 4, -1, 6);
        for (var s = 0; s < 2; s += 1)
        {
            const x = (s == 0 ? 17.2 : -17.2);
            bar(context, id + "cut" + ("slot" ~ s), [x, -7], [x, 7], 2.8, -1, 6);
        }
        for (var i = 0; i < 4; i += 1)
        {
            const sx = corners[i][0];
            const sy = corners[i][1];
            // 1.8 mm pilot hole for an M2 screw
            cyl(context, id + "cut" + ("screw" ~ i), sx * 17.5, sy * 36.5, 0.9, -1, 7);
            // motor seat, with a floor from Z -1.5 to 0
            cyl(context, id + "cut" + ("bore" ~ i), sx * 57, sy * 57, bore, 0, 14);
            cyl(context, id + "cut" + ("floor" ~ i), sx * 57, sy * 57, 2.5, -2, 0.5);
            // side slit: lets the motor wires out and gives the press fit some spring
            const ux = sx * (57 - 17.5);
            const uy = sy * (57 - 36.5);
            const n = sqrt(ux * ux + uy * uy);
            var vx = -uy / n;
            var vy = ux / n;
            if (vy * sy > 0)
            {
                vx = -vx;
                vy = -vy;
            }
            bar(context, id + "cut" + ("slit" ~ i), [sx * 57, sy * 57], [sx * 57 + 7.5 * vx, sy * 57 + 7.5 * vy], 2.4, -1.5, 14);
        }
        opBoolean(context, id + "subtract", {
                    "tools" : qCreatedBy(id + "cut", EntityType.BODY),
                    "targets" : qCreatedBy(id + "add", EntityType.BODY),
                    "operationType" : BooleanOperationType.SUBTRACTION });

        const frame = qCreatedBy(id + "add", EntityType.BODY);
        println("Bodies: " ~ size(evaluateQuery(context, frame)));
        println("Volume: " ~ toString(evVolume(context, { "entities" : frame })));
    });

// straight bar of a given width from point a to point b (top view), between heights z0 and z1
function bar(context is Context, id is Id, a is array, b is array, width, z0, z1)
{
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const n = sqrt(dx * dx + dy * dy);
    const ox = -dy / n * width / 2;
    const oy = dx / n * width / 2;
    var sketch = newSketchOnPlane(context, id + "sketch", {
            "sketchPlane" : plane(vector(0, 0, z0) * millimeter, vector(0, 0, 1), vector(1, 0, 0)) });
    skPolyline(sketch, "outline", { "points" : [
                    vector(a[0] + ox, a[1] + oy) * millimeter,
                    vector(b[0] + ox, b[1] + oy) * millimeter,
                    vector(b[0] - ox, b[1] - oy) * millimeter,
                    vector(a[0] - ox, a[1] - oy) * millimeter,
                    vector(a[0] + ox, a[1] + oy) * millimeter] });
    skSolve(sketch);
    opExtrude(context, id + "extrude", {
                "entities" : qSketchRegion(id + "sketch"),
                "direction" : vector(0, 0, 1),
                "endBound" : BoundingType.BLIND,
                "endDepth" : (z1 - z0) * millimeter });
    opDeleteBodies(context, id + "delete", { "entities" : qCreatedBy(id + "sketch", EntityType.BODY) });
}

function cyl(context is Context, id is Id, x, y, r, z0, z1)
{
    fCylinder(context, id, {
                "bottomCenter" : vector(x, y, z0) * millimeter,
                "topCenter" : vector(x, y, z1) * millimeter,
                "radius" : r * millimeter });
}

// box with rounded vertical corners, made of two boxes and four cylinders
function roundBox(context is Context, id is Id, cx, cy, w, l, r, z0, z1)
{
    fCuboid(context, id + "a", {
                "corner1" : vector(cx - w / 2 + r, cy - l / 2, z0) * millimeter,
                "corner2" : vector(cx + w / 2 - r, cy + l / 2, z1) * millimeter });
    fCuboid(context, id + "b", {
                "corner1" : vector(cx - w / 2, cy - l / 2 + r, z0) * millimeter,
                "corner2" : vector(cx + w / 2, cy + l / 2 - r, z1) * millimeter });
    const centres = [[1, 1], [-1, 1], [-1, -1], [1, -1]];
    for (var i = 0; i < 4; i += 1)
    {
        cyl(context, id + ("c" ~ i), cx + centres[i][0] * (w / 2 - r), cy + centres[i][1] * (l / 2 - r), r, z0, z1);
    }
}

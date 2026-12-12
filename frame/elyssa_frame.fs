// Concept B. Paste below the FeatureScript and import lines of an Onshape Feature Studio.

annotation { "Feature Type Name" : "Elyssa drone frame" }
export const elyssaFrame = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Motor hole diameter" }
        isLength(definition.motorHole, { (millimeter) : [7, 8.4, 10] } as LengthBoundSpec);
    }
    {
        // concept B: Z = 0 is the top of the carrier PCB, Elyssa sits at Z = 11
        const bore = definition.motorHole / millimeter / 2;
        const motors = [[52, 52], [-52, 52], [-52, -52], [52, -52]];
        const roots = [[17.7, 32.5], [-17.7, 32.5], [-17.7, -32.5], [17.7, -32.5]];

        slab(context, id + "add" + "leftWall", -15.8, -14.2, -33.5, 31, 0, 7);
        slab(context, id + "add" + "rightWall", 11.4, 12.8, -33.5, 31, 0, 7);
        slab(context, id + "add" + "frontStop", -15.8, 12.8, 25.5, 26.7, 0, 5);
        slab(context, id + "add" + "rearStop", -15.8, 12.8, -25.6, -24.5, 0, 5);
        slab(context, id + "add" + "frontBeam", -19, 19, 29, 34.7, 0, 7);
        slab(context, id + "add" + "rearBeam", -19, 19, -34.7, -32.6, 0, 7);
        slab(context, id + "add" + "rail", 16.4, 19, -34.7, 34.7, 0, 7);
        slab(context, id + "add" + "railLeft", -19, -16.4, -34.7, 34.7, 0, 7);
        slab(context, id + "add" + "spar", 11.4, 19, -3.9, 0.3, 0, 7);
        slab(context, id + "add" + "sparLeft", -19, -14.2, -3.9, 0.3, 0, 7);
        slab(context, id + "add" + "padFront", 11.4, 12.8, 17, 21, 0, 11);
        slab(context, id + "add" + "padRear", 11.4, 12.8, -11, -7, 0, 11);
        cyl(context, id + "add" + "postFront", -13.1, 32, 2.4, 0, 11);
        cyl(context, id + "add" + "postRear", -13.1, -32, 2.4, 0, 11);
        cyl(context, id + "add" + "bossFront", 18.2, 32, 2.2, 0, 7);
        cyl(context, id + "add" + "bossFrontL", -18.2, 32, 2.2, 0, 7);
        cyl(context, id + "add" + "bossRear", 18.2, -32, 2.2, 0, 7);
        cyl(context, id + "add" + "bossRearL", -18.2, -32, 2.2, 0, 7);
        for (var i = 0; i < 4; i += 1)
        {
            const a = armData(roots[i], motors[i]);
            arm(context, id + "add" + ("arm" ~ i), a, 0, a.len, 0, 0, 8);
            const corners = [[19, 34.7], [-19, 34.7], [-19, -34.7], [19, -34.7]];
            gusset(context, id + "add" + ("gusset" ~ i), a, corners[i]);
            cyl(context, id + "add" + ("holder" ~ i), motors[i][0], motors[i][1], 5.7, 0, 18);
            leg(context, id + "add" + ("leg" ~ i), a, motors[i]);
        }
        opBoolean(context, id + "union", {
                    "tools" : qCreatedBy(id + "add", EntityType.BODY),
                    "operationType" : BooleanOperationType.UNION });

        // lightening windows and holes
        slab(context, id + "cut" + "l1", -16.1, -13.8, -19, -9, 1.2, 4.8);
        slab(context, id + "cut" + "l2", -16.1, -13.8, -11, -5, 1.2, 4.8);
        slab(context, id + "cut" + "l3", -16.1, -13.8, 9, 19, 1.2, 4.8);
        slab(context, id + "cut" + "r1", 11, 13.2, 6, 14, 1.2, 4.8);
        slab(context, id + "cut" + "r2", 11, 13.2, -22, -13, 1.2, 4.8);
        slab(context, id + "cut" + "rail1", 15.9, 19.5, 5, 18, 1.2, 5.4);
        slab(context, id + "cut" + "railLeft1", -19.5, -16.1, 5, 18, 1.2, 5.4);
        slab(context, id + "cut" + "rail2", 15.9, 19.5, -18, -8, 1.2, 5.4);
        slab(context, id + "cut" + "railLeft2", -19.5, -16.1, -18, -8, 1.2, 5.4);
        slab(context, id + "cut" + "frontPocket", -7, 7, 30.2, 33.2, 0.8, 8);
        slab(context, id + "cut" + "rear1", -4.5, -1.5, -36, -31, 1.5, 5.5);
        slab(context, id + "cut" + "rear2", 1.5, 4.5, -36, -31, 1.5, 5.5);
        cyl(context, id + "cut" + "screwFront", -13.1, 32, 1.1, -1, 12);
        cyl(context, id + "cut" + "screwRear", -13.1, -32, 1.1, -1, 12);
        // pilot holes for the two carrier screws, from below
        cyl(context, id + "cut" + "pilotFront", 18.2, 32, 0.85, -1, 6);
        cyl(context, id + "cut" + "pilotFrontL", -18.2, 32, 0.85, -1, 6);
        cyl(context, id + "cut" + "pilotRear", 18.2, -32, 0.85, -1, 6);
        cyl(context, id + "cut" + "pilotRearL", -18.2, -32, 0.85, -1, 6);
        for (var i = 0; i < 4; i += 1)
        {
            const a = armData(roots[i], motors[i]);
            const mx = motors[i][0];
            const my = motors[i][1];
            // arm: closed tube, print with 3 walls (1.2 mm) and 15 % infill
            
            cyl(context, id + "cut" + ("bore" ~ i), mx, my, bore, 1.2, 19);
            cyl(context, id + "cut" + ("pin" ~ i), mx, my, 1.5, -1, 2);
            var vx = -a.d[1];
            var vy = a.d[0];
            if (vy * my > 0)
            {
                vx = -vx;
                vy = -vy;
            }
            bar(context, id + "cut" + ("slit" ~ i), [mx, my], [mx + 7.5 * vx, my + 7.5 * vy], 2.4, 0, 19);
        }
        opBoolean(context, id + "subtract", {
                    "tools" : qCreatedBy(id + "cut", EntityType.BODY),
                    "targets" : qCreatedBy(id + "add", EntityType.BODY),
                    "operationType" : BooleanOperationType.SUBTRACTION });

        // cross ribs inside the arms
        for (var i = 0; i < 4; i += 1)
        {
            const a = armData(roots[i], motors[i]);
            ramp(context, id + "rib" + ("ramp" ~ i), a, motors[i]);
            const spots = [];
            for (var k = 0; k < size(spots); k += 1)
            {
                const u = spots[k] * a.len;
                const h = halfWidth(spots[k]) - 0.6;
                const c = [a.root[0] + a.d[0] * u, a.root[1] + a.d[1] * u];
                bar(context, id + "rib" + ("r" ~ i ~ "x" ~ k), [c[0] - a.d[1] * h, c[1] + a.d[0] * h], [c[0] + a.d[1] * h, c[1] - a.d[0] * h], 0.8, 0, 4);
            }
        }
        const frame = qUnion([qCreatedBy(id + "add", EntityType.BODY), qCreatedBy(id + "rib", EntityType.BODY)]);
        opBoolean(context, id + "join", { "tools" : frame, "operationType" : BooleanOperationType.UNION });
        paint(context, frame, "Frame", color(0.95, 0.55, 0.1));

        println("Frame bodies: " ~ size(evaluateQuery(context, frame)));
        const cg = evApproximateCentroid(context, { "entities" : frame }) / millimeter;
        println("Frame centre of mass x y: " ~ toString(cg[0]) ~ " " ~ toString(cg[1]));
        println("Frame volume mm3: " ~ toString(evVolume(context, { "entities" : frame }) / (millimeter * millimeter * millimeter)));
    });

annotation { "Feature Type Name" : "Elyssa fit check" }
export const elyssaFitCheck = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
    }
    {
        var items = [];
        const solids = evaluateQuery(context, qBodyType(qEverything(EntityType.BODY), BodyType.SOLID));
        for (var i = 0; i < size(solids); i += 1)
        {
            items = append(items, { "name" : "frame or foot " ~ i, "q" : solids[i] });
        }
        const green = color(0.1, 0.5, 0.3);
        const black = color(0.15, 0.15, 0.15);
        const grey = color(0.6, 0.65, 0.75);

        items = board(context, id + "carrier", items, "Carrier PCB", -1.6, green);
        items = board(context, id + "elyssa", items, "Elyssa PCB", 11, color(0.2, 0.6, 0.4));
        items = block(context, id + "parts", items, "Carrier parts", [-13.5, -0.5, -22, 22, -4.1, -1.6], black);
        items = block(context, id + "hf1", items, "Female header A", [13.2, 15.75, 0.75, 28.69, 0, 8.5], black);
        items = block(context, id + "hf2", items, "Female header B", [13.2, 15.75, -32.3, -4.33, 0, 8.5], black);
        items = block(context, id + "hm1", items, "Pin header A", [13.2, 15.75, 0.75, 28.69, 8.5, 11], black);
        items = block(context, id + "hm2", items, "Pin header B", [13.2, 15.75, -32.3, -4.33, 8.5, 11], black);
        items = block(context, id + "j10", items, "Power pin 1", [-11.78, -11.13, -27.16, -26.52, 0, 11], black);
        items = block(context, id + "j10b", items, "Power pin 2", [-9.78, -9.13, -27.16, -26.52, 0, 11], black);
        items = block(context, id + "batt", items, "Battery 49.6x25x8.5", [-13.9, 11.1, -24.3, 25.3, 0, 8.5], grey);
        items = block(context, id + "sd", items, "microSD socket", [-8.55, 8.75, -34.9, -17.85, 9, 11], grey);
        items = block(context, id + "usb", items, "USB-C", [-17.5, -9.85, -4.76, 4.76, 12.6, 15.8], grey);
        items = block(context, id + "cs1", items, "Carrier screw front", [17.6, 18.8, 31.4, 32.6, -1.6, 4.4], grey);
        items = block(context, id + "cs3", items, "Carrier screw front left", [-18.8, -17.6, 31.4, 32.6, -1.6, 4.4], grey);
        items = block(context, id + "cs2", items, "Carrier screw rear", [17.6, 18.8, -32.6, -31.4, -1.6, 4.4], grey);
        items = block(context, id + "cs4", items, "Carrier screw rear left", [-18.8, -17.6, -32.6, -31.4, -1.6, 4.4], grey);

        const posts = [32, -32];
        for (var i = 0; i < 2; i += 1)
        {
            cyl(context, id + ("screw" ~ i) + "s", -13.1, posts[i], 1.0, -3.8, 12.6);
            cyl(context, id + ("screw" ~ i) + "h", -13.1, posts[i], 1.9, 12.6, 14);
            const q = qCreatedBy(id + ("screw" ~ i), EntityType.BODY);
            opBoolean(context, id + ("screwJoin" ~ i), { "tools" : q, "operationType" : BooleanOperationType.UNION });
            paint(context, q, "Screw M2 " ~ (i + 1), grey);
            items = append(items, { "name" : "Screw " ~ (i + 1), "q" : q });
        }
        const motors = [[52, 52], [-52, 52], [-52, -52], [52, -52]];
        for (var i = 0; i < 4; i += 1)
        {
            cyl(context, id + ("motor" ~ i), motors[i][0], motors[i][1], 4.25, 1.2, 24.2);
            paint(context, qCreatedBy(id + ("motor" ~ i), EntityType.BODY), "Motor " ~ (i + 1), grey);
            items = append(items, { "name" : "Motor " ~ (i + 1), "q" : qCreatedBy(id + ("motor" ~ i), EntityType.BODY) });
            cyl(context, id + ("prop" ~ i), motors[i][0], motors[i][1], 37.5, 25.5, 26.5);
            paint(context, qCreatedBy(id + ("prop" ~ i), EntityType.BODY), "Propeller " ~ (i + 1), color(0.2, 0.4, 0.8, 0.3));
            items = append(items, { "name" : "Propeller " ~ (i + 1), "q" : qCreatedBy(id + ("prop" ~ i), EntityType.BODY) });
        }

        var found = 0;
        for (var i = 0; i < size(items); i += 1)
        {
            for (var j = i + 1; j < size(items); j += 1)
            {
                const clashes = evCollision(context, { "tools" : items[i].q, "targets" : items[j].q });
                for (var c in clashes)
                {
                    const kind = toString(c['type']);
                    if (kind == "INTERFERE" || kind == "TARGET_IN_TOOL" || kind == "TOOL_IN_TARGET")
                    {
                        println("CLASH: " ~ items[i].name ~ " / " ~ items[j].name);
                        found += 1;
                        break;
                    }
                }
            }
        }
        elyssaDetails(context, id + "details");
        println("Items checked: " ~ size(items) ~ ", clashing pairs: " ~ found);
    });

function board(context is Context, id is Id, items is array, name is string, z, col) returns array
{
    const hw = z < 0 ? 20.5 : 16.02;
    if (z < 0) { carrierPlate(context, id + "plate", z); } else { slab(context, id + "plate", -hw, hw, -35.02, 35.02, z, z + 1.6); }
    cyl(context, id + "h1", -13.1, 32, 1.1, z - 1, z + 3);
    cyl(context, id + "h2", -13.1, -32, 1.1, z - 1, z + 3);
    const q = qCreatedBy(id + "plate", EntityType.BODY);
    if (z < 0)
    {
        cyl(context, id + "h3", 18.2, 32, 1.1, z - 1, z + 3);
        cyl(context, id + "h4", 18.2, -32, 1.1, z - 1, z + 3);
        cyl(context, id + "h5", -18.2, 32, 1.1, z - 1, z + 3);
        cyl(context, id + "h6", -18.2, -32, 1.1, z - 1, z + 3);
        opBoolean(context, id + "drillCarrier", { "tools" : qUnion([qCreatedBy(id + "h3", EntityType.BODY), qCreatedBy(id + "h4", EntityType.BODY), qCreatedBy(id + "h5", EntityType.BODY), qCreatedBy(id + "h6", EntityType.BODY)]), "targets" : q, "operationType" : BooleanOperationType.SUBTRACTION });
    }
    opBoolean(context, id + "drill", {
                "tools" : qUnion([qCreatedBy(id + "h1", EntityType.BODY), qCreatedBy(id + "h2", EntityType.BODY)]),
                "targets" : q,
                "operationType" : BooleanOperationType.SUBTRACTION });
    paint(context, q, name, col);
    return append(items, { "name" : name, "q" : q });
}

function block(context is Context, id is Id, items is array, name is string, b is array, col) returns array
{
    slab(context, id, b[0], b[1], b[2], b[3], b[4], b[5]);
    paint(context, qCreatedBy(id, EntityType.BODY), name, col);
    return append(items, { "name" : name, "q" : qCreatedBy(id, EntityType.BODY) });
}

function paint(context is Context, q is Query, name is string, col)
{
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : name });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : col });
}

function armData(root is array, tip is array) returns map
{
    const dx = tip[0] - root[0];
    const dy = tip[1] - root[1];
    const n = sqrt(dx * dx + dy * dy);
    return { "root" : root, "d" : [dx / n, dy / n], "len" : n };
}

// spline outline of the arm: wide at the root, slim waist, round to the motor holder
function halfWidth(t) { return tubeHalf(t * 39.46); } function oldHalfWidth(t)
{
    if (t < 0.35)
        return 5 - 1.2 * sin(t / 0.35 * 90 * degree);
    if (t < 0.7)
        return 3.8 - 0.4 * (t - 0.35) / 0.35;
    return 3.4 + 0.1 * (t - 0.7) / 0.3;
}

function arm(context is Context, id is Id, a is map, u0, u1, shrink, z0, z1)
{
    var left = [];
    var right = [];
    for (var k = 0; k <= 6; k += 1)
    {
        const u = u0 + (u1 - u0) * k / 6;
        const h = halfWidth(u / a.len) - shrink;
        const cx = a.root[0] + a.d[0] * u;
        const cy = a.root[1] + a.d[1] * u;
        left = append(left, vector(cx - a.d[1] * h, cy + a.d[0] * h) * millimeter);
        right = append(right, vector(cx + a.d[1] * h, cy - a.d[0] * h) * millimeter);
    }
    var sketch = newSketchOnPlane(context, id + "sketch", {
            "sketchPlane" : plane(vector(0, 0, z0) * millimeter, vector(0, 0, 1), vector(1, 0, 0)) });
    skFitSpline(sketch, "left", { "points" : left });
    skFitSpline(sketch, "right", { "points" : right });
    skLineSegment(sketch, "start", { "start" : left[0], "end" : right[0] });
    skLineSegment(sketch, "end", { "start" : left[6], "end" : right[6] });
    skSolve(sketch);
    extrudeSketch(context, id, z1 - z0);
}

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
    extrudeSketch(context, id, z1 - z0);
}

function extrudeSketch(context is Context, id is Id, depth)
{
    opExtrude(context, id + "extrude", {
                "entities" : qSketchRegion(id + "sketch"),
                "direction" : vector(0, 0, 1),
                "endBound" : BoundingType.BLIND,
                "endDepth" : depth * millimeter });
    opDeleteBodies(context, id + "delete", { "entities" : qCreatedBy(id + "sketch", EntityType.BODY) });
}

function slab(context is Context, id is Id, x0, x1, y0, y1, z0, z1)
{
    fCuboid(context, id, {
                "corner1" : vector(x0, y0, z0) * millimeter,
                "corner2" : vector(x1, y1, z1) * millimeter });
}

function cyl(context is Context, id is Id, x, y, r, z0, z1)
{
    fCylinder(context, id, {
                "bottomCenter" : vector(x, y, z0) * millimeter,
                "topCenter" : vector(x, y, z1) * millimeter,
                "radius" : r * millimeter });
}

// curved arm root: both arm sides flow into the frame edges without a step
function gusset(context is Context, id is Id, a is map, corner is array)
{
    const h = halfWidth(14 / a.len);
    const sx = corner[0] > 0 ? 1 : -1;
    const sy = corner[1] > 0 ? 1 : -1;
    var curves = {};
    for (var side in [1, -1])
    {
        const end = [a.root[0] + a.d[0] * 14 - a.d[1] * h * side, a.root[1] + a.d[1] * 14 + a.d[0] * h * side];
        var key = "side";
        var mid = [corner[0], end[1] - a.d[1] * (end[0] - corner[0]) / a.d[0]];
        var start = [corner[0], mid[1] - sy * 7];
        if (a.d[0] * side * sy > 0)
        {
            key = "face";
            mid = [end[0] - a.d[0] * (end[1] - corner[1]) / a.d[1], corner[1]];
            start = [mid[0] - sx * 6, corner[1]];
        }
        var points = [];
        for (var k = 0; k <= 6; k += 1)
        {
            const t = k / 6;
            const x = (1 - t) * (1 - t) * start[0] + 2 * t * (1 - t) * mid[0] + t * t * end[0];
            const y = (1 - t) * (1 - t) * start[1] + 2 * t * (1 - t) * mid[1] + t * t * end[1];
            points = append(points, vector(x, y) * millimeter);
        }
        curves[key] = points;
    }
    const inX = (corner[0] - sx * 1.5) * millimeter;
    const inY = (corner[1] - sy * 1.5) * millimeter;
    var sketch = newSketchOnPlane(context, id + "sketch", {
            "sketchPlane" : plane(vector(0, 0, 0) * millimeter, vector(0, 0, 1), vector(1, 0, 0)) });
    skFitSpline(sketch, "face", { "points" : curves["face"] });
    skFitSpline(sketch, "side", { "points" : curves["side"] });
    skLineSegment(sketch, "tip", { "start" : curves["face"][6], "end" : curves["side"][6] });
    skPolyline(sketch, "inside", { "points" : [curves["side"][0], vector(inX, curves["side"][0][1]), vector(inX, inY), vector(curves["face"][0][0], inY), curves["face"][0]] });
    skSolve(sketch);
    extrudeSketch(context, id, 7);
}

// landing leg under a motor holder: side outline x end outline, trimmed to the holder and arm
function leg(context is Context, id is Id, a is map, m is array)
{
    const d = vector(a.d[0], a.d[1], 0);
    const w = vector(-a.d[1], a.d[0], 0);
    const c = vector(m[0], m[1], 0) * millimeter;
    // seen from the side: straight outer edge, long curve up into the arm
    var side = newSketchOnPlane(context, id + "sideSketch", {
            "sketchPlane" : plane(c + w * 6 * millimeter, -w, d) });
    skFitSpline(side, "curve", { "points" : [vector(0.5, -12) * millimeter, vector(-1, -8) * millimeter, vector(-4, -4) * millimeter, vector(-9, 0) * millimeter] });
    skPolyline(side, "rest", { "points" : [vector(-9, 0) * millimeter, vector(-9, 0.5) * millimeter, vector(4.5, 0.5) * millimeter, vector(4.5, -12) * millimeter, vector(0.5, -12) * millimeter] });
    skSolve(side);
    opExtrude(context, id + "side", { "entities" : qSketchRegion(id + "sideSketch"), "direction" : -w, "endBound" : BoundingType.BLIND, "endDepth" : 12 * millimeter });
    // seen from the end: both sides curve in to a narrow tip
    var front = newSketchOnPlane(context, id + "endSketch", {
            "sketchPlane" : plane(c - d * 10 * millimeter, d, w) });
    skFitSpline(front, "right", { "points" : [vector(1.6, -12) * millimeter, vector(2, -8) * millimeter, vector(3, -4) * millimeter, vector(4.4, 0) * millimeter] });
    skFitSpline(front, "left", { "points" : [vector(-1.6, -12) * millimeter, vector(-2, -8) * millimeter, vector(-3, -4) * millimeter, vector(-4.4, 0) * millimeter] });
    skLineSegment(front, "tip", { "start" : vector(-1.6, -12) * millimeter, "end" : vector(1.6, -12) * millimeter });
    skPolyline(front, "top", { "points" : [vector(4.4, 0) * millimeter, vector(4.4, 0.5) * millimeter, vector(-4.4, 0.5) * millimeter, vector(-4.4, 0) * millimeter] });
    skSolve(front);
    opExtrude(context, id + "end", { "entities" : qSketchRegion(id + "endSketch"), "direction" : d, "endBound" : BoundingType.BLIND, "endDepth" : 17 * millimeter });
    opDeleteBodies(context, id + "delete", { "entities" : qUnion([qCreatedBy(id + "sideSketch", EntityType.BODY), qCreatedBy(id + "endSketch", EntityType.BODY)]) });
    // trim to the round holder plus the arm behind it
    cyl(context, id + "trimRound", m[0], m[1], 5.7, -13, 1);
    bar(context, id + "trimArm", [m[0] - a.d[0] * 10, m[1] - a.d[1] * 10], m, 9.2, -13, 1);
    opBoolean(context, id + "trim", { "tools" : qUnion([qCreatedBy(id + "trimRound", EntityType.BODY), qCreatedBy(id + "trimArm", EntityType.BODY)]), "operationType" : BooleanOperationType.UNION });
    opBoolean(context, id + "common", { "tools" : qUnion([qCreatedBy(id + "side", EntityType.BODY), qCreatedBy(id + "end", EntityType.BODY), qCreatedBy(id + "trimRound", EntityType.BODY), qCreatedBy(id + "trimArm", EntityType.BODY)]), "operationType" : BooleanOperationType.INTERSECTION });
}

// curved ramp from the top of the motor holder down onto the arm
function ramp(context is Context, id is Id, a is map, m is array)
{
    const d = vector(a.d[0], a.d[1], 0);
    const w = vector(-a.d[1], a.d[0], 0);
    const c = vector(m[0], m[1], 0) * millimeter;
    var sketch = newSketchOnPlane(context, id + "sketch", {
            "sketchPlane" : plane(c + w * 3.4 * millimeter, -w, d) });
    skFitSpline(sketch, "curve", { "points" : [vector(-4.6, 17) * millimeter, vector(-6.3, 12) * millimeter, vector(-9, 9) * millimeter, vector(-12, 8) * millimeter] });
    skPolyline(sketch, "rest", { "points" : [vector(-12, 8) * millimeter, vector(-12, 7) * millimeter, vector(-4.6, 7) * millimeter, vector(-4.6, 17) * millimeter] });
    skSolve(sketch);
    opExtrude(context, id + "extrude", { "entities" : qSketchRegion(id + "sketch"), "direction" : -w, "endBound" : BoundingType.BLIND, "endDepth" : 6.8 * millimeter });
    opDeleteBodies(context, id + "delete", { "entities" : qCreatedBy(id + "sketch", EntityType.BODY) });
}

// Simplified Elyssa, looks only (not part of the collision check). Positions from elyssa_v5.kicad_pcb
function elyssaDetails(context is Context, id is Id)
{
    const chip = color(0.1, 0.1, 0.1);
    const metal = color(0.75, 0.75, 0.78);
    const gold = color(0.9, 0.72, 0.2);
    const cream = color(0.95, 0.93, 0.82);
    const parts = [
        ["ESP32-S3", -4.32, 2.68, 14.98, 21.98, 0.9, chip],
        ["IMU", 1.14, 4.14, -0.99, 1.51, 0.9, chip],
        ["Charger", 0.72, 3.72, -15.43, -12.43, 1.0, chip],
        ["Regulator", -7.18, -4.28, -16.43, -14.83, 1.1, chip],
        ["USB protection", -5.26, -3.66, -1.42, 1.48, 1.1, chip],
        ["MOSFET", -0.84, 0.46, -10.18, -7.28, 1.1, chip],
        ["Diode SS34", -5.53, -2.53, -11.83, -7.23, 2.2, chip],
        ["Inductor", -11.73, -7.73, -17.83, -13.83, 1.8, chip],
        ["Crystal 40 MHz", 6.81, 8.81, 17.79, 20.29, 0.8, metal],
        ["Crystal 32 kHz", -9.11, -7.61, 16.51, 19.71, 0.8, metal],
        ["Qwiic connector", -2.0, 4.0, -34.07, -29.82, 2.9, cream],
        ["Button A", -14.24, -10.21, -11.43, -8.51, 1.6, metal],
        ["Button A cap", -13.1, -11.3, -10.9, -9.1, 2.4, chip],
        ["Button B", -14.25, -10.22, 8.21, 11.13, 1.6, metal],
        ["Button B cap", -13.1, -11.3, 8.8, 10.6, 2.4, chip],
        ["LED 1", -15.35, -13.07, 21.98, 24.03, 0.8, cream],
        ["LED 2", -15.29, -13.03, 18.98, 21.03, 0.8, cream],
        ["LED 3", -15.35, -13.09, 15.98, 18.03, 0.8, cream],
        ["LED 4", -15.35, -13.09, 12.98, 15.03, 0.8, cream],
        ["RGB LED", 13.18, 15.3, -3.93, 0.37, 1.2, cream]];
    for (var i = 0; i < size(parts); i += 1)
    {
        const p = parts[i];
        slab(context, id + ("p" ~ i), p[1], p[2], p[3], p[4], 12.6, 12.6 + p[5]);
        paint(context, qCreatedBy(id + ("p" ~ i), EntityType.BODY), p[0], p[6]);
    }
    for (var k = 0; k < 24; k += 1)
    {
        if (k != 11 && k != 12)
        {
            const y = 27.43 - 2.54 * k;
            slab(context, id + ("pin" ~ k), 14.15, 14.8, y - 0.32, y + 0.32, 12.6, 14.2);
            paint(context, qCreatedBy(id + ("pin" ~ k), EntityType.BODY), "Header pin", gold);
        }
    }
    for (var m = 0; m < 5; m += 1)
    {
        const x = -4.4 + 3.7 * m;
        const top = m % 2 == 0 ? 33.8 : 29.4;
        slab(context, id + ("ant" ~ m), x, x + 0.8, 29.4, 34.4, 12.6, 12.75);
        paint(context, qCreatedBy(id + ("ant" ~ m), EntityType.BODY), "Antenna", gold);
        if (m < 4)
        {
            slab(context, id + ("link" ~ m), x + 0.8, x + 3.7, top, top + 0.6, 12.6, 12.75);
            paint(context, qCreatedBy(id + ("link" ~ m), EntityType.BODY), "Antenna", gold);
        }
    }
}

// optimized arm (topopt.py, compare_frames.py): half width of the tube along the arm
function tubeHalf(u) { const us = [0, 8, 16, 26, 36]; const hs = [4.5, 5.2, 5.4, 5.0, 4.2]; if (u >= 36) return 4.2; var k = 0; while (u > us[k + 1]) k += 1; return hs[k] + (hs[k + 1] - hs[k]) * (u - us[k]) / (us[k + 1] - us[k]); }

// carrier PCB outline from carrier/carrier_outline.py (closed fit spline through the same points)
function carrierPlate(context is Context, id is Id, z) { const p = [[20.8, 32], [19.8, 34.4], [15.5, 34.8], [11.5, 33.2], [0, 30], [-9, 32.6], [-13.1, 34.7], [-18.2, 34.8], [-20.8, 32.5], [-19.5, 29], [-16, 24], [-15, 12], [-14, 0], [-15, -12], [-16, -24], [-19.5, -29], [-20.8, -32.5], [-18.2, -34.8], [-13.1, -34.7], [-9, -32.6], [0, -30], [11.5, -33.2], [15.5, -34.8], [19.8, -34.4], [20.8, -32], [19.8, -28], [17.4, -20], [16.9, -8], [16.9, 8], [17.4, 20], [19.8, 28], [20.8, 32]]; var pts = []; for (var k = 0; k < size(p); k += 1) { pts = append(pts, vector(p[k][0], p[k][1]) * millimeter); } var sketch = newSketchOnPlane(context, id + "sketch", { "sketchPlane" : plane(vector(0, 0, z) * millimeter, vector(0, 0, 1), vector(1, 0, 0)) }); skFitSpline(sketch, "outline", { "points" : pts }); skSolve(sketch); extrudeSketch(context, id, 1.6); }

"""FreeCAD geometry for an inverted DIP socket. All distances in mm.
Import chip_holder without creating document objects, or run as a demo.
"""
import FreeCAD as App
import Part
from math import hypot, isfinite
from operator import index

PITCH = 2.54
WEB = 0.8
FLOOR = 1.6
DEPTH = 7.0
BEVEL = 0.5
END_WALL = 1.2
NOTCH_RADIUS = 0.8
EJECT_DIAMETER = 3.0
DOT_DIAMETER = 1.6
DOT_DEPTH = 0.6
SIDE_MARGIN = 7.95
END_MARGIN = 6.7
LENGTH_ALLOWANCE = 0.44   # extra length beyond one pitch per pin in a row
V = App.Vector


def _wire(points, height):
    vertices = [V(u, v, height) for u, v in points]
    return Part.makePolygon(vertices + vertices[:1])


def _solid(shape):
    if len(shape.Solids) != 1 or not shape.isValid():
        raise RuntimeError("Expected one valid connected solid")
    return shape.Solids[0]


def chip_holder(pins=8, width=8.1, x=0, y=0, z=0, theta=0):
    """Return (conductors, insulator), without touching any FreeCAD document.

    width is the clear distance between opposing contact faces.
    (x,y,z) locates the underside centre. At zero angle the notch faces
    +Y and pin 1 is on the +X side nearest the notch. Positive theta is
    anticlockwise in degrees viewed from +Z. Conductors.Solids[0] is
    pin 1, then down the right row and back up the left.
    """
    pins = index(pins)
    if pins < 2 or pins % 2:
        raise ValueError("pins must be a positive even integer")
    if not all(map(isfinite, (width, x, y, z, theta))) or width <= EJECT_DIAMETER:
        raise ValueError("Use finite dimensions and a width larger than the ejector hole")
    n = pins // 2
    a = width / 2
    b = max((n * PITCH + LENGTH_ALLOWANCE) / 2, EJECT_DIAMETER / 2 + WEB)
    rx, ry = a + SIDE_MARGIN, b + END_MARGIN
    h, w = FLOOR + DEPTH, WEB / 2
    body = Part.makeBox(2*rx, 2*ry, h, V(-rx, -ry, 0))

    def rim(d):
        u, v = a+d, b+d
        return _wire([(-u,-v), (u,-v), (u,v), (-u,v)], h-BEVEL+d)

    entry = Part.makeLoft([rim(0), rim(BEVEL)], True, True)
    pocket = Part.makeBox(2*a, 2*b, DEPTH-BEVEL, V(-a,-b,FLOOR)).fuse(entry)
    body = body.cut(pocket)
    body = body.cut(Part.makeCylinder(EJECT_DIAMETER/2, FLOOR+1, V(0,0,-0.5)))
    body = body.cut(Part.makeCylinder(NOTCH_RADIUS, DEPTH+1, V(0,b,FLOOR)))
    mark = Part.makeCylinder(DOT_DIAMETER/2, DOT_DEPTH+1, V(a+1.45,b+3.2,h-DOT_DEPTH))

    # Number the dividers from -Y to +Y. Their slopes vary uniformly
    # from -1 to +1. Offset each side normally to keep the web constant.
    def edge(j, sign):
        slope = (2*j-n)/(n-2) if n > 2 else 0.0
        v = (j-n/2)*PITCH + sign*w*hypot(1, slope)
        return [(a,v), (rx,v+SIDE_MARGIN*slope)]

    def outline(i):
        end = b + END_WALL
        lower = edge(i, 1) if i else [(a,-end),(w,-end),(w,-ry),(rx,-ry)]
        upper = edge(i+1, -1) if i+1 < n else [(a,end),(w,end),(w,ry),(rx,ry)]
        return lower + upper[::-1]

    contacts = []
    for side, order in [(1, reversed(range(n))), (-1, range(n))]:
        for i in order:
            points = [(side*u,v) for u,v in outline(i)]
            block = Part.Face(_wire(points, FLOOR)).extrude(V(0,0,DEPTH))
            contacts.append(_solid(block.cut(pocket).removeSplitter()))

    # Subtract before marking so the dimple remains empty.
    for contact in contacts:
        body = body.cut(contact)
    insulator = _solid(body.removeSplitter())
    contacts[0] = _solid(contacts[0].cut(mark))
    conductors = Part.Compound(contacts)
    placement = App.Placement(V(x,y,z), App.Rotation(V(0,0,1), theta))
    for shape in (conductors, insulator):
        shape.Placement = placement.multiply(shape.Placement)
    return conductors, insulator


def show_test(conductors, insulator):
    """Display just two material objects in a dedicated test document."""
    doc = App.listDocuments().get("ChipHolderTest")
    if doc is None:
        doc = App.newDocument("ChipHolderTest")
    App.setActiveDocument(doc.Name)
    for name, shape, colour in [
        ("Conductors", conductors, (0.21,0.26,0.30)),
        ("Insulator", insulator, (1.0,1.0,1.0))
    ]:
        obj = doc.getObject(name) or doc.addObject("Part::Feature", name)
        obj.Shape = shape
        if App.GuiUp:
            obj.ViewObject.ShapeColor = colour
            obj.ViewObject.DisplayMode = "Flat Lines"
    doc.recompute()
    if App.GuiUp:
        import FreeCADGui as Gui
        view = Gui.activeDocument().activeView()
        view.viewAxonometric()
        view.fitAll()


if __name__ == "__main__":
    conducting, insulating = chip_holder()
    show_test(conducting, insulating)

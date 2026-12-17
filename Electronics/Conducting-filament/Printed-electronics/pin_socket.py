"""Pin socket and horizontal conducting spring strip, in millimetres.
Call reset_strip() once at the start of a circuit. pin_socket() returns
the two socket solids and extends the separate strip. spring_strip()
returns a copy for displaying or slicing. The first call adds two spares.
The tapered foot goes into the deeper seat on the +Y side of each socket.
"""
import FreeCAD as App
import Part
from math import isfinite
V = App.Vector

PITCH = 2.54
PIN = 0.60
CORE = 1.74
SIDE_WALL = 0.80
LENGTH = 6.4
HEIGHT = 9.2
FLOOR = 0.8
BORE = 0.94                 # X width
FRONT = -PIN/2
BACK = 1.60                 # rear face of bore
SEAT = 2.8                  # pin stops here
ROOT = 1.2                  # bottom of foot
FOOT = 1.0                  # foot length in Y
PRESS = 0.04                # nominal interference in Y only
CLEARANCE = 0.25            # total clearance across the slot
LEAF_WIDTH = BORE - CLEARANCE
LEAF_THICKNESS = 0.45       # along Y
DEFLECTION = 0.12           # designed interference with square pin
TAB = 0.40                  # one narrow line at the foot
TAB_LENGTH = 0.8
RAIL = 2.0
SPARES = 2
_strip = None
_count = 0


def _box(width, y0, y1, z0, z1):
    return Part.makeBox(width, y1-y0, z1-z0, V(-width/2,y0,z0))


def _one(shape):
    shape = shape.removeSplitter()
    if len(shape.Solids) != 1 or not shape.isValid():
        raise ValueError("Expected one valid solid. Check socket dimensions.")
    return shape.Solids[0]


def _spring(travel=0.0, seated=False, flat=False):
    # Side profile extruded across X. For the optional assembly illustration
    # only, compress the foot and shift the nose by the specified travel.
    f = BACK-FOOT + (PRESS if seated else 0)
    tip = FRONT+PIN-DEFLECTION+travel
    t = LEAF_THICKNESS
    shoulder = SEAT+0.2
    nose = HEIGHT-1.6
    top = HEIGHT-0.2
    lip = tip+0.40
    yz = [(f+0.2,ROOT),(BACK-0.2,ROOT),(BACK,ROOT+0.2),
          (BACK,SEAT),(f+t,SEAT),(f+t,shoulder),
          (tip+t,nose),(tip+t,nose+0.4),(lip+t,top),
          (lip,top),(tip,nose+0.4),(tip,nose),(f,shoulder),
          (f,ROOT+0.2)]
    if flat:
        pts = [V(PITCH/2 + y - (BACK-FOOT/2), RAIL+TAB_LENGTH+z-ROOT, 0)
               for y,z in yz]
        return _one(Part.Face(Part.makePolygon(pts+pts[:1])).extrude(V(0,0,LEAF_WIDTH)))
    pts = [V(-LEAF_WIDTH/2,y,z) for y,z in yz]
    return _one(Part.Face(Part.makePolygon(pts+pts[:1])).extrude(V(LEAF_WIDTH,0,0)))


def _pieces():
    if not (0 < CORE < PITCH and PITCH < CORE+2*SIDE_WALL <= 2*PITCH-CORE+1e-9
            and PIN < BORE < CORE and 0 < LEAF_WIDTH < BORE
            and 0 < DEFLECTION < PIN and 0 <= PRESS < 0.2
            and 0 < TAB <= FOOT-0.4):
        raise ValueError("Check row spacing, pin, spring or tab dimensions.")
    half = LENGTH/2
    blank = _box(CORE,-half+SIDE_WALL,half,FLOOR,HEIGHT)
    # U-shaped jacket, open at +Y, with insulating sole below.
    jacket = _one(_box(CORE+2*SIDE_WALL,-half,half,0,HEIGHT).cut(blank))
    cavity = _box(BORE,FRONT,BACK,SEAT,HEIGHT+1)
    mortise = _box(BORE,BACK-FOOT+PRESS,BACK,ROOT,SEAT+0.1)
    body = _one(blank.cut(cavity.fuse(mortise)))
    return body, jacket


def reset_strip():
    """Start a new batch. Previously returned copies remain unchanged."""
    global _strip, _count
    _strip, _count = None, 0


def spring_count():
    return _count


def spring_strip(x=0, y=0, z=0):
    """Copy of the current strip with its lower left rail corner at x,y,z."""
    if _strip is None:
        raise ValueError("Build at least one pin socket first")
    result = _strip.copy()
    result.translate(V(x,y,z))
    return result


def _unit():
    # Extrude the bending profile directly from the bed.
    leaf = _spring(flat=True)
    rail = Part.makeBox(PITCH,RAIL,LEAF_WIDTH)
    neck = Part.makeBox(TAB,TAB_LENGTH,LEAF_WIDTH,V((PITCH-TAB)/2,RAIL,0))
    return _one(rail.fuse(neck).fuse(leaf))


def _append():
    global _strip, _count
    block = _unit()
    strip, n = _strip, _count
    for _ in range(1 if n else 1+SPARES):
        unit = block.copy()
        unit.translate(V(n*PITCH,0,0))
        strip = unit if strip is None else _one(strip.fuse(unit))
        n += 1
    _strip, _count = strip, n


def pin_socket(x=0, y=0, z=0, theta=0):
    """Return (fixed conductor, insulator) as two solids.
    Base centre and pin axis are at x,y. Degrees anticlockwise from +Y
    when viewed from above. For theta=0 step neighbouring sockets along X
    by PITCH. Fuse their insulators and keep conductors independent.
    """
    if not all(map(isfinite,(x,y,z,theta))):
        raise ValueError("Use finite coordinates and angle")
    conductor, jacket = _pieces()
    p = App.Placement(V(x,y,z),App.Rotation(V(0,0,1),theta))
    for shape in (conductor,jacket):
        shape.Placement = p.multiply(shape.Placement)
    _append()
    return conductor, jacket


def show_test(conducting, insulating):
    doc = App.listDocuments().get("PinSocketTest") or App.newDocument("PinSocketTest")
    App.setActiveDocument(doc.Name)
    for name, shape, colour in [("Conductor",conducting,(0.21,0.26,0.30)),
                                ("Insulator",insulating,(1.0,1.0,1.0)),
                                ("SpringStrip",spring_strip(5,0,0),(0.21,0.26,0.30))]:
        obj = doc.getObject(name) or doc.addObject("Part::Feature",name)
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
    reset_strip()
    conducting, insulating = pin_socket()
    show_test(conducting, insulating)


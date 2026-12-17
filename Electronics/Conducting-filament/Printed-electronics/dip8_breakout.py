"""DIP-8 with eight sockets and a separate spring strip. Run DIP8Breakout.FCMacro
from the same directory, or import breakout() from FreeCAD Python.
Dimensions in mm. Notch at +Y, pin 1 upper right as seen from +Z.
"""
import FreeCAD as App
import Part
import chip_holder as chip
import pin_socket as jack
from itertools import combinations

V = App.Vector
WIDTH = 8.1  # separation of contact faces, not the nominal lead centres


def socket_positions(width=WIDTH):
    """Pin order. The open +Y end of each terminal faces the chip."""
    d = jack.PITCH/2
    a = width/2 + chip.SIDE_MARGIN + jack.LENGTH/2
    b = (4*chip.PITCH + chip.LENGTH_ALLOWANCE)/2 + chip.END_MARGIN + jack.LENGTH/2
    return [(d,b,180), (a,d,90), (a,-d,90), (d,-b,0),
            (-d,-b,0), (-a,-d,-90), (-a,d,-90), (-d,b,180)]


def join(a,b):
    union = a.fuse(b).removeSplitter()
    if len(union.Solids) != 1 or not union.isValid():
        raise ValueError("Failed to join parts into one valid solid")
    return union.Solids[0]


def breakout(x=0, y=0, z=0, theta=0, width=WIDTH):
    """Return the conducting compound (pin order) and insulating solid.
    Rotate anticlockwise about +Z in degrees, then place the base centre.
    """
    contacts, carrier = chip.chip_holder(pins=8, width=width)
    paths = []
    for i, (u,v,angle) in enumerate(socket_positions(width)):
        terminal, shell = jack.pin_socket(u,v,0,angle)
        paths.append(join(contacts.Solids[i], terminal))
        carrier = join(carrier, shell)
    for a,b in combinations(paths,2):
        if a.distToShape(b)[0] < chip.WEB-1e-6:
            raise ValueError("Insufficient conductor separation")
    for path in paths:
        if path.common(carrier).Volume > 1e-6:
            raise ValueError("Conductor overlaps insulation")
    conductors = Part.Compound(paths)
    pose = App.Placement(V(x,y,z),App.Rotation(V(0,0,1),theta))
    for shape in (conductors, carrier):
        shape.Placement = pose.multiply(shape.Placement)
    return conductors, carrier


def show(conductors, carrier, springs=None):
    """Accept either the two circuit shapes or those shapes plus a strip.
    Keep the strip separate from the circuit even if built at the origin.
    """
    if springs is None:
        springs = jack.spring_strip()
    springs = springs.copy()
    box, board = springs.BoundBox, carrier.BoundBox
    if box.intersect(board):
        springs.translate(V(board.Center.x-box.Center.x,
                            board.YMin-3.4-box.YMax, -box.ZMin))
    doc = App.listDocuments().get("DIP8Breakout") or App.newDocument("DIP8Breakout")
    App.setActiveDocument(doc.Name)
    for name,shape,colour in [('Conductors',conductors,(0.21,0.26,0.30)),
                              ('Insulator',carrier,(1.0,1.0,1.0)),
                              ('SpringStrip',springs,(0.21,0.26,0.30))]:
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
    return doc


if __name__ == "__main__":
    jack.reset_strip()  # only once per circuit, even with multiple subassemblies
    conducting, insulating = breakout()
    show(conducting, insulating, jack.spring_strip())

DIP-8 breakout | revision 2

Unzip the folder and run DIP8Breakout.FCMacro in FreeCAD. Keep the three
Python modules beside it. The circuit is defined in dip8_breakout.py.
Its breakout() function returns the conducting compound in pin order,
then the insulating solid. Open DIP8-strip.html locally for a preview.

The pocket is for an inverted DIP-8 with sprung leads, 2.54 mm pitch,
8.10 mm between contact faces, 10.60 mm long, 7 mm deep. Check the actual
part before printing. A bare SOIC ATtiny412 will not fit. An adaptor's
board and leads must also fit the pocket and make contact.

Load Conductors.stl and Insulator.stl together as parts of ONE object.
Preserve their relative XYZ origins. The conductor starts at Z=0.8 mm.
Do not drop it separately to the bed. The white insulating sole faces
down. Assign conducting filament to Conductors and ordinary filament to
Insulator. Print SpringStrip.stl as a separate conducting part, flat on the bed.
Its origin is independent of the two circuit files. Check the slicer
preview for the 0.40 mm breakaway necks, 0.45 mm flexures and 0.69 mm
strip thickness. Test the fit before printing a batch.

For one socket and three springs run PinSocket.FCMacro. For the full
breakout run DIP8Breakout.FCMacro. Each makes three material/part objects.

For custom circuits in FreeCAD Python, with this folder on sys.path:
    import pin_socket as jack
    jack.reset_strip()  # once per complete circuit
    conductor, jacket = jack.pin_socket()
    conductor2, jacket2 = jack.pin_socket(2.54, 0, 0, 0)
    strip = jack.spring_strip()  # snapshot with four springs
    Part.show(strip)  # after importing Part, in a separate print document

The strip grows from its left end towards +X with fixed pitch. Each
successful call adds one spring plus two spares on the first call only.
Repeat spring_strip() to retrieve the latest geometry. In a custom assembly
pass x,y,z to spring_strip() to place its lower left corner clear of the
circuit. The 0.25 mm clearance applies across the 0.94 mm bore. The foot
still has nominal 0.04 mm interference in the other direction.

Viewed from above with notch at the top (+Y), the external sockets are
top left to right     8  1
right top to bottom   2  3
bottom left to right  5  4
left top to bottom    7  6

Snap each spring off the strip, trim the stub flush and slide its tapered foot into
the deeper seat on the chip side of the hole, foot first. The spring bows away from the chip. The external pins are
0.60 mm square. Fit and flexure have not been tested in filament.

Before fitting the IC, measure all eight paths from the inserted external
pins to the corresponding pocket faces. Check isolation between all pairs.
Check voltage drop under load at the chip contacts before programming.

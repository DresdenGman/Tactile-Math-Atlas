"""Touch-guided scripts. Spoken by eSpeak NG when that program is installed.

Each script says the plate is a prototype. Nothing here is a test result.
"""

from __future__ import annotations

_END = "This plate is a prototype. It has not been tested with students."


def _s(body: str) -> str:
    return body.strip() + "\n\n" + _END + "\n"


SCRIPTS = {
    "legend": _s(
        """
This is the legend. It teaches the textures used on every other plate.
Hold the plate with the notch on the near edge, toward you, a little to the right.
The clipped corner is then the far right corner.
At the near left, a round dome is the home mark. It is on every full plate.
Just above that dome, braille reads: legend. Above the braille, the large print reads LEGEND.
The empty square at the far left is a label window. The inside is flat on purpose, so a sticker or a tag can be added later. Nothing is fixed there now.
To the right of the window is a raised bar exactly twenty millimeters long, with the large print 20 beside it.
In the middle are the textures, each with a braille name.
The low flat bar is the axis.
The taller smooth cord is the main curve.
The separate round beads are a second curve, so two graphs can share a plate.
The short crossbars, like a ladder, are a third line. On the exponential plate that ladder is the mirror line.
The round dome in the last row is the origin, where the axes cross.
The pointed cone is a special point: a place a tangent touches, or a zero.
The left edge has two dovetail slots and the right edge has two tongues. Tongues fit the next plate's slots. Any full plate fits any other. A suggested order is in the project notes.
"""
    ),
    "linear": _s(
        """
This is the linear plate. The large print reads LINEAR. The braille reads: linear.
Hold it the same way as the legend: notch toward you, clipped corner far right.
Find the origin, the round dome where the two axes cross. That point is zero on both axes.
The smooth cord through the dome is the line y equals x.
From the origin, the cord goes up as you move right, and down as you move left.
It is a straight cord, not a curve. The slope is one, and because the scales match, it feels like a diagonal.
Raised ticks cross the axes. Where a number fit without touching the cord, it is in braille, without a number sign. On these graphs the number sign is left off on purpose, which is the usual rule for a graph that uses more than one quadrant. Zero is the dome, not a written digit.
The arrow at the right end of the horizontal axis points toward greater x. The arrow at the far end of the vertical axis points toward greater y.
A separate tone file plays the same line. Time moves from left to right. Pitch goes up as the cord goes up.
"""
    ),
    "quadratic": _s(
        """
This is the quadratic plate. Large print: QUADRATIC. Braille: quadratic.
The cord is y equals x squared. It sits on the origin dome and rises on both sides.
Start at the dome. Move left. The cord leaves the axis and climbs. Come back to the dome and move right. It climbs the same way. The two sides match. That symmetry is the even shape of a square.
The bottom is flat compared with the steep ends. The flat place is the minimum, and it is the origin.
The cord never goes below the horizontal axis.
Ticks mark units. Braille numbers, where they fit, have no number sign.
The tone file is the same parabola: pitch is low at the middle and rises toward either end, because the file plays from left to right.
"""
    ),
    "cubic": _s(
        """
This is the cubic plate. Large print: CUBIC. Braille: cubic.
The cord is y equals x cubed.
Start at the origin dome. Just there, the cord is flatter than it is at the ends. That flat passage is the inflection: the bend changes side.
Move right. The cord rises, slowly at first, then steeply. Move left from the origin. The cord falls, slowly at first, then steeply. The left side is the right side turned over. The function is odd.
Unlike the parabola, this cord does go below the axis.
The tone file follows the cord from left to right: pitch falls on the left of the origin, levels through the dome, then rises.
"""
    ),
    "frame": _s(
        """
This is the swap frame. Large print: SWAP FRAME. Braille: frame.
The middle of the plate is a shallow bay. A function tile drops into it.
Three round pins stand in the bay. Each tile has three holes. The tile's clipped corner matches the clipped corner of the bay, so the tile only sits one way: braille toward you.
The fit clearance was drawn for a 0.4 millimeter nozzle and has not been checked on a real printer. If a tile is tight, do not sand the braille. The notes explain the clearance.
The tiles in this set are linear, quadratic, cubic, and sine. Swap them to feel how the cord changes while the frame stays put.
There is no tone file for the empty frame. Each tile has its own.
"""
    ),
    "trig": _s(
        """
This is the sine and cosine plate. Large print: SINE COSINE. Braille: sine cosine.
Two waves share the axes. The smooth cord is sine. The beaded line is cosine.
A key near the far edge repeats that: a short cord with the braille word sine, and short beads with the braille word cosine.
Start at the origin dome. The smooth cord passes through the dome. At that point sine is zero, and it is climbing if you move right.
The beads do not pass through the dome. At the origin, cosine is one, so the beads are at the top of the wave.
Move right along the smooth cord. It rises, then falls through the axis, then rises again at the right edge. One full period is the width of the window, from negative pi to pi. The braille at the ends reads minus p i, and p i.
The beaded wave is the same shape, shifted. Where the cord crosses zero, the beads are at a peak or a pit, and the other way around.
The tone file plays the smooth sine first, then the beaded cosine. Pitch follows the wave. A soft noise means the wave is below the axis.
"""
    ),
    "exp_log": _s(
        """
This is the exponential and logarithm plate. Large print: EXP AND LOG. Braille: exp and log.
Three textures share the window. The smooth cord is the exponential, e to the x. The beads are the natural log, only on the right of the vertical axis, where x is positive. The ladder of crossbars is the straight line y equals x. The key calls that ladder rule.
The scales match, so the ladder really is the mirror line. Where you can feel both the cord and the beads, they are reflections of each other across the ladder.
The exponential is always above the horizontal axis. It climbs and leaves through the top of the window. The log crosses the horizontal axis at x equals 1, and it falls as you move left toward the vertical axis. It is not drawn for negative x.
The tone file plays the exponential, then the log, then the mirror line.
"""
    ),
    "tangent": _s(
        """
This is the tangent plate. Large print: TANGENT. Braille: tangent.
The smooth cord is the parabola y equals x squared. The ladder is a straight line, the tangent at x equals 1.
Find the cone. That point is where the ladder touches the cord. They meet at one place and do not cross there. The value is 1, and the slope of the ladder is 2, because the derivative of x squared is 2 x, and x is 1.
Trace the cord. It is curved. Trace the ladder. It is straight, and it keeps that same steepness on both sides of the cone.
The key names them: curve, and slope.
The tone file plays the parabola first, then the straight tangent.
"""
    ),
    "normal": _s(
        """
This is the normal plate. Large print: NORMAL. Braille: normal.
Three bell curves share a center at the origin. They are normal densities, not sketches.
The hatched curve is the narrow one. Braille in the key: half. That is sigma 0.5. It is the tall peak.
The smooth cord is sigma 1. Braille in the key: one.
The beads are the wide one. Braille in the key: wide. That is sigma 1.5. The peak is lower, and the tails reach farther.
All three are highest at the center and fall off on both sides. A smaller sigma is a taller, tighter bell. The area under each curve is the same, but a finger cannot add that area up. What you can feel is the height and the spread.
The tone file plays half, then one, then wide. The tall bell swings through a larger pitch range.
"""
    ),
    "binomial": _s(
        """
This is the binomial plate. Large print: BINOMIAL. Braille: binomial.
Eleven blocks stand in a row. They are the probabilities for the number of heads in ten fair coins, from zero heads up to ten.
Run a finger across the tops. The middle blocks are tall. The blocks at both ends are short. The tallest is five, the middle.
In front of the blocks, braille numbers with a number sign mark zero, five, and ten. This plot sits in one quadrant, so the number sign stays.
Behind the blocks, a smooth cord traces a normal bell with the same center and the same spread. The cord is a line on the plate, not a wire in the air. Its high point lines up with the tallest block.
The tone file plays the eleven probabilities as separate notes, left to right. Higher probability, higher pitch.
"""
    ),
    "paraboloid": _s(
        """
This is the paraboloid. Large print: PARABOLOID. Braille: paraboloid.
It is a bowl. The function is z equals x squared plus y squared.
Start at the rim and move toward the middle. The surface falls. The lowest point is the center. That is the minimum, at zero.
Every direction away from the center climbs. The corners of the patch are the highest.
A post at the near left of the surface is a height gauge. Raised rings mark about one third of the height, two thirds, and the top. The center of the bowl is as low as the floor beside the post. The rim is about as high as the top ring. The vertical scale is stretched so the bowl is deep enough to feel. It is not the same scale as the width.
The tone file is one slice through the middle, the parabola you get by holding y at zero.
"""
    ),
    "saddle": _s(
        """
This is the saddle. Large print: SADDLE. Braille: saddle.
The function is z equals x squared minus y squared.
Find the cone. It sits on the pass in the middle. That point is not a peak and not a pit.
From the cone, two opposite directions climb, and the other two descend. The high corners and the low corners alternate around the edge.
If you trace a path that stays high, you are on the ridge. If you trace a path that falls away, you are in the channel. Both paths cross at the cone.
The post at the near left is the height gauge, with rings, same idea as on the bowl.
The tone file is the slice through the middle of the patch.
"""
    ),
    "wave": _s(
        """
This is the wave. Large print: WAVE. Braille: wave.
The function is z equals sine of x, times cosine of y.
Trace a row from left to right, about halfway back. You should feel a rise and a fall, like the sine cord on the trig plate.
Move one valley farther from you and trace again. The rise and the fall have swapped. Peaks and pits alternate across the patch.
There is no single high point. There is a grid of them.
The post at the near left gauges the height from a pit floor to a peak.
The tone file is the slice closest to y equals zero, which is a sine wave.
"""
    ),
    "zeta_line": _s(
        """
This is the zeta line. Large print: ZETA LINE. Braille: zeta line.
The cord is the size of the Riemann zeta function along the critical line, the numbers one half plus i t, for t from 10 to 40.
When the cord comes down to the horizontal axis, zeta is zero there. A cone marks each of those dips. In this window there are six cones. They are the first six zeros on the critical line.
Between the cones the cord rises into hills. The hills are not the same height. That unevenness is part of the function, not a printing flaw.
Braille numbers along the axis, with a number sign, mark 10, 20, 30, and 40. This plot is a one-quadrant graph of a magnitude, so the number sign is kept.
The vertical scale is fit to the window. A hill that feels twice as tall is about twice the modulus, within that scaling.
The tone file follows the cord from t equals 10 to t equals 40. Pitch drops toward each cone. This is a picture. It is not a proof about where the zeros lie.
"""
    ),
    "zeta_surface": _s(
        """
This is the zeta surface. Large print: ZETA SURFACE. Braille: zeta surface.
The patch is part of the critical strip. Left to right is the real part, sigma, from near 0 to near 1. Near to far is the imaginary part, t, from 12 to 30.
Height is not the raw size of zeta. It is a logarithm of one plus that size, stretched to about twelve millimeters. The logarithm keeps the trenches feelable. Without it, the peaks would swamp them.
The trenches that run across the middle of the patch are the zeros on the critical line. Your finger drops into a trench and climbs out the other side.
The pole of zeta, at 1, is outside this window on purpose.
The post at the near left gauges the compressed height, not a raw modulus.
The tone file is one left-to-right slice through the middle of the strip. The plate is a visualization.
"""
    ),
    "tile_linear": _s(
        """
This is the linear tile. It drops into the swap frame. The clipped corner of the tile matches the clipped corner of the bay, and the braille faces you.
Braille reads: linear.
The cord is y equals x, the same identity line as the full linear plate, on a smaller window.
Three holes take the three pins. Do not force a tile that does not sit flat.
The tone file is the same line, left to right.
"""
    ),
    "tile_quadratic": _s(
        """
This is the quadratic tile, for the swap frame. Braille reads: quadratic.
The cord is y equals x squared. It bottoms on the axis and rises on both sides, the same parabola as the full plate, in a smaller window.
Swap it with the linear tile to feel a straight cord become a curve.
"""
    ),
    "tile_cubic": _s(
        """
This is the cubic tile, for the swap frame. Braille reads: cubic.
The cord is y equals x cubed. It flattens through the origin and steepens at both ends, falling on the left and rising on the right.
"""
    ),
    "tile_sine": _s(
        """
This is the sine tile, for the swap frame. Braille reads: sine.
The cord is one period of sine, from negative pi to pi. It crosses the axis at the origin, rises to the right, and falls to the left.
Cosine is not a separate tile. Both waves are on the full trig plate.
"""
    ),
}

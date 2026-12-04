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
Raised ticks cross the axes one unit apart. On the horizontal axis, braille marks minus 2, minus 1, 1, and 2, without a number sign. On these graphs the number sign is left off on purpose, which is the usual rule for a graph that uses more than one quadrant. The vertical axis has ticks at minus 1 and 1 but no braille numbers, because there was no clear room for them. Minus 2 and 2 fall at the very ends of the vertical axis, so they get no tick. Zero is the dome, not a written digit.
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
Ticks mark units. On the horizontal axis, braille marks minus 2 and 2. The ticks at minus 1 and 1 have no number, because there was no clear room. On the vertical axis, braille marks 2. The tick at 1 has no number, and 4 falls at the top end of the axis, where there is no tick. These braille numbers have no number sign.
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
Move right along the smooth cord. It rises, then falls through the axis, then rises again at the right edge. One full period is the width of the window, from negative pi to pi. Just above the left end, braille reads minus p i. The right end, at pi, has the arrowhead and no braille, because there was no room for it.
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
Ticks mark units. Braille marks minus 1 on the horizontal axis and 1 on the vertical axis. The ticks at x equals 1, and at y equals minus 1 and 2, have no number, because there was no clear room for them.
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
On the vertical axis, braille marks 2. The tick at y equals 4, and the tick at x equals 2, have no number, and the cone has no braille word beside it, because there was no clear room.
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
The horizontal axis runs from t equals 10 at the left end to t equals 40 at the right end, with ticks at 20 and 30. None of these numbers is written in braille on this plate. 10 and 40 are the ends of the axis, and there was no clear room for 20 and 30. The cones are where to count from.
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
    "integral": _s(
        """
This is the integral plate. Large print: INTEGRAL. Braille: integral.
The smooth cord is y equals x squared, the same parabola shape as the quadratic plate, on a taller window.
Under the cord, from x equals 0 to x equals 4, a field of raised dots fills the area down to the horizontal axis, including where the area is thin. In the empty upper left, the large print reads AREA and the braille reads: area. That names the dots. There is no separate unlabeled sample of the texture.
Two cones sit on the axis at the ends of that interval.
Ticks on the horizontal axis are one unit apart, at 1, 2, 3, and 4. Only 1 has a braille number. There was no clear room for 2, 3, and 4, so count the ticks from 1. The cones sit on 0 and 4. On the vertical axis, braille marks 4, 8, and 16.
The exact area is 64 thirds, about 21.3. A finger cannot add the dots up to that number. The dots show where the area is.
The vertical scale is fit to the window, so the cord is steeper than it would be if the scales matched.
The tone file plays the cord from left to right, then the running total of the area, which climbs from 0 to 64 thirds.
This is the area picture from AP Calculus Unit 6, Integration and Accumulation of Change. Unit 8 uses that area again.
"""
    ),
    "riemann_left": _s(
        """
This is the left sum. Large print: LEFT SUM. Braille: left sum.
The smooth cord is y equals x squared, the same curve as the integral plate, in the same window.
Four rectangles stand on the axis from 0 to 4, with a gap between them you can feel. Each one takes its height from the left end of its interval. The true heights are 0, 1, 4, and 9. The first interval is an open frame, not a filled block, because the height there is zero. The top of the frame sits above the cord, with domes along that rail, so the interval is not hidden under the curve. A filled rectangle shorter than 6 millimeters is drawn at 6. Each filled rectangle is at least 3 millimeters taller than the one before it, so the height-1 and height-4 rectangles are a little taller than the true values. The cord is round and taller than the flat tops.
The rectangles are flat on top. The cord is round and taller. Where the cord rises above a flat top, the rectangle is under the curve.
Ticks on the horizontal axis are one unit apart, at 1, 2, 3, and 4, one at each rectangle edge. Only 1 has a braille number. There was no clear room for 2, 3, and 4, so count from 1. On the vertical axis, braille marks 4, 8, and 16.
The sum of the four areas is 14. The exact area on the integral plate is 64 thirds, about 21.3, so this sum is short.
The tone file plays the cord, then four notes for the four heights.
This is a left Riemann sum, AP Calculus Unit 6, topic 6.2, Approximating Areas with Riemann Sums.
"""
    ),
    "riemann_right": _s(
        """
This is the right sum. Large print: RIGHT SUM. Braille: right sum.
Same cord, y equals x squared, from 0 to 4. Four flat rectangles, with a gap between them. This time the height comes from the right end of each interval: 1, 4, 9, and 16. A filled rectangle shorter than 6 millimeters is drawn at 6, so the first one is a little taller than the true height 1. Each filled rectangle is at least 3 millimeters taller than the one before it.
The cord is still the round line. The rectangles are the flat blocks. Because the curve is climbing, each flat top is above the cord on that interval, except where they meet at the right edge.
As on the left sum, the horizontal ticks are at 1, 2, 3, and 4, and only 1 has a braille number; there was no clear room for 2, 3, and 4. The vertical axis is marked 4, 8, and 16.
The sum is 30, which is more than 64 thirds. The left plate was short. This one is tall.
The tone file plays the cord, then the four heights.
AP Calculus Unit 6, topic 6.2.
"""
    ),
    "riemann_mid": _s(
        """
This is the midpoint sum. Large print: MID SUM. Braille: mid sum.
Same cord and same four intervals, with a gap between the rectangles. The height of each flat rectangle is the value in the middle of the interval: at 0.5, 1.5, 2.5, and 3.5. Those heights are 0.25, 2.25, 6.25, and 12.25. A filled rectangle shorter than 6 millimeters is drawn at 6, and each filled rectangle is at least 3 millimeters taller than the one before it, so the first two are a little taller than those true heights.
As on the left sum, the horizontal ticks are at 1, 2, 3, and 4, and only 1 has a braille number; there was no clear room for 2, 3, and 4. The vertical axis is marked 4, 8, and 16.
The sum is 21. The exact area is 64 thirds, about 21.3, so this one lands close.
Trace a flat top and then the cord. The cord is above the flat top on one side of the sample and below it on the other.
The tone file plays the cord, then the four heights.
AP Calculus Unit 6, topic 6.2.
"""
    ),
    "polar_cardioid": _s(
        """
This is the cardioid. Large print: CARDIOID. Braille: cardioid.
This plate is a polar graph. The origin dome is the pole. Two low rings sit at r equals 1 and r equals 2. Eight low spokes run out from the pole, one every 45 degrees. The rings and the spokes are thinner and shorter than the cord.
Theta 0 is the ray to the right. Angles increase counterclockwise. 90 degrees is the ray pointing away from you. Braille numbers mark 0 and 180. 90 and 270 do not get numbers. Each would have to sit straight past the end of its own spoke, and there is no room there: 90 would sit on the scale bar, and 270 would run into the space kept clear above the title. The spokes are still there.
The tall cord is r equals 1 plus cosine theta. At the right, r is 2, the outer ring. At the far ray, r is 1. At the left, r is 0, so the cord comes into the pole and makes a cusp.
The tone file plays the radius as the angle goes from 0 to a full turn. Pitch follows r. It is not a left-to-right sweep of x.
AP Calculus BC, Unit 9, Parametric Equations, Polar Coordinates, and Vector-Valued Functions, topic 9.7. Calculus AB does not include this unit.
"""
    ),
    "polar_rose": _s(
        """
This is the rose. Large print: ROSE. Braille: rose.
Same kind of polar grid as the cardioid: two low rings, at one half and at 1, and eight low spokes. The cord is taller than the grid. Theta 0 is to the right. As on the cardioid, braille numbers mark 0 and 180 only; there is no room for 90 and 270 past the ends of their spokes.
The cord is r equals cosine of 2 theta. It has four petals, one along each axis direction. Between petals the cord passes through the pole. When the formula gives a negative r, the point is drawn in the opposite direction. That is the usual polar rule, and it is why the petals sit on the axes.
The tone file plays r against the angle. A negative r is the noisy part of the tone, the same sign cue as a negative y on the other plates.
AP Calculus BC, Unit 9, topic 9.7.
"""
    ),
    "parametric": _s(
        """
This is the parametric plate. Large print: PARAMETRIC. Braille: parametric.
The cord is a circle: x equals cosine t, y equals sine t, as t runs from 0 to 2 pi.
Find the bead on the right, at (1, 0). That is the start, t equals 0. The x axis ends in an arrowhead right beside the bead. Just above that arrowhead, to the right of the bead, the braille reads: start.
Four arrows sit just outside the cord. They point along the trip, counterclockwise: up on the right, left at the far side, down on the left, and right at the near side.
Ticks cross the axes at minus 1 and 1. Only the tick at y equals 1, at the far side, has a braille number. There was no clear room for the other three.
A vertical line through the circle meets the cord twice, so this curve is not a function of x. That is why it is drawn as a parametric curve.
The tone file does not sweep left to right. Time follows t, and pitch follows y. Left to right would play the top and the bottom on top of each other.
AP Calculus BC, Unit 9, topic 9.1, Defining and Differentiating Parametric Equations. Calculus AB does not include this unit.
"""
    ),
    "scatter": _s(
        """
This is the scatter plate. Large print: SCATTER. Braille: scatter.
Beside the title, the large print reads MADE UP, and the braille reads: made up. These eight points are not measurements. They were typed in so the least-squares line would be exactly y equals x plus 1.
The domes are the points. Reading x from 1 through 8, the y values are 3, 2, 3, 6, 7, 6, 7, and 10.
The ladder is the least-squares line, y equals x plus 1. It is lower than the domes, and it stops short of each dome so you can feel the point by itself. The scales match, so that slope feels like 45 degrees.
On the horizontal axis, ticks sit at 2, 4, 6, and 8. Braille marks 6 and 8; there was no clear room for 2 and 4. On the vertical axis, braille marks 2, 6, and 10.
The tone file plays the eight points as separate notes, left to right, then the line.
AP Statistics, from the Course and Exam Description effective Fall 2026, Unit 5, Regression Analysis, topic 5.5, Least-Squares Regression. The 2019 description called this Unit 2, Exploring Two-Variable Data.
"""
    ),
    "clt_pop": _s(
        """
This is the population plate. Large print: POPULATION. Braille: population.
Five blocks stand for a made-up population. The values, from the left, are 0, 1, 2, 3, and 4. The weights are 9, 5, 3, 2, and 1 out of 20. The left block is the tall one. The right block is the short one. The distribution is skewed to the right.
These weights were chosen so the mean is 21 twentieths, that is 1.05, and so the later plates can be computed exactly. They are not a class of students and not a survey.
Each bar grows up the plate from a baseline. A longer bar is a larger probability. This is not a block standing up off the plate.
Large print 25 and 50, to the left, mark probability 25 percent and 50 percent. Braille 25 sits under the large print 25. There was no room for a braille 50 under the large print 50. The same two marks, and the same millimeters for the same probability, are used on the one-draw, five-draw, and thirty-draw plates. Compare lengths across those plates.
Braille numbers with a number sign mark 0, 1, 2, 3, and 4 along the baseline. Each bar is centered on its tick. This is a one-quadrant plot, so the number sign stays.
A bar that would be shorter than 2.4 millimeters is drawn at 2.4 millimeters, so the tail is still present and a little exaggerated.
The tone file plays the five probabilities as notes.
These four plates are full plates, not tiles in the swap frame. The bars need the room.
AP Statistics, Course and Exam Description effective Fall 2026, Unit 2, topic 2.12, Sampling Distributions and the Central Limit Theorem. The 2019 description put this in Unit 5, topic 5.7.
"""
    ),
    "clt_n1": _s(
        """
This is the one-draw plate. Large print: ONE DRAW. Braille: one draw.
It is the sampling distribution of the sample mean when the sample has one observation. One draw is a single value from the population, so the five bars have the same lengths as the population plate: weights 9, 5, 3, 2, and 1. They use the same baseline and the same 25 and 50 percent ticks.
The mean is still 1.05. The spread is still the population's spread.
Nothing was simulated. There is no random seed. The bars are the exact probabilities.
AP Statistics, Fall 2026 Unit 2, topic 2.12. The 2019 description: Unit 5, topic 5.7.
"""
    ),
    "clt_n5": _s(
        """
This is the five-draw plate. Large print: FIVE DRAWS. Braille: five draws.
Each bar is a bin of width one fifth for the mean of a sample of five draws from the made-up population. Each bin is centered on a multiple of one fifth, so the bar for a mean of exactly 1 sits on the 1 tick. The bars grow up from the same baseline, on the same 25 and 50 percent scale, as the other sampling plates.
The distribution was computed by convolving the weights 9, 5, 3, 2, and 1 exactly five times, in integers. It is not a simulation and it has no random seed.
The mean is still 1.05. The variance is the population variance divided by 5, so the bars make a wider hump than the thirty-draw plate and a smoother shape than the five spikes of the population. Bins under probability 0.01 are left off.
The tone file plays the bins that were kept, left to right.
AP Statistics, Fall 2026 Unit 2, topic 2.12.
"""
    ),
    "clt_n30": _s(
        """
This is the thirty-draw plate. Large print: THIRTY DRAWS. Braille: thirty draws.
Same population, same axis, same exact convolution, now for the mean of 30 draws. The variance is the population variance divided by 30.
The bars make a narrow mound near 1.05: short, then taller, then tallest, then shorter again. That is the bell. The same 25 and 50 percent ticks are on this plate, so a bar here that matches a bar on the population plate is the same probability, not a bar that was stretched to fill the plate.
The mean is still exactly 21 twentieths. Bins are one fifth wide, centered on multiples of one fifth, so the tallest bar sits on the 1 tick. Bins under probability 0.01 are omitted. The variance is the population variance divided by 30.
The tone file plays the remaining bins from left to right.
AP Statistics, Fall 2026 Unit 2, topic 2.12, Sampling Distributions and the Central Limit Theorem.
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

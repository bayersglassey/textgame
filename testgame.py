#!/usr/bin/env python
from textgame import Location, Door, Item, Actor, main

kitchen = Location('Kitchen', 'A cozy little place.')
porch1 = Location('Porch', 'Just outside of the kitchen.')
porch2 = Location('Porch', 'Down the porch towards the back yard.')
patio = Location('Patio', 'A little patio just outside the back door. '
    'You can see the back yard over a short fence.')
yard1 = Location('Yard',
    'In the back yard, next to the patio at the back of the house, '
    'and the porch alongside of the house. '
    'A short fence separates the yard from the patio.')
porch_stairs = Location('Stairs', 'A few stairs leading down from the porch. '
    'A gate opens into the driveway.')
porch_gate = Door('Gate', 'A gate between the porch and the driveway.')
driveway = Location('Driveway', 'A smallish driveway, sloping down to the front street. '
    'A grey car is here.')
plum = Item('Plum', 'There is a bluish-purple plum here.')
fig = Item('Fig', 'There is a little fig here.')

kitchen.add_bilink(porch1)
porch1.add_bilink(porch2, 'Yard')
porch1.add_bilink(porch_stairs)
porch_stairs.add_bilink(porch_gate)
porch_gate.add_bilink(driveway)
porch2.add_bilink(patio)
porch2.add_bilink(yard1)
yard1.add_link(plum)
yard1.add_link(fig)


if __name__ == '__main__':

    actor = Actor('Someone')
    main(kitchen, actor)

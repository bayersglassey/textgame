#!/usr/bin/env python
import sys
from argparse import ArgumentParser


class Link:

    def __init__(self, location, title=None):
        self.title = title if title is not None else location.title
        self.location = location

    def __str__(self):
        return self.title

    def __repr__(self):
        return f"{self.__class__.__name__}({self.location})"


class Location:

    def __init__(self, title='Location', description=None):
        self.title = title
        self.description = description
        self.links = []

    def __str__(self):
        return self.title

    def __repr__(self):
        return f"{self.__class__.__name__}({self.title})"

    def child_of(self, other):
        return self is other

    def add_link(self, other, title=None):
        self.links.append(Link(other, title))

    def add_bilink(self, other, self_title=None, other_title=None):
        self.links.append(Link(other, self_title))
        other.links.append(Link(self, other_title))

    def find_link(self, other):
        for link in self.links:
            if link.location is other:
                return link
        return None

    def remove_link(self, other):
        link = self.find_link(other)
        if link is not None:
            self.links.remove(link)
            return link
        return None

    def describe(self):
        if self.description is not None:
            print()
            print(self.description)

    def describe_links(self):
        for link in self.links:
            print(f"  * {link}")

    def move_to(self, other):
        return other.move_from(self)

    def move_from(self, other):
        return self

    def do(self, cmd, actor):
        for link in self.links:
            if cmd.lower() == link.title.lower():
                print(f"Moved from {self} to {link}!")
                return self.move_to(link.location)
        else:
            return self.unrecognized(cmd)
        return self

    def unrecognized(self, cmd):
        print("I'm not sure what you mean.")
        return self


class Interactor(Location):

    previous_location = None

    def child_of(self, other):
        if self is other:
            return True
        if self.previous_location is not None:
            return self.previous_location.child_of(other)
        return False

    def describe_links(self):
        super().describe_links()
        print(f"  * Back (to: {self.previous_location})")

    def move_from(self, other):

        # HACK!..
        # We really want to return a *new* object here, I think...
        self.previous_location = other

        return self

    def do(self, cmd, actor):
        if cmd == 'back' or cmd == self.previous_location.title.lower():
            return self.previous_location
        return super().do(cmd, actor)


class Item(Interactor):

    taken = False

    def describe_links(self):
        super().describe_links()
        if self.taken:
            print(f"  * Drop")
        else:
            print(f"  * Take")

    def do(self, cmd, actor):
        if cmd == 'drop':
            if not self.taken:
                print("Already dropped!")
                return self
            else:
                # HACK: we assume we're in actor.inventory
                # (that is, that self.previous_location is actor.inventory)
                actor.inventory.previous_location.add_link(self)
                actor.inventory.remove_link(self)
                self.taken = False
                print("Ok, dropped!")
                return self.previous_location
        elif cmd == 'take':
            if self.taken:
                print("Already taken!")
                return self
            else:
                self.previous_location.remove_link(self)
                actor.inventory.add_link(self)
                self.taken = True
                print("Ok, taken!")
                return self.previous_location
        return super().do(cmd, actor)


class Door(Interactor):

    open = False

    def describe_links(self):
        # Don't use super(), specifically we skip over Interactor
        # (because it would show self.links even if we are closed)
        if self.open:
            print("  * Close")
        else:
            print("  * Open")
        if self.open:
            Location.describe_links(self)
        else:
            print(f"  * {self.previous_location}")

    def do(self, cmd, actor):
        if cmd == 'open':
            if self.open:
                print("Already open!")
            else:
                print("Ok, opened!")
                self.open = True
            return self
        elif cmd == 'close':
            if not self.open:
                print("Already closed!")
            else:
                print("Ok, closed!")
                self.open = False
            return self
        else:
            if self.open:
                return super().do(cmd, actor)
            elif cmd == self.previous_location.title.lower():
                return self.previous_location


class Inventory(Interactor):
    pass


class Actor:

    def __init__(self, title):
        self.title = title
        self.inventory = Inventory("Inventory", f"The inventory of: {title}")

    def __str__(self):
        return self.title

    def __repr__(self):
        return f"{self.__class__.__name__}({self.title})"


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


def print_title(title):
    SCW = 80
    left = f"----- {title} "
    right = '-' * (SCW - len(left))
    print(left + right)


def parse_args():
    parser = ArgumentParser()
    parser.add_argument('--debug', '-d', action='store_true')
    return parser.parse_args()


if __name__ == '__main__':

    opts = parse_args()

    location = kitchen
    actor = Actor('Someone')

    while True:
        print()
        print_title(location.title)
        location.describe()
        print()
        print("Exits:")
        location.describe_links()
        print()
        cmd = input("Your command? ")
        if cmd == 'quit':
            break
        elif cmd in ('i', 'inventory') and not location.child_of(actor.inventory):
            actor.inventory.move_from(location)
            location = actor.inventory
        else:
            location = location.do(cmd, actor)

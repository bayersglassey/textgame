#!/usr/bin/env python
import sys
from argparse import ArgumentParser


class BadInput(Exception):
    """Indicates bad user input, e.g. parse error, or naming a location which
    doesn't exist, etc."""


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

    def get_links(self):
        # We copy the list of links so that subclasses overriding this method
        # can modify the list.
        return self.links.copy()

    def get_actions(self):
        # Return a list of "actions" -- strings to be displayed, which look
        # like links, but are actually references to methods of this class,
        # to be run when that action is selected by user.
        # See also: action
        return []

    def describe(self):
        if self.description is not None:
            print()
            print(self.description)

    def move_to(self, other):
        return other.move_from(self)

    def move_from(self, other):
        return self

    def action(self, cmd, actor):
        method = getattr(self, "do_" + cmd)
        return method(actor)

    def unrecognized(self, cmd):
        print("I'm not sure what you mean.")
        raise BadInput("Unrecognized command")


class Interactor(Location):

    previous_location = None

    def child_of(self, other):
        if self is other:
            return True
        if self.previous_location is not None:
            return self.previous_location.child_of(other)
        return False

    def move_from(self, other):

        # HACK!..
        # We really want to return a *new* object here, I think...
        self.previous_location = other

        return self

    def describe(self):
        super().describe()
        print()
        print(f"Previous location: {self.previous_location}")

    def get_actions(self):
        actions = super().get_actions()
        actions.append("Back")
        return actions

    def do_back(self, actor):
        return self.previous_location


class Item(Interactor):

    taken = False

    def get_actions(self):
        actions = super().get_actions()
        actions.append("Drop" if self.taken else "Take")
        return actions

    def do_drop(self, actor):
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

    def do_take(self, actor):
        if self.taken:
            print("Already taken!")
            return self
        else:
            self.previous_location.remove_link(self)
            actor.inventory.add_link(self)
            self.taken = True
            print("Ok, taken!")
            return self.previous_location


class Door(Interactor):

    open = False

    def get_links(self):
        if self.open:
            return super().get_links()
        return []

    def get_actions(self):
        actions = super().get_actions()
        actions.append("Close" if self.open else "Open")
        return actions

    def do_open(self, actor):
        if self.open:
            print("Already open!")
        else:
            print("Ok, opened!")
            self.open = True
        return self

    def do_close(self, actor):
        if not self.open:
            print("Already closed!")
        else:
            print("Ok, closed!")
            self.open = False
        return self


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

    quit = False
    while not quit:
        links = location.get_links()
        actions = location.get_actions()

        # Display location's description
        print()
        print_title(location.title)
        location.describe()
        if links:
            print()
            print("Exits:")
            for link in links:
                print(f"  * {link}")
        if actions:
            print()
            print("Actions:")
            for action in actions:
                print(f"  * {action}")

        # Parse a command
        # (As many times as it takes to get a legal one)
        get_a_command = True
        while get_a_command:

            # Set to True to continue the loop
            get_a_command = False

            print()
            cmd = input("Your command? ")

            if cmd == 'quit':
                quit = True
                break

            if cmd in ('i', 'inventory'):
                if location.child_of(actor.inventory):
                    print("Already in the inventory.")
                    get_a_command = True
                    continue
                actor.inventory.move_from(location)
                location = actor.inventory
                break

            try:
                # This is our "parser".
                # Except it doesn't actually do any parsing...
                # It just matches user's entered command against links
                # and actions.
                for action in actions:
                    if cmd == action.lower():
                        location = location.action(cmd, actor)
                        break
                else:
                    for link in links:
                        if cmd.lower() == link.title.lower():
                            print(f"Moved from {location} to {link}!")
                            location = location.move_to(link.location)
                            break
                    else:
                        print("I'm not sure what you mean.")
                        raise BadInput("Unrecognized command")
            except BadInput:
                get_a_command = True

from passage import formation, batch, invitation, exchange, onwards, S, M, R
from support import need, cut


def centers(world, actor):
    return list(world.people[actor].germ.centers.values())


def pop_cloth_contact(arm):
    contacts = centers(arm, M)[0].contacts
    last = contacts.pop()
    return lambda: contacts.append(last)


def clear_paper_uses(arm):
    uses = centers(arm, M)[1].uses
    saved = uses[:]
    uses.clear()
    return lambda: uses.extend(saved)


def clear_body_access(arm, actor):
    available = arm.bodies[actor].access
    arm.bodies[actor].access = False
    return lambda: setattr(arm.bodies[actor], 'access', available)


def pop_public_witness(arm):
    c = centers(arm, M)[1]
    last = c.members.pop()
    need(last == len(arm.people[M].log) and last not in c.exercise, 'witness')
    return lambda: c.members.append(last)


def remove_grouped_exercise(arm):
    c, = centers(arm, R)
    need(len(c.uses) == 2, 'single and grouped exercises expected')
    last = c.uses.pop()
    return lambda: c.uses.append(last)


def zero_stamina(arm, actor):
    stamina = arm.bodies[actor].stamina
    arm.bodies[actor].stamina = 0
    return lambda: setattr(arm.bodies[actor], 'stamina', stamina)


def remove_house_access(arm, actor):
    arm.access.remove(actor)
    return lambda: arm.access.add(actor)


def transfer_priority(arm):
    need(arm.owner == S, 'unexpected owner')
    arm.owner = M
    return lambda: setattr(arm, 'owner', S)


def base_world():
    world = formation()
    batch(world)
    invitation(world)
    return world


def exposure_world():
    world = formation(watched=False)
    batch(world)
    invitation(world)
    exchange(world)
    return world


def initial_cuts(world):
    return {
        'm_cloth_contacts': cut(
            world, pop_cloth_contact, lambda h: exchange(h)[0]),
        'm_paper_uses': cut(
            world, clear_paper_uses, lambda h: exchange(h)[0]),
        'm_body_access': cut(
            world, lambda arm: clear_body_access(arm, M),
            lambda h: exchange(h)[0]),
        'r_body_access': cut(
            world, lambda arm: clear_body_access(arm, R),
            lambda h: exchange(h)[1]),
    }


def later_cuts(world):
    return {
        'm_public_witness': cut(
            world, pop_public_witness, lambda h: onwards(h)['mariam']),
        'r_uses': cut(
            world, remove_grouped_exercise, lambda h: onwards(h)['calc']),
        'm_stamina': cut(
            world, lambda arm: zero_stamina(arm, M),
            lambda h: onwards(h)['mariam']),
    }


def house_access_cut(world):
    return cut(
        world, lambda arm: remove_house_access(arm, M),
        lambda h: onwards(h)['sales'])


def surgery():
    world = base_world()
    cuts = initial_cuts(world)
    exchange(world)
    cuts.update(later_cuts(world))
    cuts['m_house_access'] = house_access_cut(exposure_world())
    world = base_world()
    exchange(world, witness=False)
    cuts['access_changes_answer'] = cut(
        world, lambda arm: remove_house_access(arm, M), lambda h: onwards(h)['reply'])
    world = formation(observed=False)
    batch(world)
    invitation(world)
    exchange(world, witness=False)
    cuts['who_controls_machine'] = cut(world, transfer_priority, lambda h: onwards(h)['reply'])
    need(len(cuts) == 10, 'expected ten distinct cuts')
    return cuts

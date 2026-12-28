# Attachments, equipment and hair

Define sockets and constrained axes in local coordinates. Record the supported mass, allowed play, collision partners and ownership at each event. Match visible resting placement at I and evaluate lag and contacts at II. At III feed reaction loads back through the mount.

| Item | Construction | Check |
|---|---|---|
| Earring or pendant | Pivot at the actual hole, offset mass center, limit swing against nearby surfaces | Head turn, neck collision, hair entanglement |
| Necklace or chain | Solve connected links or an inextensible guide with local link orientation. Exclude only intended adjacent contact | Sag, snag, twist, link separation |
| Backpack or scabbard | Rigid payload with multiple compliant strap anchors and a contact shell | Bounce, shoulder pressure, load balance and clearance while sitting |
| Belt and buckle | Tensioned strip through loops with a rigid closure | Sliding, buckle pressure and torso flexion |
| Glasses, hat, helmet | Seat on bridge, ears, band or padding with friction and stops | Tilt, head shake, support gaps and hair clearance |
| Hair or fur | Bind scalp roots and root tangents. Simulate representative guides with stretch, bend, twist, drag and inter-bundle contact. Interpolate render strands | Rapid reversal, shoulder collision and stray render strands |
| Held or holstered prop | Choose a single owner or one coupled constraint system with multiple contact patches | Handoff continuity and grip slip |

For a handoff preserve world pose with new_local = inverse(new_socket_world) * old_world. Transfer linear and angular velocity at release, including angular motion at the attachment offset. Remove the old constraint as the new one takes load. Test grab, turn, stop, drop and reset. Do not apply a parent transform and dynamic integration twice.

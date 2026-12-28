# Level III | Armor

- **Separate rigid and soft parts.** Keep steel plates rigid under ordinary contact. Articulate overlaps, compress padding and transmit reactions to the wearer. Let code enable damage and supply material parameters. For an impact estimate normal energy as 0.5*m_eff*v_n^2 using effective contact mass and relative closing speed. Use energy only for screening. Require a calibrated yield or failure criterion accounting for contact area, geometry, thickness and support before permanent deformation. Default to no permanent damage without such data.

## Assemble a joint

Fit the liner first. Mount plates at their pivots or straps with measured clearance. Sweep the full pose range before dynamics. Identify which plate slides above the other and keep edge contact against neighboring plates, cloth and padding. Limit travel before a hard edge enters the body. If the pose fails, adjust overlap or reduce motion.

Run a press, glancing tap and calibrated load. Log normal and tangential impulses, remaining padding thickness and loads at fasteners. Separate reversible flex, plastic yield, fastener failure and detachment. Without a validated damage model keep the plate rigid and expose the impact event to code. On detachment preserve momentum and remove the released constraint. Restore initial damage and attachment state on reset.

# Water and traffic

The ocean grid concentrates vertices below the camera. Two long swells
displace the surface; the smaller ripples and current streaks use the
weather noise field. The terrain height maps drive shallow water and
breaking foam. Reflections approximate broad hills and the Golden Gate
span using reflected rays, not a second render of every object. The
bridge plane assumes the same 0.10 radian rotation as the model.

Two freighters and four ferries follow fictional circuits. Their wakes
use the same swell phase as the water, but follow the vessel heading
rather than recording a trail through turns. Bridge cars share one
instanced mesh. These are decorative, not collision objects; ocean
clearance remains relative to mean sea level.

After import, run `godot --headless --path . -s tests/harbor.gd` to
check the routes and traffic. A display run also checks the rendered
instance transform. Fly east through the Gate at dawn to see the tower
reflections, wakes and sunlight. Follow the Marin shore to inspect foam.

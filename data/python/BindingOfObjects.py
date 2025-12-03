import math
import miniscroll
import orx
import random

from enum import Enum

class Direction(Enum):
  North = "North"
  South = "South"
  East = "East"
  West = "West"

DIRECTIONS: list[Direction] = [value for _, value in Direction.__dict__.items()]

def _random_direction() -> Direction:
  return random.choice(DIRECTIONS)

class EnemyBug(miniscroll.Mini):
  def on_create(self) -> None:
    # Initialize the time since changing direction
    self._time_since_direction_change = 0.0
    # Initial movement direction
    self._direction = _random_direction()
    # Get movement speed from config
    self._movement_speed = orx.config.get_float("MovementSpeed")
    # Get direction change time interval from config
    self._direction_change_interval = orx.config.get_float("DirectionChangeInterval")

  def on_update(self, dt: float):
    speed = orx.vector.Vector(0, 0, 0)

    # Set rotation, flip, and speed based on the object's current direction
    # of movement
    match self._direction:
      case Direction.North:
        speed.y = -self._movement_speed
        self.o.set_rotation(math.radians(270))
        self.o.set_flip(False, False)
      case Direction.South:
        speed.y = self._movement_speed
        self.o.set_rotation(math.radians(90))
        self.o.set_flip(False, False)
      case Direction.West:
        speed.x = -self._movement_speed
        self.o.set_rotation(0)
        self.o.set_flip(True, False)
      case Direction.East:
        speed.x = self._movement_speed
        self.o.set_rotation(0)
        self.o.set_flip(False, False)

    # Update object's movement speed
    self.o.set_speed(speed)

    # Update time since the direction has changed
    self._time_since_direction_change += dt
    # Time since direction change exceeds interval of direction change?
    if self._time_since_direction_change >= self._direction_change_interval:
      # Reset the time since direction change
      self._time_since_direction_change = 0
      # Pick a new movement direction
      self._direction = _random_direction()

class Hero(miniscroll.Mini):
  def on_create(self) -> None:
    # Get movement speed from config
    self._movement_speed = orx.config.get_float("MovementSpeed")

  def on_update(self, dt: float) -> None:
    # Use movement input to define a movement direction vector
    input_x = orx.input.get_value("MoveRight") - orx.input.get_value("MoveLeft")
    input_y = orx.input.get_value("MoveDown") - orx.input.get_value("MoveUp")
    input_direction = orx.vector.Vector(input_x, input_y, 0)

    if input_direction.size() > 1.0:
      # Normalize the vector to avoid movement that's too fast on diagonals
      input_direction.normalize()

    # Update the object's speed using the input direction scaled to our
    # movement speed
    self.o.set_speed(input_direction * self._movement_speed)

  def on_collide(self, collision: miniscroll.Collision) -> None:
    # Add a flash effect
    self.o.add_fx("FX-Flash")

def init():
  # Register object config section names with miniscroll classes
  miniscroll.classes = {
    "O-Hero": Hero,
    "O-EnemyBug": EnemyBug,
  }

  # Push [Main] as the default config section
  orx.config.push_section("Main")

  # Create viewports defined in [Main]
  for i in range(0, orx.config.get_list_count("ViewportList")):
    orx.viewport.create_from_config(orx.config.get_string("ViewportList", i))

  # Create the scene
  orx.object.create_from_config("Scene");

def update(dt: float):
  # Check to see if we should quit the game
  if orx.input.has_been_activated("Quit"):
    orx.close()

def camera_update(dt: float):
  # Get camera proxy control object
  with orx.config.Section("MainCamera"):
    id = orx.config.get_guid("ID")
  camera = orx.object.from_guid(id)
  if camera is not None:
    # Round camera position
    position = camera.get_position()
    position.round()
    camera.set_position(position)

# Register camera update callback
orx.on_camera_update = camera_update

# Setup engine callbacks for miniscroll
miniscroll.setup(init, update)

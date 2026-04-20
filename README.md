# Rhino Pinch Cloth MVP

Mac camera hand pinch interaction prototype for Rhino/Grasshopper cloth grab.

## Files

- `vision_sender.py`: camera + MediaPipe hand tracking, sends UDP JSON.
- `run_sender.sh`: create venv, install deps, run sender.
- `gh/udp_receiver_ghpython.py`: GhPython receiver for UDP packets.
- `gh/grab_controller_ghpython.py`: GhPython grab state controller.

## Quick Start

1. Open Rhino + Grasshopper.
2. Build a cloth mesh and Kangaroo solver graph.
3. Add a GhPython component and paste `gh/udp_receiver_ghpython.py`.
   - Inputs: `run` (bool), `port` (int, default `5055`)
4. Add another GhPython component and paste `gh/grab_controller_ghpython.py`.
   - Inputs: `cloth_points`, `pinch`, `x`, `y`, `plane`, `width`, `height`
5. In Kangaroo goals:
   - Use regular cloth goals: edge length + gravity + collision.
   - Add dynamic anchor logic:
     - when `anchor_on = True`, anchor `cloth_points[grabbed_index]` to `anchor_pt`
     - when `anchor_on = False`, disable/remove this anchor
6. Start sender:
   - `./run_sender.sh`

## Data Packet

UDP JSON example (127.0.0.1:5055):

```json
{
  "pinch": true,
  "x": 0.42,
  "y": 0.61,
  "z": 0.0,
  "confidence": 0.89,
  "dist": 0.031,
  "ts": 1772458000.12
}
```

## Notes

- Use low cloth resolution first (e.g. 20x20) for stable real-time behavior.
- Tune pinch thresholds in `vision_sender.py` args: `--pinch-on`, `--pinch-off`.
- For smoother behavior, increase damping in Kangaroo and keep `smooth` around `0.25`.

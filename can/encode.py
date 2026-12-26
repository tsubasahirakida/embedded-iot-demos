"""DBC を使って、値を CAN の8バイトに詰める。"""
import json
from pathlib import Path

import cantools

HERE = Path(__file__).parent
db = cantools.database.load_file(HERE / "vehicle.dbc")
message = db.get_message_by_name("VehicleStatus")

values = {"Speed": 42.5, "Rpm": 2200, "CoolantTemp": 90, "Gear": 3, "Brake": 1}
data = message.encode(values)

print(f"id   = 0x{message.frame_id:03X}")
print(f"data = {data.hex(' ')}  ({len(data)} bytes)")
for i, byte in enumerate(data):
    print(f"  byte {i}: 0x{byte:02x} = {byte:08b}")
print("decode:", message.decode(data))

text = json.dumps(values, separators=(",", ":"))
print(f"JSON = {text}  ({len(text.encode())} bytes)")

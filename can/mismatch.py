"""同じ8バイトを、正しい DBC とずれた DBC で読み比べる。"""
from pathlib import Path

import cantools

HERE = Path(__file__).parent
right = cantools.database.load_file(HERE / "vehicle.dbc")
wrong = cantools.database.load_file(HERE / "vehicle_wrong.dbc")

values = {"Speed": 42.5, "Rpm": 2200, "CoolantTemp": 90, "Gear": 3, "Brake": 1}
data = right.encode_message("VehicleStatus", values)

print(f"data  = {data.hex(' ')}")
print("right:", right.decode_message("VehicleStatus", data))
print("wrong:", wrong.decode_message("VehicleStatus", data))

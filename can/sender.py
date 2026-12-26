"""送る ECU。UDP マルチキャストの仮想バスに、100 ミリ秒ごとに送る。"""
import time
from pathlib import Path

import can
import cantools

HERE = Path(__file__).parent
db = cantools.database.load_file(HERE / "vehicle.dbc")
message = db.get_message_by_name("VehicleStatus")

# hop_limit=0 は、パケットをこの Mac の外に出さない指定
with can.Bus(channel="239.74.163.2", interface="udp_multicast", hop_limit=0) as bus:
    speed = 40.0
    for _ in range(50):
        values = {"Speed": speed, "Rpm": 2200, "CoolantTemp": 90, "Gear": 3, "Brake": 0}
        bus.send(can.Message(
            arbitration_id=message.frame_id,
            data=message.encode(values),
            is_extended_id=False,
        ))
        speed += 0.1
        time.sleep(0.1)

print("sent 50 frames")

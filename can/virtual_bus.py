"""1つのプロセスの中の仮想バスで、送る ECU と受ける ECU を動かす。"""
import time
from pathlib import Path

import can
import cantools

HERE = Path(__file__).parent
db = cantools.database.load_file(HERE / "vehicle.dbc")
message = db.get_message_by_name("VehicleStatus")


def make_frame(speed):
    values = {"Speed": speed, "Rpm": 2200, "CoolantTemp": 90, "Gear": 3, "Brake": 0}
    return can.Message(
        arbitration_id=message.frame_id,
        data=message.encode(values),
        is_extended_id=False,
    )


with can.Bus("car", interface="virtual") as engine, can.Bus("car", interface="virtual") as meter:
    # 100 ミリ秒ごとに送り続ける
    task = engine.send_periodic(make_frame(40.0), period=0.1)

    start = time.monotonic()
    for i in range(6):
        rx = meter.recv(timeout=1)
        speed = db.decode_message(rx.arbitration_id, rx.data)["Speed"]
        elapsed = time.monotonic() - start
        print(f"{elapsed:5.2f}s  id=0x{rx.arbitration_id:03X}  {rx.data.hex(' ')}  Speed={speed}")
        if i == 2:
            # 値が変わったら、送る中身を差し替える
            task.modify_data(make_frame(45.0))

    task.stop()

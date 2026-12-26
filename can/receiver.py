"""受ける ECU。引数の DBC を使って読む。"""
import sys
from pathlib import Path

import can
import cantools

HERE = Path(__file__).parent
dbc = sys.argv[1] if len(sys.argv) > 1 else "vehicle.dbc"
db = cantools.database.load_file(HERE / dbc)

with can.Bus(channel="239.74.163.2", interface="udp_multicast") as bus:
    print(f"waiting... (dbc={dbc})", flush=True)
    for _ in range(5):
        rx = bus.recv(timeout=30)
        if rx is None:
            sys.exit("timeout: no frame")
        values = db.decode_message(rx.arbitration_id, rx.data, decode_choices=False)
        print(
            f"{rx.data.hex(' ')}  "
            f"Speed={values['Speed']:.2f} Rpm={values['Rpm']} CoolantTemp={values['CoolantTemp']}",
            flush=True,
        )

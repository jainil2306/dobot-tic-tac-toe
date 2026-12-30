
# version: Python3
# NEXUS ROBOT ARENA - DOBOT CONTROLLER

from DobotEDU import *
import socket
import time
import math

# ==========================================
# 1. ROBOT SETTINGS
# ==========================================

HOST = "127.0.0.1"
PORT = 5005

PEN_UP = 28.3
PEN_DOWN = 8.26
TRANSIT_Z = 60.0
R_ANGLE = -2.3

X_SIZE = 8.0
O_RADIUS = 9.0
O_SEGMENTS = 24

# ==========================================
# 2. VERIFIED COORDINATES
# ==========================================

CELLS = {
    "top_left":      (357.3, 38.6),
    "top_middle":    (357.3, -6.0),
    "top_right":     (357.3, -38.3),

    "middle_left":   (319.9, 38.0),
    "center":        (319.9, -6.0),
    "middle_right":  (317.2, -42.0),

    "bottom_left":   (280.1, 40.7),
    "bottom_middle": (280.1, -1.7),
    "bottom_right":  (280.1, -40.8)
}

# ==========================================
# 3. ROBOT MOVEMENT
# ==========================================

def move_robot(x, y, z):

    result = m_lite.set_ptpcmd(
        ptp_mode=2,
        x=x,
        y=y,
        z=z,
        r=R_ANGLE
    )

    if result is False:
        raise RuntimeError("Robot movement failed")

    time.sleep(0.7)


# ==========================================
# 4. SAFE CELL APPROACH
# ==========================================

def prepare_cell(x, y):

    pose = m_lite.get_pose("COM10")

    move_robot(
        pose["x"],
        pose["y"],
        TRANSIT_Z
    )

    move_robot(x, y, TRANSIT_Z)

    move_robot(x, y, PEN_UP)


# ==========================================
# 5. DRAW X
# ==========================================

def draw_x(cell):

    if cell not in CELLS:
        raise ValueError("Invalid cell: " + cell)

    x, y = CELLS[cell]
    s = X_SIZE

    print("Drawing X:", cell)

    prepare_cell(x, y)

    # First diagonal
    move_robot(x-s, y-s, PEN_UP)
    move_robot(x-s, y-s, PEN_DOWN)

    move_robot(x+s, y+s, PEN_DOWN)

    move_robot(x+s, y+s, PEN_UP)

    # Second diagonal
    move_robot(x-s, y+s, PEN_UP)
    move_robot(x-s, y+s, PEN_DOWN)

    move_robot(x+s, y-s, PEN_DOWN)

    move_robot(x+s, y-s, PEN_UP)

    print("X completed:", cell)


# ==========================================
# 6. DRAW O
# ==========================================

def draw_o(cell):

    if cell not in CELLS:
        raise ValueError("Invalid cell: " + cell)

    x, y = CELLS[cell]
    radius = O_RADIUS

    print("Drawing O:", cell)

    prepare_cell(x, y)

    start_x = x + radius
    start_y = y

    move_robot(start_x, start_y, PEN_UP)
    move_robot(start_x, start_y, PEN_DOWN)

    for i in range(1, O_SEGMENTS + 1):

        angle = 2 * math.pi * i / O_SEGMENTS

        px = x + radius * math.cos(angle)
        py = y + radius * math.sin(angle)

        move_robot(px, py, PEN_DOWN)

    move_robot(start_x, start_y, PEN_UP)

    print("O completed:", cell)


# ==========================================
# 7. COMMAND PROCESSOR
# ==========================================

def process_command(command):

    command = command.strip()

    if command == "PING":

        return "PONG: DOBOT READY"

    elif command.startswith("DRAW_X,"):

        cell = command.split(",", 1)[1].strip()

        draw_x(cell)

        return "DONE:X:" + cell

    elif command.startswith("DRAW_O,"):

        cell = command.split(",", 1)[1].strip()

        draw_o(cell)

        return "DONE:O:" + cell

    else:

        return "ERROR: UNKNOWN COMMAND"


# ==========================================
# 8. TCP SERVER
# ==========================================

server = socket.socket(
    socket.AF_INET,
    socket.SOCK_STREAM
)

server.setsockopt(
    socket.SOL_SOCKET,
    socket.SO_REUSEADDR,
    1
)

server.bind((HOST, PORT))
server.listen(5)

print("================================")
print(" NEXUS ROBOT ARENA")
print(" DOBOT CONTROLLER READY")
print("================================")

print("Robot pose:", m_lite.get_pose("COM10"))
print("Pen up:", PEN_UP)
print("Pen down:", PEN_DOWN)

try:

    while True:

        connection, address = server.accept()

        print("CONNECTED:", address)

        try:

            data = connection.recv(1024)

            if not data:
                continue

            command = data.decode().strip()

            print("COMMAND:", command)

            try:

                response = process_command(command)

            except Exception as error:

                response = "ERROR:" + str(error)
                print("ROBOT ERROR:", error)

            connection.sendall(
                (response + "\n").encode()
            )

            print("RESPONSE:", response)

        finally:

            connection.close()
            print("CLIENT DISCONNECTED")

except KeyboardInterrupt:

    print("SERVER STOPPED")

finally:

    server.close()

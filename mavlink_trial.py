from pymavlink import mavutil

address = "udpin:127.0.0.1:14551"
vehicle = mavutil.mavlink_connection(address)

print("Heartbeat bekleniyor...")
vehicle.wait_heartbeat(timeout=10)
print("Bağlandı! sistem:", vehicle.target_system)
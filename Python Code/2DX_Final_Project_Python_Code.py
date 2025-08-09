import serial
import numpy as np
import math
import open3d as o3d

# Modify the following line with your own serial port details
s = serial.Serial('COM4', 115200, timeout=10)
print("Opening: " + s.name)

# Reset the buffers
s.reset_output_buffer()
s.reset_input_buffer()

# Wait for user's signal to start the program
input("Press Enter to start communication...")

# Send the start command to the MCU
s.write('s'.encode())


f = open("project2_2dx_1.xyz", "w")

numberOfSlices = 3 # Number of slices (z layers)
z = 0
empty_threshold = 4  # Number of consecutive empty lines to indicate end of a slice

print("Waiting for data to begin...")

# Process each slice
for slice_index in range(numberOfSlices):
    print(f"\nRecording slice {slice_index+1} of {numberOfSlices}...")
    consecutive_empty = 0
    
    # Wait for the first non-empty line to start this slice
    while True:
        line = s.readline().decode().strip()
        if line:
            try:
                distance, angle = map(float, line.split(','))
                x = distance * math.cos(angle)
                y = distance * math.sin(angle)
                f.write(f"{x} {y} {z}\n")
                print(f"Recorded: Distance: {distance} mm, Angle: {angle}")
            except ValueError:
                print(f"Invalid data: {line}")
            consecutive_empty = 0  # reset counter
            break
        else:
            print("Waiting for data...")
    
    # Now keep reading and processing lines for this slice
    while consecutive_empty < empty_threshold:
        line = s.readline().decode().strip()
        if line:
            try:
                distance, angle = map(float, line.split(','))
                x = distance * math.cos(angle)
                y = distance * math.sin(angle)
                f.write(f"{x} {y} {z}\n")
                print(f"Recorded: Distance: {distance} mm, Angle: {angle}")
            except ValueError:
                print(f"Invalid data: {line}")
            consecutive_empty = 0  # reset counter if valid data arrives
        else:
            consecutive_empty += 1

    remaining = numberOfSlices - slice_index - 1
    print(f"Slice complete. {remaining} slice(s) remaining.")
    z += 500  # Increase z for the next slice

f.close()

print("Data recording complete. Proceeding to plot data.")


pcd = o3d.io.read_point_cloud("project2_2dx_1.xyz", format="xyz")
print("Visualizing the point cloud...")
o3d.visualization.draw_geometries([pcd])

# ---- Build a lineset to connect the points ----
points = np.asarray(pcd.points)
num_points = len(points)
print(f"Total points: {num_points}")

# Create an index list for the vertices
vertex_indices = list(range(num_points))
lines = []

# 1. Connect each consecutive point (to visualize the overall ordering)
for i in range(num_points - 1):
    lines.append([vertex_indices[i], vertex_indices[i + 1]])

# 2. Connect points within each slice to form closed loops
slice_size = int(num_points / numberOfSlices)
print(f"Slice size (points per slice): {slice_size}")
start_index = 0
for s_idx in range(numberOfSlices):
    for i in range(1, slice_size):
        lines.append([vertex_indices[start_index + i - 1], vertex_indices[start_index + i]])
    # Close the loop
    lines.append([vertex_indices[start_index + slice_size - 1], vertex_indices[start_index]])
    start_index += slice_size

# 3. Connect corresponding vertices between adjacent slices
start_index = 0
for s_idx in range(numberOfSlices - 1):
    for i in range(slice_size):
        try:
            lines.append([vertex_indices[start_index + i], vertex_indices[start_index + slice_size + i]])
        except IndexError:
            print("IndexError in inter-slice connection")
    start_index += slice_size


line_set = o3d.geometry.LineSet(
    points=o3d.utility.Vector3dVector(points),
    lines=o3d.utility.Vector2iVector(lines)
)

print("Visualizing the lineset...")
o3d.visualization.draw_geometries([line_set])

print("Closing: " + s.name)
s.close()

